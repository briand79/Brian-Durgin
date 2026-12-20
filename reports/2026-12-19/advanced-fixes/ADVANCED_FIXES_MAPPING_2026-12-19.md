# Advanced Test & Driver Hostile Test Fixes — Failure-to-Fix Mapping (2026-12-19)

**Date:** Saturday, December 19, 2026 (America/Chicago, UTC-6)  
**Scope:** Fresh copies only in `/workspace/advanced_fixes_2026-12-19/fixed_files/`. Zero existing local files or Google Drive files were modified.  
**Omega-Cleanliness:** Every fixed file verified at **0 comments, 0 docstrings, 0 `$` characters**, preserving exact Omega constants (`Ω = 4π sr`, `Ψ₀ = 1000 Hz`, `γ_sync = 0.05`, `τ_sync = 20 s`, `ℓ₀ = 1 m`).

---

## 1. `sol_lattice_xrpl_bind.py` (Sol Lattice XRPL Binding)

| Failure ID / Source | Root Cause | Minimal Omega-Clean Fix |
|---|---|---|
| `xrpl_eight_laws_gate_schema_mismatch` (Critical) | `eight_laws_gate()` unconditionally passed `harms_plant_life` to `MASTER.DeclaredEffects(...)`, crashing with `TypeError` when paired with older `SOL_LATTICE_MASTER.py` copies lacking that field. | Inspected `MASTER.DeclaredEffects.__dataclass_fields__`; passes `harms_plant_life=bool(...)` when supported and enforces Law 1 plant-life denial directly when paired with legacy `DeclaredEffects`. Coerces truthy inputs with `bool()`. |
| `xrpl_nan_inf_in_tx` (High) | `canonical()` called `json.dumps(...)` without `allow_nan=False`, and `tx_signing_hash()` did not reject non-finite floats in `Amount` or nested structures. | Added recursive `_check_finite(obj)` rejecting any non-finite `float` (`NaN`, `Inf`, `-Inf`) with `BindError`, enforced `allow_nan=False` in `canonical()`, and validated non-empty `str` `TransactionType` / `Account` and finite payload in `tx_signing_hash()`. |

---

## 2. Omega C-Base (`sol_os_net_zero_barrier.h`, `sol_os_net_zero_barrier.c`, `sol_plane_base_omega.c`, `sol_bottom_layers.c`)

| Failure ID / Source | Root Cause | Minimal Omega-Clean Fix |
|---|---|---|
| `cbase_os_nonce_replay` & missing tag check (High) | `sol_os_dispatch_simulation()` never verified `env->simulation_tag`, never checked `env->source_act` / `sol_law_gate`, and never checked nonce replay on the receiver/dispatch side. | Added `dispatched[SOL_MAX_NONCES]` / `dispatched_count` to `sol_os_t` (`sol_os_net_zero_barrier.h`). In `sol_os_dispatch_simulation()`, validated non-null payload & port `50255`, checked `sol_require_addressable(env->source_act)` and `sol_law_gate(env->law, env->destination_act)`, verified `env->simulation_tag` against `sol_sim_digest64` (returning `SOL_ERR_DIGEST` on mismatch), rejected duplicate dispatched nonces with `SOL_ERR_REPLAY`, enforced `SOL_MAX_NONCES` capacity (`SOL_ERR_CAPACITY`), and recorded newly dispatched nonces without breaking valid `make` -> `dispatch` sequences. |
| `cbase_calm_ticks_wraparound` | `sol_barrier_tick()` incremented `unsigned long calm_ticks` past `ULONG_MAX`, wrapping silently to `0`. | Added `<limits.h>` and saturated `if (base->calm_ticks < ULONG_MAX) base->calm_ticks++;` in `sol_plane_base_omega.c`. |
| `cbase_watchdog_ticks_wraparound` | `sol_firmware_tick()` incremented `unsigned long watchdog_ticks` past `ULONG_MAX`, wrapping silently to `0`. | Added `<limits.h>` and saturated `if (fw->watchdog_ticks < ULONG_MAX) fw->watchdog_ticks++;` in `sol_bottom_layers.c`. |

---

## 3. `SOL_LATTICE_MASTER.py` (Quantum 9 / The Plane Master)

| Failure ID / Source | Root Cause | Minimal Omega-Clean Fix |
|---|---|---|
| `q9_master_scale_1e300` | `quantum9_master_state()` squared unscaled `q9_raw` components and allowed non-finite `integral_term + lambda_sync` to normalize as `inf / inf = nan`. | Checked `math.isfinite(val)` on each component (raising `ValueError` on IEEE 754 overflow) and normalized by dividing by `max_abs = max(abs(v))` before squaring/summing so large finite vectors (e.g., `1e200`) normalize cleanly to unit norm with zero overflow. |
| `q9_master_huge_neg_dt_drift` | `math.exp(-dt_drift_s / tau_sync_s)` raised an unhandled `OverflowError` on `dt_drift_s = -1e6`. | Validated `dt_drift_s >= 0.0` (elapsed drift time is non-negative), raising a clean `ValueError` and guaranteeing `exp(-dt_drift_s / tau_sync_s) ∈ (0, 1]`. |

---

## 4. `emv_lattice_sim.py` (EMV Sol Lattice Simulator)

| Failure ID / Source | Root Cause | Minimal Omega-Clean Fix |
|---|---|---|
| `emv_gate_atc_over_16bit` | `gate()` checked `atc >= 0` and `atc > last_atc` but did not enforce the 16-bit EMV tag `9F36` ceiling (`0xFFFF`), accepting `atc = 65536`. | Enforced `0 <= atc <= 0xFFFF` and `0 <= last_atc <= 0xFFFF` in `gate()`, returning `False` for any out-of-range ATC. |

---

