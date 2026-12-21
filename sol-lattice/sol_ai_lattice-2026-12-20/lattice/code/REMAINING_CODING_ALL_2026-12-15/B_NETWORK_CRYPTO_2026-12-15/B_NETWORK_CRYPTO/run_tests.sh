set -eu
cd "$(dirname "$0")"
python3 -m unittest test_b_network_crypto -v
gcc -std=c11 -Wall -Wextra -Werror -O2 -o /tmp/test_sol_frame test_sol_frame.c sol_frame.c
/tmp/test_sol_frame
python3 fuzz_parser.py 20000
