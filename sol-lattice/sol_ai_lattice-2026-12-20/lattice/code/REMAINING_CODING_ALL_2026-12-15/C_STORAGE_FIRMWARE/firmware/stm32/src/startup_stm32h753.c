

#include <stdint.h>
extern uint32_t _estack, _sdata, _edata, _sidata, _sbss, _ebss;
extern int main(void);
void Reset_Handler(void);
void Default_Handler(void){ for(;;){} }
__attribute__((weak, alias("Default_Handler"))) void NMI_Handler(void);
__attribute__((weak, alias("Default_Handler"))) void HardFault_Handler(void);
__attribute__((weak, alias("Default_Handler"))) void MemManage_Handler(void);
__attribute__((weak, alias("Default_Handler"))) void BusFault_Handler(void);
__attribute__((weak, alias("Default_Handler"))) void UsageFault_Handler(void);
__attribute__((weak, alias("Default_Handler"))) void SVC_Handler(void);
__attribute__((weak, alias("Default_Handler"))) void PendSV_Handler(void);
__attribute__((weak, alias("Default_Handler"))) void SysTick_Handler(void);
#if defined(__arm__) || defined(__thumb__)
__attribute__((section(".isr_vector"), used))
const void *g_vectors[] = {
  &_estack, Reset_Handler, NMI_Handler, HardFault_Handler, MemManage_Handler,
  BusFault_Handler, UsageFault_Handler, 0,0,0,0, SVC_Handler, 0,0,
  PendSV_Handler, SysTick_Handler,

};
#endif
void Reset_Handler(void){
#if defined(__arm__) || defined(__thumb__)
  uint32_t *src=&_sidata, *dst=&_sdata;
  while(dst<&_edata) *dst++=*src++;
  for(dst=&_sbss; dst<&_ebss; dst++) *dst=0;

#endif
  (void)main();
  for(;;){}
}
