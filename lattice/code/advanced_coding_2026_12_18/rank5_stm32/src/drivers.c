#include "drivers.h"

#include <string.h>

#include "hash.h"
#include "zeroize.h"

fw_status_t fw_uart_init(fw_uart_t *uart)
{
    if (uart == NULL) {
        return FW_ERR_INVALID;
    }
    memset(uart, 0, sizeof(*uart));
    uart->initialized = true;
    return FW_OK;
}

fw_status_t fw_uart_write(fw_uart_t *uart, const uint8_t *data, size_t len)
{
    if (uart == NULL || !uart->initialized || (data == NULL && len > 0u)) {
        return FW_ERR_INVALID;
    }
    if (len > FW_UART_BUFFER_LEN - uart->tx_len) {
        return FW_ERR_IO;
    }
    memcpy(uart->tx + uart->tx_len, data, len);
    uart->tx_len += len;
    return FW_OK;
}

fw_status_t fw_uart_read(fw_uart_t *uart, uint8_t *out, size_t len, size_t *read_len)
{
    size_t available;
    size_t take;

    if (uart == NULL || !uart->initialized || out == NULL || read_len == NULL) {
        return FW_ERR_INVALID;
    }
    available = uart->rx_len - uart->rx_pos;
    take = len < available ? len : available;
    memcpy(out, uart->rx + uart->rx_pos, take);
    uart->rx_pos += take;
    *read_len = take;
    if (uart->rx_pos == uart->rx_len) {
        uart->rx_len = 0u;
        uart->rx_pos = 0u;
        fw_zeroize(uart->rx, sizeof(uart->rx));
    }
    return FW_OK;
}

fw_status_t fw_uart_inject_rx(fw_uart_t *uart, const uint8_t *data, size_t len)
{
    if (uart == NULL || !uart->initialized || (data == NULL && len > 0u)) {
        return FW_ERR_INVALID;
    }
    if (uart->rx_pos > 0u) {
        size_t remaining = uart->rx_len - uart->rx_pos;
        memmove(uart->rx, uart->rx + uart->rx_pos, remaining);
        uart->rx_len = remaining;
        uart->rx_pos = 0u;
    }
    if (len > FW_UART_BUFFER_LEN - uart->rx_len) {
        return FW_ERR_IO;
    }
    memcpy(uart->rx + uart->rx_len, data, len);
    uart->rx_len += len;
    return FW_OK;
}

fw_status_t fw_gpio_init(fw_gpio_t *gpio)
{
    if (gpio == NULL) {
        return FW_ERR_INVALID;
    }
    memset(gpio, 0, sizeof(*gpio));
    gpio->initialized = true;
    return FW_OK;
}

fw_status_t fw_gpio_configure_output(fw_gpio_t *gpio, uint32_t pin)
{
    if (gpio == NULL || !gpio->initialized || pin >= FW_GPIO_PIN_COUNT) {
        return FW_ERR_INVALID;
    }
    gpio->output[pin] = true;
    return FW_OK;
}

fw_status_t fw_gpio_set(fw_gpio_t *gpio, uint32_t pin, bool level)
{
    if (gpio == NULL || !gpio->initialized || pin >= FW_GPIO_PIN_COUNT) {
        return FW_ERR_INVALID;
    }
    if (!gpio->output[pin]) {
        return FW_ERR_STATE;
    }
    gpio->level[pin] = level;
    return FW_OK;
}

fw_status_t fw_gpio_get(const fw_gpio_t *gpio, uint32_t pin, bool *level)
{
    if (gpio == NULL || !gpio->initialized || pin >= FW_GPIO_PIN_COUNT || level == NULL) {
        return FW_ERR_INVALID;
    }
    *level = gpio->level[pin];
    return FW_OK;
}

fw_status_t fw_flash_init(fw_flash_t *flash)
{
    if (flash == NULL) {
        return FW_ERR_INVALID;
    }
    memset(flash->memory, 0xff, sizeof(flash->memory));
    flash->initialized = true;
    flash->fail_next_write = false;
    return FW_OK;
}

fw_status_t fw_flash_erase(fw_flash_t *flash, size_t offset, size_t len)
{
    if (flash == NULL || !flash->initialized || offset > FW_FLASH_LEN ||
        len > FW_FLASH_LEN - offset) {
        return FW_ERR_INVALID;
    }
    memset(flash->memory + offset, 0xff, len);
    return FW_OK;
}

fw_status_t fw_flash_write(fw_flash_t *flash, size_t offset, const uint8_t *data, size_t len)
{
    size_t i;

    if (flash == NULL || !flash->initialized || (data == NULL && len > 0u) ||
        offset > FW_FLASH_LEN || len > FW_FLASH_LEN - offset) {
        return FW_ERR_INVALID;
    }
    if (flash->fail_next_write) {
        flash->fail_next_write = false;
        return FW_ERR_IO;
    }
    for (i = 0; i < len; i++) {
        if ((flash->memory[offset + i] & data[i]) != data[i]) {
            return FW_ERR_IO;
        }
    }
    for (i = 0; i < len; i++) {
        flash->memory[offset + i] = (uint8_t)(flash->memory[offset + i] & data[i]);
    }
    return FW_OK;
}

