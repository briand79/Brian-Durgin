# Sol Lattice AI Omega Prime: Native Android APK and iOS Xcode App Scaffold + GitHub Actions APK Builder (2026-12-30)

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

Repository package: `sol-lattice/galactus255-native-mobile-2026-12-30/`. Its
phone-page source is the sibling
`sol-lattice/sol-lattice-phone-simulator-pwa-2026-12-30/`; the bundle script
uses repository-relative paths to refresh both native shells.

## What this is

Native app shells that bundle the Sol Lattice AI Omega Prime phone simulator (the installable PWA page from the 2026-12-30 phone simulator suite) so it runs offline as an installed app:

## The simulator inside, in plain words (updated 2027-01-01)

**Try it live first: https://briand79.github.io/Brian-Durgin/phone_simulator_omega_prime.html**
(the same page these shells bundle; it also installs as a PWA from that link). The four
bundled HTML copies in this package are byte-identical to each other and carry the full
simulator. It is a training and information simulator for the SOL Lattice design and
controls nothing real. What is in it:

- The base simulator: act/IP node mapper (acts 1 to 255; act 0 is Sol, never assigned),
  envelope builder and inspector, the Eight Laws gate, the 7-of-11 quorum, operator
  token and UART checks.
- Facility profiles: 3 facilities (Power Plant, Water Treatment Plant, Wastewater
  Plant), 17 departments, 54 drill scenarios, each department with a band-correct
  equipment node map, monitored parameters, a plain explanation of what it does, and
  what it wants from its simulator.
- Both-required admission: AEAD and an ML-DSA-87 signature verdict must both pass
  (the signature verdict is a modeled simulation step, labeled in the page; no real
  ML-DSA cryptography in the page), following Brian's ruling of 2026-12-31 (PR #147).
- An event ledger with incident replay, alarms grouped by the six bands, and a
  printable shift/incident report.
- Drills: cascade, quorum (one seat compromised and excluded, one refusing; 7 or more
  valid approvals across 3 or more blocs or it fails safe), all-stop wave (paper bench
  figures of record 29.5 ms all-stop and 524.82 ms zeroize, labeled as paper figures;
  animation timing illustrative), and red-team (replay, forged signature, rogue node;
  each refused with its reason).
- Trend view, shift handover with a modeled signature step, two linked sites with a
  link-drop control, trainee scoring, build-your-own profile mode (band-checked, Sol 0
  refused), an Eight Laws auditor's walk-through with a printable sheet, a work-order
  layer with envelope sign-off, and a plain-language refusal explainer.
- The 15 sectors in Brian's order (Water, Sewer, Trash, Gas, Hospital, Police, Fire,
  Military, Transport, Comms, Housing, Plants, Organics, Rocks, Atmosphere) with 61
  subsystems, parameters, real-fault drill scenarios and band-correct node maps; water
  treatment folds into Water and wastewater into Sewer; cross-sector cascades are
  ledgered at every sector they touch.
- Every parameter is a typed-number input: type a value, the gauge takes it, crossing
  a limit raises the band alarm and writes to the ledger. Every parameter carries its
  meaning, unit, normal range, and what happens past its limits.
- A plain-language guide (the lattice, the Eight Laws, act addresses and Sol 0, the
  envelope and the both-required rule, how to read the gauges), weather events from
  the Atmosphere sector rolling across sectors, a people-count impact layer (served
  population is operator-entered; impacts show on the panels and in the report), and
  depleting supplies whose resupply arrives as a Transport movement (ordered, in
  transit, delivered, all ledgered; running out has stated consequences, for example
  chlorine out fails disinfection and raises a protection-band alarm).
- Named Command nodes 1 to 15: quorum seats 1 to 11 are Ecology 1, Ecology 2, Ecology
  3, Engineering 1, Engineering 2, Indigenous Steward 1, Indigenous Steward 2,
  Agriculture 1, Agriculture 2, Ethics, At-Large; posts 12 to 15 hold no quorum vote:
  12 All-Stop Authority, 13 Ledger Anchor, 14 Cage Watch, 15 Succession Watch. The
  gate's voting blocs stay the filed 3/3/3/2 grouping by seat number; the role names
  are the human-oversight names for the same seats.

To use the simulator without building the apps, open the live link above, or download
`phone_simulator_omega_prime.html` from the PWA package and open the file in a browser;
it runs fully offline. `test_mobile_profiles.py` covers the bundled copies: byte
identity, feature presence, and the engine running from a mobile copy.

- C engine (added 2027-01-01): each of the four bundled page copies embeds
  the Plane Base Omega C core compiled to WebAssembly (`sol_c_engine.js`,
  package `sol-lattice/galactus255-c-engine-wasm-2027-01-01`, embedded
  verbatim - a test proves it byte-identical to the package file). The
  page's C engine panel shows "C engine: live" only when the module loads
  and routes the law gate, addressability/band, 7-of-11 quorum and
  both-required envelope admission verdicts (modeled AEAD / ML-DSA-87
  inputs, labeled simulation) plus ledger verification through the real C
  code; if the module cannot load, the panel says so plainly and those
  verdicts stay disabled. Tests: `test_c_engine_wiring.py`.

- Android: a Java WebView shell that loads `file:///android_asset/www/index.html`.
- iOS: a Swift WKWebView shell that loads the bundled `www/index.html` with `loadFileURL`.

The package-local workflow files are templates. The active iOS build is
`.github/workflows/build-ios.yml`.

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
- `test_mobile_scaffold.py`: pytest suite for the Gradle files, manifest, resources, `MainActivity.java`, `Info.plist`, Swift sources, `project.pbxproj`, icon PNG dimensions, mandatory PWA source parity in both `www/` folders, the Android and iOS workflow YAML, and the clean Omega audit of the Python files.
- `make_app_icons_and_bundle.py`: regenerates the launcher and AppIcon PNGs and copies the current repository PWA assets into both `www/` folders.
- `pytest_mobile_scaffold.log`, `omega_audit.txt`, `SHA256SUMS.txt`: live verification output.

## Build status (honest)

- Java, the Android SDK and Gradle are not installed on the Linux box where this package was prepared. No `.apk` has been compiled here, and no Android build output is included.
- The package's Android debug configuration is for testing only; the `build-android-apk.yml` file in `workflow/` is a template for the sibling Android package, not an active workflow for this directory.
- `.github/workflows/build-ios.yml` compiles the iOS target for the Simulator SDK on `macos-15` without code signing. It does not install on a physical iPhone; device installation, TestFlight and App Store distribution require Apple Developer signing.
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

This folder contains 8 tracked files and 3 tracked subfolders.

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
- [test_c_engine_wiring.py](test_c_engine_wiring.py)
- [test_mobile_profiles.py](test_mobile_profiles.py)
- [test_mobile_scaffold.py](test_mobile_scaffold.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
