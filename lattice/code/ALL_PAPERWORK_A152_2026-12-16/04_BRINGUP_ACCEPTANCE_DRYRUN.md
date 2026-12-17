# Bring-up and acceptance - dry run only, nothing ordered or flashed

Preconditions before any step: Brian reopens quoting, confirms board
ruling/finish/quantity, landed total shown, payment/address approval.
1. Inspect boards: dimensions, layer stack, silk, solder mask.
2. Unpowered checks: shorts on 3.3 V / 2.5 V rails, DNP positions
   J10 JP3 R36 R37 R38 empty, U9 variant HC TG144 verified by marking.
3. Current-limited first power; record rail voltages and idle current.
4. EVAL-AD7606SDZ link LK3 position A (3.3 V VDRIVE) both boards.
5. Volatile-first FPGA load only on Brian order; hash-verify bitstream
   SHA-256 40dccdad...fa7 (A150) before any load; smoke tests: clock,
   bridge loopback, ADC/DAC path, token SPI, contention interlock.
6. Security smoke: Sol 0 refused, 256 loopback only, quorum 6 deny /
   7 allow, tamper latch, all-stop, zeroize drill on test keys only.
7. Soak 1,000 iterations minimum, log everything, rollback plan ready.
Acceptance: all above logged PASS, no unexplained current/heat,
ledger verifies, replay refused. Any FAIL stops; no deployment.
