# Rank 4 RTL Formal Verification — Plane Omega Prime

Brian Durgin designs, laws, architecture and rulings; code written under his orders, open source under his name.

Full real implementations only. No simple or placeholder commands, no stubs, no do-all wrappers. Every module below carries its actual logic, and `run_rank4.py` audits the code files for banned incomplete-work markers, comments, hashes and dollar signs outside the testbench exception noted below.

## Run

`python3 run_rank4.py`

Exit code 0 means every check passed. Exact counts land in `results.json`; tool logs land in `build/`.

## Modules

- `rtl/eight_laws_gate_fixed.v` — Eight Laws gate. Evaluation order 0, 1, 2, 4, 5, 6, 7, 8, 3, so Law 3 self-preservation is last and never overrides Laws 0, 1 or 2. `effects_auth` is required before any law is evaluated. Law 2 also requires `sig_ok`. Law 5 adaptation violation blocks in order. Law 7 requires a valid hash, or a patch with quorum, passing tests, not-weaker and Congress authorisation together. Act 0 and acts above 255 are never routable. Critical actions require quorum. `final_denied` latches on trip request or an evaluated Law 0 violation, trip wins over clear, and it clears only when clear request, quorum, test pass and Congress authorisation are all present in the same cycle. The latch has no reset input, so a reset cannot clear it.
- `rtl/quorum_anti_capture.v` — 7-of-11 quorum with anti-capture blocs (0-2, 3-5, 6-8, 9-10), per-bloc cap 2, span at least 3 blocs, total at least 7, plus complemented votes and even parity encoding that fails closed on tamper. Exactly 162 of 2048 vote vectors pass.
- `rtl/q9_parity_core.v` — Quantum Nine Prime parity arithmetic for q0 to q8. C9 = (2/9)J9 − I9 is carried exactly as integer `c9_x9 = 2*J9 − 9*I9`, scaled by 9, so there is no divider and no rounding. Inputs outside the guard bound produce zero outputs and `valid = 0`, fail closed. Simulation only: this is arithmetic, not a physical quantum chip, and no quantum hardware is claimed.
- `rtl/cdc_sync.v` — two-flop level synchroniser, 8-bit bus variant, toggle pulse synchroniser, and asynchronous-assert synchronous-deassert reset synchroniser.
- `rtl/plane_omega_top.v` — integration top wiring reset sync, all-stop CDC, quorum, gate and Q9 core together.
- `formal/formal_properties.v` — assertion harness proved with Yosys SAT (`sat -verify -prove-asserts -seq 6 -set-init-zero`): allow implies authenticated effects, signature, routable act, no all-stop, no final_denied, no law violation, Law 7 satisfied and quorum for critical actions; quorum implies encoding, caps, span and threshold; Law 3, 5 and 7 blockers only fire in correct order; Q9 outputs match the exact scaled formula or fail closed; final_denied only falls after an authorised clear with no trip, and a trip always latches. sby is not installed on this machine, so bounded Yosys SAT plus exhaustive simulation is the formal route used, stated plainly.
- `gen_q9_vectors.py` — generates Q9 parity vectors from exact Python `Fraction` arithmetic: scalar grid, guard edges, basis states, and seeded random q0-q8 vectors. The testbench checks RTL against those vectors value for value.
- `tb/` — exhaustive and directed testbenches: all 2048 quorum vectors plus 4096 encoding-tamper vectors, all 512 law-violation sets across effects authorisation, signature, Law 7 hash, critical and quorum, Law 7 patch combinations, act and all-stop denials, every final_denied clear combination with and without trip, Q9 parity vectors, CDC latency, reset assert and deassert timing, pulse synchronisation, and top integration.

## Clean code

RTL and formal files contain no comments, no hashes and no dollar signs. Python files contain no comments, docstrings, prints or hashes. Testbenches are the one unavoidable exception: Verilog testbenches need delay operators for timing and system tasks to open result files, write counts and return an exit status, so `tb/*.v` uses those for timing and reporting only. No design logic lives in those calls.

## Honest limits

Local simulation and bounded formal proof only, depth 6 cycles for the sequential assertions, exhaustive combinational simulation for quorum and law combinations. No fabrication, no flashing, no board, no physical chip, no real nodes or keys, no deployment, no certification. `final_denied` power-on value uses FPGA-style initialisation; an ASIC version needs a separate always-on latch design. CDC metastability cannot be proved by RTL simulation; synchroniser placement and timing constraints are board work not done here. Congress authorisation for Law 7 has not been obtained; it is an input that defaults to whoever drives the top level, and the gate denies Law 7 without it. Quantum Nine Prime remains software, formulas and tests held and complete, fabrication next.
