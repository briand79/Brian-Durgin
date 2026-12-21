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
unsigned int sol_fnv1a32_sim(const unsigned char *data, size_t len, unsigned int seed) {
    unsigned int hash = seed ? seed : 2166136261u;
    size_t i;
    if (!data) return hash;
    for (i = 0; i < len; i++) {
        hash ^= data[i];
        hash *= 16777619u;
    }
    return hash;
}
sol_status_t sol_envelope_validate_sim(const sol_envelope_sim_t *envelope) {
    if (!envelope) return SOL_ERR;
    if (envelope->src_act == 0 || envelope->dst_act == 0) return SOL_ERR;
    if (envelope->src_act == 256 || envelope->dst_act == 256) return SOL_ERR;
    if (envelope->src_act < 1 || envelope->src_act > 255) return SOL_ERR;
    if (envelope->dst_act < 1 || envelope->dst_act > 255) return SOL_ERR;
    if (envelope->port != SOL_ENVELOPE_PORT) return SOL_ERR;
    return SOL_OK;
}
sol_status_t sol_ledger_replay_sim(const sol_envelope_sim_t *entries, size_t count, unsigned int expected_head) {
    unsigned int chain = 2166136261u;
    size_t i;
    if (!entries || count == 0) return SOL_ERR;
    for (i = 0; i < count; i++) {
        unsigned char bytes[12];
        if (sol_envelope_validate_sim(&entries[i]) != SOL_OK) return SOL_ERR;
        if (i > 0 && entries[i].sequence != entries[i - 1].sequence + 1) return SOL_ERR;
        bytes[0] = (unsigned char)entries[i].src_act;
        bytes[1] = (unsigned char)entries[i].dst_act;
        bytes[2] = (unsigned char)(entries[i].port >> 8);
        bytes[3] = (unsigned char)entries[i].port;
        bytes[4] = (unsigned char)(entries[i].sequence >> 24);
        bytes[5] = (unsigned char)(entries[i].sequence >> 16);
        bytes[6] = (unsigned char)(entries[i].sequence >> 8);
        bytes[7] = (unsigned char)entries[i].sequence;
        bytes[8] = (unsigned char)(chain >> 24);
        bytes[9] = (unsigned char)(chain >> 16);
        bytes[10] = (unsigned char)(chain >> 8);
        bytes[11] = (unsigned char)chain;
        chain = sol_fnv1a32_sim(bytes, sizeof(bytes), chain);
        if (entries[i].fnv_chain != 0 && entries[i].fnv_chain != chain) return SOL_ERR;
    }
    return chain == expected_head ? SOL_OK : SOL_ERR;
}
