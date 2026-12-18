#include "bootloader.h"

#include <string.h>

#include "hash.h"
#include "zeroize.h"

static size_t fw_slot_offset(fw_slot_t slot)
{
    return slot == FW_SLOT_A ? 0u : FW_SLOT_IMAGE_MAX;
}

static uint32_t fw_metadata_crc(const fw_slot_metadata_t *metadata)
{
    fw_slot_metadata_t copy = *metadata;
    uint32_t crc;

    copy.metadata_crc = 0u;
    crc = fw_crc32((const uint8_t *)&copy, sizeof(copy));
    fw_zeroize(&copy, sizeof(copy));
    return crc;
}

static void fw_metadata_seal(fw_slot_metadata_t *metadata)
{
    metadata->metadata_crc = fw_metadata_crc(metadata);
}

static bool fw_slot_valid_value(fw_slot_t slot)
{
    return slot == FW_SLOT_A || slot == FW_SLOT_B;
}

fw_slot_t fw_bootloader_other_slot(fw_slot_t slot)
{
    return slot == FW_SLOT_A ? FW_SLOT_B : FW_SLOT_A;
}

fw_status_t fw_bootloader_init(fw_bootloader_t *boot, fw_flash_t *flash)
{
    if (boot == NULL || flash == NULL || !flash->initialized) {
        return FW_ERR_INVALID;
    }
    memset(boot, 0, sizeof(*boot));
    boot->flash = flash;
    boot->active = FW_SLOT_A;
    boot->pending = FW_SLOT_B;
    boot->has_pending = false;
    boot->min_version = 0u;
    boot->rollback_count = 0u;
    return FW_OK;
}

fw_status_t fw_bootloader_install(fw_bootloader_t *boot, fw_slot_t slot, uint32_t version,
                                  const uint8_t *image, size_t image_len)
{
    fw_slot_metadata_t metadata;
    fw_status_t status;

    if (boot == NULL || boot->flash == NULL || !fw_slot_valid_value(slot) || version == 0u ||
        image == NULL || image_len == 0u || image_len > FW_SLOT_IMAGE_MAX) {
        return FW_ERR_INVALID;
    }
    if (version < boot->min_version) {
        return FW_ERR_ROLLBACK_VERSION;
    }
    status = fw_flash_erase(boot->flash, fw_slot_offset(slot), FW_SLOT_IMAGE_MAX);
    if (status != FW_OK) {
        return status;
    }
    status = fw_flash_write(boot->flash, fw_slot_offset(slot), image, image_len);
    if (status != FW_OK) {
        memset(&boot->slots[slot], 0, sizeof(boot->slots[slot]));
        return status;
    }
    memset(&metadata, 0, sizeof(metadata));
    metadata.version = version;
    metadata.image_len = (uint32_t)image_len;
    status = fw_sha256(image, image_len, metadata.image_hash);
    if (status != FW_OK) {
        return status;
    }
    metadata.boot_attempts = 0u;
    metadata.confirmed = false;
    metadata.valid = true;
    fw_metadata_seal(&metadata);
    boot->slots[slot] = metadata;
    return fw_bootloader_verify_slot(boot, slot);
}

fw_status_t fw_bootloader_verify_slot(fw_bootloader_t *boot, fw_slot_t slot)
{
    const fw_slot_metadata_t *metadata;
    uint8_t image[FW_SLOT_IMAGE_MAX];
    uint8_t digest[FW_HASH_LEN];
    fw_status_t status;
    bool matches;

    if (boot == NULL || boot->flash == NULL || !fw_slot_valid_value(slot)) {
        return FW_ERR_INVALID;
    }
    metadata = &boot->slots[slot];
    if (!metadata->valid || metadata->version == 0u || metadata->image_len == 0u ||
        metadata->image_len > FW_SLOT_IMAGE_MAX) {
        return FW_ERR_SLOT_CORRUPT;
    }
    if (metadata->metadata_crc != fw_metadata_crc(metadata)) {
        return FW_ERR_SLOT_CORRUPT;
    }
    if (metadata->version < boot->min_version) {
        return FW_ERR_ROLLBACK_VERSION;
    }
    status = fw_flash_read(boot->flash, fw_slot_offset(slot), image, metadata->image_len);
    if (status != FW_OK) {
        fw_zeroize(image, sizeof(image));
        return status;
    }
    status = fw_sha256(image, metadata->image_len, digest);
    fw_zeroize(image, sizeof(image));
    if (status != FW_OK) {
        return status;
    }
    matches = fw_hash_equal(digest, metadata->image_hash);
    fw_zeroize(digest, sizeof(digest));
    return matches ? FW_OK : FW_ERR_SLOT_CORRUPT;
}

