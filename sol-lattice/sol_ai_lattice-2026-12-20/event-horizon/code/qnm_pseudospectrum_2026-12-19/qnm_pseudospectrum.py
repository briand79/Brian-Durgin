import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "..",
                               "EVENT_HORIZON_EXCITATION_GREYBODY_2026-12-19"))
import excitation_greybody as eg

KNOWN = {
    (1, 0): 0.2929361333 - 0.0976599889j,
    (1, 1): 0.2644486506 - 0.3062573916j,
    (1, 2): 0.2295393349 - 0.5401334250j,
    (2, 0): 0.4836438722 - 0.0967587760j,
}
C_SCALAR = 2.0
BUMPS = ("peak", "outer", "ripple")


def potential_peak(l):
    x = np.linspace(-20.0, 60.0, 4001)
    return float(np.max(eg.potential(eg.r_of_x(x), l, C_SCALAR)))


def bump_values(x, kind, eps, v_peak):
    if kind == "peak":
        return eps * v_peak / np.cosh(x / 2.0) ** 2
    if kind == "outer":
        return eps * v_peak / np.cosh((x - 8.0) / 3.0) ** 2
    return eps * v_peak * np.sin(2.0 * x) * np.exp(-x * x / 50.0)


def integrate_perturbed(y, w, l, segments, kind, eps, v_peak):
    w2 = w * w
    p, v = complex(y[0]), complex(y[1])
    for x0, x1, h_abs in segments:
        n_steps = max(1, int(round(abs(x1 - x0) / h_abs)))
        h = (x1 - x0) / n_steps
        xs = x0 + 0.5 * h * np.arange(2 * n_steps + 1)
        vs = eg.potential(eg.r_of_x(xs), l, C_SCALAR)
        if kind is not None:
            vs = vs + bump_values(xs, kind, eps, v_peak)
        vs_list = vs.tolist()
        for i in range(n_steps):
            v0, vm, v1 = vs_list[2 * i], vs_list[2 * i + 1], vs_list[2 * i + 2]
            k1p, k1v = v, (v0 - w2) * p
            p2, v2 = p + 0.5 * h * k1p, v + 0.5 * h * k1v
            k2p, k2v = v2, (vm - w2) * p2
            p3, v3 = p + 0.5 * h * k2p, v + 0.5 * h * k2v
            k3p, k3v = v3, (vm - w2) * p3
            p4, v4 = p + h * k3p, v + h * k3v
            k4p, k4v = v4, (v1 - w2) * p4
            p += h / 6.0 * (k1p + 2 * k2p + 2 * k3p + k4p)
            v += h / 6.0 * (k1v + 2 * k2v + 2 * k3v + k4v)
    return np.array([p, v])


def a_in_pole(w, l, kind=None, eps=0.0, x_start=-30.0, x_out=60.0, h=0.02):
    v_peak = potential_peak(l)
    phase = np.exp(-1j * w * x_start)
    y_h = integrate_perturbed(np.array([phase, -1j * w * phase]), w, l,
                              [(x_start, 0.0, h)], kind, eps, v_peak)
    r_out = float(eg.r_of_x(np.array([x_out]))[0])
    basis = {}
    for name, sign in (("up", 1.0), ("down", -1.0)):
        yb = eg.basis_state(x_out, r_out, np.array([w]), l, C_SCALAR, sign)
        yb = np.array([complex(yb[0][0]), complex(yb[1][0])])
        basis[name] = integrate_perturbed(yb, w, l, [(x_out, 0.0, h)],
                                          kind, eps, v_peak)
    wronskian_up = y_h[0] * basis["up"][1] - y_h[1] * basis["up"][0]
    return wronskian_up / (2j * w)


def find_fundamental(l, kind=None, eps=0.0):
    w0 = KNOWN[(l, 0)]
    w1 = w0 * (1.0 + 0.01 + 0.01j)
    f0 = a_in_pole(w0, l, kind, eps)
    f1 = a_in_pole(w1, l, kind, eps)
    for _ in range(30):
        if f1 == f0:
            break
        w2 = w1 - f1 * (w1 - w0) / (f1 - f0)
        step = abs(w2 - w1)
        w0, f0, w1 = w1, f1, w2
        f1 = a_in_pole(w1, l, kind, eps)
        if step < 1e-11:
            break
    return w1, f1


