#ifndef BOOTLOADER_H
#define BOOTLOADER_H

#include "drivers.h"
#include "firmware_types.h"

typedef enum {
    FW_SLOT_A = 0,
    FW_SLOT_B = 1
} fw_slot_t;

typedef struct {
    uint32_t version;
    uint32_t image_len;
    uint8_t image_hash[FW_HASH_LEN];
    uint32_t boot_attempts;
    bool confirmed;
    bool valid;
    uint32_t metadata_crc;
} fw_slot_metadata_t;

typedef struct {
    fw_flash_t *flash;
    fw_slot_metadata_t slots[2];
    fw_slot_t active;
    fw_slot_t pending;
    bool has_pending;
    uint32_t min_version;
    uint32_t rollback_count;
} fw_bootloader_t;

fw_slot_t fw_bootloader_other_slot(fw_slot_t slot);
fw_status_t fw_bootloader_init(fw_bootloader_t *boot, fw_flash_t *flash);
fw_status_t fw_bootloader_install(fw_bootloader_t *boot, fw_slot_t slot, uint32_t version,
                                  const uint8_t *image, size_t image_len);
fw_status_t fw_bootloader_verify_slot(fw_bootloader_t *boot, fw_slot_t slot);
fw_status_t fw_bootloader_set_pending(fw_bootloader_t *boot, fw_slot_t slot);
fw_status_t fw_bootloader_select(fw_bootloader_t *boot, fw_slot_t *selected);
fw_status_t fw_bootloader_confirm(fw_bootloader_t *boot, fw_slot_t slot);
fw_status_t fw_bootloader_rollback(fw_bootloader_t *boot, fw_slot_t *selected);

#endif
