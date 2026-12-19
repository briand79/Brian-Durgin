"""Time-domain Schwarzschild scalar ringdown (WB-001 FDTD) + QNM extraction.

Brian Durgin design/orders; code written under his orders, open source under
his name. Paper/simulation only. Moves no Event Horizon formula/design;
negative-energy source remains open, manufacturing closed.

Equation (geometric units G=c=1, mass M):
    d_tt Psi - d_{r*r*} Psi + V_l(r) Psi = 0
    r* = r + 2M ln|r/(2M) - 1|
    V_l = (1 - 2M/r) [ l(l+1)/r^2 + 2M/r^3 ]
Leapfrog FDTD, Mur absorbing boundaries, Courant 0.9.
Extraction: nonlinear least-squares damped sinusoid
    Psi(t) = A exp(-w_I (t-t0)) cos(w_R (t-t0) + phi) + C
on a late-time window, cross-checked by a Prony (matrix-pencil style) fit.
Reference: Leaver continued-fraction scalar QNMs (fundamental n=0), as held
in Brian's master record: l=1: 0.292936-0.097660i, l=2: 0.483644-0.096759i
(WKB-3 in record: l=2: 0.48321-0.09680i). l=0: 0.110455-0.104896i.
"""
import numpy as np
from scipy.optimize import curve_fit

LEAVER = {0: 0.110455 - 0.104896j, 1: 0.292936 - 0.097660j, 2: 0.483644 - 0.096759j}
WKB3 = {2: 0.48321 - 0.09680j}


def tortoise(r, mass=1.0):
    return r + 2.0 * mass * np.log(np.abs(r / (2.0 * mass) - 1.0))


def radius_from_tortoise(r_star, mass=1.0):
    r = np.maximum(np.abs(r_star), 2.01 * mass)
    for _ in range(80):
        f = tortoise(r, mass) - r_star
        fp = 1.0 / (1.0 - 2.0 * mass / r)
        r = np.maximum(r - f / fp, 2.000001 * mass)
    return r


def potential(r, mass, ell):
    return (1.0 - 2.0 * mass / r) * (ell * (ell + 1.0) / r**2 + 2.0 * mass / r**3)


def evolve(ell=2, mass=1.0, dx=0.05, courant=0.9, r_star_min=-80.0,
           r_star_max=160.0, center=5.0, width=1.5, observer=25.0,
           duration=160.0):
    """Evolve Gaussian initial data; return (t, psi_at_observer, x, V)."""
    dt = courant * dx
    x = np.arange(r_star_min, r_star_max + dx, dx)
    r = radius_from_tortoise(x, mass)
    v = potential(r, mass, ell)
    psi = np.exp(-((x - center) ** 2) / (2.0 * width**2))
    psi_prev = psi.copy()  # zero initial velocity
    idx = int(np.argmin(np.abs(x - observer)))
    steps = int(round(duration / dt))
    t = np.empty(steps)
    y = np.empty(steps)
    mur = (dt - dx) / (dt + dx)
    for i in range(steps):
        lap = np.zeros_like(psi)
        lap[1:-1] = (psi[2:] - 2.0 * psi[1:-1] + psi[:-2]) / dx**2
        nxt = 2.0 * psi - psi_prev + dt**2 * (lap - v * psi)
        nxt[0] = psi[1] + mur * (nxt[1] - psi[0])
        nxt[-1] = psi[-2] + mur * (nxt[-2] - psi[-1])
        psi_prev, psi = psi, nxt
        t[i] = (i + 1) * dt
        y[i] = psi[idx]
    return t, y, x, v


def fit_damped_sinusoid(t, y, t0=50.0, t1=100.0, w_guess=0.48):
    m = (t >= t0) & (t <= t1)
    tt, yy = t[m], y[m]

    def model(tt_, A, wr, wi, phi, C):
        return A * np.exp(-wi * (tt_ - t0)) * np.cos(wr * (tt_ - t0) + phi) + C

    p, cov = curve_fit(model, tt, yy,
                       p0=[np.max(np.abs(yy)), w_guess, 0.097, 0.0, 0.0],
                       maxfev=40000)
    resid = yy - model(tt, *p)
    return {
        "omega": complex(p[1], -abs(p[2])),
        "amplitude": float(p[0]), "phase": float(p[3]), "offset": float(p[4]),
        "rms_residual": float(np.sqrt(np.mean(resid**2))),
        "rel_residual": float(np.sqrt(np.mean(resid**2)) / np.max(np.abs(yy))),
        "sigma_wr": float(np.sqrt(cov[1, 1])), "sigma_wi": float(np.sqrt(cov[2, 2])),
        "t0": t0, "t1": t1, "model": model, "params": p,
    }


def prony(t, y, t0=50.0, t1=100.0, order=2):
    """Prony extraction on uniformly sampled window; returns dominant omega."""
    m = (t >= t0) & (t <= t1)
    yy = y[m] - np.mean(y[m])
    dt = float(t[1] - t[0])
    n = len(yy)
    # Build Hankel-like linear prediction: y[k] = sum_j c_j y[k-j-1]
    rows = n - order
    A = np.column_stack([yy[order - j - 1: order - j - 1 + rows] for j in range(order)])
    coef, *_ = np.linalg.lstsq(A, yy[order:], rcond=None)
    roots = np.roots(np.concatenate([[1.0], -coef]))
    omegas = 1j * np.log(roots.astype(complex)) / dt  # root z=exp(-i w dt)
    # physical root: positive real part, negative imaginary part
    cand = [w for w in omegas if w.real > 0.01 and w.imag < 0]
    return max(cand, key=lambda w: w.real) if cand else complex(np.nan, np.nan)


def extract(ell, dx=0.05, t0=50.0, t1=100.0):
    t, y, x, v = evolve(ell=ell, dx=dx)
    fit = fit_damped_sinusoid(t, y, t0, t1, w_guess=LEAVER[ell].real)
    fit["prony_omega"] = prony(t, y, t0, t1)
    fit["leaver"] = LEAVER[ell]
    fit["err_re_pct"] = 100.0 * abs(fit["omega"].real - LEAVER[ell].real) / LEAVER[ell].real
    fit["err_im_pct"] = 100.0 * abs(fit["omega"].imag - LEAVER[ell].imag) / abs(LEAVER[ell].imag)
    fit["Q"] = fit["omega"].real / (2.0 * abs(fit["omega"].imag))
    fit["tau"] = 1.0 / abs(fit["omega"].imag)
    return t, y, x, v, fit


if __name__ == "__main__":
    for ell in (1, 2):
        _, _, _, _, f = extract(ell)
        print(f"l={ell} fit wM = {f['omega'].real:.6f} {f['omega'].imag:+.6f}i "
              f"Leaver {f['leaver'].real:.6f} {f['leaver'].imag:+.6f}i "
              f"errRe={f['err_re_pct']:.3f}% errIm={f['err_im_pct']:.3f}% "
              f"Q={f['Q']:.3f} tau/M={f['tau']:.3f} relresid={f['rel_residual']:.2e} "
              f"Prony {f['prony_omega'].real:.6f} {f['prony_omega'].imag:+.6f}i")
