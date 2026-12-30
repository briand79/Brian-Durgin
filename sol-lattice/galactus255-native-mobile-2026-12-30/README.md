# Sol Lattice AI Omega Prime: Native Android APK and iOS Xcode App Scaffold + GitHub Actions APK Builder (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Staged for PR #95 on briand79/Brian-Durgin. Nothing in this package modifies existing repository files.

## What this is

Native app shells that bundle the Sol Lattice AI Omega Prime phone simulator (the installable PWA page from the 2026-12-30 phone simulator suite) so it runs offline as an installed app:

- Android: a Java WebView shell that loads `file:///android_asset/www/index.html`.
- iOS: a Swift WKWebView shell that loads the bundled `www/index.html` with `loadFileURL`.

Proposed repository location: `sol-lattice/sol-lattice-mobile-app-2026-12-30/` (with `android/`, `ios/`, `test_mobile_scaffold.py`), and the workflow at `.github/workflows/build-android-apk.yml`.

## Contents

- `android/`: standalone Gradle project.
  - `settings.gradle`, `build.gradle` (Android Gradle Plugin 8.7.3), `gradle.properties`, `app/build.gradle` (applicationId `com.sollattice.omegaprime`, compileSdk 34, minSdk 24, targetSdk 34, Java 17).
  - `app/src/main/AndroidManifest.xml`: single launcher activity, no permissions requested (the app is offline-only and does not declare INTERNET).
  - `app/src/main/java/com/sollattice/omegaprime/MainActivity.java`: WebView with JavaScript enabled, DOM storage enabled, file access for bundled assets, navigation kept inside `file:///android_asset/`, status bar and navigation bar set to the lattice background `#071020`, hardware/gesture back button goes back in the WebView history when possible and otherwise leaves the app.
  - `app/src/main/res/mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png` and `ic_launcher_round.png`: 48, 72, 96, 144 and 192 px icons, same emblem as the PWA icon.
  - `app/src/main/res/values/`: app name, colors and a NoActionBar theme with the dark status bar.
  - `app/src/main/assets/www/`: `index.html` (byte-identical copy of `phone_simulator_omega_prime.html`), `phone_simulator_omega_prime.html`, `manifest.webmanifest`, `sw.js`, `icons/`.
- `ios/`: Xcode project template.
  - `SolLatticeOmegaPrime.xcodeproj/project.pbxproj`, `SolLatticeOmegaPrime/Info.plist`, `AppDelegate.swift`, `ViewController.swift` (WKWebView, JavaScript enabled, only file URLs allowed, back/forward swipe gestures, light status bar content).
  - `SolLatticeOmegaPrime/Assets.xcassets/AppIcon.appiconset/`: 18 icon PNGs (iPhone, iPad and 1024 px marketing) plus `Contents.json`.
  - `SolLatticeOmegaPrime/www/`: the same bundled web app as Android.
- `workflow/build-android-apk.yml`: GitHub Actions workflow. Runs on push to `main` when mobile app files change, on pull requests touching those files, and on manual dispatch. On `ubuntu-latest` it sets up JDK 17 (`actions/setup-java@v4`) and Gradle 8.9 (`gradle/actions/setup-gradle@v4`), runs `gradle assembleDebug` in `sol-lattice/sol-lattice-mobile-app-2026-12-30/android/`, checks that `app/build/outputs/apk/debug/app-debug.apk` exists and is non-empty, and uploads it as the artifact `sol-lattice-ai-omega-prime-debug-apk`.
- `test_mobile_scaffold.py`: pytest suite for the Gradle files, manifest, resources, `MainActivity.java`, `Info.plist`, Swift sources, `project.pbxproj`, icon PNG dimensions, bundled `www` integrity and the workflow YAML, plus the clean Omega audit of the Python files.
- `make_app_icons_and_bundle.py`: regenerates the launcher and AppIcon PNGs and re-copies the phone simulator assets into both `www/` folders.
- `pytest_mobile_scaffold.log`, `omega_audit.txt`, `SHA256SUMS.txt`: live verification output.

## Build status (honest)

- Java, the Android SDK and Gradle are not installed on the Linux box where this package was prepared. No `.apk` has been compiled here, and no Android build output is included.
- The Android debug APK is meant to be compiled by the GitHub Actions workflow on `ubuntu-latest`, where JDK 17, the Android SDK and Gradle are available on the runner. That workflow has not run yet because this package is only staged, not yet pushed or opened as a PR.
- The iOS project has not been compiled. Building it needs Xcode on macOS. Installing on a physical iPhone, TestFlight or the App Store requires signing with an Apple Developer account.
- The debug APK produced by `assembleDebug` is signed with the standard Android debug key, which is fine for sideloading and testing but not for Google Play release.
- The bundled page registers its service worker only on HTTPS or localhost, so inside the native shells the service worker stays inactive; offline use comes from the files bundled in the app.

## Local validation

```
python3 -m pytest -v test_mobile_scaffold.py
```

The suite needs `pytest` and `pyyaml`.

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 6 tracked files and 3 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [android/](android/README.md)
- [ios/](ios/README.md)
- [workflow/](workflow/README.md)

## Manifest

- [make_app_icons_and_bundle.py](make_app_icons_and_bundle.py)
- [omega_audit.txt](omega_audit.txt)
- [pytest_mobile_scaffold.log](pytest_mobile_scaffold.log)
- [README.md](README.md)
- [SHA256SUMS.txt](SHA256SUMS.txt)
- [test_mobile_scaffold.py](test_mobile_scaffold.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
