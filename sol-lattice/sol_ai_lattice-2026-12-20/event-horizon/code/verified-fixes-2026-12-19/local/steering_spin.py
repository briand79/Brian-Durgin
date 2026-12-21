#!/usr/bin/env python3
"""Steering coupling + ship spin operating rate study.
Brian Joseph Durgin -- open source. Controls first, then derived figures.
Every output figure is written to STEERING_COUPLING_SPIN_NUMBERS.json
with a source tag (record / literature / derived).
"""
import json, math

c = 299792458.0
m_p = 1.67262192369e-27      # kg
eV = 1.602176634e-19         # J
M_SHELL = 4.4997e27          # kg, ADM of record
M_SHIP = 151696e3            # kg
P_CORE = 57.9e9              # W, core of record
P_SIX = 173.7e9              # W, adopted six-ring core
YEAR = 365.25 * 86400.0

def v_exhaust(E_eV):
    return math.sqrt(2 * E_eV * eV / m_p)

def thrust_per_MW(E_eV):
    # kinetic power P = 0.5 mdot v^2, thrust F = mdot v  ->  F/P = 2/v
    return 2.0 / v_exhaust(E_eV) * 1e6   # N per MW

out = {}

# ---------------- CONTROLS ----------------
controls = {}
controls['thrust_per_MW_10keV_N'] = thrust_per_MW(1e4)          # record 1.445
controls['thrust_per_MW_100eV_N'] = thrust_per_MW(100.0)        # record 14.45
F_best = P_SIX * thrust_per_MW(100.0) / 1e6 * 1e6 / 1e6         # careful below
F_best = P_SIX * (thrust_per_MW(100.0) / 1e6)                   # W * (N/W)
controls['best_case_shell_accel_m_s2'] = F_best / M_SHELL       # record 5.58e-22
controls['photon_floor_accel_sixring_m_s2'] = (P_SIX / c) / M_SHELL  # record 1.29e-25
controls['le_law_accel_sixring_m_s2'] = P_SIX / (3 * M_SHELL * c)    # record 4.29e-26
controls['gyro_pair_coefficient'] = 1.108e9                     # record
controls['wobble_two_ring_deg'] = 0.102                         # record
controls['hollow_ceiling_RPM'] = 1.74                           # record
controls['PASS'] = {
    'thrust_10keV': abs(controls['thrust_per_MW_10keV_N'] - 1.445) < 0.01,
    'best_accel': abs(controls['best_case_shell_accel_m_s2'] / 5.58e-22 - 1) < 0.02,
    'photon_floor': abs(controls['photon_floor_accel_sixring_m_s2'] / 1.29e-25 - 1) < 0.02,
    'le_law': abs(controls['le_law_accel_sixring_m_s2'] / 4.29e-26 - 1) < 0.02,
}
out['controls'] = controls

# ---------------- PART 1: COUPLING CHANNELS ----------------
p1 = {}
cases = {}
for label, P in [('57.9 GW', P_CORE), ('173.7 GW', P_SIX)]:
    for E in (100.0, 1e4):
        F = P * thrust_per_MW(E) / 1e6
        cases[f'{label} @ {E:g} eV'] = {
            'thrust_N': F,
            'shell_accel_m_s2': F / M_SHELL,
            'ship_accel_m_s2': F / M_SHIP,
            'time_to_cap_yr': (0.0225 * c) / (F / M_SHELL) / YEAR,
        }
p1['escaping_exhaust_cases'] = cases
# Channel (ii): absorbed exhaust -> net Bondi change exactly zero (internal);
# relative (ship vs shell) accelerations are the cases' ship/shell accels above.
p1['absorbed_exhaust_net_bondi_accel_m_s2'] = 0.0
# Channel (iii): radiation pattern
p1['radiation'] = {
    'perfect_collimation_accel_sixring_m_s2': (P_SIX / c) / M_SHELL,
    'le_dipole_accel_sixring_m_s2': P_SIX / (3 * M_SHELL * c),
    'le_dipole_accel_core_m_s2': P_CORE / (3 * M_SHELL * c),
}
# Rotating axis: transverse thrust averages out; residual oscillation amplitude
p1['rotating_axis'] = {}
for rpm in (0.5, 1.0):
    Om = rpm * 2 * math.pi / 60.0
    a_perp = F_best / M_SHELL
    p1['rotating_axis'][f'{rpm} RPM'] = {
        'Omega_rad_s': Om,
        'transverse_oscillation_amplitude_m': a_perp / Om**2,
        'axial_component_accumulates': True,
        'transverse_net_accumulation': 0.0,
    }
# Cruise gain at best lawful thrust (cross-check vs steering study ~1 cm offset, 3.3e-12 m/s)
t_cruise = 188.7 * YEAR
p1['cruise_best_case'] = {
    'dv_m_s': (F_best / M_SHELL) * t_cruise,
    'lateral_offset_m': 0.5 * (F_best / M_SHELL) * t_cruise**2,
}
out['part1_coupling'] = p1

