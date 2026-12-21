#!/bin/sh
set -eu; . "$(dirname "$0")/_guard.sh"; guard_dry_run "$@"
MEDIUM="${MEDIUM:-nvme}"
if [ "$MEDIUM" = nvme ]; then echo "DRY-RUN: nvme smart-log -o json <USER_SUPPLY_DEVICE> | parse_nvme_smart"
else echo "DRY-RUN: smartctl -j -a <USER_SUPPLY_DEVICE> | parse_smartctl  (eMMC: also mmc extcsd read)"; fi
echo "Thresholds: temp warn>=70C crit>=80C; wear warn>=80% crit>=95%; spare warn<=25% crit<=10%; any media error/critical warning = critical."
