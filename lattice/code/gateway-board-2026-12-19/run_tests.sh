#!/bin/sh
set -e
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -v
gcc -std=c11 -Wall -Wextra -Werror -DGW_HOST_TEST firmware/stm32h753/gateway_board.c firmware/stm32h753/test_gateway_board.c -o /tmp/test_gateway_board
/tmp/test_gateway_board
python3 power_thermal.py
