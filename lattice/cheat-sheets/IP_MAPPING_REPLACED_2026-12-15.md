# IP Mapping Replaced — 2026-12-15

Technical information only. No code reproduced.

## What changed

The old simplified IP mapping in the all-in-one script was removed and
replaced with the mapping of record (A78/A132, A133). Only the address
resolver changed; the Zero-Barrier and EMV parts were not touched.

- Act 0 — Sol, never routable, refused.
- Acts 1–15 — Command, 192.168.8.1–15.
- Acts 16–95 — Monitoring, 192.168.16.16–95.
- Acts 96–165 — Intervention, 192.168.96.96–165.
- Acts 166–215 — Restoration, 10.168.0.166–215. Plane resident
  168–215 with sectors core, power, water, gas, sewer, airports, other.
  Acts 166–167 are Restoration outside the Plane sectors.
- Acts 216–245 — Protection, 10.216.0.216–245.
- Acts 246–255 — Science, 10.246.0.246–255. Node 255 is Science;
  ALL_STOP stays a separate signal.
- Act 256 — Loopback, 127.0.0.1, resident in the Command base with
  Command alias 192.168.8.16, not a 16th Command node.
- Every act also carries its /32 overlay form and its band name;
  Plane acts carry their sector name. Utility control stays false
  on every result.

## Test result

- Before: 165 of 255 node addresses did not match the record.
- After: **255 acts checked, 0 mismatches, 255 unique addresses.**
- Boundary spots checked 15/15, including Act 176 Restoration/power
  at 10.168.0.176 and Node 255 Science at 10.246.0.255.
- Loopback 256 verified. Sol 0 and 7 other invalid inputs
  (out of range, boolean, text, decimal, empty) all refused, 8/8.
- The script itself runs clean, exit 0, in its own folder only:
  status OK, locks cleared 0, no stage scripts present or run.
  Its internal Zero-Barrier and EMV checks still pass unchanged.
- Updated file: 6,629 bytes, 219 lines,
  SHA-256 09d57f28799849cb3f2a4b1ecd10d4ddbd25746aebcf4da0ddaea015fbd18e07.

## One item left for Brian's ruling

The A137 .254 gateway rule was an archive-map rule. It was not put on
the node resolver, because Science Act 254 itself holds 10.246.0.254
in its band — a node would be holding the gateway address. If Brian
wants a gateway layer on the nodes, that Science-band conflict needs
his ruling first. Nothing was invented to paper over it.

Nothing uploaded, posted, or merged anywhere else.
