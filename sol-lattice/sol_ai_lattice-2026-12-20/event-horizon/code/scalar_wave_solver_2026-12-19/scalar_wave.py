import numpy as np

def trapezoid(y, x=None, dx=1.0):
    integrate = getattr(np, "trapezoid", None)
    if integrate is None:
        integrate = np.trapz
    return integrate(y, x=x, dx=dx)


def tortoise(r, mass):
    return r + 2.0 * mass * np.log(np.abs(r / (2.0 * mass) - 1.0))


def radius_from_tortoise(r_star, mass):
    r = np.maximum(np.abs(r_star), 2.01 * mass)
    for _ in range(60):
        f = tortoise(r, mass) - r_star
        fp = 1.0 / (1.0 - 2.0 * mass / r)
        r = r - f / fp
        r = np.maximum(r, 2.000001 * mass)
    return r


def potential(r, mass, ell):
    f = 1.0 - 2.0 * mass / r
    return f * (ell * (ell + 1.0) / r**2 + 2.0 * mass / r**3)


class ScalarWaveSolver:
    def __init__(self, mass=1.0, ell=1, r_star_min=-60.0, r_star_max=120.0, dx=0.1, courant=0.9):
        self.mass = mass
        self.ell = ell
        self.dx = dx
        self.dt = courant * dx
        self.courant = courant
        self.x = np.arange(r_star_min, r_star_max + dx, dx)
        if mass > 0:
            self.r = radius_from_tortoise(self.x, mass)
            self.v = potential(self.r, mass, ell)
        else:
            self.r = np.abs(self.x)
            self.v = np.zeros_like(self.x)
        self.psi = np.zeros_like(self.x)
        self.psi_prev = np.zeros_like(self.x)
        self.time = 0.0

    def set_gaussian(self, center=30.0, width=3.0, amplitude=1.0):
        self.psi = amplitude * np.exp(-((self.x - center) ** 2) / (2.0 * width**2))
        self.psi_prev = self.psi.copy()
        self.time = 0.0

    def step(self):
        lap = np.zeros_like(self.psi)
        lap[1:-1] = (self.psi[2:] - 2.0 * self.psi[1:-1] + self.psi[:-2]) / self.dx**2
        accel = lap - self.v * self.psi
        psi_next = 2.0 * self.psi - self.psi_prev + self.dt**2 * accel
        psi_next[0] = self.psi[1] + (self.dt - self.dx) / (self.dt + self.dx) * (psi_next[1] - self.psi[0])
        psi_next[-1] = self.psi[-2] + (self.dt - self.dx) / (self.dt + self.dx) * (psi_next[-2] - self.psi[-1])
        self.psi_prev = self.psi
        self.psi = psi_next
        self.time += self.dt

    def run(self, duration):
        steps = int(round(duration / self.dt))
        for _ in range(steps):
            self.step()
        return self.time

    def energy(self):
        dpsi_dt = (self.psi - self.psi_prev) / self.dt
        dpsi_dx = np.gradient(self.psi, self.dx)
        density = 0.5 * (dpsi_dt**2 + dpsi_dx**2 + self.v * self.psi**2)
        return float(trapezoid(density, self.x))


def cfl_limit(dx, courant_max=1.0):
    return courant_max * dx


def local_timestepping(mass=1.0, ell=1, duration=40.0, coarse_dx=0.2, ratio=2):
    coarse = ScalarWaveSolver(mass=mass, ell=ell, dx=coarse_dx, courant=0.9)
    coarse.set_gaussian()
    fine = ScalarWaveSolver(mass=mass, ell=ell, r_star_min=-20.0, r_star_max=40.0, dx=coarse_dx / ratio, courant=0.9)
    fine.set_gaussian()
    coarse_steps = int(round(duration / coarse.dt))
    for _ in range(coarse_steps):
        coarse.step()
        for _ in range(ratio):
            fine.step()
    return coarse, fine
