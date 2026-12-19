import math

C_HZ = 32311.0
TINE_T_M = 0.055
TINE_COEFF = 818.7
FORK_Q = 2000.0

WB001 = {0.0: 0.4836438722 - 0.0967587760j}
WB4 = {
    0.0: 0.2929361333 - 0.0976599889j,
    0.3: 0.3201264576 - 0.0966913169j,
    0.6: 0.3602846874 - 0.0922424822j,
    0.9: 0.4372338080 - 0.0718481321j,
    0.99: 0.4934232838 - 0.0367119850j,
}
WB5 = {
    0.0: 0.3736716844 - 0.0889623157j,
    0.3: 0.4195266818 - 0.0877292719j,
    0.6: 0.4940447818 - 0.0837652022j,
    0.9: 0.6716142721 - 0.0648692359j,
    0.99: 0.8708926587 - 0.0293904242j,
}
WB5_STALE = {
    0.0: 0.37367168 - 0.08896232j,
    0.3: 0.41973391 - 0.08782356j,
    0.6: 0.49515634 - 0.08415349j,
    0.9: 0.67523057 - 0.06555700j,
    0.99: 0.87442643 - 0.02965805j,
}
MODES = {"WB-001 scalar l=2": WB001, "WB-4 scalar l=m=1": WB4, "WB-5 grav l=m=2": WB5}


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


def coupling(delta_hz, gamma):
    return gamma * gamma / (delta_hz * delta_hz + gamma * gamma)


def delta_for_coupling(c, gamma):
    return gamma * math.sqrt(1.0 / c - 1.0)


def fork_linewidth_hz(f_hz):
    return f_hz / FORK_Q


def ratio_wb5_wb4(spin):
    return WB5[spin].real / WB4[spin].real


def table_at_freq(f_hz=440.0):
    rows = []
    for name, modes in MODES.items():
        for spin, omega in modes.items():
            mass = mass_for_freq(omega, f_hz)
            rows.append((name, spin, omega, mass, gamma_hz(omega, mass),
                         quality(omega), tau_s(omega, mass)))
    return rows


def table_at_mass(mass_sun=35.48):
    rows = []
    for name, modes in MODES.items():
        for spin, omega in modes.items():
            rows.append((name, spin, omega, freq_hz(omega, mass_sun),
                         gamma_hz(omega, mass_sun), quality(omega),
                         tau_s(omega, mass_sun)))
    return rows


if __name__ == "__main__":
    for row in table_at_freq():
        print(row[0], row[1], round(row[3], 3), round(row[4], 2), round(row[5], 3))
    for spin in WB4:
        print("ratio", spin, round(ratio_wb5_wb4(spin), 6))
