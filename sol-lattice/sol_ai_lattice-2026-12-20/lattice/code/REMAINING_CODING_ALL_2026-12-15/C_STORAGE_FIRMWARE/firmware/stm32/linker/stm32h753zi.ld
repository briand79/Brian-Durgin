

ENTRY(Reset_Handler)
_estack = ORIGIN(RAM) + LENGTH(RAM);
MEMORY {
  BOOT  (rx)  : ORIGIN = 0x08000000, LENGTH = 128K
  FLASH (rx)  : ORIGIN = 0x08020000, LENGTH = 1920K
  RAM   (rwx) : ORIGIN = 0x20000000, LENGTH = 512K
}
SECTIONS {
  .isr_vector : { KEEP(*(.isr_vector)) } > BOOT
  .text : { *(.text*) *(.rodata*) } > FLASH
  .data : { _sdata = .; *(.data*) _edata = .; } > RAM AT > FLASH
  _sidata = LOADADDR(.data);
  .bss  : { _sbss = .; *(.bss*) *(COMMON) _ebss = .; } > RAM
  /DISCARD/ : { *(.note*) *(.comment*) }
}
