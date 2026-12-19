import csv
import hashlib
import json
import pathlib
import re
import sys
ROOT = pathlib.Path(__file__).resolve().parent
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    errors = []
    gerbers = sorted((ROOT / "gerbers").glob("*"))
    if len(gerbers) < 13:
        errors.append("gerber count")
    if not list((ROOT / "gerbers").glob("*.drl")):
        errors.append("drill missing")
    for layer in ["F_Cu", "B_Cu", "In1_Cu", "In2_Cu", "Edge_Cuts"]:
        if not list((ROOT / "gerbers").glob("*" + layer + "*")):
            errors.append("layer " + layer)
    pnp = list(csv.DictReader(open(ROOT / "docs/PNP_CPL_PLACEMENT.csv")))
    if len(pnp) != 170:
        errors.append("pnp rows " + str(len(pnp)))
    bom = list(csv.DictReader(open(ROOT / "docs/BOM_ADAPTER_ASSEMBLY.csv")))
    if len(bom) < 35:
        errors.append("bom rows")
    fitted = sum(int(row["QtyFitted"]) for row in bom)
    system_bom = (ROOT / "docs/BOM_SYSTEM.csv").read_text()
    if re.search(r"\$\s*\d|\bUSD\b", system_bom, re.I):
        errors.append("price in system bom")
    drc = json.load(open(ROOT / "docs/DRC_ROUTED_2026-12-15.json"))
    if drc["unconnected_items"]:
        errors.append("drc unconnected")
    if any(v.get("severity") == "error" for v in drc["violations"]):
        errors.append("drc errors")
    bit = ROOT / "firmware/sol_lattice_255_ulx3s_25mhz.bit"
    if sha(bit) != "6a3c841dc7b856c7b369a6230df606491e247ac38201dd3e56f73f546f6f71f1":
        errors.append("bitstream hash")
    for name in ["ASSEMBLY_WIRING_CABINET.md", "PROVISIONING_RUNBOOK.md", "BRINGUP_PROCEDURE.md", "MB1364_SIGNOFF_SHEET.md"]:
        text = (ROOT / "docs" / name).read_text()
        if len(text) < 500:
            errors.append("short doc " + name)
    signoff = (ROOT / "docs/MB1364_SIGNOFF_SHEET.md").read_text()
    if "MB1364_VERIFIED=1" not in signoff:
        errors.append("signoff gate")
    bringup = (ROOT / "docs/BRINGUP_PROCEDURE.md").read_text()
    if bringup.count("PASS/FAIL") != 15:
        errors.append("bringup steps")
    sums = ROOT / "SHA256SUMS"
    if sums.exists():
        for line in sums.read_text().splitlines():
            digest, rel = line.split("  ", 1)
            if sha(ROOT / rel) != digest:
                errors.append("sum mismatch " + rel)
    if errors:
        print("PAPER_BUILD_FAIL " + ";".join(errors))
        return 1
    print("PAPER_BUILD_PASS gerbers=%d pnp=%d bom_lines=%d fitted=%d drc_warnings=%d" % (len(gerbers), len(pnp), len(bom), fitted, len(drc["violations"])))
    return 0
if __name__ == "__main__":
    sys.exit(main())
