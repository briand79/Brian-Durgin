#include "sol_hw_trust.h"
#include <assert.h>
#include <string.h>
int main(void) {
    sol_hw_trust_t trust;
    unsigned char seed[32];
    unsigned char zero[32];
    memset(seed, 0xA5, sizeof(seed));
    memset(zero, 0, sizeof(zero));
    sol_hw_trust_init_user_supply(&trust);
    assert(trust.key_user_supply == 1);
    assert(sol_hw_trust_key_ready(&trust) == 0);
    assert(sol_hw_sign_real(&trust, seed, sizeof(seed)) == SOL_ERR_USER_SUPPLY);
    assert(sol_hw_seal_real(&trust, seed, sizeof(seed)) == SOL_ERR_USER_SUPPLY);
    assert(sol_hw_validate_seed(seed, 32) == SOL_OK);
    assert(sol_hw_validate_seed(zero, 32) == SOL_ERR);
    assert(sol_hw_validate_seed(seed, 31) == SOL_ERR);
    assert(sol_hw_quorum_check(7, 11) == SOL_OK);
    assert(sol_hw_quorum_check(6, 11) == SOL_ERR_QUORUM);
    assert(sol_hw_quorum_check(7, 10) == SOL_ERR_QUORUM);
    assert(sol_hw_board_gate(&trust) == SOL_ERR);
    trust.pwr_ok = 1;
    trust.mesh_ok = 1;
    assert(sol_hw_board_gate(&trust) == SOL_OK);
    trust.glitch_volt = 1;
    assert(sol_hw_board_gate(&trust) == SOL_ERR);
    assert(sol_hw_direction_interlock_oe(1, 0, 1, 1) == 1);
    assert(sol_hw_direction_interlock_oe(1, 1, 1, 1) == 0);
    assert(sol_wg_subnet_is_record("10.99.0.0/16") == 1);
    assert(sol_wg_subnet_is_record("10.255.0.0/16") == 0);
    assert(SOL_WG_PORT == 51820);
    {
        sol_envelope_sim_t entries[3];
        unsigned int chain = 2166136261u;
        int i;
        for (i = 0; i < 3; i++) {
            unsigned char bytes[12];
            entries[i].src_act = 1;
            entries[i].dst_act = 255;
            entries[i].port = SOL_ENVELOPE_PORT;
            entries[i].sequence = (unsigned int)(i + 1);
            bytes[0] = 1; bytes[1] = 255;
            bytes[2] = (unsigned char)(SOL_ENVELOPE_PORT >> 8);
            bytes[3] = (unsigned char)SOL_ENVELOPE_PORT;
            bytes[4] = 0; bytes[5] = 0; bytes[6] = 0;
            bytes[7] = (unsigned char)(i + 1);
            bytes[8] = (unsigned char)(chain >> 24);
            bytes[9] = (unsigned char)(chain >> 16);
            bytes[10] = (unsigned char)(chain >> 8);
            bytes[11] = (unsigned char)chain;
            chain = sol_fnv1a32_sim(bytes, sizeof(bytes), chain);
            entries[i].fnv_chain = chain;
        }
        assert(sol_ledger_replay_sim(entries, 3, chain) == SOL_OK);
        assert(sol_ledger_replay_sim(entries, 3, chain ^ 1u) == SOL_ERR);
        entries[1].sequence = 99;
        assert(sol_ledger_replay_sim(entries, 3, chain) == SOL_ERR);
        entries[1].sequence = 2;
        entries[0].dst_act = 0;
        assert(sol_envelope_validate_sim(&entries[0]) == SOL_ERR);
        entries[0].dst_act = 256;
        assert(sol_envelope_validate_sim(&entries[0]) == SOL_ERR);
        entries[0].dst_act = 255;
        entries[0].port = 51820;
        assert(sol_envelope_validate_sim(&entries[0]) == SOL_ERR);
    }
    return 0;
}
