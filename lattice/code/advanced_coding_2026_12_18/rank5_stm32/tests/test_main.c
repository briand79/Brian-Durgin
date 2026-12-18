#include <stdlib.h>
#include <string.h>

#include "bootloader.h"
#include "drivers.h"
#include "hash.h"
#include "laws.h"
#include "main_loop.h"
#include "mldsa87.h"
#include "mldsa87_test_vector.h"
#include "secure_update.h"
#include "watchdog.h"
#include "zeroize.h"

#define CHECK(condition)                                                                           \
    do {                                                                                           \
        if (!(condition)) {                                                                        \
            return 1;                                                                              \
        }                                                                                          \
    } while (0)

typedef struct {
    fw_drivers_t drivers;
    fw_bootloader_t boot;
    fw_mldsa87_verifier_t verifier;
    fw_secure_update_t update;
} test_setup_t;

static const uint8_t image_a[] = {
    0x50u, 0x4cu, 0x41u, 0x4eu, 0x45u, 0x20u, 0x42u, 0x41u, 0x53u, 0x45u, 0x20u, 0x4fu,
    0x4du, 0x45u, 0x47u, 0x41u, 0x20u, 0x76u, 0x31u, 0x00u, 0x01u, 0x02u, 0x03u, 0x04u
};

static const uint8_t image_b[] = {
    0x50u, 0x4cu, 0x41u, 0x4eu, 0x45u, 0x20u, 0x42u, 0x41u, 0x53u, 0x45u, 0x20u, 0x4fu,
    0x4du, 0x45u, 0x47u, 0x41u, 0x20u, 0x76u, 0x32u, 0x00u, 0x05u, 0x06u, 0x07u, 0x08u
};

static int setup_init(test_setup_t *setup)
{
    memset(setup, 0, sizeof(*setup));
    CHECK(fw_drivers_init(&setup->drivers) == FW_OK);
    CHECK(fw_bootloader_init(&setup->boot, &setup->drivers.flash) == FW_OK);
    CHECK(fw_bootloader_install(&setup->boot, FW_SLOT_A, 1u, image_a, sizeof(image_a)) == FW_OK);
    CHECK(fw_bootloader_confirm(&setup->boot, FW_SLOT_A) == FW_OK);
    setup->verifier.public_key = test_pk_1;
    setup->verifier.public_key_len = sizeof(test_pk_1);
    setup->verifier.context = NULL;
    setup->verifier.context_len = 0u;
    CHECK(fw_secure_update_init(&setup->update, 1u, fw_signature_verify_mldsa87,
                                &setup->verifier) == FW_OK);
    return 0;
}

static int manifest_init(fw_update_manifest_t *manifest)
{
    memset(manifest, 0, sizeof(*manifest));
    manifest->version = 2u;
    manifest->image_len = (uint32_t)test_msg_1_len;
    CHECK(fw_sha256(test_msg_1, test_msg_1_len, manifest->expected_hash) == FW_OK);
    manifest->quorum_approvals = FW_QUORUM_REQUIRED;
    manifest->quorum_total = FW_QUORUM_TOTAL;
    manifest->tests_passed = true;
    return 0;
}

static int test_sha256_empty(void)
{
    static const uint8_t expected[FW_HASH_LEN] = {
        0xe3u, 0xb0u, 0xc4u, 0x42u, 0x98u, 0xfcu, 0x1cu, 0x14u, 0x9au, 0xfbu, 0xf4u,
        0xc8u, 0x99u, 0x6fu, 0xb9u, 0x24u, 0x27u, 0xaeu, 0x41u, 0xe4u, 0x64u, 0x9bu,
        0x93u, 0x4cu, 0xa4u, 0x95u, 0x99u, 0x1bu, 0x78u, 0x52u, 0xb8u, 0x55u
    };
    uint8_t digest[FW_HASH_LEN];
    CHECK(fw_sha256(NULL, 0u, digest) == FW_OK);
    CHECK(fw_hash_equal(digest, expected));
    return 0;
}

static int test_sha256_abc(void)
{
    static const uint8_t expected[FW_HASH_LEN] = {
        0xbau, 0x78u, 0x16u, 0xbfu, 0x8fu, 0x01u, 0xcfu, 0xeau, 0x41u, 0x41u, 0x40u,
        0xdeu, 0x5du, 0xaeu, 0x22u, 0x23u, 0xb0u, 0x03u, 0x61u, 0xa3u, 0x96u, 0x17u,
        0x7au, 0x9cu, 0xb4u, 0x10u, 0xffu, 0x61u, 0xf2u, 0x00u, 0x15u, 0xadu
    };
    uint8_t digest[FW_HASH_LEN];
    CHECK(fw_sha256((const uint8_t *)"abc", 3u, digest) == FW_OK);
    CHECK(fw_hash_equal(digest, expected));
    return 0;
}

