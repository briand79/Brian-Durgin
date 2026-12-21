#include "main_loop.h"

#include <string.h>

#include "laws.h"
#include "zeroize.h"

fw_status_t fw_main_init(fw_main_t *main_state, fw_bootloader_t *bootloader,
                         fw_secure_update_t *update)
{
    fw_status_t status;

    if (main_state == NULL || bootloader == NULL || update == NULL) {
        return FW_ERR_INVALID;
    }
    memset(main_state, 0, sizeof(*main_state));
    main_state->state = FW_MAIN_INIT;
    main_state->bootloader = bootloader;
    main_state->update = update;
    status = fw_watchdog_init(&main_state->watchdog, 10u, 1000u);
    if (status != FW_OK) {
        return status;
    }
    return FW_OK;
}

fw_status_t fw_main_load_secret(fw_main_t *main_state, const uint8_t *secret, size_t len)
{
    if (main_state == NULL || secret == NULL || len == 0u || len > FW_SECRET_LEN) {
        return FW_ERR_INVALID;
    }
    if (main_state->state == FW_MAIN_ZEROIZED || main_state->state == FW_MAIN_FAULT) {
        return FW_ERR_STATE;
    }
    fw_zeroize(main_state->secret, sizeof(main_state->secret));
    memcpy(main_state->secret, secret, len);
    return FW_OK;
}

fw_status_t fw_main_kick_watchdog(fw_main_t *main_state, uint32_t now_ms)
{
    fw_status_t status;

    if (main_state == NULL) {
        return FW_ERR_INVALID;
    }
    if (main_state->state != FW_MAIN_RUNNING && main_state->state != FW_MAIN_IDLE &&
        main_state->state != FW_MAIN_UPDATE_PENDING) {
        return FW_ERR_STATE;
    }
    status = fw_watchdog_kick(&main_state->watchdog, now_ms);
    if (status != FW_OK) {
        main_state->state = FW_MAIN_FAULT;
        main_state->fault_count++;
    }
    return status;
}

fw_status_t fw_main_request_action(fw_main_t *main_state, uint32_t action_flags)
{
    if (main_state == NULL) {
        return FW_ERR_INVALID;
    }
    if (main_state->state != FW_MAIN_RUNNING) {
        return FW_ERR_STATE;
    }
    return fw_laws_evaluate(action_flags);
}

fw_status_t fw_main_step(fw_main_t *main_state, fw_main_event_t event, uint32_t now_ms)
{
    fw_status_t status;

    if (main_state == NULL) {
        return FW_ERR_INVALID;
    }
    if (event == FW_EVENT_ZEROIZE) {
        status = fw_zeroize_and_verify(main_state->secret, sizeof(main_state->secret));
        if (status != FW_OK) {
            main_state->state = FW_MAIN_FAULT;
            main_state->fault_count++;
            return status;
        }
        fw_watchdog_disarm(&main_state->watchdog);
        main_state->state = FW_MAIN_ZEROIZED;
        return FW_OK;
    }
    if (event == FW_EVENT_RESET) {
        status = fw_zeroize_and_verify(main_state->secret, sizeof(main_state->secret));
        if (status != FW_OK) {
            main_state->state = FW_MAIN_FAULT;
            main_state->fault_count++;
            return status;
        }
        fw_watchdog_disarm(&main_state->watchdog);
        main_state->selftest_passed = false;
        main_state->state = FW_MAIN_INIT;
        return FW_OK;
    }
    if (event == FW_EVENT_FAULT) {
        fw_zeroize(main_state->secret, sizeof(main_state->secret));
        main_state->state = FW_MAIN_FAULT;
        main_state->fault_count++;
        return FW_OK;
    }
    switch (main_state->state) {
    case FW_MAIN_INIT:
        if (event != FW_EVENT_BOOT) {
            return FW_ERR_STATE;
        }
        main_state->state = FW_MAIN_SELFTEST;
        return FW_OK;
    case FW_MAIN_SELFTEST:
        if (event == FW_EVENT_SELFTEST_PASS) {
            main_state->selftest_passed = true;
            main_state->state = FW_MAIN_IDLE;
            return fw_watchdog_arm(&main_state->watchdog, now_ms);
        }
        if (event == FW_EVENT_SELFTEST_FAIL) {
            main_state->selftest_passed = false;
            main_state->state = FW_MAIN_FAULT;
            main_state->fault_count++;
            return FW_ERR_STATE;
        }
        return FW_ERR_STATE;
    case FW_MAIN_IDLE:
        if (event == FW_EVENT_START) {
            if (!main_state->selftest_passed) {
                return FW_ERR_STATE;
            }
            main_state->state = FW_MAIN_RUNNING;
            return FW_OK;
        }
        if (event == FW_EVENT_TICK) {
            status = fw_watchdog_check(&main_state->watchdog, now_ms);
            if (status != FW_OK) {
                main_state->state = FW_MAIN_FAULT;
                main_state->fault_count++;
            }
            return status;
        }
        return FW_ERR_STATE;
    case FW_MAIN_RUNNING:
        if (event == FW_EVENT_UPDATE_READY) {
            if (main_state->update->state != FW_UPDATE_READY_TO_APPLY) {
                return FW_ERR_STATE;
            }
            main_state->state = FW_MAIN_UPDATE_PENDING;
            return FW_OK;
        }
        if (event == FW_EVENT_TICK) {
            status = fw_watchdog_check(&main_state->watchdog, now_ms);
            if (status != FW_OK) {
                fw_zeroize(main_state->secret, sizeof(main_state->secret));
                main_state->state = FW_MAIN_FAULT;
                main_state->fault_count++;
            }
            return status;
        }
        return FW_ERR_STATE;
    case FW_MAIN_UPDATE_PENDING:
        if (event == FW_EVENT_UPDATE_APPLIED) {
            if (main_state->update->state != FW_UPDATE_APPLIED) {
                return FW_ERR_STATE;
            }
            main_state->state = FW_MAIN_IDLE;
            return FW_OK;
        }
        if (event == FW_EVENT_TICK) {
            status = fw_watchdog_check(&main_state->watchdog, now_ms);
            if (status != FW_OK) {
                main_state->state = FW_MAIN_FAULT;
                main_state->fault_count++;
            }
            return status;
        }
        return FW_ERR_STATE;
    case FW_MAIN_FAULT:
        return FW_ERR_STATE;
    case FW_MAIN_ZEROIZED:
        return FW_ERR_STATE;
    }
    return FW_ERR_STATE;
}
