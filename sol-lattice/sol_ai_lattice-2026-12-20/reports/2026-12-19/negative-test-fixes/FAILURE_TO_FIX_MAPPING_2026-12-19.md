# Negative Test Failure-to-Fix Mapping (2026-12-19)

Scope: Minimal validation fixes for all 58 failures (9 BROKE, 49 FAILED_TO_REJECT) surfaced by the 2026-12-18 hostile-input / negative test run across 11 files, plus the 2 `None`-attestation `TypeError` cases flagged in the Muse comparison audit (60 total items fixed).

All edits were performed strictly on fresh copies in `/workspace/negative_test_fixes_2026-12-19/`. No files in `/workspace/negative_test_2026-12-18/`, no other workspace files, and no existing Google Drive files were modified.

## Summary by File

| File | Original Failures | Extra Note Fixed | Status After Fix | Omega-Clean Check |
|---|---:|---:|---|---|
| `sol_lattice_card_reader.py` | 2 BROKE | 1 (`None` TypeError) | All 3 fixed (returns `False`) | Documented (0 comments, 32 docstrings, 0 `$`) |
| `sol_lattice_card_reader_omega.py` | 2 BROKE | 1 (`None` TypeError) | All 3 fixed (returns `False`) | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `emv_lattice_sim.py` | 1 BROKE, 13 FAILED_TO_REJECT | — | All 14 fixed | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `SOL_LATTICE_MASTER.py` | 14 FAILED_TO_REJECT | — | All 14 fixed | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `sol_lattice_xrpl_bind.py` | 1 FAILED_TO_REJECT | — | Fixed | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `planetary_hold_timer.py` | 11 FAILED_TO_REJECT | — | All 11 fixed | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `zero_barrier_humans_v3.py` | 1 FAILED_TO_REJECT | — | Fixed | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `markets_sector.py` | 1 FAILED_TO_REJECT | — | Fixed | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `banking_sector.py` | 1 FAILED_TO_REJECT | — | Fixed | Omega-clean (0 comments, 0 docstrings, 0 `$`) |
| `build.py` (Event Horizon) | 4 BROKE, 5 FAILED_TO_REJECT | — | All 9 fixed | Original style preserved (7 comments, 0 docstrings, 0 `$`) |
| `sol_plane_base_omega.c` | 2 FAILED_TO_REJECT | — | Both fixed | Omega-clean C (0 `//`, 0 `/*`, 0 `$`) |

## Detailed Failure-to-Fix Mapping

### 1. `sol_lattice_card_reader.py` & `sol_lattice_card_reader_omega.py`
- **Failures (4 BROKE + 2 Muse-comparison notes):**
  - `verify_card_attestation` with corrupted digest dict -> unhandled `KeyError: 'digest_sha256'` (both modules)
  - `verify_card_attestation` with empty dict `{}` -> unhandled `KeyError: 'digest'` (both modules)
  - `verify_card_attestation(None)` -> unhandled `TypeError: 'NoneType' object is not subscriptable` (both modules; previously counted as held up in the negative run)
- **Root cause:** Direct dictionary subscripting (`att['digest']`, `att['digest_sha256']`, `att['identity']['mldsa87_pk']`, `att['signature']['mldsa87']`) without validating dict types, required keys, or hex strings.
- **Minimal fix:** Guard `verify_card_attestation` to check `isinstance(att, dict)`, presence and types of `digest`, `digest_sha256`, `identity.mldsa87_pk`, and `signature.mldsa87`, and wrap hashing/hex-decoding/verification in `except (TypeError, ValueError, KeyError): return False`. All three invalid inputs now cleanly return `False`.

### 2. `emv_lattice_sim.py`
- **Failures (1 BROKE, 13 FAILED_TO_REJECT):**
  - `parse`: indefinite length `0x80`, length overflow `0x84 FFFFFFFF`, truncated length `0x82 0x01`, truncated value (declares 16B, gives 5B), and 5,000-byte `0x9F` nested TLV bomb (unhandled `IndexError`).
  - `tlv`: 65,000-byte oversized `9F10` TLV payload silently encoded.
  - `lattice_digest`: accepted null bytes / control characters, `NaN`/`Inf`, `None`, and empty dict `{}`.
  - `bcd_amount`: accepted `bool True` (since `bool` subclasses `int` in Python).
  - `gate`: allowed negative ATC (`-1 > -2`), `bool` ATC (`True > False`), and non-string truthy `harm=True`.