static int test_sha256_streaming(void)
{
    uint8_t data[1000];
    uint8_t one_shot[FW_HASH_LEN];
    uint8_t streamed[FW_HASH_LEN];
    fw_sha256_t ctx;
    size_t i;
    for (i = 0; i < sizeof(data); i++) {
        data[i] = (uint8_t)(i * 37u + 11u);
    }
    CHECK(fw_sha256(data, sizeof(data), one_shot) == FW_OK);
    fw_sha256_init(&ctx);
    fw_sha256_update(&ctx, data, 1u);
    fw_sha256_update(&ctx, data + 1u, 63u);
    fw_sha256_update(&ctx, data + 64u, 500u);
    fw_sha256_update(&ctx, data + 564u, sizeof(data) - 564u);
    fw_sha256_final(&ctx, streamed);
    CHECK(fw_hash_equal(one_shot, streamed));
    return 0;
}

static int test_crc32_known(void)
{
    CHECK(fw_crc32((const uint8_t *)"123456789", 9u) == 0xcbf43926u);
    CHECK(fw_crc32(NULL, 0u) == 0u);
    return 0;
}

static int test_zeroize_verify(void)
{
    uint8_t secret[64];
    memset(secret, 0xa5, sizeof(secret));
    CHECK(!fw_is_zeroized(secret, sizeof(secret)));
    CHECK(fw_zeroize_and_verify(secret, sizeof(secret)) == FW_OK);
    CHECK(fw_is_zeroized(secret, sizeof(secret)));
    return 0;
}

static int test_zeroize_invalid(void)
{
    CHECK(fw_zeroize_and_verify(NULL, 8u) == FW_ERR_INVALID);
    CHECK(fw_zeroize_and_verify(NULL, 0u) == FW_OK);
    CHECK(!fw_is_zeroized(NULL, 8u));
    return 0;
}

static int test_watchdog_kick_in_window(void)
{
    fw_watchdog_t wd;
    CHECK(fw_watchdog_init(&wd, 10u, 1000u) == FW_OK);
    CHECK(fw_watchdog_arm(&wd, 0u) == FW_OK);
    CHECK(fw_watchdog_kick(&wd, 500u) == FW_OK);
    CHECK(fw_watchdog_kick(&wd, 1000u) == FW_OK);
    CHECK(wd.kick_count == 2u);
    CHECK(!wd.faulted);
    return 0;
}

static int test_watchdog_early_fault(void)
{
    fw_watchdog_t wd;
    CHECK(fw_watchdog_init(&wd, 100u, 1000u) == FW_OK);
    CHECK(fw_watchdog_arm(&wd, 0u) == FW_OK);
    CHECK(fw_watchdog_kick(&wd, 50u) == FW_ERR_WATCHDOG_EARLY);
    CHECK(wd.faulted);
    CHECK(fw_watchdog_kick(&wd, 500u) == FW_ERR_WATCHDOG_LATE);
    return 0;
}

static int test_watchdog_late_kick_fault(void)
{
    fw_watchdog_t wd;
    CHECK(fw_watchdog_init(&wd, 10u, 1000u) == FW_OK);
    CHECK(fw_watchdog_arm(&wd, 0u) == FW_OK);
    CHECK(fw_watchdog_kick(&wd, 1001u) == FW_ERR_WATCHDOG_LATE);
    CHECK(wd.faulted);
    return 0;
}

static int test_watchdog_check_timeout(void)
{
    fw_watchdog_t wd;
    CHECK(fw_watchdog_init(&wd, 10u, 1000u) == FW_OK);
    CHECK(fw_watchdog_arm(&wd, 2000u) == FW_OK);
    CHECK(fw_watchdog_check(&wd, 3000u) == FW_OK);
    CHECK(fw_watchdog_check(&wd, 3001u) == FW_ERR_WATCHDOG_LATE);
    CHECK(wd.faulted);
    return 0;
}

static int test_watchdog_invalid_window(void)
{
    fw_watchdog_t wd;
    CHECK(fw_watchdog_init(&wd, 1000u, 1000u) == FW_ERR_INVALID);
    CHECK(fw_watchdog_init(&wd, 10u, 0u) == FW_ERR_INVALID);
    CHECK(fw_watchdog_init(NULL, 10u, 1000u) == FW_ERR_INVALID);
    return 0;
}

static int test_watchdog_unarmed(void)
{
    fw_watchdog_t wd;
    CHECK(fw_watchdog_init(&wd, 10u, 1000u) == FW_OK);
    CHECK(fw_watchdog_kick(&wd, 100u) == FW_ERR_STATE);
    CHECK(fw_watchdog_check(&wd, 100u) == FW_ERR_STATE);
    return 0;
}

static int test_laws_clean(void)
{
    CHECK(fw_laws_evaluate(0u) == FW_OK);
    return 0;
}

static int test_laws_harm_denied(void)
{
    CHECK(fw_laws_evaluate(FW_LAW_FLAG_HARM_EARTH_OR_HUMANS) == FW_ERR_LAW);
    CHECK(fw_laws_evaluate(FW_LAW_FLAG_HARM_PLANT_ANIMAL_ENV) == FW_ERR_LAW);
    CHECK(fw_laws_evaluate(FW_LAW_FLAG_INFORMATION_TAMPER) == FW_ERR_LAW);
    CHECK(fw_laws_evaluate(FW_LAW_FLAG_HIDDEN_ACTION) == FW_ERR_LAW);
    return 0;
}

