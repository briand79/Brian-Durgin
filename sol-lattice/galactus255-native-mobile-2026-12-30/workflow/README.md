# workflow

Design by Brian Joseph Durgin. Code by Muse, built with help from @grok.

This folder is part of the Sol Lattice AI Omega Prime native Android APK and iOS Xcode app scaffold (2026-12-30).

Path: `workflow`.

Read the parent package [README.md](../README.md) for the scaffold overview, build notes, and verification status.

`build-ios.yml` is the package's iOS workflow template; the active copy is
`.github/workflows/build-ios.yml`. It builds the app for the iOS Simulator SDK
on `macos-15` without signing or installing it on a physical device.
Successful runs publish `sol-lattice-ios-simulator-app` for testing with
the macOS iOS Simulator; it is not an installable iPhone release.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 4 tracked files and 0 tracked subfolders.

## Index

- [Parent folder](../README.md)

There are no tracked subfolders.

## Manifest

- [build-android-apk.yml](build-android-apk.yml)
- [build-ios.yml](build-ios.yml)
- [generate-gradle-wrapper.yml](generate-gradle-wrapper.yml)
- [README.md](README.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
