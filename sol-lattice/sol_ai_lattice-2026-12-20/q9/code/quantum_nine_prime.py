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
    if not values or any(not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x) for x in values):
        raise ValueError("finite amplitudes required")
    return values

def normalize(q):
    q = _finite(q)
    n = math.sqrt(sum(x * x for x in q))
    if n == 0:
        raise ValueError("zero state")
    return [x / n for x in q]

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
    vals = [psi, rs, r_omega, g_dot_dphi, dt, dphi, tau]
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) for v in vals):
        raise ValueError("finite coupling inputs required")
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
    return {"states": STATES, "probabilities": probs, "spread": i16(q), "advisory_only": True, "physical_chip": False, "fabrication_next": True}