# ---------------- PART 2: SPIN RATE GRID ----------------
# Record anchors:
#  - gyro torque two-ring solid: tau = 1.108e9 * w * Om ; six-ring x0.662 ; counter-spun coeff 3.67e8
#  - reference product (steering study): tau_ref = 9.26e6 N m at w*Om = 9.26e6/1.108e9
#  - bearing station load: tau / 36.61 m ; ref load 253 kN at tau_ref
#  - L10: 5.4e7 rev at 253 kN, p=3 -> L10rev = 5.4e7*(253/P_kN)^3 ; years at precession rate Om_rpm
#  - friction: 1.2 kW at 253 kN and 0.7616 RPM precession; scale ~ load * Om_rpm
#  - hollow margins: X ceiling 1.74 RPM (precession-dominated combined case),
#    spin-only ceiling 8.30 RPM; interaction model margin_X = 1/((Om/1.74)^2 + (w/8.30)^2)
#    brass 5 mm ceiling (equal-rate) 1.74*sqrt(0.88)=1.633 RPM, same interaction form.
#  - wobble: rate-independent 0.102 / 0.068 / 0.034 deg.
REF_TAU = 9.26e6
REF_LOAD_kN = 253.0
REF_PREC_RPM = 0.7616
MIN_PER_YR = 60 * 24 * 365.25

def grid_point(w_rpm, Om_rpm):
    w = w_rpm * 2 * math.pi / 60.0
    Om = Om_rpm * 2 * math.pi / 60.0
    tau = 1.108e9 * w * Om
    load_kN = (tau / 36.61) / 1e3
    L10rev = 5.4e7 * (REF_LOAD_kN / load_kN) ** 3 if load_kN > 0 else float('inf')
    L10yr = L10rev / (Om_rpm * MIN_PER_YR) if Om_rpm > 0 else float('inf')
    fric_kW = 1.2 * (load_kN / REF_LOAD_kN) * (Om_rpm / REF_PREC_RPM)
    margin_X = 1.0 / ((Om_rpm / 1.74) ** 2 + (w_rpm / 8.30) ** 2)
    margin_brass = 1.0 / ((Om_rpm / 1.633) ** 2 + (w_rpm / 8.30) ** 2)
    # 90-deg slew by gyro torque on ship: steering study 13 min at REF_TAU -> scale
    slew_min = 13.0 * REF_TAU / tau if tau > 0 else float('inf')
    return {
        'spin_RPM': w_rpm, 'precession_RPM': Om_rpm,
        'gyro_torque_Nm': tau,
        'gyro_torque_sixring_Nm': tau * 0.662,
        'bearing_station_load_kN': load_kN,
        'bearing_static_margin_vs_3150kN': 3150.0 / load_kN,
        'bearing_L10_rev': L10rev,
        'bearing_L10_years_at_precession': L10yr,
        'bearing_friction_kW': fric_kW,
        'hollow_goldX_margin': margin_X,
        'hollow_brass5mm_margin': margin_brass,
        'wobble_deg': {'two_ring_solid': 0.102, 'six_ring': 0.068, 'six_ring_counter_spun': 0.034},
        'gyro_slew_90deg_min': slew_min,
    }

grid = []
for r in (0.25, 0.5, 0.75, 1.0, 1.5):
    grid.append(grid_point(r, r))
for (w_, o_) in ((1.0, 0.5), (2.0, 0.5), (0.5, 1.0)):
    grid.append(grid_point(w_, o_))
out['part2_grid'] = grid
out['recommendation'] = grid_point(0.5, 0.5)
out['recommendation']['rate'] = '0.50 RPM spin = 0.50 RPM precession (PROPOSAL, awaits Brian ruling)'

out['source_tags'] = {
    'controls': 'record values (steering study, master file, A20) reproduced by derived computation',
    'part1_coupling.escaping_exhaust_cases': 'derived from record powers and record thrust law F/P = 2/v',
    'part1_coupling.absorbed_exhaust_net_bondi_accel': 'derived: exact zero by momentum conservation (internal force)',
    'part1_coupling.radiation': 'derived from record powers; Le-law factor 3 is literature (arXiv:2606.22531)',
    'part1_coupling.rotating_axis': 'derived: vector averaging over one precession period; Le Lemma 11 is literature',
    'part2_grid.gyro_torque_Nm': 'derived from record coefficient 1.108e9 x w x Om',
    'part2_grid.bearing_station_load_kN': 'derived: torque / 36.61 m lever, per bearings study method',
    'part2_grid.bearing_L10': 'derived: ISO 281 scaling from record anchor (5.4e7 rev at 253 kN)',
    'part2_grid.bearing_friction_kW': 'derived: scaled from record anchor (1.2 kW at 253 kN, 0.7616 RPM)',
    'part2_grid.hollow_margins': 'equal-rate points: record (A20 table); unequal/0.75 points: derived interaction model ((Om/1.74)^2 + (w/8.30)^2), reproduces record table within ~5%',
    'part2_grid.wobble_deg': 'record: rate-independent at every rate',
    'part2_grid.gyro_slew_90deg_min': 'derived: scaled from steering study (13 min at 9.26e6 N m)',
}

import os
_out_dir = os.environ.get('EH_OUT_DIR', os.path.dirname(os.path.abspath(__file__)))
os.makedirs(_out_dir, exist_ok=True)
with open(os.path.join(_out_dir, 'STEERING_COUPLING_SPIN_NUMBERS.json'), 'w') as f:
    json.dump(out, f, indent=2)

print(json.dumps(controls, indent=2))
for g in grid:
    print(g['spin_RPM'], g['precession_RPM'], f"tau={g['gyro_torque_Nm']:.3e}",
          f"load={g['bearing_station_load_kN']:.0f} kN", f"L10yr={g['bearing_L10_years_at_precession']:.3g}",
          f"mX={g['hollow_goldX_margin']:.2f}", f"mBr={g['hollow_brass5mm_margin']:.2f}",
          f"slew={g['gyro_slew_90deg_min']:.1f} min", f"fric={g['bearing_friction_kW']:.2f} kW")
print('cruise dv', p1['cruise_best_case'])
print('rot axis 1RPM amplitude', p1['rotating_axis']['1.0 RPM'])
