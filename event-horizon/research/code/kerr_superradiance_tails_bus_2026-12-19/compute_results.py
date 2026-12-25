import json
import numpy as np
import kerr_superradiance as ks
import kerr_tails as kt
import bus_fault_dump as bus


def main():
    out = {}
    peaks = []
    for s, l in ks.MODES:
        for a in (0.5, 0.9, 0.99):
            peak = ks.peak_amplification(s, l, a)
            peak["s"] = s
            peak["l"] = l
            peak["a"] = a
            peaks.append(peak)
    out["peaks"] = peaks
    out["scan"] = ks.scan_table()
    tails = []
    for a in (0.0, 0.5, 0.9, 0.99):
        run = kt.tail_run(a, dx=0.05)
        run.pop("centres")
        run.pop("envelope")
        tails.append(run)
    coarse = {}
    for a in (0.9, 0.99):
        run = kt.tail_run(a, dx=0.1)
        coarse[str(a)] = {
            "envelope_200": run["envelope_200"],
            "envelope_400": run["envelope_400"],
            "slope_200_400": run["slope_200_400"],
        }
    out["tails"] = tails
    out["tails_coarse_dx0p1"] = coarse
    out["bus"] = bus.summary()
    with open("RESULTS_2026-12-19.json", "w") as handle:
        json.dump(out, handle, indent=2)


if __name__ == "__main__":
    main()
