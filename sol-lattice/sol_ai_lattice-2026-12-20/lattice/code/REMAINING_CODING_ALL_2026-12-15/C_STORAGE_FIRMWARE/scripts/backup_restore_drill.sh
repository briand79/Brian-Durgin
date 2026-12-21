#!/bin/sh
set -eu; . "$(dirname "$0")/_guard.sh"; guard_dry_run "$@"
echo "DRY-RUN: python3 -c backup_tree(src,dest) -> MANIFEST.json sha256 per file"
echo "DRY-RUN: restore_tree verifies every digest BEFORE writing; refuses non-empty dest"
echo "Drill on temp dirs only; real backup media/targets are USER_SUPPLY."
