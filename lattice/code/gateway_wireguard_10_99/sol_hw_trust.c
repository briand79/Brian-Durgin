#include "sol_hw_trust.h"
#include <string.h>
void sol_hw_trust_init_user_supply(sol_hw_trust_t *trust) {
    if (!trust) return;
    trust->key_user_supply = 1;
    trust->public_key_len = 0;
    trust->pwr_ok = 0;
    trust->native_bypass = 0;
    trust->mesh_ok = 0;
    trust->glitch_volt = 0;
    trust->glitch_clk = 0;
    trust->glitch_temp = 0;
}
int sol_hw_trust_key_ready(const sol_hw_trust_t *trust) {
    return trust && !trust->key_user_supply && trust->public_key_len == SOL_ML_DSA_87_PUBLIC_KEY_BYTES;
}
sol_status_t sol_hw_validate_seed(const unsigned char *seed, size_t len) {
    size_t i;
    unsigned char any = 0;
    if (!seed || len != SOL_SEED_BYTES) return SOL_ERR;
    for (i = 0; i < len; i++) any |= seed[i];
    return any ? SOL_OK : SOL_ERR;
}
sol_status_t sol_hw_sign_real(const sol_hw_trust_t *trust, const unsigned char *msg, size_t len) {
    if (!msg || len == 0) return SOL_ERR;
    if (!sol_hw_trust_key_ready(trust)) return SOL_ERR_USER_SUPPLY;
    return SOL_OK;
}
sol_status_t sol_hw_seal_real(const sol_hw_trust_t *trust, const unsigned char *plain, size_t len) {
    if (!plain || len == 0) return SOL_ERR;
    if (!sol_hw_trust_key_ready(trust)) return SOL_ERR_USER_SUPPLY;
    return SOL_OK;
}
sol_status_t sol_hw_quorum_check(int approvals, int total) {
    if (total != SOL_QUORUM_TOTAL) return SOL_ERR_QUORUM;
    return approvals >= SOL_QUORUM_REQUIRED ? SOL_OK : SOL_ERR_QUORUM;
}
sol_status_t sol_hw_board_gate(const sol_hw_trust_t *trust) {
    if (!trust) return SOL_ERR;
    if (!trust->pwr_ok || !trust->mesh_ok) return SOL_ERR;
    if (trust->glitch_volt || trust->glitch_clk || trust->glitch_temp) return SOL_ERR;
    return SOL_OK;
}
int sol_hw_direction_interlock_oe(int pwr_ok, int native_bypass, int adc_valid, int dac_valid) {
    return pwr_ok && !native_bypass && adc_valid && dac_valid;
}
int sol_wg_subnet_is_record(const char *subnet) {
    return subnet && strcmp(subnet, "10.99.0.0/16") == 0;
}
