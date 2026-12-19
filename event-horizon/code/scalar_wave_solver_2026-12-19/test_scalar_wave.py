import numpy as np
from scalar_wave import ScalarWaveSolver, cfl_limit, local_timestepping, potential, radius_from_tortoise, tortoise


def test_tortoise_roundtrip():
    r = np.array([2.5, 3.0, 6.0, 20.0, 100.0])
    back = radius_from_tortoise(tortoise(r, 1.0), 1.0)
    assert np.max(np.abs(back - r)) < 1e-8


def test_potential_peak_near_photon_sphere():
    r = np.linspace(2.1, 20.0, 20000)
    peak = r[np.argmax(potential(r, 1.0, 1))]
    assert 2.7 < peak < 3.3


def test_cfl_limit():
    assert cfl_limit(0.1) == 0.1


def test_flat_space_pulse_splits_and_conserves():
    s = ScalarWaveSolver(mass=0.0, ell=0, r_star_min=-80.0, r_star_max=80.0, dx=0.1)
    s.set_gaussian(center=0.0, width=3.0)
    e0 = s.energy()
    s.run(20.0)
    left = np.max(np.abs(s.psi[s.x < -10]))
    right = np.max(np.abs(s.psi[s.x > 10]))
    assert left > 0.3 and right > 0.3
    assert abs(s.energy() - e0) / e0 < 0.05


def test_schwarzschild_stable_and_bounded():
    s = ScalarWaveSolver(mass=1.0, ell=1, dx=0.1)
    s.set_gaussian(center=30.0, width=3.0)
    s.run(80.0)
    assert np.all(np.isfinite(s.psi))
    assert np.max(np.abs(s.psi)) < 1.5


def test_convergence_second_order():
    errors = []
    for dx in (0.2, 0.1, 0.05):
        s = ScalarWaveSolver(mass=0.0, ell=0, r_star_min=-80.0, r_star_max=80.0, dx=dx)
        s.set_gaussian(center=0.0, width=3.0)
        s.run(10.0)
        exact = 0.5 * np.exp(-((s.x - 10.0) ** 2) / 18.0) + 0.5 * np.exp(-((s.x + 10.0) ** 2) / 18.0)
        errors.append(np.sqrt(np.mean((s.psi - exact) ** 2)))
    assert errors[1] < errors[0] / 2.5
    assert errors[2] < errors[1] / 2.5


def test_local_timestepping_runs():
    coarse, fine = local_timestepping(duration=10.0)
    assert abs(coarse.time - 10.0) < 0.2
    assert abs(fine.time - 10.0) < 0.2
    assert np.all(np.isfinite(fine.psi))
