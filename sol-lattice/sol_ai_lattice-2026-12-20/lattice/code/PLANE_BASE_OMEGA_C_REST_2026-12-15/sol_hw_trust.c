#include "sol_hw_trust.h"
#include <string.h>
void sol_hw_trust_init_user_supply(sol_hw_trust_t *trust){
 if(trust==NULL) return;
 memset(trust,0,sizeof(*trust));
 trust->key_user_supply=1; trust->public_key_len=0;
 trust->pwr_ok=0; trust->native_bypass=0; trust->mesh_ok=0;
}
int sol_hw_trust_key_ready(const sol_hw_trust_t *trust){
 return trust!=NULL&&!trust->key_user_supply&&trust->public_key_len==SOL_ML_DSA_87_PUBLIC_KEY_BYTES;
}
sol_status_t sol_hw_validate_seed(const unsigned char *seed, size_t len){
 if(seed==NULL||len!=SOL_SEED_BYTES) return SOL_ERR_ARG;
 return SOL_OK;
}
sol_status_t sol_hw_sign_real(const sol_hw_trust_t *trust, const unsigned char *msg, size_t len){
 if(trust==NULL||msg==NULL||len==0) return SOL_ERR_ARG;
 if(!sol_hw_trust_key_ready(trust)) return SOL_ERR_USER_SUPPLY;
 return SOL_ERR_HARDWARE;
}
sol_status_t sol_hw_seal_real(const sol_hw_trust_t *trust, const unsigned char *plain, size_t len){
 if(trust==NULL||plain==NULL||len==0) return SOL_ERR_ARG;
 if(!sol_hw_trust_key_ready(trust)) return SOL_ERR_USER_SUPPLY;
 return SOL_ERR_HARDWARE;
}
sol_status_t sol_hw_quorum_check(int approvals, int total){
 if(total!=SOL_QUORUM_TOTAL||approvals<0||approvals>total) return SOL_ERR_ARG;
 return approvals>=SOL_QUORUM_REQUIRED?SOL_OK:SOL_ERR_STATE;
}
sol_status_t sol_hw_board_gate(const sol_hw_trust_t *trust){
 if(trust==NULL) return SOL_ERR_ARG;
 if(!trust->pwr_ok||trust->native_bypass) return SOL_ERR_STATE;
 if(trust->glitch_volt||trust->glitch_clk||trust->glitch_temp||!trust->mesh_ok) return SOL_ERR_STATE;
 return SOL_OK;
}
int sol_hw_direction_interlock_oe(int pwr_ok, int native_bypass, int adc_valid, int dac_valid){
 return pwr_ok&&!native_bypass&&adc_valid&&!dac_valid;
}
