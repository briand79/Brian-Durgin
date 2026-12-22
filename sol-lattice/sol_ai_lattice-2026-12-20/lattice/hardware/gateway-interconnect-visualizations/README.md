# Gateway interconnect visualizations

These are views of the existing paper-only gateway KiCad files, exported with
KiCad 10.0.9. The source design is unchanged:

- `gateway-outline-top-7704x5744.png` is a 7704 x 5744 top-side 3D view.
- `gateway-schematic.svg` is a scalable export of the existing schematic.

The board source contains an outline, connector-zone labels, and net
declarations, not a placed and routed board. Its schematic is a label-based
design input, not a completed electrical design. These views do not add
components or establish electrical correctness, fabrication readiness, or
new ERC/DRC results. See `../../code/gateway-board-2026-12-19/05_KICAD_PACKAGE.md`.