static int test_laws_unsigned_denied(void)
{
    CHECK(fw_laws_evaluate(FW_LAW_FLAG_UNSIGNED_ORDER) == FW_ERR_LAW);
    CHECK(fw_laws_evaluate(FW_LAW_FLAG_SELF_PRESERVATION_OVERRIDE) == FW_ERR_LAW);
    return 0;
}

static int test_laws_unknown_flag(void)
{
    CHECK(fw_laws_evaluate(1u << 20) == FW_ERR_INVALID);
    return 0;
}

static int test_uart_roundtrip(void)
{
    fw_uart_t uart;
    uint8_t out[8];
    size_t read_len = 0u;
    CHECK(fw_uart_init(&uart) == FW_OK);
    CHECK(fw_uart_write(&uart, (const uint8_t *)"ready", 5u) == FW_OK);
    CHECK(uart.tx_len == 5u);
    CHECK(memcmp(uart.tx, "ready", 5u) == 0);
    CHECK(fw_uart_inject_rx(&uart, (const uint8_t *)"boot", 4u) == FW_OK);
    CHECK(fw_uart_read(&uart, out, sizeof(out), &read_len) == FW_OK);
    CHECK(read_len == 4u);
    CHECK(memcmp(out, "boot", 4u) == 0);
    CHECK(fw_uart_read(&uart, out, sizeof(out), &read_len) == FW_OK);
    CHECK(read_len == 0u);
    return 0;
}

static int test_uart_overflow(void)
{
    fw_uart_t uart;
    uint8_t data[FW_UART_BUFFER_LEN];
    memset(data, 0x41, sizeof(data));
    CHECK(fw_uart_init(&uart) == FW_OK);
    CHECK(fw_uart_write(&uart, data, sizeof(data)) == FW_OK);
    CHECK(fw_uart_write(&uart, data, 1u) == FW_ERR_IO);
    CHECK(fw_uart_inject_rx(&uart, data, sizeof(data)) == FW_OK);
    CHECK(fw_uart_inject_rx(&uart, data, 1u) == FW_ERR_IO);
    return 0;
}

static int test_gpio_set_get(void)
{
    fw_gpio_t gpio;
    bool level = false;
    CHECK(fw_gpio_init(&gpio) == FW_OK);
    CHECK(fw_gpio_set(&gpio, 3u, true) == FW_ERR_STATE);
    CHECK(fw_gpio_configure_output(&gpio, 3u) == FW_OK);
    CHECK(fw_gpio_set(&gpio, 3u, true) == FW_OK);
    CHECK(fw_gpio_get(&gpio, 3u, &level) == FW_OK);
    CHECK(level);
    CHECK(fw_gpio_set(&gpio, 3u, false) == FW_OK);
    CHECK(fw_gpio_get(&gpio, 3u, &level) == FW_OK);
    CHECK(!level);
    return 0;
}

static int test_gpio_invalid_pin(void)
{
    fw_gpio_t gpio;
    bool level = false;
    CHECK(fw_gpio_init(&gpio) == FW_OK);
    CHECK(fw_gpio_configure_output(&gpio, FW_GPIO_PIN_COUNT) == FW_ERR_INVALID);
    CHECK(fw_gpio_set(&gpio, FW_GPIO_PIN_COUNT, true) == FW_ERR_INVALID);
    CHECK(fw_gpio_get(&gpio, FW_GPIO_PIN_COUNT, &level) == FW_ERR_INVALID);
    return 0;
}

static int test_flash_nor_rules(void)
{
    fw_flash_t flash;
    uint8_t value = 0u;
    uint8_t first = 0x0fu;
    uint8_t raise_bits = 0xf0u;
    CHECK(fw_flash_init(&flash) == FW_OK);
    CHECK(fw_flash_read(&flash, 0u, &value, 1u) == FW_OK);
    CHECK(value == 0xffu);
    CHECK(fw_flash_write(&flash, 0u, &first, 1u) == FW_OK);
    CHECK(fw_flash_write(&flash, 0u, &raise_bits, 1u) == FW_ERR_IO);
    CHECK(fw_flash_erase(&flash, 0u, 1u) == FW_OK);
    CHECK(fw_flash_write(&flash, 0u, &raise_bits, 1u) == FW_OK);
    CHECK(fw_flash_read(&flash, 0u, &value, 1u) == FW_OK);
    CHECK(value == 0xf0u);
    return 0;
}

static int test_flash_write_fault(void)
{
    fw_flash_t flash;
    uint8_t value = 0x55u;
    CHECK(fw_flash_init(&flash) == FW_OK);
    flash.fail_next_write = true;
    CHECK(fw_flash_write(&flash, 0u, &value, 1u) == FW_ERR_IO);
    CHECK(!flash.fail_next_write);
    CHECK(fw_flash_write(&flash, 0u, &value, 1u) == FW_OK);
    return 0;
}