def pole_shift_table(eps_levels=(0.002, 0.01, 0.05)):
    rows = []
    for l in (1, 2):
        base, _ = find_fundamental(l)
        for kind in BUMPS:
            for eps in eps_levels:
                moved, _ = find_fundamental(l, kind, eps)
                rows.append({
                    "l": l, "kind": kind, "eps": eps, "base": base,
                    "moved": moved, "shift": abs(moved - base),
                    "kappa": abs(moved - base) / eps,
                })
    return rows


def evolve(l=1, kind=None, eps=0.0, dx=0.05, duration=120.0):
    courant = 0.9
    dt = courant * dx
    x = np.arange(-80.0, 160.0 + dx, dx)
    sys.path.insert(0, os.path.join(
        BASE, "..", "EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19"))
    import kerr_greybody_overtone as kg
    r = kg.radius_from_tortoise(x, 0.0)
    potential = (1.0 - 2.0 / r) * (l * (l + 1) / r ** 2 + C_SCALAR / r ** 3)
    if kind is not None:
        potential = potential + bump_values(x, kind, eps, potential_peak(l))
    psi = np.exp(-((x - 5.0) ** 2) / (2.0 * 1.5 ** 2))
    psi_prev = psi.copy()
    observer = int(np.argmin(np.abs(x - 25.0)))
    steps = int(round(duration / dt))
    t = np.empty(steps)
    y = np.empty(steps)
    mur = (dt - dx) / (dt + dx)
    for i in range(steps):
        lap = np.zeros_like(psi)
        lap[1:-1] = (psi[2:] - 2.0 * psi[1:-1] + psi[:-2]) / dx ** 2
        nxt = 2.0 * psi - psi_prev + dt ** 2 * (lap - potential * psi)
        nxt[0] = psi[1] + mur * (nxt[1] - psi[0])
        nxt[-1] = psi[-2] + mur * (nxt[-2] - psi[-1])
        psi_prev, psi = psi, nxt
        t[i] = (i + 1) * dt
        y[i] = psi[observer]
    return t, y


def fit_fixed_modes(t, y, start, end, n_modes, tail=False):
    mask = (t >= start) & (t <= end)
    tt, yy = t[mask], y[mask]
    tau = tt - start
    omegas = [KNOWN[(1, n)] for n in range(n_modes)]
    columns = []
    for om in omegas:
        env = np.exp(om.imag * tau)
        columns.append(env * np.cos(om.real * tau))
        columns.append(env * np.sin(om.real * tau))
    if tail:
        columns.append((tt / 50.0) ** -5.0)
    design = np.column_stack(columns)
    coef, _, _, singular = np.linalg.lstsq(design, yy, rcond=None)
    resid = yy - design @ coef
    amps = np.array([coef[2 * i] + 1j * coef[2 * i + 1]
                     for i in range(n_modes)])
    return {
        "start": float(start), "end": float(end), "n_modes": n_modes,
        "relative_rms": float(np.sqrt(np.mean(resid ** 2))
                              / np.sqrt(np.mean(yy ** 2))),
        "amplitudes": amps, "magnitudes": np.abs(amps),
        "condition": float(singular[0] / singular[-1]),
    }


def overtone_amplitude_table(eps_levels=(0.0, 0.01, 0.05)):
    rows = []
    for eps in eps_levels:
        kind = None if eps == 0.0 else "peak"
        t, y = evolve(1, kind, eps)
        fit = fit_fixed_modes(t, y, 30.0, 90.0, 3, tail=True)
        fit["eps"] = eps
        rows.append(fit)
    return rows


def overtone_profile(t, y, start=30.0, end=90.0):
    base = fit_fixed_modes(t, y, start, end, 3, tail=True)
    profile = {}
    for label, om1 in (
            ("true", KNOWN[(1, 1)]),
            ("im_plus_0.02", KNOWN[(1, 1)] - 0.02j),
            ("im_minus_0.02", KNOWN[(1, 1)] + 0.02j),
            ("re_plus_0.02", KNOWN[(1, 1)] + 0.02),
            ("re_minus_0.02", KNOWN[(1, 1)] - 0.02)):
        saved = KNOWN[(1, 1)]
        KNOWN[(1, 1)] = om1
        try:
            moved = fit_fixed_modes(t, y, start, end, 3, tail=True)
        finally:
            KNOWN[(1, 1)] = saved
        profile[label] = moved["relative_rms"] / base["relative_rms"]
    return base, profile
