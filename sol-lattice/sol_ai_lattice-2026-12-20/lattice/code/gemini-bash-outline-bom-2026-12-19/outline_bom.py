import argparse
import csv
import hashlib
import json
import pathlib
import sys
OUTLINE = (
    ("1 Identity", "SOL Lattice, Plane, Quantum Nine Prime, Plane Base Omega, Plane Omega Prime"),
    ("2 Laws", "Eight Laws Rev B above networking and chip, quorum 7-of-11 critical"),
    ("3 Acts", "0 Sol never routable, 1-255 bands, 256 loopback"),
    ("4 Networking", "VLANs 8 16 96 168 216 246, WireGuard 10.99.0.0/16, UDP 50255 envelope"),
    ("5 Crypto", "ML-DSA-87 FIPS 204, ML-KEM FIPS 203, AES-256-GCM, keys USER_SUPPLY"),
    ("6 Chip", "Nine nine-state units, 9^9 = 387420489, simulation, fabrication next"),
    ("7 Board", "ULX3S, NUCLEO-H753ZI MB1364 gate, SE050, Nitrokey, adapter Rev2"),
    ("8 Gates", "No quote, order, flash, deploy, post, keygen, SCADA without Brian ruling"),
    ("9 Status", "Paper and simulation held, hardware-born keys and real nodes and audit next"),
)
FORBIDDEN_COLUMNS = ("price", "cost", "usd", "quote_total")
def load_bom(path):
    with pathlib.Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields = tuple(reader.fieldnames or ())
        rows = list(reader)
    lowered = tuple(field.lower() for field in fields)
    bad = tuple(field for field in lowered if field in FORBIDDEN_COLUMNS)
    if bad:
        raise ValueError("pricing column refused: " + ",".join(bad))
    if not rows:
        raise ValueError("empty BOM")
    for row in rows:
        if not row.get("item") or not row.get("part") or not row.get("qty"):
            raise ValueError("BOM row missing item part qty")
    return fields, rows
def build(bom_path, out_dir):
    fields, rows = load_bom(bom_path)
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    lines = ["# Bash Outline and BOM 2026-12-19", "", "No pricing. Nothing ordered.", ""]
    for title, body in OUTLINE:
        lines.append("## " + title)
        lines.append(body)
        lines.append("")
    lines.append("## BOM contents")
    for row in rows:
        lines.append("- " + row["line"] + " " + row["item"] + ": " + row["part"] + " x" + row["qty"] + " [" + row["supply"] + "]")
    outline_text = "\n".join(lines) + "\n"
    (out / "OUTLINE.md").write_text(outline_text, encoding="utf-8")
    report = {
        "bom_lines": len(rows),
        "bom_fields": list(fields),
        "pricing_columns": 0,
        "orders_placed": 0,
        "wireguard": "10.99.0.0/16",
        "mb1364_gate": "ACTIVE_BEFORE_QUOTES",
        "keys": "USER_SUPPLY",
        "outline_sha256": hashlib.sha256(outline_text.encode("utf-8")).hexdigest(),
        "items": [row["item"] for row in rows],
    }
    (out / "bom_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report
def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--bom", default="BOM_NO_PRICING.csv")
    parser.add_argument("--out-dir", default="./out")
    args = parser.parse_args(argv)
    report = build(args.bom, args.out_dir)
    sys.stdout.write(json.dumps(report, sort_keys=True) + "\n")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