static int test_flash_bounds(void)
{
    fw_flash_t flash;
    uint8_t value = 0u;
    CHECK(fw_flash_init(&flash) == FW_OK);
    CHECK(fw_flash_write(&flash, FW_FLASH_LEN, &value, 1u) == FW_ERR_INVALID);
    CHECK(fw_flash_read(&flash, FW_FLASH_LEN - 1u, &value, 2u) == FW_ERR_INVALID);
    CHECK(fw_flash_erase(&flash, FW_FLASH_LEN, 1u) == FW_ERR_INVALID);
    return 0;
}

static int test_se050_fingerprint_ok(void)
{
    fw_se050_t se050;
    CHECK(fw_se050_init(&se050, true) == FW_OK);
    CHECK(fw_se050_check_fingerprint(&se050, test_pk_1, sizeof(test_pk_1)) ==
          FW_ERR_USER_SUPPLY);
    CHECK(fw_se050_provision_fingerprint(&se050, test_pk_1, sizeof(test_pk_1)) == FW_OK);
    CHECK(fw_se050_check_fingerprint(&se050, test_pk_1, sizeof(test_pk_1)) == FW_OK);
    CHECK(fw_se050_provision_fingerprint(&se050, test_pk_1, sizeof(test_pk_1)) == FW_ERR_STATE);
    return 0;
}

static int test_se050_wrong_key(void)
{
    fw_se050_t se050;
    uint8_t wrong_key[FW_MLDSA87_PK_LEN];
    memcpy(wrong_key, test_pk_1, sizeof(wrong_key));
    wrong_key[0] = (uint8_t)(wrong_key[0] ^ 0xffu);
    CHECK(fw_se050_init(&se050, true) == FW_OK);
    CHECK(fw_se050_provision_fingerprint(&se050, test_pk_1, sizeof(test_pk_1)) == FW_OK);
    CHECK(fw_se050_check_fingerprint(&se050, wrong_key, sizeof(wrong_key)) == FW_ERR_SIGNATURE);
    return 0;
}

static int test_se050_absent(void)
{
    fw_se050_t se050;
    CHECK(fw_se050_init(&se050, false) == FW_OK);
    CHECK(fw_se050_provision_fingerprint(&se050, test_pk_1, sizeof(test_pk_1)) ==
          FW_ERR_USER_SUPPLY);
    CHECK(fw_se050_check_fingerprint(&se050, test_pk_1, sizeof(test_pk_1)) ==
          FW_ERR_USER_SUPPLY);
    return 0;
}

static int test_nitrokey_approvals_count(void)
{
    fw_nitrokey_t nitrokey;
    uint32_t count = 0u;
    uint32_t operator_id;
    CHECK(fw_nitrokey_init(&nitrokey, true) == FW_OK);
    for (operator_id = 1u; operator_id <= FW_QUORUM_REQUIRED; operator_id++) {
        CHECK(fw_nitrokey_record_approval(&nitrokey, operator_id, test_msg_1, test_msg_1_len) ==
              FW_OK);
    }
    CHECK(fw_nitrokey_count_approvals(&nitrokey, test_msg_1, test_msg_1_len, &count) == FW_OK);
    CHECK(count == FW_QUORUM_REQUIRED);
    CHECK(fw_nitrokey_count_approvals(&nitrokey, image_a, sizeof(image_a), &count) == FW_OK);
    CHECK(count == 0u);
    return 0;
}

static int test_nitrokey_duplicate_denied(void)
{
    fw_nitrokey_t nitrokey;
    uint32_t count = 0u;
    CHECK(fw_nitrokey_init(&nitrokey, true) == FW_OK);
    CHECK(fw_nitrokey_record_approval(&nitrokey, 1u, test_msg_1, test_msg_1_len) == FW_OK);
    CHECK(fw_nitrokey_record_approval(&nitrokey, 1u, test_msg_1, test_msg_1_len) ==
          FW_ERR_STATE);
    CHECK(fw_nitrokey_count_approvals(&nitrokey, test_msg_1, test_msg_1_len, &count) == FW_OK);
    CHECK(count == 1u);
    return 0;
}

static int test_nitrokey_absent_and_clear(void)
{
    fw_nitrokey_t nitrokey;
    uint32_t count = 0u;
    CHECK(fw_nitrokey_init(&nitrokey, false) == FW_OK);
    CHECK(fw_nitrokey_record_approval(&nitrokey, 1u, test_msg_1, test_msg_1_len) ==
          FW_ERR_USER_SUPPLY);
    CHECK(fw_nitrokey_init(&nitrokey, true) == FW_OK);
    CHECK(fw_nitrokey_record_approval(&nitrokey, 1u, test_msg_1, test_msg_1_len) == FW_OK);
    CHECK(fw_nitrokey_clear_approvals(&nitrokey) == FW_OK);
    CHECK(fw_is_zeroized(nitrokey.approvals, sizeof(nitrokey.approvals)));
    CHECK(fw_nitrokey_count_approvals(&nitrokey, test_msg_1, test_msg_1_len, &count) == FW_OK);
    CHECK(count == 0u);
    return 0;
}

