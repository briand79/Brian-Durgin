import numpy as np
from scipy.integrate import solve_ivp

def price_exponent(ell, location="fixed_r"):
    if location == "fixed_r":
        return -(2 * ell + 3)
    if location == "null_infinity":
        return -(ell + 2)
    if location == "horizon":
        return -(2 * ell + 3)
    raise ValueError(location)

def tortoise(r, mass=1.0):
    return r + 2.0 * mass * np.log(np.abs(r / (2.0 * mass) - 1.0))

def radius_from_tortoise(x, mass=1.0):
    r = np.maximum(np.abs(x), 2.01 * mass)
    for _ in range(60):
        r = r - (tortoise(r, mass) - x) / (1.0 / (1.0 - 2.0 * mass / r))
        r = np.maximum(r, 2.000001 * mass)
    return r

def tail_fit(ell=0, duration=600.0, dx=0.2):
    x = np.arange(-400.0, 800.0 + dx, dx)
    r = radius_from_tortoise(x)
    f = 1.0 - 2.0 / r
    v = f * (ell * (ell + 1.0) / r**2 + 2.0 / r**3)
    dt = 0.9 * dx
    g = np.exp(-((x - 10.0) ** 2) / 18.0)
    psi = np.zeros_like(x)
    prev = -dt * g
    idx = int(np.argmin(np.abs(x - 10.0)))
    ts, ys, t = [], [], 0.0
    for _ in range(int(duration / dt)):
        lap = np.zeros_like(psi)
        lap[1:-1] = (psi[2:] - 2.0 * psi[1:-1] + psi[:-2]) / dx**2
        nxt = 2.0 * psi - prev + dt**2 * (lap - v * psi)
        nxt[0] = psi[1] + (dt - dx) / (dt + dx) * (nxt[1] - psi[0])
        nxt[-1] = psi[-2] + (dt - dx) / (dt + dx) * (nxt[-2] - psi[-1])
        prev, psi, t = psi, nxt, t + dt
        ts.append(t)
        ys.append(psi[idx])
    ts, ys = np.array(ts), np.array(ys)
    bt, by = [], []
    for lo in range(60, int(duration) - 20, 20):
        m = (ts >= lo) & (ts < lo + 20)
        bt.append(lo + 10.0)
        by.append(np.max(np.abs(ys[m])))
    bt, by = np.array(bt), np.array(by)
    m = bt >= 200
    slope = float(np.polyfit(np.log(bt[m]), np.log(by[m]), 1)[0])
    return slope, bt, by

def horizon_omega(a, mass=1.0):
    rp = mass + np.sqrt(mass**2 - a**2)
    return a / (2.0 * mass * rp)

def superradiant(a, omega, m=1):
    return 0.0 < omega < m * horizon_omega(a)

def amplification(a, omega, m=1):
    rp = 1.0 + np.sqrt(max(0.0, 1.0 - a * a))
    rm = 1.0 - np.sqrt(max(0.0, 1.0 - a * a))
    k = omega - m * horizon_omega(a)
    aval = 2.0 - 0.2 * (a * omega) ** 2
    lam = aval + a * a * omega * omega - 2.0 * a * m * omega
    rgrid = np.concatenate([rp + np.logspace(-12, 0, 400), np.linspace(rp + 1.0, 200.0, 800)])
    if a > 0:
        xsgrid = rgrid + (2.0 * rp / (rp - rm)) * np.log(np.abs(rgrid - rp)) - (2.0 * rm / (rp - rm)) * np.log(np.abs(rgrid - rm))
    else:
        xsgrid = rgrid + 2.0 * np.log(np.abs(rgrid / 2.0 - 1.0))
    order = np.argsort(xsgrid)
    xsgrid, rgrid = xsgrid[order], rgrid[order]
    def rhs(xs, y):
        r = float(np.interp(xs, xsgrid, rgrid))
        d = (r - rp) * (r - rm)
        dp = 2.0 * r - 2.0
        q = (r * r + a * a) / d
        qp = (2.0 * r * d - (r * r + a * a) * dp) / d**2
        kk = (r * r + a * a) * omega - a * m
        return [y[1], -(dp / (d * q) + qp / q**2) * y[1] - (kk * kk - d * lam) / (d * d * q * q) * y[0]]
    x0 = -40.0
    y0 = [np.exp(-1j * k * x0), -1j * k * np.exp(-1j * k * x0)]
    sol = solve_ivp(rhs, [x0, 100.0], y0, rtol=1e-8, atol=1e-10, dense_output=True, max_step=0.5)
    xs = np.linspace(70.0, 100.0, 601)
    u = sol.sol(xs)[0]
    mat = np.column_stack([np.exp(-1j * omega * xs), np.exp(1j * omega * xs)])
    coef = np.linalg.lstsq(mat, u, rcond=None)[0]
    return float(abs(coef[1] / coef[0]) ** 2 - 1.0)

def table():
    rows = []
    for a in (0.0, 0.5, 0.9, 0.99):
        for w in (0.1, 0.2, 0.3, 0.45):
            rows.append((a, w, horizon_omega(a), superradiant(a, w), amplification(a, w)))
    return rows

if __name__ == "__main__":
    slope, bt, by = tail_fit(0)
    print("tail l=0 slope", round(slope, 3), "Price", price_exponent(0))
    for row in table():
        print(row[0], row[1], round(row[2], 6), row[3], round(row[4], 6))
