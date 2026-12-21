#include "sol_bottom_layers.h"
#include <limits.h>
#include <string.h>
static const sol_band_info_t bands[] = {
 {SOL_BAND_COMMAND,"command",1,15,"192.168.8.0/24"},
 {SOL_BAND_MONITORING,"monitoring",16,95,"192.168.16.0/24"},
 {SOL_BAND_INTERVENTION,"intervention",96,165,"192.168.96.0/24"},
 {SOL_BAND_RESTORATION,"restoration",166,215,"10.168.0.0/24"},
 {SOL_BAND_PROTECTION,"protection",216,245,"10.216.0.0/24"},
 {SOL_BAND_SCIENCE,"science",246,255,"10.246.0.0/24"}
};
int sol_is_addressable(int act){ return act>=1 && act<=SOL_SCIENCE_ACT; }
sol_status_t sol_require_addressable(int act){
 if(act==SOL_ACT) return SOL_ERR_SOL;
 if(act==SOL_LOOPBACK_ACT) return SOL_ERR_LOOPBACK;
 if(!sol_is_addressable(act)) return SOL_ERR_ACT;
 return SOL_OK;
}
sol_status_t sol_band_for_act(int act, sol_band_info_t *out){
 size_t i; sol_status_t st=sol_require_addressable(act);
 if(st!=SOL_OK) return st;
 if(out==NULL) return SOL_ERR_ARG;
 for(i=0;i<sizeof(bands)/sizeof(bands[0]);i++){
  if(act>=bands[i].first && act<=bands[i].last){ *out=bands[i]; return SOL_OK; }
 }
 return SOL_ERR_ACT;
}
sol_status_t sol_law_gate(sol_law_t law, int act){
 sol_status_t st=sol_require_addressable(act);
 if(st!=SOL_OK) return st;
 if(law<SOL_LAW_0_EARTH || law>SOL_LAW_8_FINAL_COMMAND) return SOL_ERR_LAW;
 return SOL_OK;
}
sol_status_t sol_sector_range(sol_sector_t sector, int *first, int *last){
 static const int ranges[][2]={{16,95},{16,95},{16,95},{16,95},{16,95},{168,175},{176,183},{184,189},{190,195},{196,201},{202,207},{208,215}};
 if(first==NULL||last==NULL) return SOL_ERR_ARG;
 if(sector<SOL_SECTOR_FINANCE||sector>SOL_SECTOR_PLANE_OTHER) return SOL_ERR_ARG;
 *first=ranges[sector][0]; *last=ranges[sector][1]; return SOL_OK;
}
sol_status_t sol_sector_act(sol_sector_t sector, int prefix, int *out_act){
 int first,last; sol_status_t st;
 if(out_act==NULL||prefix<0||prefix>999) return SOL_ERR_ARG;
 st=sol_sector_range(sector,&first,&last); if(st!=SOL_OK) return st;
 *out_act=first+(prefix%(last-first+1));
 return sol_require_addressable(*out_act);
}
const char *sol_loopback_address(void){ return "127.0.0.1"; }
const char *sol_act_one_gateway(void){ return "192.168.8.1"; }
uint64_t sol_sim_digest64(const unsigned char *data, size_t len, uint64_t seed){
 uint64_t h=seed^1469598103934665603ULL; size_t i;
 if(data==NULL) return h;
 for(i=0;i<len;i++){ h^=(uint64_t)data[i]; h*=1099511628211ULL; }
 return h;
}
sol_status_t sol_boot_image_make(sol_boot_image_t *img, const char *name, int version, int act, const unsigned char *payload, size_t len){
 sol_status_t st;
 if(img==NULL||name==NULL||payload==NULL||len==0||version<0) return SOL_ERR_ARG;
 st=sol_require_addressable(act); if(st!=SOL_OK) return st;
 img->name=name; img->version=version; img->act=act; img->payload=payload; img->payload_len=len;
 img->digest=sol_sim_digest64(payload,len,0); img->signature_user_supply=1;
 return SOL_OK;
}
static sol_status_t boot_check(sol_bootloader_t *bl, const sol_boot_image_t *img){
 sol_status_t st;
 if(bl==NULL||img==NULL) return SOL_ERR_ARG;
 st=sol_require_addressable(img->act); if(st!=SOL_OK) return st;
 if(img->version<bl->minimum_version) return SOL_ERR_ROLLBACK;
 if(sol_sim_digest64(img->payload,img->payload_len,0)!=img->digest) return SOL_ERR_DIGEST;
 return SOL_OK;
}
sol_status_t sol_bootloader_verify_real(sol_bootloader_t *bl, const sol_boot_image_t *img){
 sol_status_t st=boot_check(bl,img);
 if(st!=SOL_OK){ if(bl!=NULL) bl->failures++; return st; }
 if(img->signature_user_supply) return SOL_ERR_USER_SUPPLY;
 return SOL_ERR_HARDWARE;
}
sol_status_t sol_bootloader_boot_simulation(sol_bootloader_t *bl, const sol_boot_image_t *img){
 sol_status_t st=boot_check(bl,img);
 if(st!=SOL_OK){ if(bl!=NULL) bl->failures++; return st; }
 bl->booted_version=img->version; bl->booted_act=img->act;
 if(img->version>bl->minimum_version) bl->minimum_version=img->version;
 return SOL_OK;
}
sol_status_t sol_firmware_init(sol_firmware_t *fw, int act){
 sol_status_t st; if(fw==NULL) return SOL_ERR_ARG;
 st=sol_require_addressable(act); if(st!=SOL_OK) return st;
 memset(fw,0,sizeof(*fw)); fw->act=act; fw->state=SOL_FW_OFF; fw->slot='A'; return SOL_OK;
}
sol_status_t sol_firmware_start(sol_firmware_t *fw){
 if(fw==NULL) return SOL_ERR_ARG;
 if(fw->zeroized) return SOL_ERR_STATE;
 fw->state=SOL_FW_RUNNING; return SOL_OK;
}
sol_status_t sol_firmware_tick(sol_firmware_t *fw){
 if(fw==NULL||fw->state!=SOL_FW_RUNNING) return SOL_ERR_STATE;
 if(fw->watchdog_ticks<ULONG_MAX) fw->watchdog_ticks++;
 return SOL_OK;
}
sol_status_t sol_firmware_stage_update(sol_firmware_t *fw, char slot){
 if(fw==NULL||(slot!='A'&&slot!='B')||slot==fw->slot) return SOL_ERR_ARG;
 fw->slot=slot; return SOL_OK;
}
sol_status_t sol_firmware_all_stop(sol_firmware_t *fw){
 if(fw==NULL) return SOL_ERR_ARG;
 fw->all_stop=1; fw->state=SOL_FW_STOPPED; return SOL_OK;
}
sol_status_t sol_firmware_zeroize(sol_firmware_t *fw){
 if(fw==NULL) return SOL_ERR_ARG;
 fw->zeroized=1; fw->state=SOL_FW_ZEROIZED; return SOL_OK;
}
sol_status_t sol_driver_registry_add(sol_driver_registry_t *reg, const char *name, sol_driver_kind_t kind, int act, sol_driver_t **out){
 sol_status_t st; sol_driver_t *drv;
 if(reg==NULL||name==NULL) return SOL_ERR_ARG;
 st=sol_require_addressable(act); if(st!=SOL_OK) return st;
 if(sol_driver_registry_get(reg,name)!=NULL) return SOL_ERR_STATE;
 if(reg->count>=SOL_MAX_DRIVERS) return SOL_ERR_CAPACITY;
 drv=&reg->drivers[reg->count++];
 memset(drv,0,sizeof(*drv));
 drv->name=name; drv->kind=kind; drv->act=act; drv->ready=1;
 drv->port=(kind==SOL_DRIVER_NETWORK_UDP)?SOL_UDP_PORT:0;
 if(out!=NULL) *out=drv;
 return SOL_OK;
}
sol_driver_t *sol_driver_registry_get(sol_driver_registry_t *reg, const char *name){
 size_t i; if(reg==NULL||name==NULL) return NULL;
 for(i=0;i<reg->count;i++) if(strcmp(reg->drivers[i].name,name)==0) return &reg->drivers[i];
 return NULL;
}
sol_status_t sol_network_send_simulation(sol_driver_t *drv, int destination_act, const unsigned char *payload, size_t len){
 sol_status_t st=sol_require_addressable(destination_act);
 if(st!=SOL_OK) return st;
 if(drv==NULL||drv->kind!=SOL_DRIVER_NETWORK_UDP||!drv->ready||drv->port!=SOL_UDP_PORT) return SOL_ERR_STATE;
 if(payload==NULL||len==0) return SOL_ERR_ARG;
 drv->sent_simulation++; return SOL_OK;
}
sol_status_t sol_record_driver_record(sol_driver_t *drv, int control, int scada){
 if(control||scada) return SOL_ERR_CONTROL;
 if(drv==NULL||drv->kind!=SOL_DRIVER_RECORD_ONLY||!drv->ready) return SOL_ERR_STATE;
 drv->records++; return SOL_OK;
}
sol_status_t sol_ledger_init(sol_ledger_t *ledger, size_t capacity){
 if(ledger==NULL||capacity==0||capacity>SOL_MAX_LEDGER) return SOL_ERR_ARG;
 memset(ledger,0,sizeof(*ledger)); ledger->capacity=capacity; ledger->head=0; return SOL_OK;
}
static uint64_t ledger_digest(uint64_t prev, int src, int dst, int law){
 unsigned char buf[16]; int i;
 for(i=0;i<8;i++) buf[i]=(unsigned char)(prev>>(8*i));
 buf[8]=(unsigned char)src; buf[9]=(unsigned char)(src>>8);
 buf[10]=(unsigned char)dst; buf[11]=(unsigned char)(dst>>8);
 buf[12]=(unsigned char)law; buf[13]=(unsigned char)(SOL_UDP_PORT&255);
 buf[14]=(unsigned char)(SOL_UDP_PORT>>8); buf[15]=0;
 return sol_sim_digest64(buf,sizeof(buf),prev);
}
sol_status_t sol_ledger_append(sol_ledger_t *ledger, int source_act, int destination_act, sol_law_t law, int control, int scada, size_t *out_index){
 sol_status_t st; sol_ledger_entry_t *e;
 if(control||scada) return SOL_ERR_CONTROL;
 if(ledger==NULL) return SOL_ERR_ARG;
 st=sol_require_addressable(source_act); if(st!=SOL_OK) return st;
 st=sol_law_gate(law,destination_act); if(st!=SOL_OK) return st;
 if(ledger->count>=ledger->capacity) return SOL_ERR_CAPACITY;
 e=&ledger->entries[ledger->count];
 e->previous=ledger->head; e->source_act=source_act; e->destination_act=destination_act;
 e->law=(int)law; e->port=SOL_UDP_PORT;
 e->digest=ledger_digest(e->previous,source_act,destination_act,(int)law);
 ledger->head=e->digest;
 if(out_index!=NULL) *out_index=ledger->count;
 ledger->count++; return SOL_OK;
}
int sol_ledger_verify(const sol_ledger_t *ledger){
 uint64_t prev=0; size_t i;
 if(ledger==NULL) return 0;
 for(i=0;i<ledger->count;i++){
  const sol_ledger_entry_t *e=&ledger->entries[i];
  if(e->previous!=prev||e->port!=SOL_UDP_PORT) return 0;
  if(e->digest!=ledger_digest(prev,e->source_act,e->destination_act,e->law)) return 0;
  prev=e->digest;
 }
 return prev==ledger->head;
}