static int test_storage_put_get(void)
{
    fw_storage_t storage;
    uint8_t out[FW_STORAGE_VALUE_LEN];
    size_t value_len = 0u;
    CHECK(fw_storage_init(&storage) == FW_OK);
    CHECK(fw_storage_put(&storage, 7u, image_a, sizeof(image_a)) == FW_OK);
    CHECK(fw_storage_get(&storage, 7u, out, sizeof(out), &value_len) == FW_OK);
    CHECK(value_len == sizeof(image_a));
    CHECK(memcmp(out, image_a, sizeof(image_a)) == 0);
    CHECK(fw_storage_put(&storage, 7u, image_b, sizeof(image_b)) == FW_OK);
    CHECK(fw_storage_get(&storage, 7u, out, sizeof(out), &value_len) == FW_OK);
    CHECK(memcmp(out, image_b, sizeof(image_b)) == 0);
    CHECK(fw_storage_get(&storage, 8u, out, sizeof(out), &value_len) == FW_ERR_IO);
    return 0;
}

static int test_storage_erase_zeroized(void)
{
    fw_storage_t storage;
    uint8_t out[FW_STORAGE_VALUE_LEN];
    size_t value_len = 0u;
    CHECK(fw_storage_init(&storage) == FW_OK);
    CHECK(fw_storage_put(&storage, 9u, image_a, sizeof(image_a)) == FW_OK);
    CHECK(fw_storage_erase(&storage, 9u) == FW_OK);
    CHECK(fw_is_zeroized(&storage.entries[0], sizeof(storage.entries[0])));
    CHECK(fw_storage_get(&storage, 9u, out, sizeof(out), &value_len) == FW_ERR_IO);
    return 0;
}

static int test_storage_zeroize_all(void)
{
    fw_storage_t storage;
    CHECK(fw_storage_init(&storage) == FW_OK);
    CHECK(fw_storage_put(&storage, 1u, image_a, sizeof(image_a)) == FW_OK);
    CHECK(fw_storage_put(&storage, 2u, image_b, sizeof(image_b)) == FW_OK);
    CHECK(fw_storage_zeroize_all(&storage) == FW_OK);
    CHECK(fw_is_zeroized(storage.entries, sizeof(storage.entries)));
    CHECK(storage.initialized);
    return 0;
}

static int test_bootloader_select_confirmed(void)
{
    test_setup_t setup;
    fw_slot_t selected = FW_SLOT_B;
    CHECK(setup_init(&setup) == 0);
    CHECK(fw_bootloader_select(&setup.boot, &selected) == FW_OK);
    CHECK(selected == FW_SLOT_A);
    CHECK(setup.boot.slots[FW_SLOT_A].boot_attempts == 1u);
    return 0;
}

static int test_bootloader_pending_confirm(void)
{
    test_setup_t setup;
    fw_slot_t selected = FW_SLOT_A;
    CHECK(setup_init(&setup) == 0);
    CHECK(fw_bootloader_install(&setup.boot, FW_SLOT_B, 2u, image_b, sizeof(image_b)) == FW_OK);
    CHECK(fw_bootloader_set_pending(&setup.boot, FW_SLOT_B) == FW_OK);
    CHECK(fw_bootloader_select(&setup.boot, &selected) == FW_OK);
    CHECK(selected == FW_SLOT_B);
    CHECK(fw_bootloader_confirm(&setup.boot, FW_SLOT_B) == FW_OK);
    CHECK(setup.boot.active == FW_SLOT_B);
    CHECK(!setup.boot.has_pending);
    CHECK(setup.boot.min_version == 2u);
    CHECK(setup.boot.slots[FW_SLOT_B].boot_attempts == 0u);
    return 0;
}

static int test_bootloader_rollback_boot_count(void)
{
    test_setup_t setup;
    fw_slot_t selected = FW_SLOT_A;
    uint32_t attempt;
    CHECK(setup_init(&setup) == 0);
    CHECK(fw_bootloader_install(&setup.boot, FW_SLOT_B, 2u, image_b, sizeof(image_b)) == FW_OK);
    CHECK(fw_bootloader_set_pending(&setup.boot, FW_SLOT_B) == FW_OK);
    for (attempt = 0u; attempt < FW_MAX_BOOT_ATTEMPTS; attempt++) {
        CHECK(fw_bootloader_select(&setup.boot, &selected) == FW_OK);
        CHECK(selected == FW_SLOT_B);
    }
    CHECK(fw_bootloader_select(&setup.boot, &selected) == FW_OK);
    CHECK(selected == FW_SLOT_A);
    CHECK(!setup.boot.has_pending);
    CHECK(!setup.boot.slots[FW_SLOT_B].valid);
    CHECK(setup.boot.rollback_count == 1u);
    return 0;
}

static int test_bootloader_slot_corruption_fallback(void)
{
    test_setup_t setup;
    fw_slot_t selected = FW_SLOT_B;
    CHECK(setup_init(&setup) == 0);
    CHECK(fw_bootloader_install(&setup.boot, FW_SLOT_B, 2u, image_b, sizeof(image_b)) == FW_OK);
    CHECK(fw_bootloader_set_pending(&setup.boot, FW_SLOT_B) == FW_OK);
    setup.drivers.flash.memory[FW_SLOT_IMAGE_MAX] =
        (uint8_t)(setup.drivers.flash.memory[FW_SLOT_IMAGE_MAX] ^ 0x01u);
    CHECK(fw_bootloader_verify_slot(&setup.boot, FW_SLOT_B) == FW_ERR_SLOT_CORRUPT);
    CHECK(fw_bootloader_select(&setup.boot, &selected) == FW_ERR_SLOT_CORRUPT);
    CHECK(selected == FW_SLOT_A);
    CHECK(setup.boot.rollback_count == 1u);
    return 0;
}

