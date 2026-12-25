import math

import numpy as np

import neutron_transport as nt


def test_shell_volume():
    vol = (4.0 / 3.0) * math.pi * (nt.R_OUT_M ** 3 - nt.R_IN_M ** 3)
    assert abs(vol - 293.68) < 0.05


def test_atom_density_pb():
    n_pb, n_li6, n_li7 = nt.atom_densities_cm3(0.90)
    assert abs(n_pb - 2.7445e22) / 2.7445e22 < 0.005
    assert n_li6 > n_li7


def test_atom_density_enrichment_ratio():
    n_pb, n_li6, n_li7 = nt.atom_densities_cm3(0.30)
    ratio = n_li6 / (n_li6 + n_li7)
    assert abs(ratio - 0.30) < 0.001


def test_li6_alpha_thermal():
    val = float(nt.xs_loglog(np.array([2.5e-8]), nt.LI6_ALPHA_B)[0])
    assert abs(val - 940.0) < 1.0


def test_pb_n2n_below_threshold():
    val = float(nt.xs_linear(np.array([2.0]), nt.PB_N2N_B)[0])
    assert val == 0.0


def test_pb_n2n_at_source_energy():
    val = float(nt.xs_linear(np.array([14.1]), nt.PB_N2N_B)[0])
    assert abs(val - 2.1) < 0.01


def test_boundary_outer_distance():
    pos = np.array([[5.4, 0.0, 0.0]])
    dirv = np.array([[1.0, 0.0, 0.0]])
    d, is_inner = nt.boundary_distance(pos, dirv)
    assert abs(d[0] - 0.4) < 1.0e-9
    assert not bool(is_inner[0])


def test_boundary_inner_distance():
    pos = np.array([[5.4, 0.0, 0.0]])
    dirv = np.array([[-1.0, 0.0, 0.0]])
    d, is_inner = nt.boundary_distance(pos, dirv)
    assert abs(d[0] - 0.4) < 1.0e-9
    assert bool(is_inner[0])


def test_random_unit_vectors_norm():
    rng = np.random.default_rng(7)
    v = nt.random_unit_vectors(rng, 500)
    norms = np.sqrt(np.sum(v * v, axis=1))
    assert np.all(np.abs(norms - 1.0) < 1.0e-9)


def test_reproducibility():
    a = nt.run_case(0.90, 300, 1234)
    b = nt.run_case(0.90, 300, 1234)
    assert a["TBR_local"] == b["TBR_local"]


def test_neutron_balance_small_run():
    r = nt.run_case(0.90, 2000, 99)
    created = 1.0 + r["pb_n2n_per_source"]
    fates = r["t_from_Li6_per_source"] + r["parasitic_per_source"] + r["leak_outer_per_source"] + r["cutoff_per_source"]
    assert abs(created - fates) < 0.05


def test_tbr_positive_and_multiplying():
    r = nt.run_case(0.90, 2000, 55)
    assert r["TBR_local"] > 1.0
    assert r["pb_n2n_per_source"] > 0.3


def test_enrichment_ordering():
    lo = nt.run_case(0.30, 2000, 61)
    hi = nt.run_case(0.90, 2000, 62)
    assert hi["TBR_local"] > lo["TBR_local"]


def test_effective_is_coverage_times_local():
    r = nt.run_case(0.60, 1000, 77)
    assert abs(r["TBR_effective_coverage_0p90"] - 0.90 * r["TBR_local"]) < 1.0e-12


def test_no_cutoff_loss():
    r = nt.run_case(0.90, 1000, 88)
    assert r["cutoff_per_source"] == 0.0
