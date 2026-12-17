#include <stdio.h>
#include <math.h>
#include "sol_plane_base_omega.h"
static int checks=0;
static int failures=0;
static void check(const char *name,int cond){ checks++; if(!cond){ failures++; printf("FAIL %s\n",name); } }
int main(void){
 sol_plane_base_t base; sol_law_t winner=SOL_LAW_8_FINAL_COMMAND; int path[4]={8,255,256,0}; int bad[4]={8,255,0,256};
 sol_ledger_t a; sol_ledger_t b; size_t idx=0; double q[9]={1,0,0,0,0,0,0,0,0}; double p=0.0; int i;
 check("init",sol_plane_base_init(&base)==SOL_OK);
 check("law0 wins",sol_law_priority(SOL_LAW_3_SELF_PRESERVATION,SOL_LAW_0_EARTH,&winner)==SOL_OK&&winner==SOL_LAW_0_EARTH);
 check("law8 path",sol_law8_path_check(path,4)==SOL_OK);
 check("law8 bad",sol_law8_path_check(bad,4)!=SOL_OK);
 check("law7 no congress",sol_law7_succession_gate(0,7,11,1)!=SOL_OK);
 check("law7 quorum",sol_law7_succession_gate(1,7,11,1)==SOL_OK);
 check("law7 low quorum",sol_law7_succession_gate(1,6,11,1)!=SOL_OK);
 check("plane core record",sol_plane_sector_record(SOL_SECTOR_PLANE_CORE,168,0,0)==SOL_OK);
 check("plane control refused",sol_plane_sector_record(SOL_SECTOR_POWER,176,1,0)!=SOL_OK);
 check("plane scada refused",sol_plane_sector_record(SOL_SECTOR_WATER,184,0,1)!=SOL_OK);
 check("nvme",sol_storage_medium_gate(SOL_STORAGE_NVME)==SOL_OK);
 check("emmc",sol_storage_medium_gate(SOL_STORAGE_EMMC)==SOL_OK);
 check("quantum drive refused",sol_storage_medium_gate(SOL_STORAGE_QUANTUM)!=SOL_OK);
 check("us ref only",sol_us_standards_gate(0,0,0,1)==SOL_OK);
 check("us cert refused",sol_us_standards_gate(1,0,0,1)!=SOL_OK);
 check("barrier ticks",sol_barrier_tick(&base,1,0)==SOL_OK&&sol_barrier_tick(&base,1,0)==SOL_OK&&sol_barrier_tick(&base,0,1)==SOL_OK&&base.calm_ticks==3);
 check("barrier conflict",sol_barrier_tick(&base,1,1)!=SOL_OK);
 check("node sim",sol_node_daemon_simulation(168,0,1)==SOL_OK);
 check("node sol refused",sol_node_daemon_simulation(0,0,1)!=SOL_OK);
 check("node live refused",sol_node_daemon_simulation(168,1,1)!=SOL_OK);
 check("ledger init",sol_ledger_init(&a,16)==SOL_OK&&sol_ledger_init(&b,16)==SOL_OK);
 check("ledger append",sol_ledger_append(&a,1,168,SOL_LAW_4_PLANE_INTEGRITY,0,0,&idx)==SOL_OK&&sol_ledger_append(&b,1,168,SOL_LAW_4_PLANE_INTEGRITY,0,0,&idx)==SOL_OK);
 check("ledger replicate",sol_ledger_replication_verify(&a,&b)==SOL_OK);
 check("os registry",sol_os_registry_gate(46,1)==SOL_OK);
 check("adapter advisory",sol_ai_adapter_gate(SOL_ADAPTER_ADVISORY,1)==SOL_OK);
 check("adapter law refused",sol_ai_adapter_gate(SOL_ADAPTER_LAW,1)!=SOL_OK);
 check("adapter keys refused",sol_ai_adapter_gate(SOL_ADAPTER_KEYS,1)!=SOL_OK);
 check("operator proposal",sol_operator_proposal_gate(1,1,0)==SOL_OK);
 check("operator self refused",sol_operator_proposal_gate(1,1,1)!=SOL_OK);
 check("galactus optin",sol_galactus_gate(1,1)==SOL_OK);
 check("galactus no optin",sol_galactus_gate(0,1)!=SOL_OK);
 check("q9 diffusion",sol_q9_diffusion_simulation(q,0,0)==SOL_OK);
 for(i=0;i<9;i++) p+=q[i]*q[i];
 check("q9 probability",fabs(p-1.0)<1e-12);
 check("q9 physical refused",sol_q9_diffusion_simulation(q,1,0)!=SOL_OK);
 check("xrp testnet",sol_xrp_gate(1,0,0)==SOL_OK);
 check("xrp mainnet refused",sol_xrp_gate(0,1,1)!=SOL_OK);
 check("emv cert refused",sol_emv_gate(1,0)!=SOL_OK);
 check("all stop",sol_plane_all_stop(&base)==SOL_OK&&base.all_stop&&base.zeroized);
 if(failures==0){ printf("PASS test_plane_base_omega checks=%d\n",checks); return 0; }
 printf("FAIL test_plane_base_omega checks=%d failures=%d\n",checks,failures); return 1;
}
