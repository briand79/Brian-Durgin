# Board Bring-Up Paper Checklist — Update 2026-12-19

Checklist only. Nothing here is executed, authorised or flashed.
Paper only, no flash (Brian, 2026-12-19), no quoting, no ordering,
no manufacturing. Each step waits for Brian's word in so many words.

## Board of record

- Radiona ULX3S, ECP5 FPGA. LPF pins fixed on paper; synthesis and
  place-and-route passed at 25 MHz in earlier packages; bitstream
  local only, never flashed.
- ST NUCLEO-H753ZI, STM32. MB1364 bench sign-off still pending:
  board revision, solder bridges and header orientation unverified
  in hand. Flash stays refused behind the MB1364 gate.
- NXP SE050 for classical hardware-born identity. Nothing checked
  generates ML-DSA-87 on-device; ML-DSA-87 runs in software until
  Brian's chip is built.
- Nitrokey operator and anchor keys. Bench count on paper: HSM 2
  times 2 plus Nitrokey 3 times 3 equals 5. Full quorum is 11 seats,
  7 required. Brian's ruling still needed: HSM 2 versus Nitrokey 3
  split for the remaining 6 quorum seats.
- WireGuard hub on the 10.99.0.0/16 record; 10.255 retired.

## Paper completeness, have versus missing

Have, on paper and tested in simulation:

- Q9 nine separate nine-state units, C9=(2/9)J9-I9, 9^9 = 387,420,489.
- SUM mod 9 entangling gate, Schmidt rank 9, entropy log2(9) bits.
- Nine-unit fault injection and QEC recovery (this package):
  distance 4, every single fault corrected, every double fault
  detected, seeded recovery rates measured.
- Pinout and fab-flow paper, LPF pin fix, gateway board audit and
  fixes, flash-fix package with flash refused.
- Eight Laws gate, quorum 7-of-11, operator-chip propose-only gate.

Missing or pending, named honestly:

- MB1364 bench sign-off: pending Brian and board-in-hand checks.
- KiCad ERC cannot run: no complete schematic exists yet, so ERC
  and DRC have never run on the adapter board. Gerbers on paper are
  not fabrication-ready.
- Nitrokey type split for the remaining 6 quorum seats: Brian ruling.
- Phase-fault correction for Q9: next paper layer, not done.
- Physical qubit design, chip fabrication, hardware-born keys, real
  nodes, deployment, independent audit: next stages, not done.

## Bring-up order when Brian says go

1. Paper gate: Nitrokey split ruled, MB1364 sign-off recorded.
2. Board-in-hand verification: ULX3S and NUCLEO MB1364 revisions,
   solder bridges, header orientation, 5 V pin positions marked
   before any ribbon. No GPIO ever sees 5 V.
3. KiCad gate: complete schematic symbols and footprints, ERC zero,
   route, DRC zero, gerbers reviewed. First ERC run happens here.
4. Power-first bench: current-limited 5 V, one board at a time,
   rails measured, SE050 enable low silent and high answering.
5. Link proofs: USART log, SPI loopback, I2C scan, ULX3S bitstream
   load only on Brian's flashing word, interlock contention watched.
6. Key ceremony: Nitrokey enrolment by Brian, SE050 objects under
   policy, private keys born on his hardware and never leaving it.
7. Gate proofs: tamper, all-stop, watchdog and power loss each drop
   the drive enable with no software help.
8. Network proof: WireGuard handshake, UDP 50255 envelopes, Sol 0
   unroutable, 256 loopback only.
9. Soak and audit: thermal soak against paper predictions, outside
   review before any deployment claim.
