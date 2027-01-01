/*
 * sol_engine_bridge.c - WebAssembly / native bridge over the unmodified
 * Plane Base Omega C core (PLANE_BASE_OMEGA_C_REST_2026-12-15).
 *
 * Every verdict returned here is produced by the C package's own functions:
 *   sol_law_gate, sol_require_addressable, sol_hw_quorum_check,
 *   sol_os_make_envelope_simulation, sol_os_dispatch_simulation,
 *   sol_ledger_verify, sol_sim_digest64.
 * This file only marshals arguments and holds the engine state.
 *
 * Envelope admission is BOTH-REQUIRED (board-top ruling, 2026-12-31):
 * a datagram is admitted only when the AEAD verdict AND the ML-DSA-87
 * verdict both pass. Those two crypto verdicts are MODELED inputs to this
 * bridge (simulation): the C core's real sign/seal entry points refuse by
 * design because keys are USER_SUPPLY and no hardware is present. A modeled
 * refusal is returned before the envelope is formed, so it does not consume
 * the datagram's nonce. Modeled refusal codes (bridge-level, not C package
 * status codes):
 *   1001 = AEAD modeled verdict FAIL (simulation)
 *   1002 = ML-DSA-87 modeled verdict FAIL (simulation)
 * All other return values are the C package's own sol_status_t codes.
 */
#include "sol_plane_base_omega.h"
#include <string.h>

#define SOLENG_ERR_AEAD_MODEL   1001
#define SOLENG_ERR_MLDSA_MODEL  1002

#define EXP __attribute__((used, visibility("default")))

static sol_ledger_t g_ledger;
static sol_driver_registry_t g_registry;
static sol_driver_t *g_network;
static sol_os_t g_os;
static int g_node_act;
static int g_ready;
static long g_last_index;
static uint64_t g_last_tag;
static sol_band_info_t g_band;
static unsigned char g_scratch[1024];

EXP int soleng_init(int node_act){
 sol_status_t st;
 g_ready=0; g_network=NULL; g_last_index=-1; g_last_tag=0;
 st=sol_ledger_init(&g_ledger,SOL_MAX_LEDGER); if(st!=SOL_OK) return (int)st;
 memset(&g_registry,0,sizeof(g_registry));
 st=sol_driver_registry_add(&g_registry,"net",SOL_DRIVER_NETWORK_UDP,node_act,&g_network);
 if(st!=SOL_OK) return (int)st;
 st=sol_os_init(&g_os,node_act,&g_ledger,g_network); if(st!=SOL_OK) return (int)st;
 g_node_act=node_act; g_ready=1;
 return (int)SOL_OK;
}

EXP int soleng_node_act(void){ return g_node_act; }
EXP unsigned char *soleng_scratch(void){ return g_scratch; }
EXP int soleng_scratch_cap(void){ return (int)sizeof(g_scratch); }

EXP int soleng_require_addressable(int act){ return (int)sol_require_addressable(act); }
EXP int soleng_law_gate(int law,int act){ return (int)sol_law_gate((sol_law_t)law,act); }

EXP int soleng_band_for_act(int act){
 sol_status_t st=sol_band_for_act(act,&g_band);
 if(st!=SOL_OK){ g_band.band=SOL_BAND_NONE; g_band.first=-1; g_band.last=-1; }
 return (int)st;
}
EXP int soleng_band(void){ return (int)g_band.band; }
EXP int soleng_band_first(void){ return g_band.first; }
EXP int soleng_band_last(void){ return g_band.last; }

static int count_seats(unsigned int mask){
 int n=0,i; for(i=0;i<SOL_QUORUM_TOTAL;i++) if(mask&(1u<<i)) n++; return n;
}
EXP int soleng_quorum_count(unsigned int mask){ return count_seats(mask); }
EXP int soleng_quorum_mask(unsigned int mask){ return (int)sol_hw_quorum_check(count_seats(mask),SOL_QUORUM_TOTAL); }
EXP int soleng_quorum_check(int approvals,int total){ return (int)sol_hw_quorum_check(approvals,total); }
EXP int soleng_law7_succession(int congress_authorized,int approvals,int total,int usb_present){
 return (int)sol_law7_succession_gate(congress_authorized,approvals,total,usb_present);
}

EXP int soleng_envelope_admit(int destination_act,int law,unsigned long nonce,
                              int aead_ok,int mldsa_ok,int payload_len){
 sol_envelope_t env; sol_status_t st; size_t idx=0;
 if(!g_ready) return (int)SOL_ERR_STATE;
 if(payload_len<0||payload_len>(int)sizeof(g_scratch)) return (int)SOL_ERR_ARG;
 if(!aead_ok) return SOLENG_ERR_AEAD_MODEL;
 if(!mldsa_ok) return SOLENG_ERR_MLDSA_MODEL;
 st=sol_os_make_envelope_simulation(&g_os,destination_act,(sol_law_t)law,
                                    g_scratch,(size_t)payload_len,nonce,&env);
 if(st!=SOL_OK) return (int)st;
 g_last_tag=env.simulation_tag;
 st=sol_os_dispatch_simulation(&g_os,&env,&idx);
 if(st!=SOL_OK) return (int)st;
 g_last_index=(long)idx;
 return (int)SOL_OK;
}
EXP long soleng_last_index(void){ return g_last_index; }
EXP uint64_t soleng_last_tag(void){ return g_last_tag; }

EXP int soleng_ledger_count(void){ return (int)g_ledger.count; }
EXP uint64_t soleng_ledger_head(void){ return g_ledger.head; }
EXP int soleng_ledger_verify(void){ return sol_ledger_verify(&g_ledger); }
EXP int soleng_entry_src(int i){ if(i<0||(size_t)i>=g_ledger.count) return -1; return g_ledger.entries[i].source_act; }
EXP int soleng_entry_dst(int i){ if(i<0||(size_t)i>=g_ledger.count) return -1; return g_ledger.entries[i].destination_act; }
EXP int soleng_entry_law(int i){ if(i<0||(size_t)i>=g_ledger.count) return -1; return g_ledger.entries[i].law; }
EXP uint64_t soleng_entry_prev(int i){ if(i<0||(size_t)i>=g_ledger.count) return 0; return g_ledger.entries[i].previous; }
EXP uint64_t soleng_entry_digest(int i){ if(i<0||(size_t)i>=g_ledger.count) return 0; return g_ledger.entries[i].digest; }
EXP int soleng_ledger_tamper(int i){
 if(i<0||(size_t)i>=g_ledger.count) return -1;
 g_ledger.entries[i].digest ^= 0x5A5A5A5A5A5A5A5AULL;
 return 0;
}
EXP uint64_t soleng_digest64(int len,unsigned int seed_lo,unsigned int seed_hi){
 uint64_t seed=((uint64_t)seed_hi<<32)|(uint64_t)seed_lo;
 if(len<0||len>(int)sizeof(g_scratch)) return 0;
 return sol_sim_digest64(g_scratch,(size_t)len,seed);
}
