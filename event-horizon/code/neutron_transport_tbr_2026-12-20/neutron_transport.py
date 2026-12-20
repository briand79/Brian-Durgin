import json
import math
import os
import sys

import numpy as np

R_IN_M = 5.0
R_OUT_M = 5.8
E_SOURCE_MEV = 14.1
PBLI_RHO_G_CM3 = 9.5
LI_WT_FRACTION = 0.006
N_A = 6.02214076e23
COVERAGE = 0.90
BREAKEVEN_TBR = 1.024
MAX_STEPS = 30000

E_GRID_MEV = np.array([2.5e-8, 1.0e-6, 1.0e-4, 1.0e-3, 1.0e-2, 0.1, 0.5, 1.0, 2.0, 4.0, 7.0, 10.0, 14.1, 20.0])
PB_ELASTIC_B = np.array([11.0, 10.0, 8.0, 7.0, 6.5, 6.0, 5.5, 5.2, 5.0, 5.0, 5.2, 5.4, 5.5, 5.5])
PB_INELASTIC_B = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.9, 1.6, 2.0, 2.2, 2.0])
PB_N2N_B = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.05, 0.9, 2.1, 2.2])
PB_ABSORB_B = np.array([0.17, 0.03, 0.004, 0.002, 0.002, 0.003, 0.005, 0.008, 0.012, 0.02, 0.03, 0.04, 0.05, 0.06])
LI6_ELASTIC_B = np.array([1.0, 1.2, 1.5, 1.8, 2.0, 2.2, 2.5, 2.8, 3.0, 3.2, 3.0, 2.8, 2.5, 2.3])
LI6_ALPHA_B = np.array([940.0, 148.0, 14.8, 4.7, 1.48, 0.47, 0.85, 0.30, 0.15, 0.08, 0.05, 0.04, 0.032, 0.028])
LI7_ELASTIC_B = np.array([1.0, 1.1, 1.3, 1.6, 1.9, 2.1, 2.4, 2.6, 2.8, 3.0, 2.8, 2.6, 2.4, 2.2])
LI7_BREED_B = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.06, 0.25, 0.35, 0.39, 0.40])
LI7_ABSORB_B = np.array([0.045, 0.008, 0.001, 0.0005, 0.0005, 0.001, 0.002, 0.003, 0.005, 0.008, 0.012, 0.016, 0.02, 0.024])

A_PB = 207.2
A_LI6 = 6.015
A_LI7 = 7.016
Q_N2N_MEV = 7.37
Q_LI7_MEV = 2.47
TALLY_NAMES = ("t_li6", "t_li7", "n2n", "parasitic", "leak_outer", "cavity_crossings", "cutoff")


def xs_loglog(energy, table):
    log_e = np.log10(np.clip(energy, E_GRID_MEV[0], E_GRID_MEV[-1]))
    return np.power(10.0, np.interp(log_e, np.log10(E_GRID_MEV), np.log10(table)))


def xs_linear(energy, table):
    return np.interp(energy, E_GRID_MEV, table)


def atom_densities_cm3(enrichment_li6):
    li_avg_mass = enrichment_li6 * A_LI6 + (1.0 - enrichment_li6) * A_LI7
    pb_g = PBLI_RHO_G_CM3 * (1.0 - LI_WT_FRACTION)
    li_g = PBLI_RHO_G_CM3 * LI_WT_FRACTION
    n_pb = pb_g / A_PB * N_A
    n_li = li_g / li_avg_mass * N_A
    return n_pb, n_li * enrichment_li6, n_li * (1.0 - enrichment_li6)


def random_unit_vectors(rng, count):
    z = rng.uniform(-1.0, 1.0, count)
    phi = rng.uniform(0.0, 2.0 * math.pi, count)
    s = np.sqrt(np.clip(1.0 - z * z, 0.0, 1.0))
    return np.column_stack([s * np.cos(phi), s * np.sin(phi), z])


def boundary_distance(pos, dirv):
    b = np.sum(pos * dirv, axis=1)
    r2 = np.sum(pos * pos, axis=1)
    disc_out = b * b - (r2 - R_OUT_M * R_OUT_M)
    d_out = -b + np.sqrt(np.clip(disc_out, 0.0, None))
    disc_in = b * b - (r2 - R_IN_M * R_IN_M)
    d_in = np.full(pos.shape[0], np.inf)
    hit = disc_in > 0.0
    if np.any(hit):
        cand = -b[hit] - np.sqrt(disc_in[hit])
        d_in[hit] = np.where(cand > 1.0e-10, cand, np.inf)
    return np.minimum(d_out, d_in), d_in < d_out


def elastic_factor(rng, count, mass_number):
    alpha = ((mass_number - 1.0) / (mass_number + 1.0)) ** 2
    return alpha + (1.0 - alpha) * rng.uniform(0.0, 1.0, count)


