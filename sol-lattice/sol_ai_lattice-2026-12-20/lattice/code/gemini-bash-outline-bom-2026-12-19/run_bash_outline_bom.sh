#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"
python3 outline_bom.py --bom BOM_NO_PRICING.csv --out-dir ./out
test -f out/OUTLINE.md
test -f out/bom_report.json
python3 -m unittest test_outline_bom -v