static int test_bootloader_metadata_corruption(void)
{
    test_setup_t setup;
    CHECK(setup_init(&setup) == 0);
    setup.boot.slots[FW_SLOT_A].version = 99u;
    CHECK(fw_bootloader_verify_slot(&setup.boot, FW_SLOT_A) == FW_ERR_SLOT_CORRUPT);
    return 0;
}

static int test_bootloader_no_bootable_slot(void)
{
    fw_drivers_t drivers;
    fw_bootloader_t boot;
    fw_slot_t selected = FW_SLOT_A;
    CHECK(fw_drivers_init(&drivers) == FW_OK);
    CHECK(fw_bootloader_init(&boot, &drivers.flash) == FW_OK);
    CHECK(fw_bootloader_select(&boot, &selected) == FW_ERR_NO_BOOTABLE_SLOT);
    CHECK(fw_bootloader_install(&boot, FW_SLOT_A, 1u, image_a, sizeof(image_a)) == FW_OK);
    CHECK(fw_bootloader_select(&boot, &selected) == FW_ERR_NO_BOOTABLE_SLOT);
    return 0;
}

static int test_bootloader_anti_rollback_install(void)
{
    test_setup_t setup;
    CHECK(setup_init(&setup) == 0);
    CHECK(fw_bootloader_install(&setup.boot, FW_SLOT_B, 2u, image_b, sizeof(image_b)) == FW_OK);
    CHECK(fw_bootloader_confirm(&setup.boot, FW_SLOT_B) == FW_OK);
    CHECK(fw_bootloader_install(&setup.boot, FW_SLOT_A, 1u, image_a, sizeof(image_a)) ==
          FW_ERR_ROLLBACK_VERSION);
    return 0;
}

static int test_mldsa87_direct_verify(void)
{
    uint8_t wrong_message[test_msg_1_len];
    memcpy(wrong_message, test_msg_1, test_msg_1_len);
    wrong_message[0] = (uint8_t)(wrong_message[0] ^ 0x01u);
    CHECK(fw_mldsa87_verify(test_pk_1, sizeof(test_pk_1), test_msg_1, test_msg_1_len, NULL, 0u,
                            test_sig_1, sizeof(test_sig_1)) == FW_OK);
    CHECK(fw_mldsa87_verify(test_pk_1, sizeof(test_pk_1), wrong_message, test_msg_1_len, NULL,
                            0u, test_sig_1, sizeof(test_sig_1)) != FW_OK);
    return 0;
}

static int test_update_valid_apply(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    fw_slot_t selected = FW_SLOT_A;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) == FW_OK);
    CHECK(setup.update.state == FW_UPDATE_READY_TO_APPLY);
    CHECK(fw_secure_update_apply(&setup.update, &setup.boot, test_msg_1, test_msg_1_len) ==
          FW_OK);
    CHECK(setup.update.state == FW_UPDATE_APPLIED);
    CHECK(setup.boot.has_pending);
    CHECK(setup.boot.pending == FW_SLOT_B);
    CHECK(fw_bootloader_select(&setup.boot, &selected) == FW_OK);
    CHECK(selected == FW_SLOT_B);
    CHECK(fw_bootloader_confirm(&setup.boot, FW_SLOT_B) == FW_OK);
    CHECK(setup.boot.min_version == 2u);
    return 0;
}

static int test_update_bad_hash(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    manifest.expected_hash[0] = (uint8_t)(manifest.expected_hash[0] ^ 0xffu);
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) == FW_ERR_HASH);
    CHECK(setup.update.state == FW_UPDATE_REJECTED);
    return 0;
}

static int test_update_unsigned(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len, NULL,
                                  0u) == FW_ERR_SIGNATURE);
    CHECK(setup.update.state == FW_UPDATE_REJECTED);
    return 0;
}

static int test_update_tampered_signature(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    uint8_t signature[FW_MLDSA87_SIG_LEN];
    memcpy(signature, test_sig_1, sizeof(signature));
    signature[100] = (uint8_t)(signature[100] ^ 0x01u);
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  signature, sizeof(signature)) != FW_OK);
    CHECK(setup.update.state == FW_UPDATE_REJECTED);
    return 0;
}

static int test_update_no_public_key_fail_closed(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    setup.verifier.public_key = NULL;
    setup.verifier.public_key_len = 0u;
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) == FW_ERR_USER_SUPPLY);
    CHECK(setup.update.state == FW_UPDATE_REJECTED);
    return 0;
}

static int test_update_quorum_below_seven(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    manifest.quorum_approvals = FW_QUORUM_REQUIRED - 1u;
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) == FW_ERR_QUORUM);
    CHECK(setup.update.state == FW_UPDATE_REJECTED);
    return 0;
}

