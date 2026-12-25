# Reconstructed adapter parts list

**Do not use the reconstructed list or placement files for assembly.**
The parts list and board disagree on which positions are do-not-populate
(DNP). A qualified reviewer must resolve the intended configuration.

`PARTS_LIST_READY_2026-12-16_RECONSTRUCTED.csv` is a candidate rebuilt
from the Galactus adapter Rev2 assembly bill of materials in the
December 19 paper build package. Its quantity columns were renamed for
the A152 parts audit; the other part details come from that source.

The December 16 fabrication-readiness record identifies the same adapter
and records 41 lines, 170 fitted parts and 5 do-not-populate (DNP) parts.
The candidate matches those totals, but the missing original file was not
available for a row-by-row comparison. Matching totals do not prove that
the reconstruction is identical or that the parts are suitable.

## Board and placement comparison

The reconstructed list was compared with the checked-in
`galactus255_adapter_rev2_routed_2026-12-19.kicad_pcb`, its
`galactus255_adapter_rev2_cpl_pos_2026-12-19.csv` placement file, and
the paper build package's `PNP_CPL_PLACEMENT.csv`.

- All 175 parts-list designators occur on the board, with matching
  recorded values and footprint names. The four additional board
  footprints, H1-H4, are mounting holes excluded from its BOM.
- The list marks J10, JP3, R36, R37 and R38 as DNP. The board marks
  J10, JP1, R35, R36 and R37 as DNP. In particular:

  | Position | Reconstructed list | Board design |
  | --- | --- | --- |
  | JP1 | Fitted | DNP |
  | JP3 | DNP | Fitted |
  | R35 | Fitted | DNP |
  | R38 | DNP | Fitted |

- The paper placement file has the 170 positions fitted according to
  the reconstructed list. The board placement file has all 175 parts
  positions, including the five the list marks DNP. The common placement
  rows agree on value, footprint, position, rotation and side. Do not
  assume either placement file represents the intended assembly without
  resolving the DNP discrepancy.

The comparison did not verify manufacturer part numbers, electrical
connections, component suitability, placement accuracy against the
physical board, or the lost original CSV. The files may share a source,
so agreement is not independent engineering validation.

## Design-note follow-up

The A152 bring-up dry-run note dated December 16 explicitly lists
J10, JP3, R36, R37 and R38 as empty. The December 19 paper assembly
instructions list the same positions. Both agree with the reconstructed
list, but neither explains why those positions were selected or resolves
the differing board flags. They may derive from the same source; this
is not proof of the lost CSV's contents or of the intended final design.

The checked-in board labels the two pad nets as follows:

| Position | Recorded board nets |
| --- | --- |
| JP1 | DIR_ADC and +3V3 |
| JP3 | CLK_OK and CLK_OK_G |
| R35 | 2V5_LOC and VCCA_ADC |
| R38 | DIR_ADC and GND |

These are labels in the saved board file, not verification of the
intended circuitry or a basis for choosing a population state. The
fabrication-readiness note says the adapter has no schematic. A
qualified reviewer needs the intended design configuration and a
checked electrical review before resolving the discrepancy.

This is a paper record, not approval to order, manufacture or assemble.
Check the parts and design against the final board and have an
appropriately qualified person review them before hardware use.
