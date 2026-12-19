import numpy as np

from kerr_wave import (
    KerrScalarSolver,
    RespaWaveSolver,
    ergosphere_radius,
    extract_qnm,
    horizons,
    isco_radius,
    kerr_potential,
    kerr_tortoise,
    photon_orbit_radius,
    radius_from_kerr_tortoise,
)


def test_horizons():
    r_plus, r_minus = horizons(1.0, 0.0)
    assert abs(r_plus - 2.0) < 1e-12
    assert abs(r_minus) < 1e-12
    r_plus, r_minus = horizons(1.0, 0.6)
    assert abs(r_plus - 1.8) < 1e-12
    assert abs(r_minus - 0.2) < 1e-12


def test_tortoise_roundtrip():
    r = np.array([2.5, 3.0, 5.0, 10.0, 30.0])
    back = radius_from_kerr_tortoise(kerr_tortoise(r, 1.0, 0.6), 1.0, 0.6)
    assert np.max(np.abs(back - r)) < 1e-6


def test_schwarzschild_limit_potential():
    r = np.linspace(2.1, 30.0, 500)
    expected = (1.0 - 2.0 / r) * (2.0 / r**2 + 2.0 / r**3)
    assert np.max(np.abs(kerr_potential(r, 1.0, 0.0, 1) - expected)) < 1e-12


def test_ergosphere_and_orbits():
    assert abs(ergosphere_radius(1.0, 0.9) - 2.0) < 1e-12
    assert abs(isco_radius(1.0, 0.0) - 6.0) < 1e-9
    assert isco_radius(1.0, 0.9) < isco_radius(1.0, 0.0)
    assert abs(photon_orbit_radius(1.0, 0.0) - 3.0) < 1e-9
    assert photon_orbit_radius(1.0, 0.9) < 3.0


def test_qnm_schwarzschild_known():
    solver = KerrScalarSolver(spin=0.0, dx=0.05)
    solver.set_gaussian()
    times, signal = solver.run(120.0)
    omega, gamma = extract_qnm(times, signal)
    assert abs(omega - 0.292936) < 0.005
    assert abs(gamma - 0.097660) < 0.005


def test_qnm_kerr_trend():
    results = {}
    for spin in (0.0, 0.9):
        solver = KerrScalarSolver(spin=spin, dx=0.05)
        solver.set_gaussian()
        times, signal = solver.run(120.0)
        results[spin] = extract_qnm(times, signal)
    assert results[0.9][0] > results[0.0][0]
    assert results[0.9][1] < results[0.0][1]


def test_respa_energy_and_convergence():
    coarse = RespaWaveSolver(outer_dt=0.09, inner_steps=1)
    coarse.set_gaussian()
    e0 = coarse.energy()
    coarse.run(40.0)
    fine = RespaWaveSolver(outer_dt=0.09, inner_steps=8)
    fine.set_gaussian()
    fine.run(40.0)
    assert abs(coarse.energy() - e0) / e0 < 0.01
    assert abs(fine.energy() - e0) < abs(coarse.energy() - e0)


def test_respa_matches_reference():
    respa = RespaWaveSolver(outer_dt=0.09, inner_steps=4)
    respa.set_gaussian()
    respa.run(40.0)
    ref = RespaWaveSolver(outer_dt=0.0225, inner_steps=1)
    ref.set_gaussian()
    ref.run(40.0)
    assert np.max(np.abs(respa.psi - ref.psi)) < 0.02


def test_kerr_stability():
    solver = KerrScalarSolver(spin=0.9, dx=0.1)
    solver.set_gaussian()
    solver.run(80.0)
    assert np.all(np.isfinite(solver.psi))
    assert np.max(np.abs(solver.psi)) < 2.0
