import fork_tuning_em as ft


def test_dial_law_anchor():
    mass = ft.mass_for_freq(ft.EM_KERR[0.0], 440.0)
    assert abs(mass - 18.231) < 0.01, mass
    freq = ft.freq_hz(ft.EM_KERR[0.0], mass)
    assert abs(freq - 440.0) < 1e-9


def test_em_below_scalar_and_grav():
    for spin in ft.EM_KERR:
        assert ft.EM_KERR[spin].real < ft.WB4_SCALAR[spin].real
        assert ft.EM_KERR[spin].real < ft.WB5_GRAV[spin].real
        assert 0.80 < ft.ratio_em_scalar(spin) < 0.97
        assert 0.50 < ft.ratio_em_grav(spin) < 0.70


def test_quality_rises_with_spin():
    qs = [ft.quality(ft.EM_KERR[s]) for s in sorted(ft.EM_KERR)]
    assert all(qs[i] < qs[i + 1] for i in range(len(qs) - 1))
    assert abs(qs[0] - 1.342) < 0.01
    assert abs(qs[-1] - 7.404) < 0.01


def test_table_at_mass_values():
    rows = {r["spin"]: r for r in ft.table_at_mass()}
    assert abs(rows[0.0]["freq_hz"] - 226.09) < 0.05
    assert abs(rows[0.99]["freq_hz"] - 422.01) < 0.05
    assert abs(rows[0.0]["tine_mm"] - 446.28) < 0.1


def test_separation_vs_linewidth_honest():
    for spin in ft.EM_KERR:
        sep = ft.three_mode_separation(spin)
        assert sep["em_grav_hz"] > sep["em_linewidth_hz"], spin
        if spin <= 0.6:
            assert sep["em_scalar_hz"] < sep["em_linewidth_hz"], spin


def test_tine_and_linewidth():
    assert abs(ft.tine_length_mm(440.0) - 319.93) < 0.5
    assert abs(ft.fork_linewidth_hz(440.0) - 0.22) < 1e-9


if __name__ == "__main__":
    test_dial_law_anchor()
    test_em_below_scalar_and_grav()
    test_quality_rises_with_spin()
    test_table_at_mass_values()
    test_separation_vs_linewidth_honest()
    test_tine_and_linewidth()
