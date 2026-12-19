# MB1364 bench sign-off sheet — fill in by hand, paper only

Board: NUCLEO-H753ZI (MB1364)   Serial: __________   Revision: ______
Date: __________   Bench operator: Brian Durgin   Witness: __________

Check each, initial each. Any FAIL stops quotes, assembly, and flash.

[ ] Board revision confirmed against pinout of record
[ ] Solder bridges SB62/SB60, SB55/SB53 positions verified for SE050 I2C route
[ ] Ethernet PHY solder bridges default-on confirmed
[ ] 3.3V rail selection jumper correct
[ ] SE050 SCL PB8 / SDA PB9 continuity, 4.7k pull-ups fitted
[ ] SE050 ENA PE3, 100k pull-down, answers 0x48 only when ENA high
[ ] Token SPI PB3/PB4/PB5, CS PA4 idle high
[ ] ULX3S link PD8/PD9 log-only confirmed
[ ] Power: 5V in, no 5V on GPIO, current logged ______ mA
[ ] Adapter Rev2 orientation J1/J2, J2 5V pins verified
[ ] WireGuard 10.99.0.0/16 only, 10.255 absent
[ ] Bitstream SHA256 matches package SHA256SUMS

Result: PASS / FAIL   Signature: __________________   Date: __________

Gate rule: MB1364_VERIFIED=1 may be set only after this sheet is PASS and signed.
Flash additionally needs Brian explicit flash order. Quotes need Brian explicit word.
