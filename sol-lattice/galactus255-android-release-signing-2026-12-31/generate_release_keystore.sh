#!/usr/bin/env bash
set -euo pipefail

CREDIT="Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
DRY_RUN=0
OUT_DIR="${HOME}/sol-lattice-omega-prime-release-signing"
ALIAS="sol-lattice-omega-prime"
VALIDITY_DAYS=10000
KEYSTORE_NAME="sol-lattice-omega-prime-release.keystore"

usage() {
  cat <<'EOF'
Usage: generate_release_keystore.sh [--dry-run] [--out-dir DIR] [--alias NAME]

Creates a private Android release keystore on this machine and prints the four
GitHub Actions secret values to paste into briand79/Brian-Durgin.

Never commit the keystore, the base64 file, or the passwords.

Options:
  --dry-run       Show the planned commands and exit without writing files
  --out-dir DIR   Directory for the keystore and secret text files
  --alias NAME    Key alias (default: sol-lattice-omega-prime)
  --help          Show this help
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --out-dir)
      if [ "$#" -lt 2 ]; then
        echo "Missing value for --out-dir" >&2
        exit 1
      fi
      OUT_DIR="$2"
      shift 2
      ;;
    --alias)
      if [ "$#" -lt 2 ]; then
        echo "Missing value for --alias" >&2
        exit 1
      fi
      ALIAS="$2"
      shift 2
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

KEYSTORE_PATH="${OUT_DIR}/${KEYSTORE_NAME}"
BASE64_PATH="${OUT_DIR}/ANDROID_KEYSTORE_BASE64.txt"
SECRETS_PATH="${OUT_DIR}/github-actions-secrets.txt"

echo "${CREDIT}"
echo
echo "Sol Lattice AI Omega Prime local release keystore generator"
echo "Output directory: ${OUT_DIR}"
echo "Keystore path:    ${KEYSTORE_PATH}"
echo "Key alias:        ${ALIAS}"
echo

if [ "${DRY_RUN}" -eq 1 ]; then
  echo "Dry run only. No files will be written."
  echo "Would create directory: ${OUT_DIR}"
  echo "Would run: keytool -genkeypair -noprompt -keystore ${KEYSTORE_PATH} -alias ${ALIAS} -keyalg RSA -keysize 2048 -validity ${VALIDITY_DAYS} -storetype PKCS12 -dname \"CN=Sol Lattice AI Omega Prime, OU=Release, O=Sol Lattice, L=Local, ST=Local, C=US\""
  echo "Would write base64: ${BASE64_PATH}"
  echo "Would write secret names and values: ${SECRETS_PATH}"
  echo "Would print GitHub Secrets:"
  echo "  ANDROID_KEYSTORE_BASE64"
  echo "  ANDROID_KEYSTORE_PASSWORD"
  echo "  ANDROID_KEY_ALIAS"
  echo "  ANDROID_KEY_PASSWORD"
  echo "Keep the keystore and passwords off GitHub except as Actions Secrets."
  exit 0
fi

if ! command -v keytool >/dev/null 2>&1; then
  echo "keytool was not found. Install a JDK 17 or newer and retry." >&2
  exit 1
fi

if ! command -v openssl >/dev/null 2>&1; then
  echo "openssl was not found. Install openssl and retry." >&2
  exit 1
fi

if [ -e "${KEYSTORE_PATH}" ]; then
  echo "Refusing to overwrite existing keystore: ${KEYSTORE_PATH}" >&2
  echo "Move or rename the existing file, or pass a different --out-dir." >&2
  exit 1
fi

mkdir -p "${OUT_DIR}"
chmod 700 "${OUT_DIR}"

STORE_PASS="$(openssl rand -hex 24)"
KEY_PASS="${STORE_PASS}"

keytool -genkeypair -noprompt \
  -keystore "${KEYSTORE_PATH}" \
  -alias "${ALIAS}" \
  -keyalg RSA \
  -keysize 2048 \
  -validity "${VALIDITY_DAYS}" \
  -storetype PKCS12 \
  -storepass "${STORE_PASS}" \
  -keypass "${KEY_PASS}" \
  -dname "CN=Sol Lattice AI Omega Prime, OU=Release, O=Sol Lattice, L=Local, ST=Local, C=US"

chmod 600 "${KEYSTORE_PATH}"

if base64 --help 2>&1 | grep -q -- '-w'; then
  base64 -w 0 "${KEYSTORE_PATH}" > "${BASE64_PATH}"
else
  base64 "${KEYSTORE_PATH}" | tr -d '\n' > "${BASE64_PATH}"
fi
chmod 600 "${BASE64_PATH}"

{
  echo "ANDROID_KEYSTORE_BASE64=$(cat "${BASE64_PATH}")"
  echo "ANDROID_KEYSTORE_PASSWORD=${STORE_PASS}"
  echo "ANDROID_KEY_ALIAS=${ALIAS}"
  echo "ANDROID_KEY_PASSWORD=${KEY_PASS}"
} > "${SECRETS_PATH}"
chmod 600 "${SECRETS_PATH}"

echo
echo "Keystore created. Paste these four GitHub Actions Secrets:"
echo
echo "ANDROID_KEYSTORE_BASE64"
echo "  file: ${BASE64_PATH}"
echo "ANDROID_KEYSTORE_PASSWORD"
echo "  ${STORE_PASS}"
echo "ANDROID_KEY_ALIAS"
echo "  ${ALIAS}"
echo "ANDROID_KEY_PASSWORD"
echo "  ${KEY_PASS}"
echo
echo "All four values are also saved in: ${SECRETS_PATH}"
echo "Keep that file, the keystore, and the passwords private."
echo "Do not commit them to GitHub."
echo
echo "${CREDIT}"
