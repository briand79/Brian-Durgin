

#include "bsp.h"
#include <string.h>
static volatile uint32_t g_millis; static int g_all_stopped;
static uint8_t g_scratch[256];
bsp_status_t bsp_clock_init(const bsp_clocks_t *w, bsp_clocks_t *g){
  if(!w) return BSP_ERR_ARG;
  if(g) *g=*w;
  return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_systick_init(uint32_t hz){ return hz?BSP_ERR_HW_NOT_PRESENT:BSP_ERR_ARG; }
uint32_t bsp_millis(void){ return g_millis; }
bsp_status_t bsp_irq_enable(int irqn,int prio){
  return (irqn<0||prio<0||prio>15)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_irq_disable(int irqn){ return irqn<0?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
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
  if(!c||!s||!d||!n||c->direction<0||c->direction>2) return BSP_ERR_ARG;
  return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_dma_stop(int stream){ return stream<0?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_uart_init(int port,uint32_t baud){
  return (port<0||!baud)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_uart_write(int port,const uint8_t *b,size_t n){
  return (port<0||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_uart_read(int port,uint8_t *b,size_t n,uint32_t t){
  (void)t; return (port<0||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_i2c_init(int bus,uint32_t hz){
  return (bus<0||!hz)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_i2c_write(int bus,uint8_t a,const uint8_t *b,size_t n){
  (void)a; return (bus<0||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_i2c_read(int bus,uint8_t a,uint8_t *b,size_t n){
  (void)a; return (bus<0||!b||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_spi_init(int bus,uint32_t hz,int mode){
  return (bus<0||!hz||mode<0||mode>3)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_spi_transfer(int bus,const uint8_t *tx,uint8_t *rx,size_t n){
  return (bus<0||(!tx&&!rx)||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_gpio_config(int port,int pin,bsp_gpio_mode_t m,int pull){
  (void)pull; return (port<0||pin<0||pin>15||m<BSP_GPIO_IN||m>BSP_GPIO_ANALOG)
    ?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_gpio_write(int port,int pin,int level){
  (void)level; return (port<0||pin<0||pin>15)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_gpio_read(int port,int pin,int *level){
  if(!level) return BSP_ERR_ARG;
  *level=0;
  return (port<0||pin<0||pin>15)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_adc_read(int ch,uint16_t *c){
  if(!c) return BSP_ERR_ARG;
  *c=0; return ch<0?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_dac_write(int ch,uint16_t c){
  (void)c; return ch<0?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t se050_apdu(const uint8_t *a,size_t an,uint8_t *r,size_t *rn){
  if(!a||an<4||!r||!rn||!*rn) return BSP_ERR_ARG;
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
  if(!mac) return BSP_ERR_ARG;
  for(int i=0;i<6;i++) if(mac[i]) return BSP_ERR_HW_NOT_PRESENT;
  return BSP_ERR_USER_SUPPLY;  }
bsp_status_t bsp_eth_send(const uint8_t *f,size_t n){
  return (!f||!n)?BSP_ERR_ARG:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_eth_recv(uint8_t *f,size_t *n,uint32_t t){
  (void)t; if(!f||!n) return BSP_ERR_ARG; *n=0; return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_trng_read(uint8_t *b,size_t n){
  if(!b||!n) return BSP_ERR_ARG;
  memset(b,0,n); return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_watchdog_init(uint32_t ms){ return ms?BSP_ERR_HW_NOT_PRESENT:BSP_ERR_ARG; }
bsp_status_t bsp_watchdog_feed(void){ return g_all_stopped?BSP_ERR_STATE:BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_tamper_read(bsp_tamper_t *s){
  if(!s) return BSP_ERR_ARG;
  memset(s,0,sizeof *s); return BSP_ERR_HW_NOT_PRESENT; }
bsp_status_t bsp_all_stop(void){ g_all_stopped=1; return BSP_OK; }
bsp_status_t bsp_zeroize(void){ memset(g_scratch,0,sizeof g_scratch); return BSP_OK; }
int bsp_all_stopped(void){ return g_all_stopped; }
