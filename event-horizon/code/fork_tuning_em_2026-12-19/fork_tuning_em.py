import math

C_HZ = 32311.0
TINE_T_M = 0.055
TINE_COEFF = 818.7
FORK_Q = 2000.0

EM_KERR = {
    0.0: 0.2482632642 - 0.0924877180j,
    0.3: 0.2718851496 - 0.0905352487j,
    0.6: 0.3085453970 - 0.0853322567j,
    0.9: 0.3875811159 - 0.0656248032j,
    0.99: 0.4633987711 - 0.0312924130j,
}
WB4_SCALAR = {
    0.0: 0.2929361333 - 0.0976599889j,
    0.3: 0.3201264576 - 0.0966913169j,
    0.6: 0.3602846874 - 0.0922424822j,
    0.9: 0.4372338080 - 0.0718481321j,
    0.99: 0.4934232838 - 0.0367119850j,
}
WB5_GRAV = {
    0.0: 0.3736716844 - 0.0889623157j,
    0.3: 0.4195266818 - 0.0877292719j,
    0.6: 0.4940447818 - 0.0837652022j,
    0.9: 0.6716142721 - 0.0648692359j,
    0.99: 0.8708926587 - 0.0293904242j,
}


def freq_hz(omega, mass_sun):
    return omega.real * C_HZ / mass_sun


def gamma_hz(omega, mass_sun):
    return abs(omega.imag) * C_HZ / mass_sun


def mass_for_freq(omega, f_hz):
    return omega.real * C_HZ / f_hz


def quality(omega):
    return omega.real / (2.0 * abs(omega.imag))


def tau_s(omega, mass_sun):
    return 1.0 / (2.0 * math.pi * gamma_hz(omega, mass_sun))


def tine_length_mm(f_hz, t_m=TINE_T_M):
    return 1000.0 * math.sqrt(TINE_COEFF * t_m / f_hz)


def fork_linewidth_hz(f_hz):
    return f_hz / FORK_Q


def table_at_freq(f_hz=440.0):
    rows = []
    for spin, omega in EM_KERR.items():
        mass = mass_for_freq(omega, f_hz)
        rows.append({
            "mode": "EM s=1 l=m=1", "spin": spin, "omega": omega,
            "mass_sun": mass, "gamma_hz": gamma_hz(omega, mass),
            "quality": quality(omega), "tau_s": tau_s(omega, mass),
            "tine_mm": tine_length_mm(f_hz),
        })
    return rows


def table_at_mass(mass_sun=35.48):
    rows = []
    for spin, omega in EM_KERR.items():
        rows.append({
            "mode": "EM s=1 l=m=1", "spin": spin, "omega": omega,
            "freq_hz": freq_hz(omega, mass_sun),
            "gamma_hz": gamma_hz(omega, mass_sun),
            "quality": quality(omega), "tau_s": tau_s(omega, mass_sun),
            "tine_mm": tine_length_mm(freq_hz(omega, mass_sun)),
        })
    return rows


def ratio_em_scalar(spin):
    return EM_KERR[spin].real / WB4_SCALAR[spin].real


def ratio_em_grav(spin):
    return EM_KERR[spin].real / WB5_GRAV[spin].real


def three_mode_separation(spin, mass_sun=35.48):
    f_em = freq_hz(EM_KERR[spin], mass_sun)
    f_sc = freq_hz(WB4_SCALAR[spin], mass_sun)
    f_gr = freq_hz(WB5_GRAV[spin], mass_sun)
    return {
        "spin": spin, "f_em": f_em, "f_scalar": f_sc, "f_grav": f_gr,
        "em_scalar_hz": abs(f_sc - f_em), "em_grav_hz": abs(f_gr - f_em),
        "em_linewidth_hz": gamma_hz(EM_KERR[spin], mass_sun),
        "fork_linewidth_hz": fork_linewidth_hz(f_em),
    }
