#ifndef OMEGA_HW_CONTRACTS_H
#define OMEGA_HW_CONTRACTS_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define OMEGA_QUORUM_REQUIRED 7U
#define OMEGA_QUORUM_TOTAL 11U
#define OMEGA_SE050_I2C_ADDR_RECORD 0x48U
#define OMEGA_KEYS_USER_SUPPLY 1U
typedef enum {
    OMEGA_BUS_OK = 0,
    OMEGA_BUS_ERR_POLICY = 1,
    OMEGA_BUS_ERR_QUORUM = 2,
    OMEGA_BUS_ERR_ARGUMENT = 3,
    OMEGA_BUS_ERR_APDU = 4
} omega_bus_status_t;
typedef struct {
    uint8_t i2c_bus_index;
    uint8_t se050_i2c_addr;
    uint8_t retry_limit;
    uint8_t timeout_code;
    bool mb1364_bridges_verified;
} omega_nucleo_bus_cfg_t;
typedef struct {
    uint8_t required_approvals;
    uint8_t total_slots;
    uint8_t policy_version;
    uint16_t poll_timeout_ms;
    uint8_t reserved[4];
} omega_quorum_policy_t;
typedef struct {
    uint16_t vid;
    uint16_t pid;
    uint8_t slot_index;
    bool attested;
} omega_nitrokey_slot_t;
omega_bus_status_t omega_bus_cfg_validate(const omega_nucleo_bus_cfg_t *cfg);
omega_bus_status_t omega_quorum_policy_validate(const omega_quorum_policy_t *policy);
omega_bus_status_t omega_quorum_count(const omega_quorum_policy_t *policy, const omega_nitrokey_slot_t *slots, size_t slot_count, uint8_t *approved_out);
omega_bus_status_t omega_fail_closed_gate(const omega_nucleo_bus_cfg_t *cfg, bool quorum_met, bool tamper_asserted, bool all_stop_asserted);
omega_bus_status_t omega_se050_apdu_validate(const uint8_t *tx, size_t tx_len);
bool omega_se050_status_ok(const uint8_t *rx, size_t rx_len);
#endif
