#include "watchdog.h"

#include <string.h>

fw_status_t fw_watchdog_init(fw_watchdog_t *wd, uint32_t window_min_ms, uint32_t window_max_ms)
{
    if (wd == NULL || window_max_ms == 0u || window_min_ms >= window_max_ms) {
        return FW_ERR_INVALID;
    }
    memset(wd, 0, sizeof(*wd));
    wd->window_min_ms = window_min_ms;
    wd->window_max_ms = window_max_ms;
    return FW_OK;
}

fw_status_t fw_watchdog_arm(fw_watchdog_t *wd, uint32_t now_ms)
{
    if (wd == NULL || wd->window_max_ms == 0u) {
        return FW_ERR_INVALID;
    }
    wd->last_kick_ms = now_ms;
    wd->armed = true;
    wd->faulted = false;
    wd->kick_count = 0u;
    return FW_OK;
}

fw_status_t fw_watchdog_kick(fw_watchdog_t *wd, uint32_t now_ms)
{
    uint32_t elapsed;

    if (wd == NULL || !wd->armed) {
        return FW_ERR_STATE;
    }
    if (wd->faulted) {
        return FW_ERR_WATCHDOG_LATE;
    }
    elapsed = now_ms - wd->last_kick_ms;
    if (elapsed < wd->window_min_ms) {
        wd->faulted = true;
        return FW_ERR_WATCHDOG_EARLY;
    }
    if (elapsed > wd->window_max_ms) {
        wd->faulted = true;
        return FW_ERR_WATCHDOG_LATE;
    }
    wd->last_kick_ms = now_ms;
    wd->kick_count++;
    return FW_OK;
}

fw_status_t fw_watchdog_check(fw_watchdog_t *wd, uint32_t now_ms)
{
    uint32_t elapsed;

    if (wd == NULL || !wd->armed) {
        return FW_ERR_STATE;
    }
    if (wd->faulted) {
        return FW_ERR_WATCHDOG_LATE;
    }
    elapsed = now_ms - wd->last_kick_ms;
    if (elapsed > wd->window_max_ms) {
        wd->faulted = true;
        return FW_ERR_WATCHDOG_LATE;
    }
    return FW_OK;
}

fw_status_t fw_watchdog_disarm(fw_watchdog_t *wd)
{
    if (wd == NULL) {
        return FW_ERR_INVALID;
    }
    wd->armed = false;
    return FW_OK;
}