fw_status_t fw_flash_read(const fw_flash_t *flash, size_t offset, uint8_t *out, size_t len)
{
    if (flash == NULL || !flash->initialized || (out == NULL && len > 0u) ||
        offset > FW_FLASH_LEN || len > FW_FLASH_LEN - offset) {
        return FW_ERR_INVALID;
    }
    memcpy(out, flash->memory + offset, len);
    return FW_OK;
}

fw_status_t fw_se050_init(fw_se050_t *se050, bool present)
{
    if (se050 == NULL) {
        return FW_ERR_INVALID;
    }
    memset(se050, 0, sizeof(*se050));
    se050->present = present;
    return FW_OK;
}

fw_status_t fw_se050_provision_fingerprint(fw_se050_t *se050, const uint8_t *public_key,
                                           size_t public_key_len)
{
    fw_status_t status;

    if (se050 == NULL || public_key == NULL || public_key_len == 0u) {
        return FW_ERR_INVALID;
    }
    if (!se050->present) {
        return FW_ERR_USER_SUPPLY;
    }
    if (se050->provisioned) {
        return FW_ERR_STATE;
    }
    status = fw_sha256(public_key, public_key_len, se050->public_key_fingerprint);
    if (status != FW_OK) {
        return status;
    }
    se050->provisioned = true;
    return FW_OK;
}

fw_status_t fw_se050_check_fingerprint(const fw_se050_t *se050, const uint8_t *public_key,
                                       size_t public_key_len)
{
    uint8_t fingerprint[FW_HASH_LEN];
    fw_status_t status;
    bool matches;

    if (se050 == NULL || public_key == NULL || public_key_len == 0u) {
        return FW_ERR_INVALID;
    }
    if (!se050->present || !se050->provisioned) {
        return FW_ERR_USER_SUPPLY;
    }
    status = fw_sha256(public_key, public_key_len, fingerprint);
    if (status != FW_OK) {
        return status;
    }
    matches = fw_hash_equal(fingerprint, se050->public_key_fingerprint);
    fw_zeroize(fingerprint, sizeof(fingerprint));
    return matches ? FW_OK : FW_ERR_SIGNATURE;
}

fw_status_t fw_nitrokey_init(fw_nitrokey_t *nitrokey, bool present)
{
    if (nitrokey == NULL) {
        return FW_ERR_INVALID;
    }
    memset(nitrokey, 0, sizeof(*nitrokey));
    nitrokey->present = present;
    return FW_OK;
}

fw_status_t fw_nitrokey_record_approval(fw_nitrokey_t *nitrokey, uint32_t operator_id,
                                        const uint8_t *digest, size_t digest_len)
{
    uint8_t digest_hash[FW_HASH_LEN];
    fw_status_t status;
    size_t i;
    size_t free_slot = FW_QUORUM_TOTAL;

    if (nitrokey == NULL || operator_id == 0u || digest == NULL || digest_len == 0u) {
        return FW_ERR_INVALID;
    }
    if (!nitrokey->present) {
        return FW_ERR_USER_SUPPLY;
    }
    status = fw_sha256(digest, digest_len, digest_hash);
    if (status != FW_OK) {
        return status;
    }
    for (i = 0; i < FW_QUORUM_TOTAL; i++) {
        if (nitrokey->approvals[i].used &&
            nitrokey->approvals[i].operator_id == operator_id &&
            fw_hash_equal(nitrokey->approvals[i].digest_hash, digest_hash)) {
            fw_zeroize(digest_hash, sizeof(digest_hash));
            return FW_ERR_STATE;
        }
        if (!nitrokey->approvals[i].used && free_slot == FW_QUORUM_TOTAL) {
            free_slot = i;
        }
    }
    if (free_slot == FW_QUORUM_TOTAL) {
        fw_zeroize(digest_hash, sizeof(digest_hash));
        return FW_ERR_IO;
    }
    nitrokey->approvals[free_slot].operator_id = operator_id;
    memcpy(nitrokey->approvals[free_slot].digest_hash, digest_hash, FW_HASH_LEN);
    nitrokey->approvals[free_slot].used = true;
    fw_zeroize(digest_hash, sizeof(digest_hash));
    return FW_OK;
}

