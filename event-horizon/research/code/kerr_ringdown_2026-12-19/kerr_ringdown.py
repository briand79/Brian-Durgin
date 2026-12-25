import numpy as np
from scipy.optimize import least_squares

LEAVER = {
    0.0: 0.292936 - 0.097660j,
    0.3: 0.320126 - 0.096691j,
    0.6: 0.360285 - 0.092242j,
    0.9: 0.437234 - 0.071848j,
    0.99: 0.493423 - 0.036712j,
}
SPINS = (0.0, 0.3, 0.6, 0.9)
X_MIN = -80.0
X_MAX = 160.0
CENTER = 5.0
WIDTH = 1.5
OBSERVER = 25.0
FIT_START = 60.0
FIT_END = 110.0


def horizons(spin):
    root = np.sqrt(max(1.0 - spin**2, 0.0))
    return 1.0 + root, 1.0 - root


def tortoise(r, spin):
    r = np.asarray(r, dtype=float)
    if abs(spin) < 1e-12:
        return r + 2.0 * np.log(np.abs(r / 2.0 - 1.0))
    r_plus, r_minus = horizons(spin)
    c_plus = 2.0 * r_plus / (r_plus - r_minus)
    c_minus = 2.0 * r_minus / (r_plus - r_minus)
    return (
        r
        + c_plus * np.log(np.abs(r - r_plus) / 2.0)
        - c_minus * np.log(np.abs(r - r_minus) / 2.0)
    )


def radius_from_tortoise(x, spin):
    x = np.asarray(x, dtype=float)
    r_plus, _ = horizons(spin)
    r = np.maximum(np.abs(x), r_plus * 1.01)
    for _ in range(100):
        delta = r**2 - 2.0 * r + spin**2
        step = (tortoise(r, spin) - x) * delta / (r**2 + spin**2)
        r = np.maximum(r - step, r_plus * 1.0000001)
    return r


def coefficients(r, spin, ell=1, m_mode=1, a_value=None):
    r = np.asarray(r, dtype=float)
    s = r**2 + spin**2
    delta = r**2 - 2.0 * r + spin**2
    a_lm = ell * (ell + 1.0) if a_value is None else a_value
    c2 = (s**2 - spin**2 * delta) / s**2
    drag = 4.0 * spin * m_mode * r / s**2
    c0 = (spin**2 * m_mode**2 - a_lm * delta) / s**2
    return c2, drag, c0


def spatial_operator(psi, s, s_half, dx):
    flux = s_half * (psi[1:] - psi[:-1]) / dx
    out = np.zeros_like(psi)
    out[1:-1] = (flux[1:] - flux[:-1]) / (dx * s[1:-1])
    return out


def evolve(spin, dx=0.05, courant=0.9, duration=140.0, ell=1, m_mode=1,
           center=CENTER, width=WIDTH, observer=OBSERVER, a_value=None):
    if abs(spin) >= 1.0:
        raise ValueError("spin magnitude must stay below 1")
    dt = courant * dx
    x = np.arange(X_MIN, X_MAX + dx, dx)
    r = radius_from_tortoise(x, spin)
    s = r**2 + spin**2
    r_half = radius_from_tortoise(x[:-1] + 0.5 * dx, spin)
    s_half = r_half**2 + spin**2
    c2, drag, c0 = coefficients(r, spin, ell, m_mode, a_value)
    psi = np.exp(-((x - center) ** 2) / (2.0 * width**2)).astype(complex)
    accel = (spatial_operator(psi, s, s_half, dx) + c0 * psi) / c2
    psi_prev = psi + 0.5 * dt**2 * accel
    alpha = c2 / dt**2 + 1j * drag / (2.0 * dt)
    mur = (dt - dx) / (dt + dx)
    idx = int(np.argmin(np.abs(x - observer)))
    steps = int(round(duration / dt))
    t = np.empty(steps)
    y = np.empty(steps, dtype=complex)
    for i in range(steps):
        rhs = (
            spatial_operator(psi, s, s_half, dx)
            + c0 * psi
            + 2.0 * c2 * psi / dt**2
            - c2 * psi_prev / dt**2
            + 1j * drag * psi_prev / (2.0 * dt)
        )
        psi_next = rhs / alpha
        psi_next[0] = psi[1] + mur * (psi_next[1] - psi[0])
        psi_next[-1] = psi[-2] + mur * (psi_next[-2] - psi[-1])
        psi_prev, psi = psi, psi_next
        t[i] = (i + 1) * dt
        y[i] = psi[idx]
    return t, y, x, r


