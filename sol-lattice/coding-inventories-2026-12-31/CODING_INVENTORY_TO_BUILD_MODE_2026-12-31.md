# Coding Inventory to Build Mode — Galactus-255 / SOL Lattice
Date: 2026-12-31. Inventory only — no code written, nothing pushed, no PRs or branches touched.
Repo: briand79/Brian-Durgin. Live main head at inventory time: 52b8811243a2 (Merge PR #104).
Open PRs at inventory time: #105 (PWA WebSocket bridge), #106 (P1 67.29 MHz bitstream), #108 (combine #104/#105/#106). Open issues: 0.
Scope line: paper and simulation only. No flashing, no manufacturing, no hardware-born keys, no ordering.

## Already running — NOT counted below (do not double-count)
- Collision fix for PRs #104–#106: #104 merged to main (52b8811); #105 and #106 are being landed through combine PR #108 with indexes regenerated once.
- PR #107 six-item follow-through (new package, running): (1) PWA WebSocket bridge exact Origin allowlist / reject missing Origin / masked frames / payload cap / per-peer rate limit; (2) UDP gateway ChaCha20-Poly1305 tag, nonce-replay and source-IP binding verification before forwarding; (3) phone simulator Eight Laws bit 6 aligned to P1 E_PLANT_LIFE verdict 0x02; (4) LMS structural 2512-byte checks before SPI reply assembly (crypto verification stays on the operator chip); (5) Ethernet parser IHL = 5 (strict default applied, Brian's to reverse — see Rulings); (6) Ethernet-gateway envelope RTL aligned with the P1 bit-6 Law 1 refusal.
- Already resolved by later packages, so excluded: fuzz findings 1 and 2 (fixed in galactus255-hardened-v2-2026-12-30); master lattice_ip() finding F1 (fixed in galactus255-p1-cleanup-2026-12-30, P1-A); full 2512-byte LMS frame limit (ISO 7816 chaining implemented in galactus255-iso7816-chaining-2026-12-31).

## Remaining coding items, in order (10)

1. **Finish the top-level formal proof of the NODE register.**
   Source: galactus255-formal-verification-2026-12-30/README.md, "Not discharged."
   The claims that node_addr is never Sol 0 or broadcast, and that Sol 0 and Act 256 writes never change node_addr, are NOT proven: the full-chip depth-12 run did not finish, the blackbox attempt did not remove the crypto logic, and the reduced model's BMC/prove base case hit the 900 s timeout at step 4. Coding: restructure the proof (working blackbox/cutpoint strategy for the crypto, deeper or split runs) until the claims discharge or a real counterexample appears. Simulation/solver only.

2. **Promote the sol_lattice_envelope formal result from bounded to unbounded.**
   Source: galactus255-formal-verification-2026-12-30/README.md, "Bounded result."
   BMC depth 34 passed and the induction step succeeded, but the depth-40 prove base case stopped at step 34. Coding: complete the prove run so the Sol 0 source/destination and routable-only delivery properties hold unbounded, not just to depth 34.

3. **Initialize the waveform RAM for simulation so WAVE_DATA reads stop returning X.**
   Source: galactus255-fuzz-fault-suite-2026-12-30/README.md, Findings, item 3.
   Reading WAVE_DATA (0x1B) made uart_tx X for 672 cycles because the waveform RAM is uninitialized in simulation. Coding: add simulation initialization (testbench or RTL sim init) and a regression check. Stated in the report as a simulation artifact, not a safety-output fault — small, but it is the one fuzz finding with no fix package.

4. **Propagate the P1 master IP fix to every vendored copy of the master.**
   Source: galactus255-eth-udp-gateway-2026-12-30/README.md (finding F1 note) vs galactus255-p1-cleanup-2026-12-30/README.md (P1-A fix).
   P1-A corrected lattice_ip() in the master copy inside the P1 cleanup package (F1 now reports 0 nodes outside their declared /24 there). Other packages still vendor master/driver copies written against the old behaviour, and the eth-udp gateway package still documents that it drops 192.168.0.N datagrams until the master is aligned. Coding: align all vendored copies to the corrected band mapping and re-run each package's alignment tests so the whole repo agrees.

5. **Harden the local GUI bridge's CORS to an exact origin allowlist.**
   Source: galactus255-live-gui-bridge-2026-12-30/README.md (HTTP/JSON API: Access-Control-Allow-Origin: *) read against SECURITY_AUDIT_AND_HARDENING_REPORT.md recommendation 1.
   The running follow-through job hardens PR #105's PWA bridge; the separate local GUI-to-FPGA bridge still answers any origin. Coding: exact-match allowlist (localhost / Pages origin) on this bridge too, with tests. Distinct code from the running job — no overlap in files.

6. **Vendor the A149 reference rig so the skipped HIL regression test actually runs.**
   Source: galactus255-hardened-v2-2026-12-30/README.md, Verification.
   test_cdc_option_c_hil.py: 26 passed, 1 skipped — test_a149_reference_when_available skips because the original A149 hil_rig.py is not in the repository. Coding: bring the A149 reference into the repo (or reimplement its interface) so the test executes instead of skipping. Model regression only; the hardware side of A149 is a ruling/build item (see Rulings and Boundary).

7. **Make the P0 alignment end-to-end test portable, and run the macOS CI workflow for real.**
   Source: galactus255-macos-ci-2026-12-30/README.md.
   test_p0_alignment_e2e.py depends on the original development tree and a machine-specific Icarus path, so the macOS workflow substitutes portable unit checks; the workflow itself has also never run on a macOS GitHub Actions runner (local Linux runs only). Coding: remove the machine-specific paths from the e2e test so the real end-to-end suite runs in CI, then dispatch the workflow and fix what the macOS runner surfaces.

8. **Add the Gradle wrapper to the Android project.**
   Source: galactus255-android-release-signing-2026-12-31/README.md ("There is no Gradle wrapper in the repository, so CI runs gradle assembleRelease. If a wrapper is added later, the job uses ./gradlew").
   Coding: add the wrapper (gradle 8.9, matching CI) so local and CI builds use one pinned toolchain. Small. (The keystore and secrets half of that package is NOT coding — see Boundary.)

9. **Add a macOS CI build for the iOS template project.**
   Source: galactus255-native-mobile-2026-12-30/README.md, "Build status (honest)."
   The iOS Xcode project has never been compiled; building needs Xcode on macOS, which the existing macos-15 workflow pattern can supply. Coding: a workflow that compiles the template on a macOS runner and reports. Signing, TestFlight and App Store steps are NOT coding (see Boundary).

10. **Regenerate the missing uncompressed .config for the bring-up kit.**
    Source: galactus255-ecp5-bringup-kit-2026-12-31/README.md, "Bitstream copies."
    The Hardened v2 manifest names an uncompressed .config that is not present in the repository, so the kit ships only the .bit and .svf that exist. Coding: produce the .config from the packed bitstream with ecpunpack, verify the round trip, and add it to the kit with checksums and index regeneration. Software only — using the result to flash is build mode.

## Needs Brian's ruling (not guessed, not coded around)
- **A149 CDC synchronizer sign-off.** sol_ai_lattice-2026-12-20/sol-lattice/rulings/a149-cdc-synchronizer-ruling-2026-12-20/CDC_SYNCHRONIZER_RULING_OPTIONS_2026-12-20.md is still marked "DRAFT FOR BRIAN'S RULING. Nothing in the RTL has been changed." Option C was built out as the working baseline across the 2026-12-30 packages, but the formal ruling (Option A, B, or C, per input, plus the reset scheme, for built hardware) is his to sign.
- **IPv4 options / IHL = 5.** PR #107 report recommendation 5. The running follow-through job applies the strict default (require IHL = 5, reject IPv4 options); reversing it is Brian's call.
- **Merging PR #108** (and with it #105 and #106). The PRs' standing instruction is do not merge without Brian's explicit approval; the collision job prepared the path, the merge decision is his.
- **Production Android release signing.** Whether and when to generate the production keystore and save the four GitHub Actions secrets. The pipeline code is done and merged (PR #103); the key generation is Brian's, on his own machine (see Boundary).

## Build-mode boundary — named next steps that are NOT coding (out of scope)
Everything below is a next step named in the reports that stops being software:
- **Flashing:** running the bring-up kit's flash_ecp5_sram.sh / flash_ecp5_spi.sh (or the Windows .cmd) against a real ECP5-5G board with openFPGALoader — SRAM load or persistent SPI flash.
- **Live board verification:** verify_live_ecp5_board.py --mode serial against a connected board (the --mode dry-run mock path is simulation and stays in scope).
- **Physical board work:** seating the 12 V supply, FT2232H JTAG/UART hookup, fitting R34/R35 0-ohm links, the visual check of UART balls P2/P3 (marked PARTLY CONFIRMED in ecp5_evn.lpf), holding mesh_ok on J8.
- **Board-level measurements:** metastability / MTBF / board timing measurement (Option C synth report, Limitations — tool estimates only so far).
- **Keys and provisioning:** generating the production Android release keystore and saving the four Actions secrets; generating or enrolling any real operator token / smart-card keys; real (non-test) provisioning data and entropy — the cosim and virtual-board packages deliberately use public test-only provisioning and a placeholder LFSR entropy, and replacing those with real secrets is build mode, not coding.
- **Hardware LMS verification:** LMS cryptographic verification on the physical operator chip (the coding half — structural checks before SPI reply assembly — is in the running follow-through job).
- **Apple signing:** compiling for a physical iPhone, TestFlight, and App Store distribution, which require Brian's Apple Developer signing.
- **Fabrication and ordering:** any board fabrication, parts ordering, or assembly. None is authorised; Brian's standing line is paper only, no flash, and "I can't do any manufacturing."

The line, in one sentence: if it can be written, simulated, formally proven, or CI-run without touching a board, a real key, or a purchase, it is coding and is on the list above; the moment it needs silicon, a secret, or a signature, it is build mode and it stops.
