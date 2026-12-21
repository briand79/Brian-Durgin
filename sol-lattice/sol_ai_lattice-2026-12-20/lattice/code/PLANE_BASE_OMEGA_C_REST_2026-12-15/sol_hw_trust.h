#ifndef SOL_HW_TRUST_H
#define SOL_HW_TRUST_H
#include "sol_lattice.h"
#define SOL_ML_DSA_87_PUBLIC_KEY_BYTES 2592
#define SOL_ML_DSA_87_SECRET_KEY_BYTES 4896
#define SOL_ML_DSA_87_SIGNATURE_BYTES 4627
#define SOL_AES_KEY_BYTES 32
#define SOL_BOARD_CLK_HZ 25000000
#define SOL_QUORUM_REQUIRED 7
#define SOL_QUORUM_TOTAL 11
typedef struct { int key_user_supply; size_t public_key_len; int pwr_ok; int native_bypass; int mesh_ok; int glitch_volt; int glitch_clk; int glitch_temp; } sol_hw_trust_t;
void sol_hw_trust_init_user_supply(sol_hw_trust_t *trust);
int sol_hw_trust_key_ready(const sol_hw_trust_t *trust);
sol_status_t sol_hw_validate_seed(const unsigned char *seed, size_t len);
sol_status_t sol_hw_sign_real(const sol_hw_trust_t *trust, const unsigned char *msg, size_t len);
sol_status_t sol_hw_seal_real(const sol_hw_trust_t *trust, const unsigned char *plain, size_t len);
sol_status_t sol_hw_quorum_check(int approvals, int total);
sol_status_t sol_hw_board_gate(const sol_hw_trust_t *trust);
int sol_hw_direction_interlock_oe(int pwr_ok, int native_bypass, int adc_valid, int dac_valid);
#endif