def run_bank(pos, dirv, energy, origin, dens, scale, rng, tally):
    n_pb, n_li6, n_li7 = dens
    sec_pos = []
    sec_dir = []
    sec_e = []
    sec_org = []
    steps = 0
    while pos.shape[0] > 0 and steps < MAX_STEPS:
        steps += 1
        chans = np.column_stack([
            n_pb * xs_loglog(energy, PB_ELASTIC_B),
            n_pb * xs_linear(energy, PB_INELASTIC_B),
            n_pb * xs_linear(energy, PB_N2N_B) * scale[1],
            n_pb * xs_loglog(energy, PB_ABSORB_B),
            n_li6 * xs_loglog(energy, LI6_ELASTIC_B),
            n_li6 * xs_loglog(energy, LI6_ALPHA_B) * scale[0],
            n_li7 * xs_loglog(energy, LI7_ELASTIC_B),
            n_li7 * xs_linear(energy, LI7_BREED_B),
            n_li7 * xs_loglog(energy, LI7_ABSORB_B),
        ]) * 1.0e-24
        sigma = np.sum(chans, axis=1)
        step = -np.log(1.0 - rng.uniform(0.0, 1.0, pos.shape[0])) / sigma / 100.0
        d_bound, is_inner = boundary_distance(pos, dirv)
        cross = step >= d_bound
        leak = cross & ~is_inner
        if np.any(leak):
            np.add.at(tally["leak_outer"], origin[leak], 1.0)
        inner_cross = cross & is_inner
        if np.any(inner_cross):
            np.add.at(tally["cavity_crossings"], origin[inner_cross], 1.0)
            idx = np.where(inner_cross)[0]
            b_in = np.sum(pos[idx] * dirv[idx], axis=1)
            r2_in = np.sum(pos[idx] * pos[idx], axis=1)
            far = -b_in + np.sqrt(np.clip(b_in * b_in - (r2_in - R_IN_M * R_IN_M), 0.0, None))
            new_pos = pos[idx] + dirv[idx] * (far + (step[idx] - d_bound[idx]))[:, None]
            new_r = np.sqrt(np.sum(new_pos * new_pos, axis=1))
            escaped = new_r >= R_OUT_M
            if np.any(escaped):
                np.add.at(tally["leak_outer"], origin[idx[escaped]], 1.0)
            stayed = ~escaped
            pos[idx[stayed]] = new_pos[stayed] + dirv[idx[stayed]] * 1.0e-9
            cross[idx[stayed]] = False
        keep = ~cross
        if not np.any(keep):
            pos = pos[:0]
            break
        moved = np.where(inner_cross[keep], 0.0, step[keep])
        pos = pos[keep] + dirv[keep] * moved[:, None]
        dirv = dirv[keep]
        energy = energy[keep]
        origin = origin[keep]
        chans = chans[keep]
        sigma = sigma[keep]
        pick = rng.uniform(0.0, 1.0, pos.shape[0]) * sigma
        cum = np.cumsum(chans, axis=1)
        code = np.sum(pick[:, None] > cum, axis=1)
        alive = np.ones(pos.shape[0], dtype=bool)
        for channel in range(9):
            mask = code == channel
            count = int(np.sum(mask))
            if count == 0:
                continue
            idx = np.where(mask)[0]
            if channel in (3, 8):
                np.add.at(tally["parasitic"], origin[idx], 1.0)
                alive[idx] = False
            elif channel == 5:
                np.add.at(tally["t_li6"], origin[idx], 1.0)
                alive[idx] = False
            elif channel == 0:
                energy[idx] = energy[idx] * elastic_factor(rng, count, A_PB)
                dirv[idx] = random_unit_vectors(rng, count)
            elif channel == 4:
                energy[idx] = energy[idx] * elastic_factor(rng, count, A_LI6)
                dirv[idx] = random_unit_vectors(rng, count)
            elif channel == 6:
                energy[idx] = energy[idx] * elastic_factor(rng, count, A_LI7)
                dirv[idx] = random_unit_vectors(rng, count)
            elif channel == 1:
                energy[idx] = np.clip(energy[idx] - rng.uniform(0.8, 2.6, count), 0.05 * energy[idx], None)
                dirv[idx] = random_unit_vectors(rng, count)
            elif channel == 2:
                np.add.at(tally["n2n"], origin[idx], 1.0)
                remaining = np.clip(energy[idx] - Q_N2N_MEV, 0.05, None)
                frac = rng.uniform(0.3, 0.7, count)
                sec_pos.append(pos[idx].copy())
                sec_dir.append(random_unit_vectors(rng, count))
                sec_e.append(remaining * (1.0 - frac))
                sec_org.append(origin[idx].copy())
                energy[idx] = remaining * frac
                dirv[idx] = random_unit_vectors(rng, count)
            elif channel == 7:
                np.add.at(tally["t_li7"], origin[idx], 1.0)
                energy[idx] = np.clip((energy[idx] - Q_LI7_MEV) * rng.uniform(0.2, 0.6, count), 1.0e-7, None)
                dirv[idx] = random_unit_vectors(rng, count)
        pos = pos[alive]
        dirv = dirv[alive]
        energy = energy[alive]
        origin = origin[alive]
    if pos.shape[0] > 0:
        np.add.at(tally["cutoff"], origin, 1.0)
    if sec_pos:
        return np.vstack(sec_pos), np.vstack(sec_dir), np.concatenate(sec_e), np.concatenate(sec_org)
    return None


