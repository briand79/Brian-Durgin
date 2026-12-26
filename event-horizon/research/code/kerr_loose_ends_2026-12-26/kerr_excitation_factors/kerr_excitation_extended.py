import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(
    BASE, "..", "..", "EVENT_HORIZON_KERR_EXCITATION_2026-12-19"))

import kerr_excitation as ke

SPINS = (0.0, 0.3, 0.6, 0.9, 0.99)
SPIN_PATH = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.94,
             0.97, 0.985, 0.99)
MODES = {
    "scalar_l1m1": (0, 1, 0.2929361333 - 0.0976599889j),
    "scalar_l2m2": (0, 2, 0.4836438722 - 0.0967587760j),
    "em_l1m1": (-1, 1, 0.2482633439 - 0.0924879783j),
    "grav_l2m2": (-2, 2, 0.3736716844 - 0.0889623157j),
}
RECORD_A0 = {
    "scalar_l1m1": -0.15067047 + 0.02281444j,
    "scalar_l2m2": 0.11935476 + 0.01342845j,
    "em_l1m1": -0.16140234 + 0.01185967j,
    "grav_l2m2": 0.12690236 + 0.02031510j,
}
RECORD_OMEGA_A0 = {
    "scalar_l1m1": 0.2929361333 - 0.0976599889j,
    "scalar_l2m2": 0.4836438722 - 0.0967587760j,
    "em_l1m1": 0.2482633439 - 0.0924879783j,
    "grav_l2m2": 0.3736716844 - 0.0889623157j,
}


def solve_frequency(s, l, a, w_seed, w_seed_prev):
    w0, w1 = w_seed_prev, w_seed
    f0 = ke.amplitudes(s, l, a, w0)[0]
    f1 = ke.amplitudes(s, l, a, w1)[0]
    for _ in range(60):
        if f1 == f0:
            break
        w2 = w1 - f1 * (w1 - w0) / (f1 - f0)
        if abs(w2 - w1) < 1e-12:
            return w2
        w0, f0 = w1, f1
        w1 = w2
        f1 = ke.amplitudes(s, l, a, w1)[0]
    return w1


def frequency_path(mode):
    s, l, w_start = MODES[mode]
    roots = {}
    history = []
    for a in SPIN_PATH:
        if not history:
            root = solve_frequency(s, l, a, w_start,
                                   w_start * 1.001 + 0.001j)
        elif len(history) == 1:
            w_prev = history[-1][1]
            root = solve_frequency(s, l, a, w_prev * 1.005, w_prev)
        else:
            (a_prev2, w_prev2), (a_prev, w_prev) = history[-2], history[-1]
            guess = w_prev + (w_prev - w_prev2) * (
                (a - a_prev) / (a_prev - a_prev2))
            root = solve_frequency(s, l, a, guess, w_prev)
        history.append((a, root))
        roots[a] = root
    return roots


def raw_factor(s, l, a, w, **kwargs):
    a_in, a_out, big_a, lam = ke.amplitudes(s, l, a, w, **kwargs)
    derivatives = []
    for dw in (1e-3, 5e-4):
        a_plus, _, _, _ = ke.amplitudes(s, l, a, w + dw, **kwargs)
        a_minus, _, _, _ = ke.amplitudes(s, l, a, w - dw, **kwargs)
        derivatives.append((a_plus - a_minus) / (2.0 * dw))
    d_a_in = (4.0 * derivatives[1] - derivatives[0]) / 3.0
    return a_out / (2.0 * w * d_a_in), a_in, lam


def conversion(s, l, a, w, lam):
    if s == 0:
        return 1.0 + 0.0j
    if s == -1:
        beta = np.sqrt(lam * lam + 4.0 * a * l * w
                       - 4.0 * a * a * w * w)
        if beta.real < 0.0:
            beta = -beta
        return beta / (4.0 * w * w)
    c0 = (lam * (lam + 2.0) - 12j * w
          - 12.0 * a * w * (a * w - l))
    return c0 / (16.0 * w ** 4)


def excitation_row(mode, a, w, **kwargs):
    s, l, _ = MODES[mode]
    factor_t, a_in, lam = raw_factor(s, l, a, w, **kwargs)
    conv = conversion(s, l, a, w, lam)
    return {"mode": mode, "spin_weight": s, "l": l, "m": l, "spin": a,
            "omega": w, "a_in_abs": float(abs(a_in)), "lambda": lam,
            "factor_teukolsky": factor_t, "conversion": conv,
            "factor": factor_t * conv}


def excitation_table(spins=SPINS):
    rows = []
    for mode in MODES:
        roots = frequency_path(mode)
        for a in spins:
            rows.append(excitation_row(mode, a, roots[a]))
    return rows
