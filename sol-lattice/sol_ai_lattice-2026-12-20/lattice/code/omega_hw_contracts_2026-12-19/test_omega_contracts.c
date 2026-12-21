#include "omega_hw_contracts.h"
#include <assert.h>
#include <string.h>
static omega_bus_status_t mock_se050_xchg(const omega_nucleo_bus_cfg_t *cfg, const uint8_t *tx, size_t tx_len, uint8_t *rx, size_t *rx_len) {
    if (cfg == NULL || tx == NULL || rx == NULL || rx_len == NULL) return OMEGA_BUS_ERR_ARGUMENT;
    if (omega_bus_cfg_validate(cfg) != OMEGA_BUS_OK) return OMEGA_BUS_ERR_POLICY;
    if (omega_se050_apdu_validate(tx, tx_len) != OMEGA_BUS_OK) return OMEGA_BUS_ERR_APDU;
    if (*rx_len < 2U) return OMEGA_BUS_ERR_ARGUMENT;
    rx[0] = 0x90U;
    rx[1] = 0x00U;
    *rx_len = 2U;
    return OMEGA_BUS_OK;
}
int main(void) {
    omega_nucleo_bus_cfg_t cfg = {1U, 0x48U, 3U, 1U, false};
    uint8_t tx[5] = {0x80U, 0x04U, 0x0AU, 0x00U, 0x00U};
    uint8_t bad_tx[5] = {0x80U, 0x04U, 0x0AU, 0x00U, 0x03U};
    uint8_t rx[4] = {0};
    size_t rx_len = sizeof(rx);
    assert(mock_se050_xchg(&cfg, tx, sizeof(tx), rx, &rx_len) == OMEGA_BUS_ERR_POLICY);
    assert(omega_fail_closed_gate(&cfg, true, false, false) == OMEGA_BUS_ERR_POLICY);
    cfg.mb1364_bridges_verified = true;
    assert(mock_se050_xchg(&cfg, tx, sizeof(tx), rx, &rx_len) == OMEGA_BUS_OK);
    assert(omega_se050_status_ok(rx, rx_len));
    rx_len = sizeof(rx);
    assert(mock_se050_xchg(&cfg, bad_tx, sizeof(bad_tx), rx, &rx_len) == OMEGA_BUS_ERR_APDU);
    assert(omega_fail_closed_gate(&cfg, true, true, false) == OMEGA_BUS_ERR_POLICY);
    assert(omega_fail_closed_gate(&cfg, true, false, true) == OMEGA_BUS_ERR_POLICY);
    assert(omega_fail_closed_gate(&cfg, false, false, false) == OMEGA_BUS_ERR_POLICY);
    assert(omega_fail_closed_gate(&cfg, true, false, false) == OMEGA_BUS_OK);
    omega_nucleo_bus_cfg_t wrong_addr = cfg;
    wrong_addr.se050_i2c_addr = 0x49U;
    assert(omega_bus_cfg_validate(&wrong_addr) == OMEGA_BUS_ERR_POLICY);
    omega_quorum_policy_t pol = {7U, 11U, 1U, 300U, {0}};
    omega_nitrokey_slot_t slots[7];
    memset(slots, 0, sizeof(slots));
    for (size_t i = 0; i < 7U; ++i) {
        slots[i].vid = 0x20A0U;
        slots[i].pid = 0x42B2U;
        slots[i].slot_index = (uint8_t)i;
        slots[i].attested = true;
    }
    uint8_t approved = 0U;
    assert(omega_quorum_count(&pol, slots, 6U, &approved) == OMEGA_BUS_ERR_QUORUM && approved == 6U);
    assert(omega_quorum_count(&pol, slots, 7U, &approved) == OMEGA_BUS_OK && approved == 7U);
    slots[6].slot_index = 0U;
    assert(omega_quorum_count(&pol, slots, 7U, &approved) == OMEGA_BUS_ERR_POLICY);
    slots[6].slot_index = 6U;
    slots[6].attested = false;
    assert(omega_quorum_count(&pol, slots, 7U, &approved) == OMEGA_BUS_ERR_QUORUM && approved == 6U);
    omega_quorum_policy_t bad_pol = pol;
    bad_pol.required_approvals = 6U;
    assert(omega_quorum_count(&bad_pol, slots, 7U, &approved) == OMEGA_BUS_ERR_POLICY);
    assert(OMEGA_KEYS_USER_SUPPLY == 1U);
    return 0;
}
