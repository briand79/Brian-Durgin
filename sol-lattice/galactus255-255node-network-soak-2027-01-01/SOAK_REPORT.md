# Galactus-255 255-Node Network Soak Report

Design by Brian Joseph Durgin.

Date: 2027-01-01. Simulation only. Live loopback UDP sockets for all 255 nodes. No physical FPGA board was flashed.

## Totals

- Scenarios passed: 12 / 12
- Boot mesh: PASS
- Nodes bound: 255
- Frames transmitted: 2412
- Frames received: 2412
- Frames authenticated: 2410
- Frames refused: 1553
- Partition drops: 8
- Wall seconds: 0.123689
- Frame latency us min/median/mean/max: 4.624 / 5.314 / 6.851 / 75.452
- Test-only key: TEST-ONLY deterministic soak key, not a production secret

## Six IP bands

- command: 15 nodes, 192.168.8.1 .. 192.168.8.15
- monitoring: 80 nodes, 192.168.16.16 .. 192.168.16.95
- intervention: 70 nodes, 192.168.96.96 .. 192.168.96.165
- restoration: 50 nodes, 10.168.0.166 .. 10.168.0.215
- protection: 30 nodes, 10.216.0.216 .. 10.216.0.245
- science: 10 nodes, 10.246.0.246 .. 10.246.0.255

## Scenarios

- [PASS] 0 boot 255-node ring hub and six-band mesh expected PASS observed PASS frames 539 seconds 0.03318
- [PASS] 1 Nominal 11/11 and 7/11 consensus across 3/3/3/2 blocs expected PASS observed PASS frames 18 seconds 0.000914
- [PASS] 2 Single-bloc drop 8/11 and 9/11 still reaches 7-of-11 quorum expected PASS observed PASS frames 17 seconds 0.000867
- [PASS] 3 Dual-bloc drop leaving 6/11 below quorum expected REFUSED observed REFUSED frames 6 seconds 0.000304
- [PASS] 4 Spoofed Sol 0 datagrams plaintext and AEAD expected REFUSED 0x15 observed REFUSED 0x15 frames 2 seconds 7.5e-05
- [PASS] 5 Spoofed source-IP wrong-band Sol .0 stolen src and attacker socket expected REFUSED 0x15 observed REFUSED 0x15 frames 5 seconds 0.000287
- [PASS] 6 Nonce replay storm rejection then fresh nonce accepted expected REFUSED observed REFUSED frames 1026 seconds 0.045377
- [PASS] 7 Tampered ChaCha20-Poly1305 tag expected REFUSED observed REFUSED frames 1 seconds 0.00013
- [PASS] 8 Law 0 and Law 1 plant-life bit 6 refusal propagation across 255 nodes expected FINAL LATCHED DENIAL 0x02 / 0x1D observed FINAL LATCHED DENIAL 0x02 / 0x1D frames 523 seconds 0.025345
- [PASS] 9 Node 255 Science to Node 250 telemetry expected PASS observed PASS frames 1 seconds 6.7e-05
- [PASS] 10 Split-brain partition isolates 6/5 quorum seats and blocks cross-side All-Stop expected REFUSED observed REFUSED frames 6 seconds 0.000346
- [PASS] 11 Split-brain healing restores Node 1 to Node 250 and 11/11 quorum expected PASS observed PASS frames 12 seconds 0.000594
- [PASS] 12 All-Stop flag bit 2 propagation across all 255 nodes expected PASS observed PASS frames 256 seconds 0.012594

## Governance

- 7-of-11 quorum, seats Nodes 1-11, blocs 3/3/3/2
- Law 1 E_PLANT_LIFE bit 6 latched verdict 0x02, envelope refusal 0x1D
- All-Stop is envelope flag bit 2 (0x04)
