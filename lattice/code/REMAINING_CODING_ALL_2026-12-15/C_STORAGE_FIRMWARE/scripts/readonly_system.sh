#!/bin/sh
set -eu; . "$(dirname "$0")/_guard.sh"; guard_dry_run "$@"
echo "DRY-RUN: mount -o ro /dev/mapper/plane-omega-system_<active-slot> /   (real node USER_SUPPLY)"
echo "DRY-RUN: veritysetup format <system> <hash-device>  # root hash USER_SUPPLY, signed with enrolled key"
echo "DRY-RUN: fstab: system ro; /boot ro,nosuid,nodev,noexec; ledger rw,...,sync; data rw,nosuid,nodev,noexec"
echo "Writable state lives only on ledger/data volumes; system A/B stay ro."
