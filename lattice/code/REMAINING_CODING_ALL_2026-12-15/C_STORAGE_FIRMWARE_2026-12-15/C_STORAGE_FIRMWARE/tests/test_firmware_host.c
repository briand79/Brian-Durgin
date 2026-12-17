

#include "bsp.h"
#include "bootloader.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static int fake_hash(const uint8_t *d, size_t n, uint8_t out[32]){
  uint64_t h=1469598103934665603ULL;
  for(size_t i=0;i<n;i++){ h^=d[i]; h*=1099511628211ULL; }
  for(int i=0;i<32;i++){ h^=h>>33; h*=0xff51afd7ed558ccdULL; out[i]=(uint8_t)h; }
  return 1; }
static int verify_yes(const boot_image_t *i){ (void)i; return 1; }
static int verify_no(const boot_image_t *i){ (void)i; return 0; }
static boot_image_t img(const char *n,uint32_t v,int act,char slot,const uint8_t *p,size_t len,int us){
  boot_image_t i; memset(&i,0,sizeof i); i.name=n;i.version=v;i.act=act;i.slot=slot;
  i.payload=p;i.payload_len=len;i.signature_user_supply=us;
  fake_hash(p,len,i.digest); return i; }
int main(void){
  int checks=0;

  assert(bsp_uart_init(0,115200)==BSP_ERR_HW_NOT_PRESENT); checks++;
  assert(bsp_uart_init(-1,0)==BSP_ERR_ARG); checks++;
  assert(bsp_i2c_init(0,400000)==BSP_ERR_HW_NOT_PRESENT); checks++;
  assert(bsp_spi_init(0,1000000,9)==BSP_ERR_ARG); checks++;
  assert(bsp_gpio_config(0,16,BSP_GPIO_OUT,0)==BSP_ERR_ARG); checks++;
  uint16_t counts=7; assert(bsp_adc_read(0,&counts)==BSP_ERR_HW_NOT_PRESENT&&counts==0); checks++;
  assert(bsp_dac_write(0,100)==BSP_ERR_HW_NOT_PRESENT); checks++;
  uint8_t resp[8]; size_t rn=sizeof resp;
  uint8_t apdu[4]={0x00,0xA4,0x04,0x00};
  assert(se050_apdu(apdu,4,resp,&rn)==BSP_ERR_HW_NOT_PRESENT); checks++;
  assert(se050_apdu(apdu,2,resp,&rn)==BSP_ERR_ARG); checks++;
  uint8_t key[8]; size_t kn=sizeof key;
  assert(se050_get_identity(key,&kn)==BSP_ERR_USER_SUPPLY); checks++;
  assert(nitrokey_verify_operator()==BSP_ERR_USER_SUPPLY); checks++;
  uint8_t mac0[6]={0}; assert(bsp_eth_init(mac0)==BSP_ERR_USER_SUPPLY); checks++;
  uint8_t trng[32]; memset(trng,0xAA,sizeof trng);
  assert(bsp_trng_read(trng,sizeof trng)==BSP_ERR_HW_NOT_PRESENT&&trng[0]==0); checks++;
  assert(bsp_watchdog_feed()==BSP_ERR_HW_NOT_PRESENT); checks++;
  assert(bsp_all_stop()==BSP_OK&&bsp_all_stopped()); checks++;
  assert(bsp_watchdog_feed()==BSP_ERR_STATE); checks++;
  assert(bsp_zeroize()==BSP_OK); checks++;
  bsp_dma_cfg_t dma={0,0,0,0};
  assert(bsp_dma_start(&dma,"x",resp,1)==BSP_ERR_HW_NOT_PRESENT); checks++;
  assert(bsp_irq_enable(10,16)==BSP_ERR_ARG); checks++;

  bootloader_t bl; bootloader_init(&bl,fake_hash,verify_yes);
  const uint8_t payload[]="plane-omega-image";
  boot_image_t good=img("app",2,1,'B',payload,sizeof payload-1,0);
  char slot=0;
  assert(bootloader_boot_simulation(&bl,&good,&slot)==BOOT_OK&&slot=='B'); checks++;
  uint8_t meas1[32]; memcpy(meas1,bl.measurement,32);
  assert(bootloader_measure(&bl,good.digest)==BOOT_OK); checks++;
  assert(memcmp(meas1,bl.measurement,32)!=0); checks++;
  boot_image_t sol=img("x",2,0,'B',payload,sizeof payload-1,0);
  assert(bootloader_verify_real(&bl,&sol)==BOOT_ERR_SOL); checks++;
  boot_image_t loop=img("x",2,256,'B',payload,sizeof payload-1,0);
  assert(bootloader_verify_real(&bl,&loop)==BOOT_ERR_ACT); checks++;
  boot_image_t us=img("x",2,1,'B',payload,sizeof payload-1,1);
  assert(bootloader_verify_real(&bl,&us)==BOOT_ERR_USER_SUPPLY); checks++;
  bootloader_t bl2; bootloader_init(&bl2,fake_hash,verify_no);
  assert(bootloader_verify_real(&bl2,&good)==BOOT_ERR_SIGNATURE); checks++;
  bootloader_t bl3; bootloader_init(&bl3,fake_hash,verify_yes);
  assert(bootloader_verify_real(&bl3,&good)==BOOT_OK); checks++;
  boot_image_t bad=good; bad.digest[0]^=0xFF;
  assert(bootloader_verify_real(&bl3,&bad)==BOOT_ERR_DIGEST); checks++;

  assert(bootloader_stage(&bl3,&good)==BOOT_OK); checks++;
  boot_image_t same=img("x",3,1,'A',payload,sizeof payload-1,0);
  assert(bootloader_stage(&bl3,&same)==BOOT_ERR_ARG); checks++;
  assert(bootloader_confirm_good(&bl3,2)==BOOT_OK&&bl3.active_slot=='B'
         &&bl3.anti_rollback_floor==2); checks++;
  boot_image_t old=img("x",1,1,'A',payload,sizeof payload-1,0);
  assert(bootloader_verify_real(&bl3,&old)==BOOT_ERR_ROLLBACK); checks++;

  bl3.tamper_latched=1;
  assert(bootloader_verify_real(&bl3,&good)==BOOT_ERR_TAMPER); checks++;
  bl3.tamper_latched=0;
  assert(bootloader_enter_recovery(&bl3,"boot failure")==BOOT_OK&&bl3.recovery_mode); checks++;
  assert(bootloader_law7_check(&bl3,0,0)==BOOT_ERR_LAW7); checks++;
  assert(bootloader_law7_check(&bl3,1,1)==BOOT_ERR_LAW7); checks++;
  bl3.law7_authorized=1;
  assert(bootloader_law7_check(&bl3,1,1)==BOOT_OK); checks++;
  assert(bootloader_law7_check(&bl3,1,0)==BOOT_ERR_LAW7); checks++;
  printf("firmware host checks: %d passed, 0 failed\n",checks);
  return 0; }