def fit_two_mode(t, y, t_start=FIT_START, t_end=FIT_END, omega_guess=0.35):
    mask = (t >= t_start) & (t <= t_end)
    tt = t[mask] - t_start
    yy = y[mask]

    def model(params):
        ar, ai, br, bi, wr, wi, vr, vi = params
        return (
            (ar + 1j * ai) * np.exp((-wi - 1j * wr) * tt)
            + (br + 1j * bi) * np.exp((-vi - 1j * vr) * tt)
        )

    def residual(params):
        diff = yy - model(params)
        return np.concatenate([diff.real, diff.imag])

    start = [yy[0].real / 2.0, 0.0, yy[0].real / 2.0, 0.0,
             omega_guess, 0.09, -omega_guess, 0.09]
    lower = [-np.inf, -np.inf, -np.inf, -np.inf, 0.01, 0.001, -2.0, 0.001]
    upper = [np.inf, np.inf, np.inf, np.inf, 2.0, 1.0, -0.01, 1.0]
    sol = least_squares(residual, start, bounds=(lower, upper))
    ar, ai, br, bi, wr, wi, vr, vi = sol.x
    rel = float(np.sqrt(np.mean(np.abs(yy - model(sol.x)) ** 2))
                / np.max(np.abs(yy)))
    return {
        "omega": complex(wr, -wi),
        "omega_retro": complex(vr, -vi),
        "amplitude": complex(ar, ai),
        "amplitude_retro": complex(br, bi),
        "rel_residual": rel,
        "t_start": t_start,
        "t_end": t_end,
    }


def prony(t, y, t_start=FIT_START, t_end=FIT_END, order=2):
    mask = (t >= t_start) & (t <= t_end)
    tt = t[mask] - t_start
    yy = y[mask]
    dt = float(t[1] - t[0])
    rows = len(yy) - order
    matrix = np.column_stack(
        [yy[order - j - 1: order - j - 1 + rows] for j in range(order)]
    )
    coef, *_ = np.linalg.lstsq(matrix, yy[order:], rcond=None)
    roots = np.roots(np.concatenate([[1.0], -coef]))
    omegas = 1j * np.log(roots.astype(complex)) / dt
    order_idx = np.argsort(-omegas.real)
    omegas = omegas[order_idx]
    vandermonde = np.column_stack(
        [np.exp(-1j * w * tt) for w in omegas]
    )
    amplitudes, *_ = np.linalg.lstsq(vandermonde, yy, rcond=None)
    rel = float(np.sqrt(np.mean(np.abs(yy - vandermonde @ amplitudes) ** 2))
                / np.max(np.abs(yy)))
    return {
        "omega": complex(omegas[0]),
        "omega_retro": complex(omegas[-1]),
        "amplitude": complex(amplitudes[0]),
        "amplitude_retro": complex(amplitudes[-1]),
        "rel_residual": rel,
    }


def extract(spin, dx=0.05, courant=0.9, t_start=FIT_START, t_end=FIT_END,
            a_value=None):
    t, y, x, r = evolve(spin, dx=dx, courant=courant, a_value=a_value)
    fit = fit_two_mode(t, y, t_start, t_end)
    fit["prony"] = prony(t, y, t_start, t_end)
    fit["spin"] = spin
    fit["dx"] = dx
    fit["courant"] = courant
    fit["leaver"] = LEAVER[spin]
    fit["err_re_pct"] = float(
        100.0 * abs(fit["omega"].real - LEAVER[spin].real) / LEAVER[spin].real
    )
    fit["err_im_pct"] = float(
        100.0 * abs(fit["omega"].imag - LEAVER[spin].imag)
        / abs(LEAVER[spin].imag)
    )
    fit["Q"] = fit["omega"].real / (2.0 * abs(fit["omega"].imag))
    fit["tau"] = 1.0 / abs(fit["omega"].imag)
    return t, y, x, r, fit
