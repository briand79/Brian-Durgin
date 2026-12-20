# SOL Lattice / board — industry-standard delegated rulings — 2026-12-19

Delegated by Brian 19:49 CST: "Go ahead and rule whatever is the industry standards." Muse ruled each on standard industry practice; every line overturnable by Brian with one word. Paper only; nothing ordered, flashed, fabricated, or deployed.

1. CDC approach: SHARED single clock stays (as designed, no internal crossings). Asynchronous external inputs — ADC/DAC busy and pwr_ok in u9_bridge — get two-flop synchronizers. Async FIFOs only where a genuine second clock domain is introduced later. (Industry standard: synchronize single-bit async inputs with two-flop synchronizers; FIFO/handshake only for true multi-bit domain crossings.)

2. Law 2 reset split: SPLIT resets. Operator reset clears transient operational state only. Sticky Law 0/1 faults, the ALL_STOP latch, and zeroize state clear only on a steward-quorum (7-of-11) reset. (Extends Brian's 2026-12-13 ruling that Law 0/1 faults are sticky until reset; industry standard tiered reset with privileged safety reset.)

3. Act 254/255 overlay: Acts 254 and 255 are carried as /32 host overlays on the band subnets; per-band gateway .254 addressing from the A153 ruling is unchanged (Science Act 254 owns 10.246.0.254, Science gateway 10.246.0.1, other bands keep .254); the overlay fails closed. (Industry standard: /32 host routes for special singleton endpoints.)

4. Board finish: ENIG. (Industry standard finish for fine-pitch BGA work such as the CABGA381 sites; was the standing recommendation in the board record.)

Effect: CDC coding, Law 2 reset-split coding, and Act 254/255 overlay coding are unblocked as paper/simulation work, to start on Brian's order. Board finish is a paper record only — manufacturing stays closed, MB1364 gate stands.
