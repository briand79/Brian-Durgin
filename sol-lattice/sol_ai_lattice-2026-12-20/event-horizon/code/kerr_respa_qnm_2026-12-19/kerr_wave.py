import numpy as np

def trapezoid(y, x=None, dx=1.0):
    integrate = getattr(np, "trapezoid", None)
    if integrate is None:
        integrate = np.trapz
    return integrate(y, x=x, dx=dx)


def horizons(mass, spin):
    a = spin * mass
    root = np.sqrt(max(mass**2 - a**2, 0.0))
    return mass + root, mass - root


def delta(r, mass, spin):
    a = spin * mass
    return r**2 - 2.0 * mass * r + a**2


def kerr_tortoise(r, mass, spin):
    a = spin * mass
    r_plus, r_minus = horizons(mass, spin)
    if abs(spin) < 1e-12:
        return r + 2.0 * mass * np.log(np.abs(r / (2.0 * mass) - 1.0))
    c_plus = 2.0 * mass * r_plus / (r_plus - r_minus)
    c_minus = 2.0 * mass * r_minus / (r_plus - r_minus)
    return (
        r
        + c_plus * np.log(np.abs(r - r_plus) / (2.0 * mass))
        - c_minus * np.log(np.abs(r - r_minus) / (2.0 * mass))
    )


def radius_from_kerr_tortoise(r_star, mass, spin):
    r_plus, _ = horizons(mass, spin)
    r = np.maximum(np.abs(r_star), r_plus * 1.01)
    a = spin * mass
    for _ in range(80):
        f = kerr_tortoise(r, mass, spin) - r_star
        fp = (r**2 + a**2) / delta(r, mass, spin)
        r = r - f / fp
        r = np.maximum(r, r_plus * 1.000001)
    return r


def ergosphere_radius(mass, spin, theta=np.pi / 2.0):
    a = spin * mass
    return mass + np.sqrt(max(mass**2 - (a * np.cos(theta)) ** 2, 0.0))


def isco_radius(mass, spin, prograde=True):
    a = abs(spin) if prograde else -abs(spin)
    z1 = 1.0 + (1.0 - a**2) ** (1.0 / 3.0) * ((1.0 + a) ** (1.0 / 3.0) + (1.0 - a) ** (1.0 / 3.0))
    z2 = np.sqrt(3.0 * a**2 + z1**2)
    sign = -1.0 if prograde else 1.0
    return mass * (3.0 + z2 + sign * np.sqrt(max((3.0 - z1) * (3.0 + z1 + 2.0 * z2), 0.0)))


def photon_orbit_radius(mass, spin, prograde=True):
    a = abs(spin) if prograde else -abs(spin)
    return 2.0 * mass * (1.0 + np.cos((2.0 / 3.0) * np.arccos(-a)))


def frame_drag_omega(r, mass, spin):
    a = spin * mass
    return 2.0 * mass * a * r / ((r**2 + a**2) ** 2 - a**2 * delta(r, mass, spin))


def kerr_potential(r, mass, spin, ell, m_mode=1):
    a = spin * mass
    d = delta(r, mass, spin)
    denom = r**2 + a**2
    lam = ell * (ell + 1.0)
    return d / denom**2 * (lam + 2.0 * mass * r / denom)


