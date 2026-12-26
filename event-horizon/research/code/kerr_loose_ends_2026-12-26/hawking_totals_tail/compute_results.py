import json
import os

import tail_measurement as tm

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    report = tm.full_report()
    out = {"spins": list(tm.SPINS), "families": {}}
    for family in ("scalar", "em", "grav"):
        out["families"][family] = []
        for a in tm.SPINS:
            row = dict(report[(family, a)])
            row.pop("family")
            row.pop("spin")
            out["families"][family].append({"spin": a, **row})
    with open(os.path.join(BASE, "RESULTS_2026-12-26.json"), "w") as handle:
        json.dump(out, handle, indent=1)


if __name__ == "__main__":
    main()