fw_status_t fw_bootloader_set_pending(fw_bootloader_t *boot, fw_slot_t slot)
{
    fw_status_t status;

    if (boot == NULL || !fw_slot_valid_value(slot)) {
        return FW_ERR_INVALID;
    }
    status = fw_bootloader_verify_slot(boot, slot);
    if (status != FW_OK) {
        return status;
    }
    boot->pending = slot;
    boot->has_pending = true;
    boot->slots[slot].boot_attempts = 0u;
    boot->slots[slot].confirmed = false;
    fw_metadata_seal(&boot->slots[slot]);
    return FW_OK;
}

fw_status_t fw_bootloader_rollback(fw_bootloader_t *boot, fw_slot_t *selected)
{
    fw_slot_t fallback;
    fw_status_t status;

    if (boot == NULL || selected == NULL) {
        return FW_ERR_INVALID;
    }
    fallback = boot->active;
    if (boot->has_pending && fallback == boot->pending) {
        fallback = fw_bootloader_other_slot(boot->pending);
    }
    if (boot->has_pending) {
        boot->slots[boot->pending].valid = false;
        boot->slots[boot->pending].confirmed = false;
        fw_metadata_seal(&boot->slots[boot->pending]);
        boot->has_pending = false;
        boot->rollback_count++;
    }
    status = fw_bootloader_verify_slot(boot, fallback);
    if (status != FW_OK) {
        return FW_ERR_NO_BOOTABLE_SLOT;
    }
    if (!boot->slots[fallback].confirmed) {
        return FW_ERR_NO_BOOTABLE_SLOT;
    }
    boot->active = fallback;
    boot->slots[fallback].boot_attempts++;
    fw_metadata_seal(&boot->slots[fallback]);
    *selected = fallback;
    return FW_OK;
}

fw_status_t fw_bootloader_select(fw_bootloader_t *boot, fw_slot_t *selected)
{
    fw_status_t status;

    if (boot == NULL || selected == NULL) {
        return FW_ERR_INVALID;
    }
    if (boot->has_pending) {
        fw_slot_t candidate = boot->pending;
        if (boot->slots[candidate].boot_attempts >= FW_MAX_BOOT_ATTEMPTS) {
            return fw_bootloader_rollback(boot, selected);
        }
        status = fw_bootloader_verify_slot(boot, candidate);
        if (status != FW_OK) {
            fw_status_t rollback_status = fw_bootloader_rollback(boot, selected);
            return rollback_status == FW_OK ? FW_ERR_SLOT_CORRUPT : rollback_status;
        }
        boot->slots[candidate].boot_attempts++;
        fw_metadata_seal(&boot->slots[candidate]);
        *selected = candidate;
        return FW_OK;
    }
    status = fw_bootloader_verify_slot(boot, boot->active);
    if (status != FW_OK) {
        fw_slot_t fallback = fw_bootloader_other_slot(boot->active);
        if (boot->slots[fallback].confirmed &&
            fw_bootloader_verify_slot(boot, fallback) == FW_OK) {
            boot->active = fallback;
            boot->rollback_count++;
            boot->slots[fallback].boot_attempts++;
            fw_metadata_seal(&boot->slots[fallback]);
            *selected = fallback;
            return FW_ERR_SLOT_CORRUPT;
        }
        return FW_ERR_NO_BOOTABLE_SLOT;
    }
    if (!boot->slots[boot->active].confirmed) {
        return FW_ERR_NO_BOOTABLE_SLOT;
    }
    boot->slots[boot->active].boot_attempts++;
    fw_metadata_seal(&boot->slots[boot->active]);
    *selected = boot->active;
    return FW_OK;
}

fw_status_t fw_bootloader_confirm(fw_bootloader_t *boot, fw_slot_t slot)
{
    fw_status_t status;

    if (boot == NULL || !fw_slot_valid_value(slot)) {
        return FW_ERR_INVALID;
    }
    status = fw_bootloader_verify_slot(boot, slot);
    if (status != FW_OK) {
        return status;
    }
    boot->slots[slot].confirmed = true;
    boot->slots[slot].boot_attempts = 0u;
    fw_metadata_seal(&boot->slots[slot]);
    boot->active = slot;
    if (boot->has_pending && boot->pending == slot) {
        boot->has_pending = false;
    }
    if (boot->slots[slot].version > boot->min_version) {
        boot->min_version = boot->slots[slot].version;
    }
    return FW_OK;
}