class KerrScalarSolver:
    def __init__(self, mass=1.0, spin=0.0, ell=1, m_mode=1, r_star_min=-60.0, r_star_max=120.0, dx=0.1, courant=0.9):
        if abs(spin) >= 1.0:
            raise ValueError("spin magnitude must stay below 1")
        self.mass = mass
        self.spin = spin
        self.ell = ell
        self.m_mode = m_mode
        self.dx = dx
        self.dt = courant * dx
        self.x = np.arange(r_star_min, r_star_max + dx, dx)
        self.r = radius_from_kerr_tortoise(self.x, mass, spin)
        self.v = kerr_potential(self.r, mass, spin, ell, m_mode)
        self.omega_drag = frame_drag_omega(self.r, mass, spin)
        self.psi = np.zeros_like(self.x, dtype=complex)
        self.psi_prev = np.zeros_like(self.x, dtype=complex)
        self.time = 0.0

    def set_gaussian(self, center=0.0, width=2.0, amplitude=1.0):
        self.psi = amplitude * np.exp(-((self.x - center) ** 2) / (2.0 * width**2)).astype(complex)
        self.psi_prev = self.psi.copy()
        self.time = 0.0

    def step(self):
        lap = np.zeros_like(self.psi)
        lap[1:-1] = (self.psi[2:] - 2.0 * self.psi[1:-1] + self.psi[:-2]) / self.dx**2
        drag = 1.0j * self.m_mode * self.omega_drag * self.dt
        rhs = 2.0 * self.psi - self.psi_prev + self.dt**2 * (lap - self.v * self.psi) - drag * self.psi_prev
        psi_next = rhs / (1.0 - drag)
        c = (self.dt - self.dx) / (self.dt + self.dx)
        psi_next[0] = self.psi[1] + c * (psi_next[1] - self.psi[0])
        psi_next[-1] = self.psi[-2] + c * (psi_next[-2] - self.psi[-1])
        self.psi_prev = self.psi
        self.psi = psi_next
        self.time += self.dt

    def run(self, duration, observer_x=10.0):
        steps = int(round(duration / self.dt))
        idx = int(np.argmin(np.abs(self.x - observer_x)))
        times = np.empty(steps)
        signal = np.empty(steps, dtype=complex)
        for i in range(steps):
            self.step()
            times[i] = self.time
            signal[i] = self.psi[idx]
        return times, signal

    def energy(self):
        dpsi_dt = (self.psi - self.psi_prev) / self.dt
        dpsi_dx = np.gradient(self.psi, self.dx)
        density = 0.5 * (np.abs(dpsi_dt) ** 2 + np.abs(dpsi_dx) ** 2 + self.v * np.abs(self.psi) ** 2)
        return float(trapezoid(density, self.x))


def extract_qnm(times, signal, t_min=35.0, t_max=110.0):
    mask = (times > t_min) & (times < t_max)
    t = times[mask]
    y = np.real(signal[mask])
    crossings = []
    for i in range(len(y) - 1):
        if y[i] == 0.0 or y[i] * y[i + 1] < 0.0:
            crossings.append(t[i] - y[i] * (t[i + 1] - t[i]) / (y[i + 1] - y[i]))
    crossings = np.array(crossings)
    period = 2.0 * np.median(np.diff(crossings))
    omega = 2.0 * np.pi / period
    peaks = []
    for i in range(1, len(y) - 1):
        if abs(y[i]) > abs(y[i - 1]) and abs(y[i]) >= abs(y[i + 1]) and abs(y[i]) > 1e-6:
            peaks.append((t[i], abs(y[i])))
    peak_t = np.array([p[0] for p in peaks])
    peak_a = np.array([p[1] for p in peaks])
    gamma = -np.polyfit(peak_t, np.log(peak_a), 1)[0]
    return float(omega), float(gamma)


class RespaWaveSolver:
    def __init__(self, mass=1.0, spin=0.0, ell=1, dx=0.1, outer_dt=0.09, inner_steps=4):
        self.base = KerrScalarSolver(mass=mass, spin=spin, ell=ell, dx=dx, courant=0.9)
        self.x = self.base.x
        self.v = self.base.v
        self.dx = dx
        self.outer_dt = outer_dt
        self.inner_steps = inner_steps
        self.psi = np.zeros_like(self.x)
        self.pi = np.zeros_like(self.x)
        self.time = 0.0
        self.force_evals = 0

    def set_gaussian(self, center=0.0, width=2.0, amplitude=1.0):
        self.psi = amplitude * np.exp(-((self.x - center) ** 2) / (2.0 * width**2))
        self.pi = np.zeros_like(self.x)
        self.time = 0.0
        self.force_evals = 0

    def laplacian(self, psi):
        lap = np.zeros_like(psi)
        lap[1:-1] = (psi[2:] - 2.0 * psi[1:-1] + psi[:-2]) / self.dx**2
        return lap

    def outer_step(self):
        dt = self.outer_dt
        inner_dt = dt / self.inner_steps
        self.pi = self.pi - 0.5 * dt * self.v * self.psi
        self.force_evals += 1
        for _ in range(self.inner_steps):
            self.pi = self.pi + 0.5 * inner_dt * self.laplacian(self.psi)
            self.psi = self.psi + inner_dt * self.pi
            self.pi = self.pi + 0.5 * inner_dt * self.laplacian(self.psi)
            self.force_evals += 2
        self.pi = self.pi - 0.5 * dt * self.v * self.psi
        self.force_evals += 1
        self.psi[0] = 0.0
        self.psi[-1] = 0.0
        self.time += dt

    def run(self, duration):
        steps = int(round(duration / self.outer_dt))
        for _ in range(steps):
            self.outer_step()
        return self.time

    def energy(self):
        dpsi_dx = np.gradient(self.psi, self.dx)
        density = 0.5 * (self.pi**2 + dpsi_dx**2 + self.v * self.psi**2)
        return float(trapezoid(density, self.x))
