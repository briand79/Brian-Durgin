Plane Omega Prime integrated local simulator
Brian Durgin design, code written by Muse under his orders
Date 2026-12-18
Paper and simulation only

Run the full simulator and negative sweep:
python3 run_simulator.py

Run the unit tests:
python3 -m unittest -v test_simulator.py

Files:
plane_omega_sim.py is the library. It contains the SOL Lattice acts and
simulation addresses, the Eight Laws Rev B gate, the 7-of-11 anti-capture
quorum, the hash ledger, the simulation envelope, Galactus propose-only,
Quantum Nine Prime advisory math, the Plane Base Omega update gate, and
the end-to-end run_order pipeline.
run_simulator.py runs the positive scenarios and the systematic negative
sweep, checks for duplicate case ids, writes results.json, prints a
summary, and exits nonzero on any failure.
test_simulator.py is the unittest suite.
results.json is written by run_simulator.py with every case and outcome.

Design carried in the simulator:
Act 0 is Sol and is not routable. Acts 1 to 15 Command, 16 to 95
Monitoring, 96 to 165 Intervention, 166 to 215 Restoration, 216 to 245
Protection, and 246 to 255 Science. Act 256 is loopback. Simulation
addresses are 10.255.act.1 for acts 1 to 255 and 127.0.0.1 for loopback.
Command, Intervention, and Protection acts are treated as critical in
this simulator, and any envelope marked critical is also critical.
Critical orders need the quorum.

Eight Laws Rev B order in the gate is Law 0 Earth and humans, Law 1 plant
life animals and environment, Law 2 signature and obedience, Law 4 Plane
integrity, Law 5 adaptation, Law 6 transparency, Law 7 Congress
succession, Law 8 route 8 to 255 to 256 to 0, and Law 3 self preservation
last, below Laws 0 to 2. Authenticated effects are required before any
effect is trusted. A Law 0 harm trips the final_denied latch. The latch
and all-stop survive reset and clear only with quorum plus test plus
Congress authorisation.

Quorum is 7 of 11 with anti-capture blocs of sizes 3, 3, 3, and 2, a
per-bloc cap of 2, and a span of at least 3 blocs. That rule passes
162 of 2048 vote vectors, and the runner recomputes it exhaustively.

The envelope carries ML-DSA-87 and AES-256-GCM as labels and checks them
exactly. The actual authentication in this local simulator is
HMAC-SHA256, labeled simulation everywhere. No real signing key is used,
signing with USER_SUPPLY is refused, and no AES encryption is performed
by this simulator. Replay by nonce and order id, expiry by TTL, future
envelopes, tampering, wrong keys, and malformed fields all fail closed.

Denied and unsigned orders consume no ledger. Allowed orders append to a
SHA-256 hash-chained ledger with duplicate, capacity, and rate holds.
Galactus proposes only and cannot execute, approve, or sign. A Galactus
proposal still has to pass the envelope, quorum, Eight Laws, Q9, and
ledger gates through run_order.

Quantum Nine Prime uses C9 equals (2/9)J9 minus I9 over q0 to q8, with
normalised finite states, Moore directions, and coupling guards for
non-finite inputs, non-positive radius or tau, and negative rs or dt.
Q9 is advisory only in the pipeline and an invalid Q9 state holds the
order. There is no physical chip in this simulator.

Plane Base Omega updates need the 7-of-11 anti-capture quorum plus a
passing test, a higher version, and a changed hash. The simulator
records an accepted update in the ledger before applying it, so a full
or rate-limited ledger holds the update unapplied.

Honest limits:
Effects authentication is a caller assertion in simulation. Sensing
truth is hardware and deployment work, and the oracle problem remains.
Fabrication, real nodes, hardware-born keys, deployment, certification,
and independent audit are next, not done. Quantum simulation only.
