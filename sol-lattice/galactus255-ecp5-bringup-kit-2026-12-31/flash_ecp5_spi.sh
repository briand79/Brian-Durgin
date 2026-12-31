#!/usr/bin/env bash
set -euo pipefail

KIT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
BITSTREAM="${KIT_DIR}/bitstream/galactus255_hardened_v2_ecp5_85f.bit"
EXPECTED_SHA256="2b8cb2b1f1105ad80770d590807400f9917db6f920273f776bd16396ea228f35"
BOARD="ecp5_evn"
CABLE=""
DRY_RUN=0

usage() {
  printf '%s\n' "Usage: flash_ecp5_spi.sh [--dry-run] [--board NAME] [--cable NAME] [--bitstream PATH]"
  printf '%s\n' "Persistent SPI flash programming of the Galactus-255 Hardened v2 ECP5-5G bitstream."
  printf '%s\n' "Uses openFPGALoader -f."
}

sha256_file() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    printf '%s\n' "sha256sum or shasum is required" >&2
    exit 1
  fi
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --board)
      BOARD="${2:-}"
      shift 2
      ;;
    --cable)
      CABLE="${2:-}"
      shift 2
      ;;
    --bitstream)
      BITSTREAM="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      printf '%s\n' "unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [ ! -f "$BITSTREAM" ]; then
  printf '%s\n' "bitstream not found: $BITSTREAM" >&2
  exit 1
fi

ACTUAL_SHA256="$(sha256_file "$BITSTREAM")"
if [ "$ACTUAL_SHA256" != "$EXPECTED_SHA256" ]; then
  printf '%s\n' "bitstream SHA-256 mismatch" >&2
  printf '%s\n' "expected $EXPECTED_SHA256" >&2
  printf '%s\n' "actual   $ACTUAL_SHA256" >&2
  exit 1
fi

if ! command -v openFPGALoader >/dev/null 2>&1; then
  if [ "$DRY_RUN" -ne 1 ]; then
    printf '%s\n' "openFPGALoader is required for SPI flash programming" >&2
    exit 1
  fi
fi

ARGS=(-b "$BOARD")
if [ -n "$CABLE" ]; then
  ARGS+=(-c "$CABLE")
fi
ARGS+=(-f "$BITSTREAM")

printf '%s\n' "bitstream $BITSTREAM"
printf '%s\n' "sha256 $ACTUAL_SHA256"
printf '%s\n' "target SPI flash board=$BOARD cable=${CABLE:-auto}"
printf '%s' "command openFPGALoader"
for arg in "${ARGS[@]}"; do
  printf ' %s' "$arg"
done
printf '\n'

if [ "$DRY_RUN" -eq 1 ]; then
  printf '%s\n' "dry-run: SPI flash not executed"
  exit 0
fi

openFPGALoader "${ARGS[@]}"
printf '%s\n' "SPI flash complete"