def run_case(enrichment_li6, n_histories, seed, scale=(1.0, 1.0)):
    rng = np.random.default_rng(seed)
    dens = atom_densities_cm3(enrichment_li6)
    tally = {name: np.zeros(n_histories) for name in TALLY_NAMES}
    dirs = random_unit_vectors(rng, n_histories)
    bank = (R_IN_M * dirs, dirs.copy(), np.full(n_histories, E_SOURCE_MEV), np.arange(n_histories))
    while bank is not None:
        bank = run_bank(bank[0], bank[1], bank[2], bank[3], dens, scale, rng, tally)
    per_source_t = tally["t_li6"] + tally["t_li7"]
    tbr_local = float(np.mean(per_source_t))
    tbr_se = float(np.std(per_source_t, ddof=1) / math.sqrt(n_histories)) if n_histories > 1 else 0.0
    out = {
        "enrichment_Li6": enrichment_li6,
        "n_histories": n_histories,
        "seed": seed,
        "TBR_local": tbr_local,
        "TBR_local_stat_sigma": tbr_se,
        "TBR_effective_coverage_0p90": COVERAGE * tbr_local,
        "TBR_effective_stat_sigma": COVERAGE * tbr_se,
        "t_from_Li6_per_source": float(np.mean(tally["t_li6"])),
        "t_from_Li7_per_source": float(np.mean(tally["t_li7"])),
        "pb_n2n_per_source": float(np.mean(tally["n2n"])),
        "parasitic_per_source": float(np.mean(tally["parasitic"])),
        "leak_outer_per_source": float(np.mean(tally["leak_outer"])),
        "cavity_crossings_per_source": float(np.mean(tally["cavity_crossings"])),
        "cutoff_per_source": float(np.mean(tally["cutoff"])),
        "atom_densities_cm3": {"Pb": dens[0], "Li6": dens[1], "Li7": dens[2]},
    }
    return out


def main():
    n_hist = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    results = {"method": "analog Monte Carlo, continuous energy, spherical PbLi shell",
               "geometry": {"r_inner_m": R_IN_M, "r_outer_m": R_OUT_M, "thickness_m": R_OUT_M - R_IN_M},
               "coverage_applied_after_transport": COVERAGE,
               "breakeven_TBR": BREAKEVEN_TBR,
               "cases": {}}
    for i, enr in enumerate((0.30, 0.60, 0.90)):
        results["cases"][str(enr)] = run_case(enr, n_hist, 20261220 + 1000 * i)
    base = results["cases"]["0.9"]
    low = run_case(0.90, max(2000, n_hist // 2), 777001, scale=(0.90, 0.85))
    high = run_case(0.90, max(2000, n_hist // 2), 777002, scale=(1.10, 1.15))
    sys_lo = COVERAGE * low["TBR_local"]
    sys_hi = COVERAGE * high["TBR_local"]
    eff = base["TBR_effective_coverage_0p90"]
    results["systematic_design_point"] = {
        "perturbed_low_effective": sys_lo,
        "perturbed_high_effective": sys_hi,
        "systematic_sigma_effective": 0.5 * (sys_hi - sys_lo) / 2.0 + 0.5 * abs(sys_hi - sys_lo) / 2.0,
        "note": "Half spread of the two perturbed runs is used as a one sigma systematic proxy in the report.",
    }
    results["systematic_design_point"]["systematic_sigma_effective"] = abs(sys_hi - sys_lo) / 2.0
    total_sigma = math.sqrt(base["TBR_effective_stat_sigma"] ** 2 + results["systematic_design_point"]["systematic_sigma_effective"] ** 2)
    results["design_point_summary"] = {
        "TBR_effective": eff,
        "stat_sigma": base["TBR_effective_stat_sigma"],
        "systematic_sigma": results["systematic_design_point"]["systematic_sigma_effective"],
        "total_sigma": total_sigma,
        "clears_breakeven": bool(eff - total_sigma > BREAKEVEN_TBR),
        "clears_breakeven_central_only": bool(eff > BREAKEVEN_TBR),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    sys.stdout.write(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    main()
