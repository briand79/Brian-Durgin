#ifndef FIRMWARE_TYPES_H
#define FIRMWARE_TYPES_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum {
    FW_OK = 0,
    FW_ERR_INVALID,
    FW_ERR_HASH,
    FW_ERR_SIGNATURE,
    FW_ERR_QUORUM,
    FW_ERR_TEST_GATE,
    FW_ERR_ROLLBACK_VERSION,
    FW_ERR_SLOT_CORRUPT,
    FW_ERR_NO_BOOTABLE_SLOT,
    FW_ERR_WATCHDOG_EARLY,
    FW_ERR_WATCHDOG_LATE,
    FW_ERR_ZEROIZE,
    FW_ERR_LAW,
    FW_ERR_STATE,
    FW_ERR_USER_SUPPLY,
    FW_ERR_IO
} fw_status_t;

#define FW_QUORUM_REQUIRED 7u
#define FW_QUORUM_TOTAL 11u
#define FW_MAX_BOOT_ATTEMPTS 3u
#define FW_HASH_LEN 32u
#define FW_SLOT_IMAGE_MAX 4096u
#define FW_SECRET_LEN 32u

#endif