- **Root cause:** Missing BER-TLV bounds/length-form checks in `parse` and max-size validation in `tlv`; `json.dumps` defaulted to `allow_nan=True` with no dict/control-char checks in `lattice_digest`; missing `bool` rejection in `bcd_amount` and `gate`; `gate` only checked `harm in ("earth","plant")` instead of any truthy harm flag.
- **Minimal fix:**
  - `tlv`: validate non-empty `bytes` tag, `bytes` value, and cap length at 255 bytes (rejects 65,000B oversized `9F10` payloads while preserving the module's own `main()` check `tlv_long_length` which encodes 200 bytes under tag `9F10` to test `0x81` length encoding; note that EMV Book 3 caps production tag `9F10` at 32 bytes).
  - `parse`: validate `bytes` input, tag length `<= 4` bytes, reject `n == 0` (indefinite `0x80`) and `n > 2`, and verify `i + n <= len(data)` and `i + length <= len(data)` before slicing.
  - `bcd_amount`: reject `bool`, non-`int`, negative values, and values `> 999999999999`.
  - `lattice_digest`: require non-empty `dict` with non-empty printable string keys, reject control characters (`ord(ch) < 32`) in keys/string values, and pass `allow_nan=False` to `json.dumps`.
  - `gate`: reject any truthy `harm`, reject `bool` or non-`int` `votes`/`atc`/`last_atc`, and require `atc >= 0`, `last_atc >= 0`, and `atc > last_atc`.

### 3. `SOL_LATTICE_MASTER.py`
- **Failures (14 FAILED_TO_REJECT):**
  - `lattice_ip`: accepted `float 1.5`, `bool True`, `bool False`.
  - `band_of`: accepted `float 1.5`, `bool True`.
  - `schwarzschild_radius_m`: accepted `mass=0`, `mass=NaN`, `mass=Inf`.
  - `quantum9_master_state`: accepted `omega_sr=0.0`, `omega_sr=-4*pi`, `omega_sr=1.0`, `gamma_sync=NaN`, `gamma_sync=-0.05`, `psi_ccore_hz=NaN`.
- **Root cause:** `band_of`/`lattice_ip` lacked `isinstance(..., int)` + `not isinstance(..., bool)` checks; `schwarzschild_radius_m` only checked `mass_kg < 0.0`; `quantum9_master_state` did not enforce finite scalar/vector inputs, `gamma_sync >= 0.0`, or exact `omega_sr == 4*pi sr`.
- **Minimal fix:**
  - `band_of` and `lattice_ip`: reject `bool` and non-`int` addresses with `ValueError`.
  - `schwarzschild_radius_m`: require finite non-`bool` numeric `mass_kg > 0.0`.
  - `quantum9_master_state`: validate all scalar and vector parameters are finite non-`bool` numbers, require `mass_kg >= 0.0` (using `r_s = 0.0` in the flat-space `mass_kg == 0.0` limit to preserve all existing regression tests), require `gamma_sync >= 0.0`, and require `abs(omega_sr - 4.0 * math.pi) <= 1e-9`.

### 4. `sol_lattice_xrpl_bind.py`
- **Failure (1 FAILED_TO_REJECT):** `tx_signing_hash({})` silently hashed an empty dict.
- **Root cause:** No check that `tx` is a non-empty transaction dict containing `TransactionType` and `Account`.
- **Minimal fix:** Raise `BindError` when `tx` is not a non-empty dict or lacks `TransactionType` or `Account`.

### 5. `planetary_hold_timer.py`
- **Failures (11 FAILED_TO_REJECT):** `prev_calm_ticks=-100`, `trip_limit=0/reset_limit=0`, `trip_limit=-1.0/reset_limit=5.0`, `trip_limit=NaN`, `max_step=0.0`, `max_step=-1.0`, `spike_mult=0.0`, `spike_mult=NaN`, `cascade_boost=Inf`, `cascade_boost=NaN`, `p2w_gain=-1e9`.
- **Root cause:** Config parameters were used directly without finiteness, sign, type, or ordering checks.
- **Minimal fix:** Added `_check_num` helper and validated `prev_calm_ticks` (non-negative non-`bool` `int`), `trip_limit > 0`, `reset_limit > 0`, `trip_limit >= reset_limit`, `max_step > 0`, `spike_mult > 0`, and all gains / `cascade_boost` finite and `>= 0.0`, raising `ValueError` on invalid config.

### 6. `zero_barrier_humans_v3.py`, `markets_sector.py`, `banking_sector.py`
- **Failures (3 FAILED_TO_REJECT):** `zero_barrier_burden` leaked `NaN`/`Inf` on `alert_limit=NaN, cascade_boost=Inf`; `markets_sector` leaked `NaN` on `cascade_boost=NaN`; `banking_sector` leaked `Inf`/`NaN` on `cascade_boost=Inf`.
- **Root cause:** Configuration float parameters were not checked for finiteness or valid sign.
- **Minimal fix:** Added `_check_cfg` helper in each module validating that limits/steps/multipliers are finite and `> 0.0` (with `trip_limit >= reset_limit` where applicable) and gains/`cascade_boost` are finite and `>= 0.0`, raising `ValueError` on invalid config.

### 7. `build.py` (Event Horizon)
- **Failures (4 BROKE, 5 FAILED_TO_REJECT):** `cas(0)` (`ZeroDivisionError`), `cas(-10)`, `cas(NaN)`; `short(0)` (`ZeroDivisionError`), `short(NaN)`; `rad_area(T=0)` and `rad_area(eps=0)` (`ZeroDivisionError`), `rad_area(P=-100)`, `rad_area(T=-500)`.
- **Root cause:** Unvalidated division and logarithm arguments.
- **Minimal fix:** Added inline finite/range validation raising `ValueError` in `cas` (`d > 0`), `short` (`r != 0`), and `rad_area` (`P >= 0`, `T > 0`, `0 < eps <= 1`), preserving single-line definitions and existing physics outputs.

### 8. `sol_plane_base_omega.c`
- **Failures (2 FAILED_TO_REJECT):** `sol_q9_diffusion_simulation` returned `SOL_OK` and propagated `NaN` and `+Inf/-Inf` through Q9 diffusion.
- **Root cause:** Missing `isfinite()` validation on `state[0..8]` and intermediate sums.
- **Minimal fix:** Added `#include <math.h>` and checked `if(!isfinite(state[i])) return SOL_ERR_ARG;` before summing, plus `if(!isfinite(sum)) return SOL_ERR_ARG;` and `if(!isfinite(out[i])) return SOL_ERR_ARG;` before writing back to `state`.

## Unfixed / Out-of-Scope Gaps

1. **Art Energy formula (`I·ω·Ω = M·g·d`):** Referenced only as specification text in Event Horizon docs and `build.py` line 114; no executable solver exists on Google Drive to test or patch.
2. **C++ headers (`*.hpp` in Zero Barrier A125):** `g++` / `clang++` is not installed on this box, so C++ compilation and C++ parity checks could not be executed. Their Python parity modules were fixed and verified.
3. **Verilog / RTL (`*.v`):** `iverilog` / `verilator` is not installed on this box, so RTL simulation was not run.
4. **PQC ML-DSA-87 Python tests:** System Python 3.13.5 does not have `pqcrypto` / `liboqs-python` installed (the referenced `/workspace/sol_lattice_pqc/venv/bin/python` venv is not present on this box), so the 2 ML-DSA-87 tests in `test_sol_lattice_card_reader.py` skipped and `BP17`/`BP19` in `SOL_LATTICE_MASTER.py` matched original baseline (38/40).
5. **Minor harness note on `test_cbase_adversarial.c` line 89:** The C-Base adversarial test checks `st != SOL_OK && !has_nan` on the caller's untouched `nan_state` buffer after `sol_q9_diffusion_simulation` returns `SOL_ERR_ARG`. Leaving the caller's buffer untouched on error is standard C behavior; `sol_q9_diffusion_simulation` properly returns `SOL_ERR_ARG` ("Rejected NaN state") and does not propagate NaN.
