# Bring-up checklist — gated, nothing here is authorised yet

Standing gates: no ordering, no manufacturing, no flashing, no
quoting until Brian reopens each in so many words. Keys born on
Brian's hardware only. This list is the order of work **when**
he says go, so no step gets improvised.

1. **Paper gate:** Brian rules WireGuard subnet (10.99 vs 10.255),
   RANGE, BIN/2SCOMP, Nitrokey count for 7-of-11, NVMe vs eMMC.
2. **Board-in-hand verification:** ULX3S revision, NUCLEO MB1364
   revision, solder bridges SB53/SB55/SB60/SB62 and JP6, header
   orientation, J2 5 V pin positions marked before any ribbon.
3. **KiCad gate:** complete symbols/footprints, ERC zero, route,
   DRC zero, gerbers reviewed. Adapter schematic drawn so its
   ERC can run for the first time.
4. **Power-first bench:** current-limited 5 V, one board at a
   time, rail voltages measured, SE050 ENA low = silent at 0x48,
   ENA high = answers. No GPIO ever sees 5 V.
5. **Link proofs:** USART3 log, SPI3 token loopback, I2C scan,
   ULX3S 25 MHz bitstream load (only on Brian's flashing word),
   TDM interlock contention test with `bus_contention_o` watched.
6. **Key ceremony:** Nitrokey enrolment by Brian, SE050 object
   creation under policy, WireGuard keys generated on the hosts,
   public keys only into configs. Private keys never leave hardware.
7. **Gate proofs:** tamper, all-stop, watchdog expiry and
   power-loss each drop DRIVE_ENABLE with no software help;
   T-01..T-12 from the cabinet package where they apply.
8. **Network proof:** WireGuard handshake hub-spoke, UDP 50255
   envelopes inside the tunnel, Sol 0 unroutable, 256 loopback only.
9. **Soak:** thermal soak at worst-case loads, temperatures logged
   against `04_POWER_THERMAL.md` predictions.
10. **Audit:** outside review before any deployment claim.
    SOC 2 / FIPS / CC: not held, not claimed.