static int test_update_tests_not_passed(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    manifest.tests_passed = false;
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) == FW_ERR_TEST_GATE);
    CHECK(setup.update.state == FW_UPDATE_REJECTED);
    return 0;
}

static int test_update_anti_rollback_version(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    manifest.version = 1u;
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) ==
          FW_ERR_ROLLBACK_VERSION);
    manifest.version = 0u;
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) ==
          FW_ERR_ROLLBACK_VERSION);
    return 0;
}

static int test_update_apply_before_ready(void)
{
    test_setup_t setup;
    CHECK(setup_init(&setup) == 0);
    CHECK(fw_secure_update_apply(&setup.update, &setup.boot, test_msg_1, test_msg_1_len) ==
          FW_ERR_STATE);
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_apply(&setup.update, &setup.boot, test_msg_1, test_msg_1_len) ==
          FW_ERR_STATE);
    CHECK(!setup.boot.has_pending);
    return 0;
}

static int test_update_quorum_from_nitrokey(void)
{
    test_setup_t setup;
    fw_update_manifest_t manifest;
    uint32_t count = 0u;
    uint32_t operator_id;
    CHECK(setup_init(&setup) == 0);
    CHECK(manifest_init(&manifest) == 0);
    for (operator_id = 1u; operator_id <= FW_QUORUM_REQUIRED; operator_id++) {
        CHECK(fw_nitrokey_record_approval(&setup.drivers.nitrokey, operator_id, test_msg_1,
                                          test_msg_1_len) == FW_OK);
    }
    CHECK(fw_nitrokey_count_approvals(&setup.drivers.nitrokey, test_msg_1, test_msg_1_len,
                                      &count) == FW_OK);
    manifest.quorum_approvals = count;
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) == FW_OK);
    CHECK(setup.update.state == FW_UPDATE_READY_TO_APPLY);
    return 0;
}

static int main_running_setup(test_setup_t *setup, fw_main_t *main_state)
{
    CHECK(setup_init(setup) == 0);
    CHECK(fw_main_init(main_state, &setup->boot, &setup->update) == FW_OK);
    CHECK(fw_main_step(main_state, FW_EVENT_BOOT, 0u) == FW_OK);
    CHECK(fw_main_step(main_state, FW_EVENT_SELFTEST_PASS, 0u) == FW_OK);
    CHECK(fw_main_step(main_state, FW_EVENT_START, 0u) == FW_OK);
    CHECK(main_state->state == FW_MAIN_RUNNING);
    return 0;
}

static int test_main_loop_running_action(void)
{
    test_setup_t setup;
    fw_main_t main_state;
    CHECK(main_running_setup(&setup, &main_state) == 0);
    CHECK(fw_main_request_action(&main_state, 0u) == FW_OK);
    CHECK(fw_main_kick_watchdog(&main_state, 500u) == FW_OK);
    CHECK(fw_main_step(&main_state, FW_EVENT_TICK, 600u) == FW_OK);
    CHECK(main_state.state == FW_MAIN_RUNNING);
    return 0;
}

static int test_main_loop_law_denied(void)
{
    test_setup_t setup;
    fw_main_t main_state;
    CHECK(main_running_setup(&setup, &main_state) == 0);
    CHECK(fw_main_request_action(&main_state, FW_LAW_FLAG_HARM_EARTH_OR_HUMANS) == FW_ERR_LAW);
    CHECK(fw_main_request_action(&main_state, FW_LAW_FLAG_UNSIGNED_ORDER) == FW_ERR_LAW);
    CHECK(main_state.state == FW_MAIN_RUNNING);
    return 0;
}

static int test_main_loop_watchdog_timeout_fault(void)
{
    test_setup_t setup;
    fw_main_t main_state;
    uint8_t secret[FW_SECRET_LEN];
    memset(secret, 0x5a, sizeof(secret));
    CHECK(main_running_setup(&setup, &main_state) == 0);
    CHECK(fw_main_load_secret(&main_state, secret, sizeof(secret)) == FW_OK);
    CHECK(fw_main_step(&main_state, FW_EVENT_TICK, 1001u) == FW_ERR_WATCHDOG_LATE);
    CHECK(main_state.state == FW_MAIN_FAULT);
    CHECK(main_state.fault_count == 1u);
    CHECK(fw_is_zeroized(main_state.secret, sizeof(main_state.secret)));
    return 0;
}

static int test_main_loop_zeroize_event(void)
{
    test_setup_t setup;
    fw_main_t main_state;
    uint8_t secret[FW_SECRET_LEN];
    memset(secret, 0xc3, sizeof(secret));
    CHECK(main_running_setup(&setup, &main_state) == 0);
    CHECK(fw_main_load_secret(&main_state, secret, sizeof(secret)) == FW_OK);
    CHECK(!fw_is_zeroized(main_state.secret, sizeof(main_state.secret)));
    CHECK(fw_main_step(&main_state, FW_EVENT_ZEROIZE, 100u) == FW_OK);
    CHECK(main_state.state == FW_MAIN_ZEROIZED);
    CHECK(fw_is_zeroized(main_state.secret, sizeof(main_state.secret)));
    CHECK(fw_main_request_action(&main_state, 0u) == FW_ERR_STATE);
    return 0;
}

