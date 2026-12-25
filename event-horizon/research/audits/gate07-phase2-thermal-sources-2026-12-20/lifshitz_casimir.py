import functools
import math


CREDIT = "Code by Muse, built with help from @grok."
HBAR = 1.054571817e-34
C = 299792458.0
EV = 1.602176634e-19
AU_PLASMA_ENERGY_EV = 9.03
AU_DRUDE_GAMMA_LITERATURE_EV = 0.0345
AU_DRUDE_GAMMA_PHASE2_EV = 0.053
INTEGRAL_CUTOFF = 50.0


@functools.lru_cache(maxsize=8)
def _gauss_legendre(order, lower, upper):
    if not isinstance(order, int) or isinstance(order, bool) or order < 8 or order % 2:
        raise ValueError("quadrature order must be an even integer of at least 8")
    if not math.isfinite(lower) or not math.isfinite(upper) or upper <= lower:
        raise ValueError("quadrature bounds must be finite and increasing")

    midpoint = (lower + upper) / 2.0
    half_width = (upper - lower) / 2.0
    values = []
    for index in range(1, order // 2 + 1):
        root = math.cos(math.pi * (index - 0.25) / (order + 0.5))
        for _ in range(100):
            previous = 1.0
            current = root
            for degree in range(2, order + 1):
                previous, current = (
                    current,
                    ((2.0 * degree - 1.0) * root * current
                     - (degree - 1.0) * previous) / degree,
                )
            derivative = order * (root * current - previous) / (root * root - 1.0)
            correction = current / derivative
            root -= correction
            if abs(correction) <= 2.0e-15:
                break
        else:
            raise ArithmeticError("Gauss-Legendre root did not converge")

        weight = 2.0 / ((1.0 - root * root) * derivative * derivative)
        values.append((midpoint - half_width * root, half_width * weight))
        values.append((midpoint + half_width * root, half_width * weight))
    return tuple(sorted(values))


def ideal_pressure_magnitude(gap_m):
    if not math.isfinite(gap_m) or gap_m <= 0.0:
        raise ValueError("gap must be a positive finite number of metres")
    return math.pi ** 2 * HBAR * C / (240.0 * gap_m ** 4)


def lifshitz_pressure(gap_m, model="drude", *, plasma_energy_ev=AU_PLASMA_ENERGY_EV,
                     drude_gamma_ev=AU_DRUDE_GAMMA_LITERATURE_EV, order=96):
    if not math.isfinite(gap_m) or gap_m <= 0.0:
        raise ValueError("gap must be a positive finite number of metres")
    if model not in {"drude", "plasma", "perfect"}:
        raise ValueError("model must be 'drude', 'plasma', or 'perfect'")
    if not math.isfinite(plasma_energy_ev) or plasma_energy_ev <= 0.0:
        raise ValueError("plasma energy must be positive and finite")
    if not math.isfinite(drude_gamma_ev) or drude_gamma_ev <= 0.0:
        raise ValueError("Drude damping energy must be positive and finite")

    omega_p = plasma_energy_ev * EV / HBAR
    gamma = drude_gamma_ev * EV / HBAR
    u_nodes = _gauss_legendre(order, 0.0, INTEGRAL_CUTOFF)
    mu_nodes = _gauss_legendre(order, 0.0, 1.0)
    integral = 0.0

    for u, u_weight in u_nodes:
        decay = math.exp(-u)
        u_factor = u_weight * u ** 3
        for mu, mu_weight in mu_nodes:
            if model == "perfect":
                te_reflection_squared = 1.0
                tm_reflection_squared = 1.0
            else:
                xi = C * u * mu / (2.0 * gap_m)
                if model == "drude":
                    epsilon = 1.0 + omega_p ** 2 / (xi * (xi + gamma))
                else:
                    epsilon = 1.0 + omega_p ** 2 / xi ** 2
                q_material = math.sqrt(1.0 - mu ** 2 + epsilon * mu ** 2)
                r_te = (1.0 - q_material) / (1.0 + q_material)
                r_tm = (epsilon - q_material) / (epsilon + q_material)
                te_reflection_squared = r_te * r_te
                tm_reflection_squared = r_tm * r_tm

            te_round_trip = te_reflection_squared * decay
            tm_round_trip = tm_reflection_squared * decay
            integrand = (
                te_round_trip / (1.0 - te_round_trip)
                + tm_round_trip / (1.0 - tm_round_trip)
            )
            integral += u_factor * mu_weight * integrand

    return -HBAR * C * integral / (32.0 * math.pi ** 2 * gap_m ** 4)


def reduction_factor(gap_m, model="drude", *, plasma_energy_ev=AU_PLASMA_ENERGY_EV,
                     drude_gamma_ev=AU_DRUDE_GAMMA_LITERATURE_EV, order=96):
    return abs(
        lifshitz_pressure(
            gap_m,
            model,
            plasma_energy_ev=plasma_energy_ev,
            drude_gamma_ev=drude_gamma_ev,
            order=order,
        )
    ) / ideal_pressure_magnitude(gap_m)


def benchmark_table(order=96):
    rows = []
    for gap_nm in (30.0, 100.0, 300.0, 500.0, 1000.0):
        gap_m = gap_nm * 1.0e-9
        cases = {
            "drude_gamma_34p5_mev": reduction_factor(
                gap_m, "drude", drude_gamma_ev=AU_DRUDE_GAMMA_LITERATURE_EV,
                order=order,
            ),
            "drude_gamma_53_mev": reduction_factor(
                gap_m, "drude", drude_gamma_ev=AU_DRUDE_GAMMA_PHASE2_EV,
                order=order,
            ),
            "plasma": reduction_factor(gap_m, "plasma", order=order),
        }
        rows.append({
            "gap_nm": gap_nm,
            "ideal_pressure_magnitude_pa": ideal_pressure_magnitude(gap_m),
            "reduction_factor_cases": cases,
            "model_sensitivity_min": min(cases.values()),
            "model_sensitivity_max": max(cases.values()),
            "model_sensitivity_span": max(cases.values()) - min(cases.values()),
            "uncertainty_note": (
                "Model-sensitivity span across Drude damping values used in the "
                "project and the plasma model; not a statistical confidence interval."
            ),
        })
    return {
        "formula": (
            "P = -hbar*c/(32*pi^2*a^4) * integral_0^infinity du*u^3 "
            "* integral_0^1 dmu * sum_TE,TM "
            "[r_pol(i*xi)^2*exp(-u)/(1-r_pol(i*xi)^2*exp(-u))], "
            "u=2*a*sqrt(k_perp^2+xi^2/c^2), mu=xi/(c*sqrt(k_perp^2+xi^2/c^2))."
        ),
        "optical_model": {
            "plasma_energy_hbar_omega_p_ev": AU_PLASMA_ENERGY_EV,
            "drude_damping_hbar_gamma_ev_literature_case": AU_DRUDE_GAMMA_LITERATURE_EV,
            "drude_damping_hbar_gamma_ev_phase2_case": AU_DRUDE_GAMMA_PHASE2_EV,
            "citation": (
                "Lambrecht and Reynaud, Eur. Phys. J. D 8, 309-318 (2000), "
                "https://doi.org/10.1007/s100530050041"
            ),
        },
        "numerics": {
            "quadrature": "Gauss-Legendre in u and mu",
            "order_per_dimension": order,
            "dimensionless_u_cutoff": INTEGRAL_CUTOFF,
            "perfect_conductor_control": (
                "The perfect-reflector case is compared against "
                "pi^2*hbar*c/(240*a^4)."
            ),
        },
        "rows": rows,
        "experimental_validation": {
            "published_measurement": (
                "Decca et al., Phys. Rev. D 75, 077101 (2007), "
                "https://doi.org/10.1103/PhysRevD.75.077101"
            ),
            "status": (
                "The paper reports measured pressure between gold-coated plates, "
                "but its numerical measurement series is not included in this "
                "repository. This solver is checked against the ideal-conductor "
                "control and previously recorded project theory factors. The paper "
                "is contextual only; no fit or point-by-point experimental "
                "validation is claimed."
            ),
        },
        "limitations": [
            "Zero temperature and identical, planar, semi-infinite surfaces.",
            "Local Drude/plasma response only; no tabulated optical spectrum, roughness, patch-potential, or finite-size correction.",
            "The model-sensitivity span is not a statistical uncertainty interval.",
        ],
    }


def gap_tolerance_sensitivity(gap_nm=30.0, tolerance_nm=0.5, order=96):
    if not math.isfinite(tolerance_nm) or tolerance_nm <= 0.0 or tolerance_nm >= gap_nm:
        raise ValueError("gap tolerance must be positive and smaller than the gap")
    pressures = {}
    for offset_nm in (-tolerance_nm, 0.0, tolerance_nm):
        actual_gap_m = (gap_nm + offset_nm) * 1.0e-9
        pressures[str(gap_nm + offset_nm)] = abs(
            lifshitz_pressure(actual_gap_m, "drude", order=order)
        )
    return pressures
