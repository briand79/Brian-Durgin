import math

STATES = 9
GAMMA = 0.05
TAU = 20.0
ELL0 = 1.0
PSI0 = 1000.0
OMEGA = 4.0 * math.pi
ALPHA9 = 7.2973525693e-3
KAPPA9 = ALPHA9 * (ELL0 / PSI0)

def normalize(q):
    n = math.sqrt(sum(x * x for x in q))
    if n == 0:
        raise ValueError("zero state")
    return [x / n for x in q]

def i16(q):
    q = normalize(q)
    return 1.0 - math.sqrt(max(0.0, (16.0 * sum(x ** 4 for x in q) - 1.0) / 15.0)) if len(q) == 16 else 1.0 - math.sqrt(max(0.0, (len(q) * sum(x ** 4 for x in q) - 1.0) / (len(q) - 1.0)))

def h9(q):
    if len(q) != STATES:
        raise ValueError("nine states required")
    mean = sum(q) / STATES
    return [2.0 * mean - x for x in q]

def q9_coupling(psi, rs, r_omega, g_dot_dphi, dt, dphi):
    return KAPPA9 * psi * math.exp(-rs / r_omega) * g_dot_dphi * OMEGA + GAMMA * math.exp(-dt / TAU) * math.cos(dphi)

def advisory(q):
    q = normalize(q)
    probs = [x * x for x in q]
    return {"states": STATES, "probabilities": probs, "spread": i16(q), "advisory_only": True, "physical_chip": False, "fabrication_next": True}

if __name__ == "__main__":
    print(advisory([1.0] * STATES))
