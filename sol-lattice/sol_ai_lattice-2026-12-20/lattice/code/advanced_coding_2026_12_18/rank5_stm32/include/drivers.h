#ifndef DRIVERS_H
#define DRIVERS_H

#include "firmware_types.h"

#define FW_UART_BUFFER_LEN 256u
#define FW_GPIO_PIN_COUNT 16u
#define FW_FLASH_LEN 8192u
#define FW_STORAGE_ENTRIES 8u
#define FW_STORAGE_VALUE_LEN 32u

typedef struct {
    uint8_t tx[FW_UART_BUFFER_LEN];
    size_t tx_len;
    uint8_t rx[FW_UART_BUFFER_LEN];
    size_t rx_len;
    size_t rx_pos;
    bool initialized;
} fw_uart_t;

typedef struct {
    bool level[FW_GPIO_PIN_COUNT];
    bool output[FW_GPIO_PIN_COUNT];
    bool initialized;
} fw_gpio_t;

typedef struct {
    uint8_t memory[FW_FLASH_LEN];
    bool initialized;
    bool fail_next_write;
} fw_flash_t;

typedef struct {
    bool present;
    bool provisioned;
    uint8_t public_key_fingerprint[FW_HASH_LEN];
} fw_se050_t;

typedef struct {
    uint32_t operator_id;
    uint8_t digest_hash[FW_HASH_LEN];
    bool used;
} fw_nitrokey_approval_t;

typedef struct {
    bool present;
    fw_nitrokey_approval_t approvals[FW_QUORUM_TOTAL];
} fw_nitrokey_t;

typedef struct {
    uint32_t key;
    uint8_t value[FW_STORAGE_VALUE_LEN];
    size_t value_len;
    bool used;
} fw_storage_entry_t;

typedef struct {
    fw_storage_entry_t entries[FW_STORAGE_ENTRIES];
    bool initialized;
} fw_storage_t;

typedef struct {
    fw_uart_t uart;
    fw_gpio_t gpio;
    fw_flash_t flash;
    fw_se050_t se050;
    fw_nitrokey_t nitrokey;
    fw_storage_t storage;
} fw_drivers_t;

fw_status_t fw_uart_init(fw_uart_t *uart);
fw_status_t fw_uart_write(fw_uart_t *uart, const uint8_t *data, size_t len);
fw_status_t fw_uart_read(fw_uart_t *uart, uint8_t *out, size_t len, size_t *read_len);
fw_status_t fw_uart_inject_rx(fw_uart_t *uart, const uint8_t *data, size_t len);

fw_status_t fw_gpio_init(fw_gpio_t *gpio);
fw_status_t fw_gpio_configure_output(fw_gpio_t *gpio, uint32_t pin);
fw_status_t fw_gpio_set(fw_gpio_t *gpio, uint32_t pin, bool level);
fw_status_t fw_gpio_get(const fw_gpio_t *gpio, uint32_t pin, bool *level);

fw_status_t fw_flash_init(fw_flash_t *flash);
fw_status_t fw_flash_erase(fw_flash_t *flash, size_t offset, size_t len);
fw_status_t fw_flash_write(fw_flash_t *flash, size_t offset, const uint8_t *data, size_t len);
fw_status_t fw_flash_read(const fw_flash_t *flash, size_t offset, uint8_t *out, size_t len);

fw_status_t fw_se050_init(fw_se050_t *se050, bool present);
fw_status_t fw_se050_provision_fingerprint(fw_se050_t *se050, const uint8_t *public_key,
                                           size_t public_key_len);
fw_status_t fw_se050_check_fingerprint(const fw_se050_t *se050, const uint8_t *public_key,
                                       size_t public_key_len);

fw_status_t fw_nitrokey_init(fw_nitrokey_t *nitrokey, bool present);
fw_status_t fw_nitrokey_record_approval(fw_nitrokey_t *nitrokey, uint32_t operator_id,
                                        const uint8_t *digest, size_t digest_len);
fw_status_t fw_nitrokey_count_approvals(const fw_nitrokey_t *nitrokey, const uint8_t *digest,
                                        size_t digest_len, uint32_t *count);
fw_status_t fw_nitrokey_clear_approvals(fw_nitrokey_t *nitrokey);

fw_status_t fw_storage_init(fw_storage_t *storage);
fw_status_t fw_storage_put(fw_storage_t *storage, uint32_t key, const uint8_t *value, size_t len);
fw_status_t fw_storage_get(const fw_storage_t *storage, uint32_t key, uint8_t *out,
                           size_t out_len, size_t *value_len);
fw_status_t fw_storage_erase(fw_storage_t *storage, uint32_t key);
fw_status_t fw_storage_zeroize_all(fw_storage_t *storage);

fw_status_t fw_drivers_init(fw_drivers_t *drivers);

#endif
