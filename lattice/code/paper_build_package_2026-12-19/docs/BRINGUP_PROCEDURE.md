# Bring-up procedure — pass/fail each step, paper only

Stop at first FAIL. Do not skip. Nothing here authorizes ordering or flashing; flash needs MB1364 sign-off plus Brian explicit flash order.

1. Visual: no solder bridges, pin 1 correct. PASS/FAIL ___
2. Unpowered resistance 3V3-GND, 5V-GND: no short. PASS/FAIL ___
3. Power NUCLEO alone, current sane, ST-LINK enumerates. PASS/FAIL ___
4. Power ULX3S alone 5V, current under 0.5A loaded class. PASS/FAIL ___
5. Rails: 3.3V within 5 percent, 2.5V U9 rail, supervisor TPS3702/TPS3808 not asserting. PASS/FAIL ___
6. SE050 I2C scan 0x48 with ENA high, silent with ENA low. PASS/FAIL ___
7. Ethernet link, DHCP reservation, ping gateway .254. PASS/FAIL ___
8. WireGuard handshake 10.99, 10.255 route refused. PASS/FAIL ___
9. Envelope UDP 50255 signed frame accepted, replay refused, Sol 0 refused, Act 256 refused. PASS/FAIL ___
10. Bitstream hash matches SHA256SUMS, flash only under triple gate. PASS/FAIL ___
11. FPGA 25 MHz timing, TDM bus, adc_valid/dac_valid handshake, no bus contention. PASS/FAIL ___
12. Eight Laws gate: Law 3 never overrides 0/1/2, quorum 6 refused, 7 passes. PASS/FAIL ___
13. All-stop latch, clear only quorum plus test plus Congress path. PASS/FAIL ___
14. Thermal soak 1 hour, FPGA/SDRAM temps logged, fan decision. PASS/FAIL ___
15. Soak 24 hours, ledger chain verifies, zeroize spare test. PASS/FAIL ___
