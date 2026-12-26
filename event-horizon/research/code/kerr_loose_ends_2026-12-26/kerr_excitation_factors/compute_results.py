import json
import os

import kerr_excitation_extended as kx

BASE = os.path.dirname(os.path.abspath(__file__))


def pair(value):
    return [float(value.real), float(value.imag)]


def main():
    rows = kx.excitation_table()
    out = {"spins": list(kx.SPINS), "modes": {}}
    for mode in kx.MODES:
        out["modes"][mode] = []
        for row in rows:
            if row["mode"] != mode:
                continue
            out["modes"][mode].append({
                "spin": row["spin"],
                "omega": pair(row["omega"]),
                "a_in_abs": row["a_in_abs"],
                "lambda": pair(row["lambda"]),
                "factor_teukolsky": pair(row["factor_teukolsky"]),
                "conversion": pair(row["conversion"]),
                "factor": pair(row["factor"]),
                "factor_abs": float(abs(row["factor"])),
            })
    with open(os.path.join(BASE, "RESULTS_2026-12-26.json"), "w") as handle:
        json.dump(out, handle, indent=1)


if __name__ == "__main__":
    main()
