# Sol Lattice AI Omega Prime: Release-Signed Android APK Pipeline (2026-12-31)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This additive package turns on release signing for the existing native Android app in `sol-lattice/galactus255-native-mobile-2026-12-30/`. The debug APK job and the public `android-debug-latest` GitHub Release stay in place. Production signing credentials never belong in Git.

## What changed

- `sol-lattice/galactus255-native-mobile-2026-12-30/android/app/build.gradle` reads `ANDROID_KEYSTORE_PATH`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEY_PASSWORD` from the environment. When those values are unset, debug builds still work. When they are set, `assembleRelease` signs with that keystore. `minifyEnabled` stays `false` so the WebView JavaScript and bundled assets stay intact. The README resource-merge stash and restore logic is unchanged.
- `.github/workflows/build-android-apk.yml` keeps the debug job and adds **Build and verify release-signed Android APK**.
- This folder holds the local keystore generator, the Omega-clean pytest suite, and these setup notes.

## GitHub Actions behavior

The release job always builds a signed release APK and checks it with `apksigner verify --verbose`.

1. If `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEY_PASSWORD` are all set, the job decodes the keystore to a runner temp path, runs `gradle assembleRelease`, verifies the signature, computes SHA-256, and uploads artifact `sol-lattice-ai-omega-prime-release-apk`.
2. On a push to `main`, or on `workflow_dispatch`, that production APK is published as `sol-lattice-ai-omega-prime-release.apk` plus `sol-lattice-ai-omega-prime-release.apk.sha256` on GitHub Release tag `android-release-latest`.
3. If any of the four secrets is missing, which is the expected state on pull requests and before the secrets are added, the job generates an ephemeral throwaway CI-only self-signed keystore under `/tmp`, builds and verifies the release APK the same way, and uploads artifact `sol-lattice-ai-omega-prime-release-ci-test-apk`. That CI-test APK is not published as a production release.
4. An `always()` cleanup step shreds or deletes the temporary keystore, including after a failed build.

The Android project is built with the same Gradle 8.9 toolchain as the debug job. There is no Gradle wrapper in the repository, so CI runs `gradle assembleRelease`. If a wrapper is added later, the job uses `./gradlew assembleRelease`.

## Generate your private keystore in about 60 seconds

Run one of these on your own machine. Do not generate the production keystore in GitHub Actions, and do not commit the output.

Linux or macOS:

```bash
bash sol-lattice/galactus255-android-release-signing-2026-12-31/generate_release_keystore.sh --dry-run
bash sol-lattice/galactus255-android-release-signing-2026-12-31/generate_release_keystore.sh
```

Windows:

```bat
sol-lattice\galactus255-android-release-signing-2026-12-31\generate_release_keystore.cmd --dry-run
sol-lattice\galactus255-android-release-signing-2026-12-31\generate_release_keystore.cmd
```

`--dry-run` prints the planned `keytool` and base64 steps and writes nothing. A real run needs JDK 17 or newer so `keytool` is available. The default output directory is `~/sol-lattice-omega-prime-release-signing` on Unix and `%USERPROFILE%\sol-lattice-omega-prime-release-signing` on Windows. Pass `--out-dir` to choose another private folder.

The generator writes:

- `sol-lattice-omega-prime-release.keystore`
- `ANDROID_KEYSTORE_BASE64.txt`
- `github-actions-secrets.txt`

Keep those files offline. Back up the keystore. Losing it means later APKs cannot update installs that used the old key.

## Add the four GitHub Actions Secrets

1. Open [https://github.com/briand79/Brian-Durgin/settings/secrets/actions](https://github.com/briand79/Brian-Durgin/settings/secrets/actions).
2. Click **New repository secret**.
3. Create these four secrets with the values printed by the generator:

   - `ANDROID_KEYSTORE_BASE64` — the full contents of `ANDROID_KEYSTORE_BASE64.txt`
   - `ANDROID_KEYSTORE_PASSWORD` — the store password
   - `ANDROID_KEY_ALIAS` — `sol-lattice-omega-prime` unless you passed `--alias`
   - `ANDROID_KEY_PASSWORD` — the key password

4. Save each secret. Do not put the values in issues, pull requests, workflow files, or the repository.
5. After the secrets exist, a push to `main` that touches the Android app or this workflow publishes `android-release-latest`. You can also run **Build Sol Lattice AI Omega Prime Android APK** from the Actions tab with **Run workflow**.

Until those secrets are saved, pull-request CI still proves the release-signing path with the ephemeral CI-only keystore.

## Local verification

From the repository root:

```bash
python3 -m pytest -v sol-lattice/galactus255-native-mobile-2026-12-30/test_mobile_scaffold.py
python3 -m pytest -v sol-lattice/galactus255-android-release-signing-2026-12-31/test_android_release_signing.py
python3 tools/repository/generate_shareable_file_index.py --check
python3 tools/repository/generate_directory_navigation.py --check
```

The suite needs `pytest` and `pyyaml`. It checks the Gradle signing config, workflow secret handling, the `apksigner verify` step, the absence of committed `.jks` or `.keystore` files, and the credit line.

## Files

- `generate_release_keystore.sh`
- `generate_release_keystore.cmd`
- `test_android_release_signing.py`
- `README.md`
- `SHA256SUMS.txt`

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [.gitignore](.gitignore)
- [generate_release_keystore.cmd](generate_release_keystore.cmd)
- [generate_release_keystore.sh](generate_release_keystore.sh)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_android_release_signing.py](test_android_release_signing.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