## 5. Host Drivers (`galactus255_host_driver.py` & `sol_lattice_host_driver.py`)

### `galactus255_host_driver.py` — 49 Failed-to-Reject + 9 Broke -> **139/139 Held Up, 0 Broke**
- Added strict validators `_req_int` (rejects `bool`, non-`int`, out-of-range), `_req_bytes` (requires `bytes`/`bytearray`), `_req_timeout` (rejects `bool`, `NaN`, `Inf`, `<= 0`), and `_read_u32` (validates transport register responses in `0..0xFFFFFFFF`, raising `GalactusProtocolError`).
- Hardened `SerialTransport.__init__` (non-empty `str` port, valid baudrate, finite positive timeout), `write_reg` / `read_reg` (`addr` in `0..0xFF`, `value` in `0..0xFFFFFFFF`).
- Hardened `load_cram` (bounds `0..8191`, non-empty bytes, `offset + len <= 8192`) and `read_cram` (`offset` in `0x060..8191`, `length` in `0..8192-offset`, eliminating `1e9` hang).
- Hardened `verify_identity` (via `_read_u32`), `_wait_crypto_done` (finite positive timeout, eliminating `Inf` hang), `provision_and_seal` (strict bytes + non-empty sig `<= 6144`), `run_op_auth` (`op_cmd` in `0..0xFFFF`, `sig_len` in `1..6144`), `open_quorum_round` (`purpose` in `1..3`, `task_id`/`effects` in `0..0xFF`), `verify_quorum_votes` (non-empty `dict`, `member_id` in `1..11`, non-empty bytes sig `<= 6144`), `op_cmd_task_approve` (`task_id` in `0..0xFF`), and `submit_gated_task` (exact bit-width bounds on all args + `bool` critical + `op_sig_len` in `1..6144`).

### `sol_lattice_host_driver.py` — 26 Failed-to-Reject + 3 Broke -> **61/61 Held Up, 0 Broke**
- Added strict validators `_req_int`, `_req_bytes`, `_req_timeout`, and `_read_u32`.
- Hardened `SerialTransport.__init__`, `write_reg`, `read_reg` against invalid port/timeout/addr/value.
- Hardened `verify_identity` to validate `REG_STATUS` via `_read_u32` and reject invalid version (`0` or `0xFFFF`) and garbage reserved status bits (`flags & 0xFFF0 != 0`).
- Hardened `load_cram` to enforce `0..8191` offset, bytes payload, `base_offset + padded_len <= 8192`, and reject writes crossing the `0x360` keystore boundary.
- Hardened `_wait_crypto_done` (finite positive timeout, eliminating `Inf` hang) and `run_op_auth` (`op_cmd` in `1..0xFF`, `sig_len` in `1..6144`).

---

## 6. STM32 Board Driver (`bsp_clean_omega.c` & `bsp.c`) — 27 Hostile + 3 Advanced -> **90/90 Hostile + 21/21 Advanced**

- `bsp_clock_init`: rejects null pointer, any zero clock, `sysclk_hz > 480 MHz`, `ahb_hz > sysclk_hz`, `apb1_hz > ahb_hz`, `apb2_hz > ahb_hz`; copies to `*got` only after validation passes.
- `bsp_systick_init`: enforces `1..1_000_000 Hz`.
- `bsp_irq_enable` / `bsp_irq_disable`: enforces Cortex-M NVIC range `irqn ∈ 0..239`, `prio ∈ 0..15`.
- `bsp_dma_start` / `bsp_dma_stop`: enforces `stream ∈ 0..15`, `channel ∈ 0..15`, `direction ∈ 0..2`, `circular ∈ {0, 1}`, `len ∈ 1..65535`.
- `bsp_uart_*`: enforces `port ∈ 0..7`, `baud ∈ 1..12_000_000`.
- `bsp_i2c_*`: enforces `bus ∈ 0..3`, `hz ∈ 1..1_000_000`, and 7-bit address `addr7 <= 0x7F`.
- `bsp_spi_*`: enforces `bus ∈ 0..5`, `hz ∈ 1..100_000_000`, `mode ∈ 0..3`.
- `bsp_gpio_*`: enforces `port ∈ 0..10`, `pin ∈ 0..15`, `pull ∈ 0..2`, `level ∈ {0, 1}`.
- `bsp_adc_read` / `bsp_dac_write`: enforces `ch ∈ 0..19` (ADC) and `ch ∈ 0..1` (DAC).
- `se050_apdu`: enforces `apdu_len ∈ 4..65544` and validates ISO 7816-4 short and extended `Lc` payload length consistency.
- `bsp_eth_init` / `bsp_eth_send`: rejects multicast/broadcast MAC (`mac[0] & 0x01`), preserves all-zero MAC -> `BSP_ERR_USER_SUPPLY`, and enforces Ethernet frame length `64..1518` bytes.
- `bsp_watchdog_init`: enforces `timeout_ms ∈ 1..32768` ms.

---

## 7. Hardware & Environment Items Not Patchable in Software Alone

1. **FPGA Trust-Anchor Key (`rtl/g255_anchor_pk.vh`):** Still contains a hardcoded **TEST KEY**. A real production key must never be fabricated; Brian must supply the real Sol 0 trust-anchor HSS public key before bitstream generation.
2. **Adapter Card Rev 2 PCB (KiCad):** Has 179 placed footprints with **0 copper tracks/vias and 212 unrouted nets**. Requires physical copper trace routing, DRC, and Gerber export in KiCad before fabrication.
3. **Box Environment Notes:** `pqcrypto` / `liboqs.so`, `iverilog`/`verilator`/`yosys`, `kicad-cli`, and `g++` are not installed on this Linux box, so ML-DSA-87 Python self-tests and live RTL/KiCad CLI builds require those packages on the build machine.
