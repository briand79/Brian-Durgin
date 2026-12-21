# Provisioning runbook — paper only, 2026-12-19

Keys are hardware-born only, USER_SUPPLY. Muse never generates, holds, or sees private keys.

1. Bench sign-off MB1364 sheet complete and signed by Brian.
2. SE050 first power: ENA high, I2C scan answers 0x48, read serial, record it.
3. Generate identity key inside SE050. Private key never leaves. Export public key only.
4. Nitrokey 3 x3 and HSM 2 x2 enrolled by Brian in person, PINs set by Brian, recorded nowhere in this package.
5. Quorum policy: 7-of-11 critical, bench 5 seats minimum present for bench acts, anti-capture per-bloc cap 2, span at least 3.
6. Certificates Acts 1-255 issued from public keys, ML-DSA-87 FIPS 204 verify, ML-KEM-1024 FIPS 203, AES-256-GCM.
7. WireGuard keys generated on each node, hub 10.99.0.1/16, peers 10.99.1.act/32, UDP 51820. 10.255 retired, refused.
8. VLANs 8/16/96/168/216/246, gateway .254, Sol 0 never routable, Act 256 loopback.
9. Revocation list empty at birth, rotation schedule set, secure boot hashes recorded.
10. All-stop test, zeroize test on a spare, ledger genesis hash recorded.
11. Backup: public certs and config only. No private key backup exists by design.
