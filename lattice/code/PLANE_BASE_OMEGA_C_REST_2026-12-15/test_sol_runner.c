#include <stdio.h>
#include <string.h>
#include "sol_bottom_layers.h"
#include "sol_os_net_zero_barrier.h"
#include "sol_hw_trust.h"
static int checks=0; static int failures=0;
static void expect(int cond, const char *name){
 checks++;
 if(!cond){ failures++; printf("FAIL %s\n",name); }
}
int main(void){
 int act,prefix,first,last; sol_band_info_t info; sol_zero_barrier_record_t rec;
 sol_bootloader_t bl; sol_boot_image_t img; sol_firmware_t fw;
 sol_driver_registry_t reg; sol_driver_t *net=NULL; sol_driver_t *records=NULL;
 sol_ledger_t ledger; sol_os_t os; sol_envelope_t env; size_t idx=0;
 sol_hw_trust_t trust; unsigned char seed[32];
 const unsigned char payload[]="plane-omega-prime-c-layers";
 const unsigned char msg[]="zero-barrier-record";
 memset(seed,0,sizeof(seed)); memset(&bl,0,sizeof(bl)); memset(&reg,0,sizeof(reg));
 for(act=1;act<=255;act++) expect(sol_is_addressable(act),"acts 1-255 addressable");
 expect(!sol_is_addressable(0),"sol 0 not addressable");
 expect(sol_require_addressable(0)==SOL_ERR_SOL,"sol 0 refused");
 expect(sol_require_addressable(256)==SOL_ERR_LOOPBACK,"256 loopback only");
 expect(strcmp(sol_loopback_address(),"127.0.0.1")==0,"loopback address");
 expect(strcmp(sol_act_one_gateway(),"192.168.8.1")==0,"act 1 gateway");
 expect(sol_band_for_act(1,&info)==SOL_OK&&info.band==SOL_BAND_COMMAND,"command band");
 expect(sol_band_for_act(95,&info)==SOL_OK&&info.band==SOL_BAND_MONITORING,"monitoring band");
 expect(sol_band_for_act(165,&info)==SOL_OK&&info.band==SOL_BAND_INTERVENTION,"intervention band");
 expect(sol_band_for_act(215,&info)==SOL_OK&&info.band==SOL_BAND_RESTORATION,"restoration band");
 expect(sol_band_for_act(245,&info)==SOL_OK&&info.band==SOL_BAND_PROTECTION,"protection band");
 expect(sol_band_for_act(255,&info)==SOL_OK&&info.band==SOL_BAND_SCIENCE,"science band");
 expect(sol_law_gate(SOL_LAW_0_EARTH,1)==SOL_OK,"law 0 gate");
 expect(sol_law_gate(SOL_LAW_8_FINAL_COMMAND,255)==SOL_OK,"law 8 gate");
 expect(sol_law_gate((sol_law_t)9,1)==SOL_ERR_LAW,"unknown law refused");
 expect(sol_sector_range(SOL_SECTOR_POWER,&first,&last)==SOL_OK&&first==176&&last==183,"power record range");
 expect(sol_zero_barrier_route(SOL_SECTOR_POSTAL,606,&rec)==SOL_OK&&rec.act>=16&&rec.act<=95&&rec.observation_only&&!rec.control,"postal observation route");
 expect(sol_zero_barrier_route(SOL_SECTOR_POWER,606,&rec)==SOL_OK&&rec.act>=176&&rec.act<=183,"power record route");
 expect(sol_zero_barrier_accept(16,1,0)==SOL_ERR_CONTROL,"control refused");
 expect(sol_zero_barrier_accept(16,0,1)==SOL_ERR_CONTROL,"scada refused");
 expect(sol_zero_barrier_accept(0,0,0)==SOL_ERR_SOL,"zero barrier sol refused");
 expect(sol_postal_prefix("60614-1234",&prefix)==SOL_OK&&prefix==606,"zip prefix only");
 expect(sol_telephone_prefix("1-312-555-0100",&prefix)==SOL_OK&&prefix==312,"telephone prefix only");
 expect(sol_telephone_prefix("011",&prefix)!=SOL_OK,"bad area code refused");
 expect(sol_boot_image_make(&img,"plane-omega-prime",1,1,payload,sizeof(payload)-1)==SOL_OK,"boot image");
 expect(sol_bootloader_verify_real(&bl,&img)==SOL_ERR_USER_SUPPLY,"real boot user supply refused");
 expect(sol_bootloader_boot_simulation(&bl,&img)==SOL_OK,"boot simulation");
 img.version=0; expect(sol_bootloader_boot_simulation(&bl,&img)==SOL_ERR_ROLLBACK,"rollback refused");
 expect(sol_firmware_init(&fw,1)==SOL_OK,"firmware init");
 expect(sol_firmware_start(&fw)==SOL_OK&&sol_firmware_tick(&fw)==SOL_OK,"firmware watchdog");
 expect(sol_firmware_stage_update(&fw,'B')==SOL_OK,"inactive slot update");
 expect(sol_firmware_stage_update(&fw,'B')!=SOL_OK,"active slot refused");
 expect(sol_driver_registry_add(&reg,"network",SOL_DRIVER_NETWORK_UDP,1,&net)==SOL_OK&&net->port==50255,"udp driver");
 expect(sol_driver_registry_add(&reg,"zero_barrier_records",SOL_DRIVER_RECORD_ONLY,16,&records)==SOL_OK,"record driver");
 expect(sol_record_driver_record(records,0,0)==SOL_OK,"record accepted");
 expect(sol_record_driver_record(records,1,0)==SOL_ERR_CONTROL,"record control refused");
 expect(sol_ledger_init(&ledger,16)==SOL_OK,"ledger init");
 expect(sol_os_init(&os,1,&ledger,net)==SOL_OK,"os init");
 expect(sol_os_register_task(&os,"command",1,SOL_LAW_2_SIGNATURE)==SOL_OK,"command task");
 expect(sol_os_register_task(&os,"monitoring",16,SOL_LAW_6_TRANSPARENCY)==SOL_OK,"monitoring task");
 expect(sol_os_make_envelope_simulation(&os,16,SOL_LAW_6_TRANSPARENCY,msg,sizeof(msg)-1,1,&env)==SOL_OK&&env.port==50255&&env.key_user_supply,"envelope simulation");
 expect(sol_os_make_envelope_simulation(&os,16,SOL_LAW_6_TRANSPARENCY,msg,sizeof(msg)-1,1,&env)==SOL_ERR_REPLAY,"replay refused");
 expect(sol_os_make_envelope_simulation(&os,0,SOL_LAW_6_TRANSPARENCY,msg,sizeof(msg)-1,2,&env)==SOL_ERR_SOL,"envelope sol refused");
 expect(sol_os_make_envelope_simulation(&os,256,SOL_LAW_6_TRANSPARENCY,msg,sizeof(msg)-1,3,&env)==SOL_ERR_LOOPBACK,"envelope loopback refused");
 expect(sol_os_make_envelope_simulation(&os,16,SOL_LAW_6_TRANSPARENCY,msg,sizeof(msg)-1,4,&env)==SOL_OK,"envelope second");
 expect(sol_os_dispatch_simulation(&os,&env,&idx)==SOL_OK&&idx==0,"dispatch simulation");
 expect(sol_ledger_verify(&ledger),"ledger verifies");
 sol_hw_trust_init_user_supply(&trust);
 expect(!sol_hw_trust_key_ready(&trust),"key not ready user supply");
 expect(sol_hw_validate_seed(seed,sizeof(seed))==SOL_OK,"seed 32 bytes");
 expect(sol_hw_validate_seed(seed,31)!=SOL_OK,"seed wrong length refused");
 expect(sol_hw_sign_real(&trust,msg,sizeof(msg)-1)==SOL_ERR_USER_SUPPLY,"real sign refused");
 expect(sol_hw_seal_real(&trust,msg,sizeof(msg)-1)==SOL_ERR_USER_SUPPLY,"real seal refused");
 expect(sol_hw_quorum_check(7,11)==SOL_OK,"quorum 7 of 11");
 expect(sol_hw_quorum_check(6,11)!=SOL_OK,"quorum below refused");
 expect(sol_hw_board_gate(&trust)!=SOL_OK,"board gate power off refused");
 trust.pwr_ok=1; trust.mesh_ok=1;
 expect(sol_hw_board_gate(&trust)==SOL_OK,"board gate ok");
 trust.glitch_clk=1; expect(sol_hw_board_gate(&trust)!=SOL_OK,"glitch refused");
 expect(sol_hw_direction_interlock_oe(1,0,1,0)==1,"interlock oe on");
 expect(sol_hw_direction_interlock_oe(1,0,1,1)==0,"interlock contention off");
 expect(sol_firmware_all_stop(&fw)==SOL_OK&&fw.all_stop,"all stop");
 expect(sol_firmware_zeroize(&fw)==SOL_OK&&sol_firmware_start(&fw)!=SOL_OK,"zeroize blocks start");
 if(failures==0){ printf("PASS test_sol_runner checks=%d\n",checks); return 0; }
 printf("FAIL test_sol_runner checks=%d failures=%d\n",checks,failures);
 return 1;
}
