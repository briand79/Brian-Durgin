#include "bootloader.h"
#include <string.h>
void bootloader_init(bootloader_t *bl, boot_hash_fn h, boot_verify_fn v){
  if(!bl) return;
  memset(bl,0,sizeof *bl);
  bl->active_slot='A'; bl->max_attempts=3; bl->hash=h; bl->verify=v; }
static boot_status_t check_common(bootloader_t *bl, const boot_image_t *img){
  if(!bl||!img||!img->payload||!img->payload_len) return BOOT_ERR_ARG;
  if(img->act==0) return BOOT_ERR_SOL;
  if(img->act<1||img->act>255) return BOOT_ERR_ACT;
  if(img->slot!='A'&&img->slot!='B') return BOOT_ERR_ARG;
  if(img->version<bl->anti_rollback_floor) return BOOT_ERR_ROLLBACK;
  if(bl->tamper_latched) return BOOT_ERR_TAMPER;
  if(!bl->hash) return BOOT_ERR_USER_SUPPLY;
  uint8_t got[BOOT_DIGEST_LEN];
  if(!bl->hash(img->payload,img->payload_len,got)) return BOOT_ERR_DIGEST;

  uint8_t diff=0; for(int i=0;i<BOOT_DIGEST_LEN;i++) diff|=(uint8_t)(got[i]^img->digest[i]);
  return diff?BOOT_ERR_DIGEST:BOOT_OK; }
boot_status_t bootloader_measure(bootloader_t *bl, const uint8_t stage[BOOT_DIGEST_LEN]){
  if(!bl||!stage) return BOOT_ERR_ARG;
  if(!bl->hash) return BOOT_ERR_USER_SUPPLY;
  uint8_t buf[BOOT_MEASUREMENT_LEN+BOOT_DIGEST_LEN], out[BOOT_DIGEST_LEN];
  memcpy(buf,bl->measurement,BOOT_MEASUREMENT_LEN);
  memcpy(buf+BOOT_MEASUREMENT_LEN,stage,BOOT_DIGEST_LEN);
  if(!bl->hash(buf,sizeof buf,out)) return BOOT_ERR_DIGEST;
  memcpy(bl->measurement,out,BOOT_MEASUREMENT_LEN); return BOOT_OK; }
boot_status_t bootloader_verify_real(bootloader_t *bl, const boot_image_t *img){
  boot_status_t s=check_common(bl,img); if(s) return s;
  if(img->signature_user_supply||!bl->verify) return BOOT_ERR_USER_SUPPLY;
  if(!bl->verify(img)) return BOOT_ERR_SIGNATURE;
  return bootloader_measure(bl,img->digest); }
boot_status_t bootloader_boot_simulation(bootloader_t *bl, const boot_image_t *img,
                                         char *booted_slot){
  boot_status_t s=check_common(bl,img); if(s) return s;
  s=bootloader_measure(bl,img->digest); if(s) return s;
  if(booted_slot) *booted_slot=img->slot;
  return BOOT_OK; }
boot_status_t bootloader_stage(bootloader_t *bl, const boot_image_t *img){
  if(!bl||!img) return BOOT_ERR_ARG;
  if(img->slot==bl->active_slot) return BOOT_ERR_ARG;
  boot_status_t s=check_common(bl,img); if(s) return s;
  bl->pending_slot=img->slot; bl->boot_attempts=0; return BOOT_OK; }
boot_status_t bootloader_confirm_good(bootloader_t *bl, uint32_t version){
  if(!bl||!bl->pending_slot) return BOOT_ERR_ARG;
  if(version<bl->anti_rollback_floor) return BOOT_ERR_ROLLBACK;
  bl->active_slot=bl->pending_slot; bl->pending_slot=0; bl->boot_attempts=0;
  if(version>bl->anti_rollback_floor) bl->anti_rollback_floor=version;
  return BOOT_OK; }
boot_status_t bootloader_enter_recovery(bootloader_t *bl, const char *reason){
  if(!bl||!reason||!*reason) return BOOT_ERR_ARG;
  bl->recovery_mode=1; return BOOT_OK; }
boot_status_t bootloader_law7_check(const bootloader_t *bl,
                                    int steward_enrolled, int external_authorization){
  if(!bl) return BOOT_ERR_ARG;
  if(!steward_enrolled||!external_authorization||!bl->law7_authorized)
    return BOOT_ERR_LAW7;
  return BOOT_OK; }
