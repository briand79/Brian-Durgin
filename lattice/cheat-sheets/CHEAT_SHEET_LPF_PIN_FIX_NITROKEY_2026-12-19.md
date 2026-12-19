# CHEAT SHEET — LPF PIN FIX + NITROKEY COUNT
Brian Durgin · 2026-12-19 · Paper/simulation only

9 bad CABGA381 pins FIXED: F15→C11 G15→A11 H15→B10 J15→C10 K15→A7 L15→C7 M15→A6 N15→B6 P15→A5
39 sites · 0 duplicates · clock G2 25 MHz · LVCMOS33
PnR PASS · fmax 156.13 MHz @ 25 MHz · violations 0 · no unconstrained IO
Sim PASS · lint 2 named waivers · flash REFUSED (MB1364)
Nitrokey bench: HSM 2 x2 + Nitrokey 3 x3 = 5 · full quorum 11 seats, 7 required
Remaining 6 seats split: Brian ruling pending · nothing ordered
Fabrication / hardware keys / real nodes / audit next · SOC 2 not compliant
