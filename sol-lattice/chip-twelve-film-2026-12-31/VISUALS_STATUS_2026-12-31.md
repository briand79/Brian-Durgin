# Chip Twelve film — VISUALS STAGE STATUS (2026-12-31)

**Stage STOPPED by a generation limit. The film is NOT built. No final MP4 exists.**

## The block
At clip act05a, the media-generation service returned, verbatim:

> "Your video limit for the last hour has been reached. Please try again later."

Every subsequent generation call in the run returned the same error. Per Brian's hard rule, generation stopped there: no stills substituted, no different approach taken, no retry queued.

## Completed before the block — 13 clips, Acts 0–4 fully covered
All clips 1280×720, 24 fps, 10.0 s each, in `clips/<id>/`:

- Act 0 (Opening/Sol, 49.65 s narration): act00a, act00b, act00c, act00d — 4 clips
- Act 1 (C1 ML-DSA-87, 36.08 s): act01a, act01b, act01c — 3 clips
- Act 2 (C2 AES-256-GCM, 21.01 s): act02a, act02b — 2 clips
- Act 3 (C3 Cage/Verifier, 23.60 s): act03a, act03b — 2 clips
- Act 4 (C4 Q9 wrapper, 24.98 s): act04a, act04b — 2 clips

Frame-checked: act00a (lattice web + anchor), act01a (chip macro, verification pulse), act02a (gold/cyan braided cipher rivers) — all on-subject, cinematic, no text, no engine/Event Horizon imagery.

## Not generated — 40 clips, Acts 5–15
act05a–c, act06a–b, act07a–b, act08a–b, act09a–b, act10a–b, act11a–c, act12a–c, act13a–f, act14a–m, act15a–b.
Full prompt list: `build/jobs.tsv`. Generator: `build/generate.py` (skips clips that already exist, so a resumed run picks up exactly at act05a).

## Narration (unchanged, approved)
16 final WAVs in `narration/`, 613.30 s total, per `narration/AUDIT.md`. Script untouched.

## To finish when the limit clears (needs Brian's word)
1. Re-run `build/generate.py` — generates the remaining 40 clips (note: the limit appears to be hourly; 13 clips succeeded in the first hour, so the remaining 40 may need several hourly windows or a slower pace).
2. Assemble per act (clips stretched/trimmed to each act's narration length, 0.5 s crossfades between acts, narration only, no clip audio), export `final/` MP4 at 720p, verify duration/streams, frame-check.
