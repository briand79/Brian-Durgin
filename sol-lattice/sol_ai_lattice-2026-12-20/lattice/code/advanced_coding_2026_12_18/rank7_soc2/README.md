# Rank 7 — SOC 2 Evidence Automation (Paper Only)

Plane Omega Prime is **not SOC 2 compliant**, has had **no SOC 2 audit**, and holds **no SOC 2 certification**. Nothing here may be used to self-declare compliance.

## What this is

Real automation that reads the actual git history of `~/workspace/Brian-Durgin` (commits, dates, authors, files changed, read only) and the actual test result JSON files under the advanced-coding folder, then generates:

- `EVIDENCE_PACK.md` — the full paper evidence pack with exact counts
- `results.json` — machine-readable exact counts, commits, criteria, and test summaries
- `evidence/change_log.md` — every commit mapped to SOC 2 CC criteria
- `evidence/criteria_mapping.md` — all 33 CC criteria with status `paper-draft` or `gap`
- `evidence/attestations/<commit>.md` — one quorum-plus-test attestation template per change, unsigned
- `evidence/templates/` — blank access review, vendor, HR, incident, and retention templates
- `evidence/manifest.json` — SHA-256 hash-chained manifest of the evidence files

## Ruling recorded

No change without quorum **7-of-11** and passing tests. The attestation templates are unsigned, so that control has no signed operating evidence yet. Blank signatures are a gap, not evidence.

## Run

```text
python3 soc2_evidence.py
python3 -m unittest test_soc2_evidence -v
```

Defaults: repository `~/workspace/Brian-Durgin`, test results scanned from the parent advanced-coding folder (this folder excluded), output written here. Override with `--repo`, `--test-root`, and `--output`.

## Gaps paper cannot close

Live services under observation, signed quorum attestations, test runs linked to each exact commit, access/HR/vendor/incident evidence, approved and deployed policies, signatures, and an independent CPA audit. Until those exist and an auditor reports, the honest status stays: not compliant, not certified.

<!-- directory-navigation:start -->
## Start here

Read the existing guidance in this README, then use the index to browse
subfolders and the manifest to find files in this folder.

## Overview

This folder contains 5 tracked files and 1 tracked subfolders.

## Index

- [Parent folder](../README.md)
- [evidence/](evidence/README.md)

## Manifest

- [EVIDENCE_PACK.md](EVIDENCE_PACK.md)
- [README.md](README.md)
- [results.json](results.json)
- [soc2_evidence.py](soc2_evidence.py)
- [test_soc2_evidence.py](test_soc2_evidence.py)

## Notes

This is a snapshot of Git-tracked files; ignored and untracked files
are not listed. Refer to the existing documentation for usage, status,
and limitations.
<!-- directory-navigation:end -->
