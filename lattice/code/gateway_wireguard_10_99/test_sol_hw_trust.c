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
    return 0;
}
