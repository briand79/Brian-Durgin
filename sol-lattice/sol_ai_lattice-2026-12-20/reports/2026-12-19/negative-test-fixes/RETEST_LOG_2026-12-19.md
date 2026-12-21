# Negative Test Re-Test & Regression Log (2026-12-19)

## Before vs. After Summary

| Metric | Before (2026-12-18) | After (2026-12-19) |
|---|---:|---:|
| Total negative test cases | 314 | 314 |
| HELD_UP | 256 | 314 |
| FAILED_TO_REJECT | 49 | 0 |
| BROKE (unhandled crashes) | 9 | 0 |
| Extra Muse-note `None`-attestation `TypeError` fixes | 2 crashes | 2 clean `False` returns |

*(Note: `test_cbase_adversarial.c` line 89 checks `!has_nan` on the caller's unmodified `nan_state` input array after `sol_q9_diffusion_simulation` returns `SOL_ERR_ARG`. The function itself cleanly returns `SOL_ERR_ARG` for both NaN and Inf inputs, with 0 ASan/UBSan violations under `gcc -fsanitize=address,undefined -g -O1`.)*

## Per-File Negative Re-Test Results

- `sol_lattice_card_reader.py`: 17/17 HELD_UP (`None`, `{}`, and corrupted digest dict all return `False`)
- `sol_lattice_card_reader_omega.py`: 17/17 HELD_UP (`None`, `{}`, and corrupted digest dict all return `False`)
- `emv_lattice_sim.py`: 31/31 HELD_UP (29 harness + 2 extra: 65,000B `9F10` TLV rejected, `harm=True` refused)
- `SOL_LATTICE_MASTER.py`: all 14 previously failing cases now cleanly raise `ValueError`
- `sol_lattice_xrpl_bind.py`: `tx_signing_hash({})` now cleanly raises `BindError`
- `planetary_hold_timer.py`: all 11 previously failing config cases now cleanly raise `ValueError`
- `zero_barrier_humans_v3.py`: `alert_limit=NaN, cascade_boost=Inf` cleanly raises `ValueError`
- `markets_sector.py`: `cascade_boost=NaN` cleanly raises `ValueError`
- `banking_sector.py`: `cascade_boost=Inf` cleanly raises `ValueError`
- `build.py`: 9/9 HELD_UP (all zero, negative, and NaN inputs to `cas`, `short`, `rad_area` cleanly raise `ValueError`)
- `sol_plane_base_omega.c`: `sol_q9_diffusion_simulation` returns `SOL_ERR_ARG` on all-NaN and +Inf/-Inf states; 0 ASan/UBSan errors

## Existing Regression Suite Results

| Suite | Result | Notes |
|---|---|---|
| `test_sol_lattice_card_reader.py` (documented + omega) | **88 passed, 2 skipped** | 44+44 passed; 2 skipped due to missing `pqcrypto` |
| `emv_lattice_sim.py` self-test | **23/23 PASS** | Exact parity with original |
| `SOL_LATTICE_MASTER.py --redteam` | **48/48 HELD, 0 BREACH** | Exact parity with original |
| `SOL_LATTICE_MASTER.py` `blueprint_tests()` | **38/40 PASS** | Exact parity with original (2 PQC checks require `pqcrypto`) |
| `sol_lattice_xrpl_bind.py` valid Payment hash + empty dict | **PASS** | Valid Payment returns 64-hex hash; `{}` raises `BindError` |
| `test_planetary_hold_timer.py` | **28/28 PASS** (Python) | Stops at C++ parity step because `g++` is not installed |
| `test_markets_sector.py` | **38/38 PASS** (Python) | Stops at C++ parity step because `g++` is not installed |
| `test_banking_sector.py` | **41/41 PASS** (Python) | Stops at C++ parity step because `g++` is not installed |
| `zero_barrier_humans_v3.py` valid burden + bad config | **PASS** | Valid household computes cleanly; NaN/Inf config raises `ValueError` |
| `build.py` physics self-checks | **5/5 PASS** | Exact parity with original |
| `test_plane_base_omega.c` (`-Wall -Wextra -Werror -O2`) | **38/38 PASS** | 0 warnings |
| `test_sol_runner.c` (`-Wall -Wextra -Werror -O2`) | **315/315 PASS** | 0 warnings |

## Omega-Cleanliness Verification

- `sol_lattice_card_reader_omega.py`: 0 comments, 0 docstrings, 0 `$`
- `emv_lattice_sim.py`: 0 comments, 0 docstrings, 0 `$`
- `SOL_LATTICE_MASTER.py`: 0 comments, 0 docstrings, 0 `$`
- `sol_lattice_xrpl_bind.py`: 0 comments, 0 docstrings, 0 `$`
- `planetary_hold_timer.py`: 0 comments, 0 docstrings, 0 `$`
- `zero_barrier_humans_v3.py`: 0 comments, 0 docstrings, 0 `$`
- `markets_sector.py`: 0 comments, 0 docstrings, 0 `$`
- `banking_sector.py`: 0 comments, 0 docstrings, 0 `$`
- `sol_plane_base_omega.c`: 0 `//`, 0 `/*`, 0 `$` (only standard `#include` lines)
- `sol_lattice_card_reader.py` (documented twin): 0 comments, 32 original docstrings preserved, 0 `$`
- `build.py` (documented Event Horizon script): 7 original comments preserved, 0 new comments, 0 docstrings, 0 `$`

## Integrity Confirmation

- `/workspace/negative_test_2026-12-18/`: 0 files modified.
- Existing Google Drive files: 0 files modified, overwritten, or trashed.
