#include "sol_os_net_zero_barrier.h"
#include <string.h>
sol_status_t sol_os_init(sol_os_t *os, int act, sol_ledger_t *ledger, sol_driver_t *network){
 sol_status_t st; if(os==NULL||ledger==NULL||network==NULL) return SOL_ERR_ARG;
 st=sol_require_addressable(act); if(st!=SOL_OK) return st;
 memset(os,0,sizeof(*os)); os->act=act; os->ledger=ledger; os->network=network; return SOL_OK;
}
sol_status_t sol_os_register_task(sol_os_t *os, const char *name, int act, sol_law_t law){
 sol_status_t st; sol_band_info_t info; size_t i;
 if(os==NULL||name==NULL) return SOL_ERR_ARG;
 st=sol_law_gate(law,act); if(st!=SOL_OK) return st;
 st=sol_band_for_act(act,&info); if(st!=SOL_OK) return st;
 for(i=0;i<os->task_count;i++) if(strcmp(os->tasks[i].name,name)==0) return SOL_ERR_STATE;
 if(os->task_count>=SOL_MAX_TASKS) return SOL_ERR_CAPACITY;
 os->tasks[os->task_count].name=name; os->tasks[os->task_count].act=act;
 os->tasks[os->task_count].band=info.band; os->tasks[os->task_count].law=law;
 os->task_count++; return SOL_OK;
}
sol_status_t sol_os_make_envelope_simulation(sol_os_t *os, int destination_act, sol_law_t law, const unsigned char *payload, size_t len, unsigned long nonce, sol_envelope_t *out){
 sol_status_t st; size_t i;
 if(os==NULL||out==NULL||payload==NULL||len==0) return SOL_ERR_ARG;
 st=sol_law_gate(law,destination_act); if(st!=SOL_OK) return st;
 for(i=0;i<os->seen_count;i++) if(os->seen[i]==nonce) return SOL_ERR_REPLAY;
 if(os->seen_count>=SOL_MAX_NONCES) return SOL_ERR_CAPACITY;
 os->seen[os->seen_count++]=nonce;
 memset(out,0,sizeof(*out));
 out->source_act=os->act; out->destination_act=destination_act; out->law=law;
 out->payload=payload; out->payload_len=len; out->nonce=nonce;
 out->port=SOL_UDP_PORT; out->key_user_supply=1;
 out->simulation_tag=sol_sim_digest64(payload,len,(uint64_t)nonce^((uint64_t)os->act<<8)^(uint64_t)destination_act);
 return SOL_OK;
}
sol_status_t sol_os_dispatch_simulation(sol_os_t *os, const sol_envelope_t *env, size_t *out_ledger_index){
 sol_status_t st; size_t i; int in_seen=0; uint64_t expected_tag;
 if(os==NULL||env==NULL||env->payload==NULL||env->payload_len==0||env->port!=SOL_UDP_PORT) return SOL_ERR_ARG;
 st=sol_require_addressable(env->source_act); if(st!=SOL_OK) return st;
 st=sol_law_gate(env->law,env->destination_act); if(st!=SOL_OK) return st;
 expected_tag=sol_sim_digest64(env->payload,env->payload_len,(uint64_t)env->nonce^((uint64_t)env->source_act<<8)^(uint64_t)env->destination_act);
 if(env->simulation_tag!=expected_tag) return SOL_ERR_DIGEST;
 for(i=0;i<os->dispatched_count;i++) if(os->dispatched[i]==env->nonce) return SOL_ERR_REPLAY;
 if(os->dispatched_count>=SOL_MAX_NONCES) return SOL_ERR_CAPACITY;
 for(i=0;i<os->seen_count;i++) if(os->seen[i]==env->nonce){ in_seen=1; break; }
 if(!in_seen&&os->seen_count>=SOL_MAX_NONCES) return SOL_ERR_CAPACITY;
 st=sol_network_send_simulation(os->network,env->destination_act,env->payload,env->payload_len);
 if(st!=SOL_OK) return st;
 st=sol_ledger_append(os->ledger,env->source_act,env->destination_act,env->law,0,0,out_ledger_index);
 if(st!=SOL_OK) return st;
 os->dispatched[os->dispatched_count++]=env->nonce;
 if(!in_seen) os->seen[os->seen_count++]=env->nonce;
 return SOL_OK;
}
sol_status_t sol_zero_barrier_route(sol_sector_t sector, int prefix, sol_zero_barrier_record_t *out){
 sol_status_t st; sol_band_info_t info; int act;
 if(out==NULL) return SOL_ERR_ARG;
 st=sol_sector_act(sector,prefix,&act); if(st!=SOL_OK) return st;
 st=sol_band_for_act(act,&info); if(st!=SOL_OK) return st;
 memset(out,0,sizeof(*out));
 out->sector=sector; out->prefix=prefix; out->act=act; out->band=info.band;
 out->control=0; out->scada=0; out->observation_only=1;
 return SOL_OK;
}
sol_status_t sol_zero_barrier_accept(int act, int control, int scada){
 if(control||scada) return SOL_ERR_CONTROL;
 return sol_require_addressable(act);
}
static int is_digit(char c){ return c>='0'&&c<='9'; }
sol_status_t sol_postal_prefix(const char *value, int *out_prefix){
 size_t n,i;
 if(value==NULL||out_prefix==NULL) return SOL_ERR_ARG;
 n=strlen(value);
 if(!(n==3||n==5||n==10)) return SOL_ERR_ARG;
 for(i=0;i<n;i++){
  if(n==10&&i==5){ if(value[i]!='-') return SOL_ERR_ARG; }
  else if(!is_digit(value[i])) return SOL_ERR_ARG;
 }
 *out_prefix=(value[0]-'0')*100+(value[1]-'0')*10+(value[2]-'0');
 return SOL_OK;
}
sol_status_t sol_telephone_prefix(const char *value, int *out_prefix){
 char digits[16]; size_t n=0,i; const char *area;
 if(value==NULL||out_prefix==NULL) return SOL_ERR_ARG;
 for(i=0;value[i]!='\0';i++){
  if(is_digit(value[i])){ if(n>=sizeof(digits)-1) return SOL_ERR_ARG; digits[n++]=value[i]; }
 }
 digits[n]='\0';
 if(n==11&&digits[0]=='1'){ area=digits+1; }
 else if(n==3||n==10){ area=digits; }
 else return SOL_ERR_ARG;
 if(area[0]=='0'||area[0]=='1'||(area[1]=='1'&&area[2]=='1')) return SOL_ERR_ARG;
 *out_prefix=(area[0]-'0')*100+(area[1]-'0')*10+(area[2]-'0');
 return SOL_OK;
}
