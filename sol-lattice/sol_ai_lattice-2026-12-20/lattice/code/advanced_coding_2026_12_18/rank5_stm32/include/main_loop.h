#ifndef MAIN_LOOP_H
#define MAIN_LOOP_H

#include "bootloader.h"
#include "firmware_types.h"
#include "secure_update.h"
#include "watchdog.h"

typedef enum {
    FW_MAIN_INIT = 0,
    FW_MAIN_SELFTEST,
    FW_MAIN_IDLE,
    FW_MAIN_RUNNING,
    FW_MAIN_UPDATE_PENDING,
    FW_MAIN_FAULT,
    FW_MAIN_ZEROIZED
} fw_main_state_t;

typedef enum {
    FW_EVENT_BOOT = 0,
    FW_EVENT_SELFTEST_PASS,
    FW_EVENT_SELFTEST_FAIL,
    FW_EVENT_START,
    FW_EVENT_UPDATE_READY,
    FW_EVENT_UPDATE_APPLIED,
    FW_EVENT_TICK,
    FW_EVENT_FAULT,
    FW_EVENT_ZEROIZE,
    FW_EVENT_RESET
} fw_main_event_t;

typedef struct {
    fw_main_state_t state;
    fw_watchdog_t watchdog;
    fw_bootloader_t *bootloader;
    fw_secure_update_t *update;
    uint8_t secret[FW_SECRET_LEN];
    bool selftest_passed;
    uint32_t fault_count;
} fw_main_t;

fw_status_t fw_main_init(fw_main_t *main_state, fw_bootloader_t *bootloader,
                         fw_secure_update_t *update);
fw_status_t fw_main_step(fw_main_t *main_state, fw_main_event_t event, uint32_t now_ms);
fw_status_t fw_main_kick_watchdog(fw_main_t *main_state, uint32_t now_ms);
fw_status_t fw_main_request_action(fw_main_t *main_state, uint32_t action_flags);
fw_status_t fw_main_load_secret(fw_main_t *main_state, const uint8_t *secret, size_t len);

#endif