fw_status_t fw_nitrokey_count_approvals(const fw_nitrokey_t *nitrokey, const uint8_t *digest,
                                        size_t digest_len, uint32_t *count)
{
    uint8_t digest_hash[FW_HASH_LEN];
    fw_status_t status;
    size_t i;

    if (nitrokey == NULL || digest == NULL || digest_len == 0u || count == NULL) {
        return FW_ERR_INVALID;
    }
    if (!nitrokey->present) {
        return FW_ERR_USER_SUPPLY;
    }
    status = fw_sha256(digest, digest_len, digest_hash);
    if (status != FW_OK) {
        return status;
    }
    *count = 0u;
    for (i = 0; i < FW_QUORUM_TOTAL; i++) {
        if (nitrokey->approvals[i].used &&
            fw_hash_equal(nitrokey->approvals[i].digest_hash, digest_hash)) {
            (*count)++;
        }
    }
    fw_zeroize(digest_hash, sizeof(digest_hash));
    return FW_OK;
}

fw_status_t fw_nitrokey_clear_approvals(fw_nitrokey_t *nitrokey)
{
    if (nitrokey == NULL) {
        return FW_ERR_INVALID;
    }
    return fw_zeroize_and_verify(nitrokey->approvals, sizeof(nitrokey->approvals));
}

fw_status_t fw_storage_init(fw_storage_t *storage)
{
    if (storage == NULL) {
        return FW_ERR_INVALID;
    }
    memset(storage, 0, sizeof(*storage));
    storage->initialized = true;
    return FW_OK;
}

fw_status_t fw_storage_put(fw_storage_t *storage, uint32_t key, const uint8_t *value, size_t len)
{
    size_t i;
    size_t free_slot = FW_STORAGE_ENTRIES;

    if (storage == NULL || !storage->initialized || value == NULL || len == 0u ||
        len > FW_STORAGE_VALUE_LEN) {
        return FW_ERR_INVALID;
    }
    for (i = 0; i < FW_STORAGE_ENTRIES; i++) {
        if (storage->entries[i].used && storage->entries[i].key == key) {
            fw_zeroize(storage->entries[i].value, sizeof(storage->entries[i].value));
            memcpy(storage->entries[i].value, value, len);
            storage->entries[i].value_len = len;
            return FW_OK;
        }
        if (!storage->entries[i].used && free_slot == FW_STORAGE_ENTRIES) {
            free_slot = i;
        }
    }
    if (free_slot == FW_STORAGE_ENTRIES) {
        return FW_ERR_IO;
    }
    storage->entries[free_slot].key = key;
    memcpy(storage->entries[free_slot].value, value, len);
    storage->entries[free_slot].value_len = len;
    storage->entries[free_slot].used = true;
    return FW_OK;
}

fw_status_t fw_storage_get(const fw_storage_t *storage, uint32_t key, uint8_t *out,
                           size_t out_len, size_t *value_len)
{
    size_t i;

    if (storage == NULL || !storage->initialized || out == NULL || value_len == NULL) {
        return FW_ERR_INVALID;
    }
    for (i = 0; i < FW_STORAGE_ENTRIES; i++) {
        if (storage->entries[i].used && storage->entries[i].key == key) {
            if (out_len < storage->entries[i].value_len) {
                return FW_ERR_INVALID;
            }
            memcpy(out, storage->entries[i].value, storage->entries[i].value_len);
            *value_len = storage->entries[i].value_len;
            return FW_OK;
        }
    }
    return FW_ERR_IO;
}

fw_status_t fw_storage_erase(fw_storage_t *storage, uint32_t key)
{
    size_t i;

    if (storage == NULL || !storage->initialized) {
        return FW_ERR_INVALID;
    }
    for (i = 0; i < FW_STORAGE_ENTRIES; i++) {
        if (storage->entries[i].used && storage->entries[i].key == key) {
            return fw_zeroize_and_verify(&storage->entries[i], sizeof(storage->entries[i]));
        }
    }
    return FW_ERR_IO;
}

fw_status_t fw_storage_zeroize_all(fw_storage_t *storage)
{
    fw_status_t status;

    if (storage == NULL || !storage->initialized) {
        return FW_ERR_INVALID;
    }
    status = fw_zeroize_and_verify(storage->entries, sizeof(storage->entries));
    if (status != FW_OK) {
        return status;
    }
    storage->initialized = true;
    return FW_OK;
}

fw_status_t fw_drivers_init(fw_drivers_t *drivers)
{
    fw_status_t status;

    if (drivers == NULL) {
        return FW_ERR_INVALID;
    }
    memset(drivers, 0, sizeof(*drivers));
    status = fw_uart_init(&drivers->uart);
    if (status != FW_OK) {
        return status;
    }
    status = fw_gpio_init(&drivers->gpio);
    if (status != FW_OK) {
        return status;
    }
    status = fw_flash_init(&drivers->flash);
    if (status != FW_OK) {
        return status;
    }
    status = fw_se050_init(&drivers->se050, true);
    if (status != FW_OK) {
        return status;
    }
    status = fw_nitrokey_init(&drivers->nitrokey, true);
    if (status != FW_OK) {
        return status;
    }
    return fw_storage_init(&drivers->storage);
}