static int test_main_loop_invalid_transition(void)
{
    test_setup_t setup;
    fw_main_t main_state;
    CHECK(setup_init(&setup) == 0);
    CHECK(fw_main_init(&main_state, &setup.boot, &setup.update) == FW_OK);
    CHECK(fw_main_step(&main_state, FW_EVENT_START, 0u) == FW_ERR_STATE);
    CHECK(main_state.state == FW_MAIN_INIT);
    CHECK(fw_main_step(&main_state, FW_EVENT_BOOT, 0u) == FW_OK);
    CHECK(fw_main_step(&main_state, FW_EVENT_START, 0u) == FW_ERR_STATE);
    CHECK(fw_main_step(&main_state, FW_EVENT_SELFTEST_FAIL, 0u) == FW_ERR_STATE);
    CHECK(main_state.state == FW_MAIN_FAULT);
    return 0;
}

static int test_main_loop_update_pending_flow(void)
{
    test_setup_t setup;
    fw_main_t main_state;
    fw_update_manifest_t manifest;
    CHECK(main_running_setup(&setup, &main_state) == 0);
    CHECK(manifest_init(&manifest) == 0);
    CHECK(fw_main_step(&main_state, FW_EVENT_UPDATE_READY, 100u) == FW_ERR_STATE);
    CHECK(fw_secure_update_begin(&setup.update) == FW_OK);
    CHECK(fw_secure_update_submit(&setup.update, &manifest, test_msg_1, test_msg_1_len,
                                  test_sig_1, sizeof(test_sig_1)) == FW_OK);
    CHECK(fw_main_step(&main_state, FW_EVENT_UPDATE_READY, 100u) == FW_OK);
    CHECK(main_state.state == FW_MAIN_UPDATE_PENDING);
    CHECK(fw_secure_update_apply(&setup.update, &setup.boot, test_msg_1, test_msg_1_len) ==
          FW_OK);
    CHECK(fw_main_step(&main_state, FW_EVENT_UPDATE_APPLIED, 200u) == FW_OK);
    CHECK(main_state.state == FW_MAIN_IDLE);
    CHECK(setup.boot.has_pending);
    return 0;
}

typedef int (*test_fn_t)(void);

static const test_fn_t tests[] = {
    test_sha256_empty,
    test_sha256_abc,
    test_sha256_streaming,
    test_crc32_known,
    test_zeroize_verify,
    test_zeroize_invalid,
    test_watchdog_kick_in_window,
    test_watchdog_early_fault,
    test_watchdog_late_kick_fault,
    test_watchdog_check_timeout,
    test_watchdog_invalid_window,
    test_watchdog_unarmed,
    test_laws_clean,
    test_laws_harm_denied,
    test_laws_unsigned_denied,
    test_laws_unknown_flag,
    test_uart_roundtrip,
    test_uart_overflow,
    test_gpio_set_get,
    test_gpio_invalid_pin,
    test_flash_nor_rules,
    test_flash_write_fault,
    test_flash_bounds,
    test_se050_fingerprint_ok,
    test_se050_wrong_key,
    test_se050_absent,
    test_nitrokey_approvals_count,
    test_nitrokey_duplicate_denied,
    test_nitrokey_absent_and_clear,
    test_storage_put_get,
    test_storage_erase_zeroized,
    test_storage_zeroize_all,
    test_bootloader_select_confirmed,
    test_bootloader_pending_confirm,
    test_bootloader_rollback_boot_count,
    test_bootloader_slot_corruption_fallback,
    test_bootloader_metadata_corruption,
    test_bootloader_no_bootable_slot,
    test_bootloader_anti_rollback_install,
    test_mldsa87_direct_verify,
    test_update_valid_apply,
    test_update_bad_hash,
    test_update_unsigned,
    test_update_tampered_signature,
    test_update_no_public_key_fail_closed,
    test_update_quorum_below_seven,
    test_update_tests_not_passed,
    test_update_anti_rollback_version,
    test_update_apply_before_ready,
    test_update_quorum_from_nitrokey,
    test_main_loop_running_action,
    test_main_loop_law_denied,
    test_main_loop_watchdog_timeout_fault,
    test_main_loop_zeroize_event,
    test_main_loop_invalid_transition,
    test_main_loop_update_pending_flow
};

int main(int argc, char **argv)
{
    size_t count = sizeof(tests) / sizeof(tests[0]);
    size_t i;
    int failures = 0;

    if (argc == 2 && strcmp(argv[1], "count") == 0) {
        return (int)count;
    }
    if (argc == 2) {
        long index = strtol(argv[1], NULL, 10);
        if (index < 0 || (size_t)index >= count) {
            return 2;
        }
        return tests[(size_t)index]();
    }
    if (argc != 1) {
        return 2;
    }
    for (i = 0; i < count; i++) {
        if (tests[i]() != 0) {
            failures++;
        }
    }
    return failures;
}
