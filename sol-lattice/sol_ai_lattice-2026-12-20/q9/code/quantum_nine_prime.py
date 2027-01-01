import math

STATES = 9
GAMMA = 0.05
TAU = 20.0
ELL0 = 1.0
PSI0 = 1000.0
OMEGA = 4.0 * math.pi
ALPHA9 = 7.2973525693e-3
KAPPA9 = ALPHA9 * (ELL0 / PSI0)

def _finite(q):
    values = list(q)
    if not values:
        raise ValueError("finite amplitudes required")
    result = []
    for value in values:
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError("finite amplitudes required")
        try:
            number = float(value)
        except OverflowError as exc:
            raise ValueError("finite amplitudes required") from exc
        if not math.isfinite(number):
            raise ValueError("finite amplitudes required")
        result.append(number)
    return result

def normalize(q):
    q = _finite(q)
    scale = max(abs(x) for x in q)
    if scale == 0.0:
        raise ValueError("zero state")
    scaled = [x / scale for x in q]
    norm = math.hypot(*scaled)
    return [x / norm for x in scaled]

def i16(q):
    q = _finite(q)
    return 1.0 - math.sqrt(max(0.0, (16.0 * sum(x * x for x in q) - 1.0) / 15.0))

def _nine(q):
    q = _finite(q)
    if len(q) != STATES:
        raise ValueError("nine states required")
    return q

def h9(q):
    q = _nine(q)
    mean = sum(q) / STATES
    return [2.0 * mean - x for x in q]

def q9_coupling(psi, rs, r_omega, g_dot_dphi, dt, dphi, tau=TAU):
    try:
        psi, rs, r_omega, g_dot_dphi, dt, dphi, tau = _finite(
            [psi, rs, r_omega, g_dot_dphi, dt, dphi, tau]
        )
    except ValueError as exc:
        raise ValueError("finite coupling inputs required") from exc
    if r_omega <= 0 or tau <= 0 or rs < 0 or dt < 0:
        raise ValueError("coupling out of range hold")
    value = KAPPA9 * psi * math.exp(-rs / r_omega) * g_dot_dphi * OMEGA + GAMMA * math.exp(-dt / tau) * math.cos(dphi)
    if not math.isfinite(value):
        raise ValueError("coupling non-finite hold")
    return value

def q9_probability(psi, rs, r_omega, g_dot_dphi, dt, dphi, tau=TAU):
    value = q9_coupling(psi, rs, r_omega, g_dot_dphi, dt, dphi, tau)
    if value < 0.0 or value > 1.0:
        raise ValueError("coupling outside probability range hold")
    return value

def advisory(q):
    q = normalize(_nine(q))
    probs = [x * x for x in q]
    return {"states": STATES, "probabilities": probs, "spread": i16(q), "advisory_only": True, "physical_chip": False, "fabrication_next": True, "model": "nine real amplitudes; not a physical device"}

