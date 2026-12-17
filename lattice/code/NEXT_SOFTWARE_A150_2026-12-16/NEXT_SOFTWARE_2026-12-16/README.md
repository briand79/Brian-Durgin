# A150 Next Software 2026-12-16
ECP5 synthesis/PnR/timing/bitstream (ULX3S wrapper, 25 MHz PASS, Fmax 97.40 MHz), ML-DSA-87 liboqs provider, HIL simulation. Software/testing only. No flashing, fabrication, purchase, deployment, or real enrolled key. Keys USER_SUPPLY.
Rebuild: PATH with oss-cad-suite bin, then yosys synth_ecp5, nextpnr-ecp5 --85k --package CABGA381 --freq 25, ecppack --compress. Tests: python3 -m unittest tests.test_a150 -v
