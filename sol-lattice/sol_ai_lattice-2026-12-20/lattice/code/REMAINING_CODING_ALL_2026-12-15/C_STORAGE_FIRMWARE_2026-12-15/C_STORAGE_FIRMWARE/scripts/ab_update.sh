#!/bin/sh
set -eu; . "$(dirname "$0")/_guard.sh"; guard_dry_run "$@"
echo "DRY-RUN: verify update signature (key USER_SUPPLY) + version > active + version >= anti-rollback floor"
echo "DRY-RUN: write image to INACTIVE slot only; fsync; record digest in slot_state.json"
echo "DRY-RUN: set pending slot, boot_attempts=0, max_attempts=3; reboot"
echo "DRY-RUN: health-check, then confirm_good (raises anti-rollback floor) or roll back to active slot"
