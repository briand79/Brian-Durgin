import numpy as np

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




def tail_evolve(spin, dx=0.05, duration=500.0, ell=1, m_mode=1,
                x_min=-300.0, x_max=600.0, observer=10.0):
    courant = 0.9
    dt = courant * dx
    x = np.arange(x_min, x_max + dx, dx)
    r = radius_from_tortoise(x, spin)
    s = r ** 2 + spin ** 2
    r_half = radius_from_tortoise(x[:-1] + 0.5 * dx, spin)
    s_half = r_half ** 2 + spin ** 2
    c2, drag, c0 = coefficients(r, spin, ell, m_mode)
    pulse = np.exp(-((x - 10.0) ** 2) / 18.0)
    psi = np.zeros_like(x, dtype=complex)
    prev = (-dt * pulse).astype(complex)
    alpha = c2 / dt ** 2 + 1j * drag / (2.0 * dt)
    mur = (dt - dx) / (dt + dx)
    idx = int(np.argmin(np.abs(x - observer)))
    steps = int(round(duration / dt))
    t = np.empty(steps)
    y = np.empty(steps, dtype=complex)
    for i in range(steps):
        rhs = (
            spatial_operator(psi, s, s_half, dx)
            + c0 * psi
            + 2.0 * c2 * psi / dt ** 2
            - c2 * prev / dt ** 2
            + 1j * drag * prev / (2.0 * dt)
        )
        nxt = rhs / alpha
        nxt[0] = psi[1] + mur * (nxt[1] - psi[0])
        nxt[-1] = psi[-2] + mur * (nxt[-2] - psi[-1])
        prev, psi = psi, nxt
        t[i] = (i + 1) * dt
        y[i] = psi[idx]
    return t, y


def envelope(t, y, width=20.0, start=40.0):
    centres = []
    values = []
    lo = start
    while lo + width <= t[-1]:
        mask = (t >= lo) & (t < lo + width)
        centres.append(lo + 0.5 * width)
        values.append(float(np.max(np.abs(y[mask]))))
        lo += width
    return np.array(centres), np.array(values)


def window_slope(centres, values, lo, hi):
    mask = (centres >= lo) & (centres <= hi) & (values > 0.0)
    slope, intercept = np.polyfit(np.log(centres[mask]), np.log(values[mask]), 1)
    return float(slope)


def local_slopes(centres, values, width=120.0, step=40.0):
    rows = []
    lo = 100.0
    while lo + width <= centres[-1]:
        rows.append({
            "window": [float(lo), float(lo + width)],
            "slope": window_slope(centres, values, lo, lo + width),
            "envelope_mid": float(np.interp(lo + 0.5 * width, centres, values)),
        })
        lo += step
    return rows


def tail_run(spin, dx=0.05, duration=500.0):
    t, y = tail_evolve(spin, dx=dx, duration=duration)
    centres, values = envelope(t, y)
    return {
        "spin": float(spin),
        "dx": float(dx),
        "centres": centres,
        "envelope": values,
        "slope_120_250": window_slope(centres, values, 120.0, 250.0),
        "slope_200_400": window_slope(centres, values, 200.0, 400.0),
        "local": local_slopes(centres, values),
        "envelope_200": float(np.interp(200.0, centres, values)),
        "envelope_400": float(np.interp(400.0, centres, values)),
    }


def price_exponent_schwarzschild(ell=1):
    return -(2 * ell + 3)
