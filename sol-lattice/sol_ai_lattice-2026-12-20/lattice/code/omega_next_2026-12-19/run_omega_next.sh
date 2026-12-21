#!/usr/bin/env sh
set -eu
ROOT="${1:-.}"
OUT="${2:-./omega_next_out}"
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
mkdir -p "$OUT"
python3 "$SCRIPT_DIR/omega_next.py" "$ROOT" "$OUT"
