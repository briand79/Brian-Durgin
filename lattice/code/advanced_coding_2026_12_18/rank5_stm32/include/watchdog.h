#ifndef WATCHDOG_H
#define WATCHDOG_H

#include "firmware_types.h"

typedef struct {
    uint32_t window_min_ms;
    uint32_t window_max_ms;
    uint32_t last_kick_ms;
    bool armed;
    bool faulted;
    uint32_t kick_count;
} fw_watchdog_t;

fw_status_t fw_watchdog_init(fw_watchdog_t *wd, uint32_t window_min_ms, uint32_t window_max_ms);
fw_status_t fw_watchdog_arm(fw_watchdog_t *wd, uint32_t now_ms);
fw_status_t fw_watchdog_kick(fw_watchdog_t *wd, uint32_t now_ms);
fw_status_t fw_watchdog_check(fw_watchdog_t *wd, uint32_t now_ms);
fw_status_t fw_watchdog_disarm(fw_watchdog_t *wd);

#endif
