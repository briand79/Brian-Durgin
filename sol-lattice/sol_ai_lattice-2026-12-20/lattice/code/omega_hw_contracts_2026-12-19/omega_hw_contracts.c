#include "omega_hw_contracts.h"
omega_bus_status_t omega_bus_cfg_validate(const omega_nucleo_bus_cfg_t *cfg) {
    if (cfg == NULL) return OMEGA_BUS_ERR_ARGUMENT;
    if (!cfg->mb1364_bridges_verified) return OMEGA_BUS_ERR_POLICY;
    if (cfg->se050_i2c_addr != OMEGA_SE050_I2C_ADDR_RECORD) return OMEGA_BUS_ERR_POLICY;
    if (cfg->retry_limit == 0U || cfg->retry_limit > 8U) return OMEGA_BUS_ERR_POLICY;
    if (cfg->timeout_code == 0U) return OMEGA_BUS_ERR_POLICY;
    return OMEGA_BUS_OK;
}
omega_bus_status_t omega_quorum_policy_validate(const omega_quorum_policy_t *policy) {
    if (policy == NULL) return OMEGA_BUS_ERR_ARGUMENT;
    if (policy->required_approvals != OMEGA_QUORUM_REQUIRED) return OMEGA_BUS_ERR_POLICY;
    if (policy->total_slots != OMEGA_QUORUM_TOTAL) return OMEGA_BUS_ERR_POLICY;
    if (policy->policy_version == 0U) return OMEGA_BUS_ERR_POLICY;
    if (policy->poll_timeout_ms == 0U) return OMEGA_BUS_ERR_POLICY;
    for (size_t i = 0; i < sizeof(policy->reserved); ++i) {
        if (policy->reserved[i] != 0U) return OMEGA_BUS_ERR_POLICY;
    }
    return OMEGA_BUS_OK;
}
omega_bus_status_t omega_quorum_count(const omega_quorum_policy_t *policy, const omega_nitrokey_slot_t *slots, size_t slot_count, uint8_t *approved_out) {
    omega_bus_status_t st = omega_quorum_policy_validate(policy);
    if (st != OMEGA_BUS_OK) return st;
    if (slots == NULL || approved_out == NULL) return OMEGA_BUS_ERR_ARGUMENT;
    if (slot_count > OMEGA_QUORUM_TOTAL) return OMEGA_BUS_ERR_POLICY;
    uint8_t seen[OMEGA_QUORUM_TOTAL] = {0};
    uint8_t count = 0U;
    for (size_t i = 0; i < slot_count; ++i) {
        if (!slots[i].attested || slots[i].vid == 0U || slots[i].pid == 0U) continue;
        if (slots[i].slot_index >= OMEGA_QUORUM_TOTAL) return OMEGA_BUS_ERR_POLICY;
        if (seen[slots[i].slot_index] != 0U) return OMEGA_BUS_ERR_POLICY;
        seen[slots[i].slot_index] = 1U;
        ++count;
    }
    *approved_out = count;
    return count >= policy->required_approvals ? OMEGA_BUS_OK : OMEGA_BUS_ERR_QUORUM;
}
omega_bus_status_t omega_fail_closed_gate(const omega_nucleo_bus_cfg_t *cfg, bool quorum_met, bool tamper_asserted, bool all_stop_asserted) {
    omega_bus_status_t st = omega_bus_cfg_validate(cfg);
    if (st != OMEGA_BUS_OK) return st;
    if (tamper_asserted || all_stop_asserted || !quorum_met) return OMEGA_BUS_ERR_POLICY;
    return OMEGA_BUS_OK;
}
omega_bus_status_t omega_se050_apdu_validate(const uint8_t *tx, size_t tx_len) {
    if (tx == NULL) return OMEGA_BUS_ERR_ARGUMENT;
    if (tx_len < 5U) return OMEGA_BUS_ERR_APDU;
    if (tx[0] != 0x80U) return OMEGA_BUS_ERR_APDU;
    if ((size_t)tx[4] != tx_len - 5U) return OMEGA_BUS_ERR_APDU;
    return OMEGA_BUS_OK;
}
bool omega_se050_status_ok(const uint8_t *rx, size_t rx_len) {
    if (rx == NULL || rx_len < 2U) return false;
    return rx[rx_len - 2U] == 0x90U && rx[rx_len - 1U] == 0x00U;
}
