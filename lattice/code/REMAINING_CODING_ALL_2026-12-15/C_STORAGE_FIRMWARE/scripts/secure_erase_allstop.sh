#!/bin/sh
set -eu; . "$(dirname "$0")/_guard.sh"; guard_dry_run "$@"
MEDIUM="${MEDIUM:-nvme}"
echo "DRY-RUN all-stop secure erase medium=$MEDIUM (NOT executed)"
echo "1. zeroize keys in RAM; 2. cryptsetup luksErase <USER_SUPPLY_DEVICE> (crypto-erase keyslots)"
if [ "$MEDIUM" = nvme ]; then echo "3. nvme format <USER_SUPPLY_DEVICE> --ses=2 (crypto erase) or nvme sanitize --sanact=2"
else echo "3. mmc secure-erase <USER_SUPPLY_DEVICE>"; fi
echo "4. read-back sample verify on real hardware. Arming/trigger policy is Brian's ruling; nothing runs here."
