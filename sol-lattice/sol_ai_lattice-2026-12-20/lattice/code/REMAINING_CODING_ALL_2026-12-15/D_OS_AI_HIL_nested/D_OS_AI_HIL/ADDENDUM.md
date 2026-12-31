# Addendum — Task D: OS Installers, AI Adapters, Operator AI, HIL Rig — 2026-12-15

Local package only. No Drive upload, no master-file edit, no deployment, posting, or purchase. Auth, keys, and endpoints USER_SUPPLY. No network calls with credentials; no secrets; no deletions.

Inspected before building: `PLANE_BASE_OMEGA_C_REST_2026-12-15` (addendum and `sol_plane_base_omega.h` / `sol_lattice.h` gates: AI adapter advisory-only, operator proposal gate, Law 0–8 enum, Acts/Sol/loopback) and `BOTTOM_LAYERS_2026-12-15` (addendum, `lattice_core.py`, `os_integration.py`: bands, sectors, UDP 50255, zero-barrier records only, USER_SUPPLY keys). This package carries those invariants and does not change Brian's designs.

Built in `REMAINING_CODING_2026-12-15/D_OS_AI_HIL/`: hardened Linux systemd unit + dry-run installer, macOS launchd plist + dry-run installer, Windows service install/uninstall PowerShell (dry-run by default), service hardening checks, signed-update A/B slots with health-gated commit and rollback interfaces, JSON logging with redaction and per-OS rotation plans, per-vendor AI adapter clients (OpenAI, Anthropic, Google, xAI, generic HTTP) with USER_SUPPLY auth/endpoints, rate limits, sandboxing, advisory-only refusal of act/approve, operator AI proposal gate against an authenticator interface with operator physical chip final permission, and HIL rig code with soak, power-loss/tamper fault-injection simulation, timing regression and CDC regression harnesses. Eight Laws, Acts/Sol/loopback, zero-barrier observation only, no utility control throughout.

Tests: `python3 -m unittest discover -s tests -v` — 40 ran, 40 passed, 0 failed. Shell installers verified dry-run and `sh -n` clean; launchd plist parses; HIL report passes (soak 1000 iterations with power losses, 900 committed, audit chain verified; CDC model regression 66 checks). Clean Omega Python: no comments, no hash character in any `.py` file (grep-verified).

Honest status: simulation and interface structure only. No service installed, no vendor contacted, no authenticator or board attached, no key enrolled, nothing deployed. Enrollment, target-machine installation, hardware-born keys, real nodes, fabrication, CDC synchronisers on built hardware (Brian ruling given 2026-12-31: Option C approved as final — sign-off merged as PR #132, application merged as PR #133; the built hardware itself remains ahead, nothing has run on silicon), timing closure and outside audit remain ahead.

SHA-256 of package files (addendum itself excluded):

- README.md `7f7eff5b19aed05e17fe0bb94d817851a6dbfaa2b77d092404cd5b5deba6c6ff`
- ai_adapters.py `b70366ad972933b1abd757e3ea017b1f430de2625fe3a2befefb2fb9e5acf820`
- core.py `4cfceb8927a632c589f1ee6fab6b7ca2d1675633786a329a01056ef822bd53f2`
- hil_rig.py `e0652c286239991ca1b7da65ffb896cbcfc6f39809653ce9d591dc1ee6a2494c`
- installers/linux/install.sh `894ff2564c630f9d4fb695c6de6b408adac63f08b543228f3e1d45a59f9e6d22`
- installers/linux/plane-omega-prime.service `18b988208bc8632536d69a2f40133e1a37f7337e8ac012879a42ff78dca90ffd`
- installers/macos/com.planeomegaprime.node.plist `d4c8f968ce79e982d427d3db6239e53305662957de5c22d6c3849dd84c98b3a7`
- installers/macos/install.sh `fbfdafe3ca498a42c64d1f2f2e54782870b5d90cdbee7c784c6b97029c240762`
- installers/windows/install-service.ps1 `1ad4e898ec9a46bc347a3b58123d775e9e62be9a13d3985300257e401297ef4f`
- installers/windows/uninstall-service.ps1 `3423ceb6f0a93d04d82e7f76668b3201f4a63579a0856444647c80d327c72451`
- operator_ai.py `c45416532cf7ce8cc9ca82cdf6052044b95843f4df68ac9e8433e2e3ae7fad0d`
- service_installers.py `7388b1224a73f8693d344b4c50bd94ae3d669a27822d034d9a1198a001d281df`
- signed_updates.py `032e08d81995ff16294ca995333969ec670148a02afc9eb3b62f6a7a93579ad4`
- sol_logging.py `3c947cfb424bec2ee2bb2735549b57bcdc5463ba0b909f70a02591390b49f49c`
- tests/test_d_os_ai_hil.py `ccf7610462f71d027cb30cb9c1d683e712ac07714e2319ecc985de2a995eb3d3`
