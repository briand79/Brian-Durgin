#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
gcc -std=c11 -Wall -Wextra -Werror -Ifirmware/stm32/include -Ifirmware/stm32/bootloader \
  tests/test_firmware_host.c firmware/stm32/src/bsp.c firmware/stm32/bootloader/bootloader.c \
  -o /tmp/test_firmware_host
/tmp/test_firmware_host
