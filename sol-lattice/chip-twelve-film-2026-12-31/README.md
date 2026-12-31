# THE CHIP TWELVE — film text record (2026-12-31)

The text record of the film about the coding finished on 2026-12-31 for the Quantum Nine Prime chip in Brian Durgin's SOL Lattice / Plane Omega Prime: items C1–C12, the fuzz results, Brian's three rulings, the formal proofs including the three honestly-short ones, the updated C-Base (Plane Base Omega) material, what kind of chip Quantum Nine Prime is, and the honest closing status.

Filed on Brian's order (voice call, 2026-12-31): "push to GitHub everything that we've done today." Text only, per Brian's standing rule — no binaries in this repository.

## Honest status

- **Script: complete.** 16 acts (opening, C1–C12, C-Base, the chip itself, close). `SCRIPT.md` in this package is the script of record.
- **Narration: complete.** 16 takes, one per act, Magnus (`avocado_v2:magnus`) at speed 125. Total 613.30 s (about 10 min 13 s). Every act was transcription-audited with faster-whisper; all 16 PASS — see `AUDIT.md`. Brian approved the wording on 2026-12-31 before any visuals were made.
- **Visuals: STOPPED at the video limit, not finished.** Generation hit the service's hourly video limit ("Your video limit for the last hour has been reached. Please try again later.") at clip act05a. 13 clips are complete, covering Acts 0–4 in full — all real moving generated clips, 1280×720, 24 fps, 10.0 s each, frame-checked on-subject with no engine or Event Horizon imagery. 40 clips remain (Acts 5–15). The full prompt list is `jobs.tsv`; the generator (`generate.py`) skips existing clips, so a resumed run picks up exactly at act05a. **No resume is queued: the visuals resume only on Brian's word.** Full detail in `VISUALS_STATUS_2026-12-31.md`.
- **No final film exists yet.** There is no assembled MP4.
- **Deliberately NOT in this repository:** the narration WAV files and the generated clip MP4 files. They are binary, and Brian's standing rule for this repository is text only. They live in the local project folder (`video-projects/chip-twelve-2026-12-31/` on Brian's Muse machine), not on GitHub.

## Files in this package

- `README.md` — this file.
- `SCRIPT.md` — the approved script, 16 acts.
- `AUDIT.md` — the narration transcription audit, all 16 acts PASS, with per-act durations.
- `VISUALS_STATUS_2026-12-31.md` — the visuals-stage status record: the limit block, the 13 completed clips, the 40 remaining.
- `generate.py` — the clip generator used for the visuals stage (skips existing clips).
- `jobs.tsv` — the full clip job list, act by act.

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

- [AUDIT.md](AUDIT.md)
- [generate.py](generate.py)
- [jobs.tsv](jobs.tsv)
- [README.md](README.md)
- [SCRIPT.md](SCRIPT.md)
- [VISUALS_STATUS_2026-12-31.md](VISUALS_STATUS_2026-12-31.md)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
