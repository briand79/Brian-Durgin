#!/bin/sh
set -eu; . "$(dirname "$0")/_guard.sh"; guard_dry_run "$@"
MEDIUM="${MEDIUM:-nvme}"
case "$MEDIUM" in nvme|emmc) ;; *) echo "REFUSED: MEDIUM must be nvme or emmc" >&2; exit 3;; esac
echo "DRY-RUN LUKS2 plan medium=$MEDIUM device=<USER_SUPPLY_DEVICE> key=USER_SUPPLY"
for part in system_a system_b ledger data; do
  echo "cryptsetup luksFormat --type luks2 --cipher aes-xts-plain64 --key-size 512 --hash sha256 --pbkdf argon2id --label plane-omega-$part <USER_SUPPLY_DEVICE>  # $part"
  echo "cryptsetup luksOpen <USER_SUPPLY_DEVICE> plane-omega-$part"
done
echo "Then: /etc/crypttab entries with keyscript=USER_SUPPLY; enrol Nitrokey/SE050 unlock only on Brian's hardware."
