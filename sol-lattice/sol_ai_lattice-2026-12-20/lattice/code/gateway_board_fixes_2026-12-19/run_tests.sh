#!/bin/sh
set -e
cd "$(dirname "$0")"
SANITIZERS=${SANITIZERS-address,undefined}
python3 -m unittest discover -s tests -v
gcc -std=c11 -Wall -Wextra -Werror ${SANITIZERS:+-fsanitize=$SANITIZERS} firmware/board_fixes.c firmware/test_board_fixes.c -o /tmp/test_board_fixes
/tmp/test_board_fixes
