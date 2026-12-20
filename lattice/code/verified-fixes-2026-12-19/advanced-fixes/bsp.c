#include "bsp.h"
#include <string.h>
static volatile uint32_t g_millis; static int g_all_stopped;
static uint8_t g_scratch[256];
bsp_status_t bsp_clock_init(const bsp_clocks_t *w, bsp_clocks_t *g){
  if(!w) return BSP_ERR_ARG;
  if(!w->hse_hz||!w->sysclk_hz||!w->ahb_hz||!w->apb1_hz||!w->apb2_hz) return BSP_ERR_ARG;
  if(w->sysclk_hz>480000000u||w->ahb_hz>w->sysclk_hz||w->apb1_hz>w->ahb_hz||w->apb2_hz>w->ahb_hz) return BSP_ERR_ARG;
  if(g) *g=*w;
  return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_systick_init(uint32_t hz){ return (!hz||hz>1000000u)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
uint32_t bsp_millis(void){ return g_millis; }
bsp_status_t bsp_irq_enable(int irqn,int prio){
  return (irqn<0||irqn>239||prio<0||prio>15)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_irq_disable(int irqn){ return (irqn<0||irqn>239)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
uint32_t bsp_critical_enter(void){
#if defined(__arm__) || defined(__thumb__)
  uint32_t p; __asm volatile("mrs %0, primask; cpsid i":"=r"(p)::"memory"); return p;
#else
  return 0;
#endif
}
void bsp_critical_exit(uint32_t prior){
#if defined(__arm__) || defined(__thumb__)
  if(!prior) __asm volatile("cpsie i":::"memory");
#else
  (void)prior;
#endif
}
bsp_status_t bsp_dma_start(const bsp_dma_cfg_t *c,const void *s,void *d,size_t n){
  if(!c||!s||!d||!n||n>65535u) return BSP_ERR_ARG;
  if(c->stream<0||c->stream>15||c->channel<0||c->channel>15) return BSP_ERR_ARG;
  if(c->direction<0||c->direction>2||(c->circular!=0&&c->circular!=1)) return BSP_ERR_ARG;
  return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_dma_stop(int stream){ return (stream<0||stream>15)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_uart_init(int port,uint32_t baud){
  return (port<0||port>7||!baud||baud>12000000u)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_uart_write(int port,const uint8_t *b,size_t n){
  return (port<0||port>7||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_uart_read(int port,uint8_t *b,size_t n,uint32_t t){
  (void)t; return (port<0||port>7||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_i2c_init(int bus,uint32_t hz){
  return (bus<0||bus>3||!hz||hz>1000000u)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_i2c_write(int bus,uint8_t a,const uint8_t *b,size_t n){
  return (bus<0||bus>3||a>0x7Fu||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_i2c_read(int bus,uint8_t a,uint8_t *b,size_t n){
  return (bus<0||bus>3||a>0x7Fu||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_spi_init(int bus,uint32_t hz,int mode){
  return (bus<0||bus>5||!hz||hz>100000000u||mode<0||mode>3)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_spi_transfer(int bus,const uint8_t *tx,uint8_t *rx,size_t n){
  return (bus<0||bus>5||(!tx&&!rx)||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_gpio_config(int port,int pin,bsp_gpio_mode_t m,int pull){
  return (port<0||port>10||pin<0||pin>15||m<BSP_GPIO_IN||m>BSP_GPIO_ANALOG||pull<0||pull>2)
    ?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_gpio_write(int port,int pin,int level){
  return (port<0||port>10||pin<0||pin>15||(level!=0&&level!=1))?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_gpio_read(int port,int pin,int *level){
  if(!level) return BSP_ERR_ARG;
  *level=0;
  return (port<0||port>10||pin<0||pin>15)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_adc_read(int ch,uint16_t *c){
  if(!c) return BSP_ERR_ARG;
  *c=0; return (ch<0||ch>19)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_dac_write(int ch,uint16_t c){
  (void)c; return (ch<0||ch>1)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t se050_apdu(const uint8_t *a,size_t an,uint8_t *r,size_t *rn){
  if(!a||an<4||an>65544u||!r||!rn||!*rn) return BSP_ERR_ARG;
  if(an>5){
    if(a[4]!=0){
      size_t lc=a[4];
      if(an!=5u+lc&&an!=6u+lc) return BSP_ERR_ARG;
    } else if(an==6){
      return BSP_ERR_ARG;
    } else if(an>7){
      size_t lc=((size_t)a[5]<<8)|(size_t)a[6];
      if(lc==0||(an!=7u+lc&&an!=9u+lc)) return BSP_ERR_ARG;
    }
  }
  *rn=0; return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t se050_get_identity(uint8_t *k,size_t *n){
  if(!k||!n) return BSP_ERR_ARG;
  *n=0; return BSP_ERR_USER_SUPPLY; }
bsp_status_t nitrokey_present(int *p){
  if(!p) return BSP_ERR_ARG;
  *p=0; return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t nitrokey_verify_operator(void){ return BSP_ERR_USER_SUPPLY; }
bsp_status_t bsp_usb_device_init(void){ return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_usb_host_init(void){ return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_eth_init(const uint8_t mac[6]){
  int nz=0;
  if(!mac) return BSP_ERR_ARG;
  for(int i=0;i<6;i++) if(mac[i]) nz=1;
  if(!nz) return BSP_ERR_USER_SUPPLY;
  if(mac[0]&0x01u) return BSP_ERR_ARG;
  return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_eth_send(const uint8_t *f,size_t n){
  return (!f||n<64u||n>1518u)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_eth_recv(uint8_t *f,size_t *n,uint32_t t){
  (void)t; if(!f||!n) return BSP_ERR_ARG; *n=0; return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_trng_read(uint8_t *b,size_t n){
  if(!b||!n) return BSP_ERR_ARG;
  memset(b,0,n); return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_watchdog_init(uint32_t ms){ return (!ms||ms>32768u)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_watchdog_feed(void){ return g_all_stopped?BSP_ERR_STATE:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_tamper_read(bsp_tamper_t *s){
  if(!s) return BSP_ERR_ARG;
  memset(s,0,sizeof *s); return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_all_stop(void){ g_all_stopped=1; return BSP_OK; }
bsp_status_t bsp_zeroize(void){ memset(g_scratch,0,sizeof g_scratch); return BSP_OK; }
int bsp_all_stopped(void){ return g_all_stopped; }
