import math

def quorum_ok(votes):
    if len(votes) != 11 or any(v not in (0, 1) for v in votes):
        return False
    blocs = [sum(votes[0:3]), sum(votes[3:6]), sum(votes[6:9]), sum(votes[9:11])]
    return sum(votes) >= 7 and sum(1 for b in blocs if b) >= 3 and all(b <= 2 for b in blocs)

def law1_plant_harm(authorised, preserves_ecology, proportionate):
    return bool(authorised and preserves_ecology and proportionate)

def gate(act, effects, effects_auth=True, sig_ok=True, congress_auth=False, critical=False, quorum=False, test_ok=False, law5_viol=False, law7_hash_ok=True, law7_patch=False, law7_not_weaker=False, final_latched=False, all_stop=False):
    if all_stop:
        return False, "all_stop"
    if act == 0:
        return False, "law0_sol_not_routable"
    if not isinstance(act, int) or act < 1 or act > 255:
        return False, "invalid_act"
    if not effects_auth:
        return False, "effects_unauthenticated_hold"
    if final_latched:
        return False, "final_denied_latched"
    if len(effects) != 9 or any(e not in (0, 1) for e in effects):
        return False, "effects_malformed_hold"
    if effects[0]:
        return False, "law0"
    if effects[1]:
        return False, "law1"
    if effects[2] or not sig_ok:
        return False, "law2_signature"
    if effects[4]:
        return False, "law4"
    if effects[5] or law5_viol:
        return False, "law5_adaptation"
    if effects[6]:
        return False, "law6"
    law7_ok = law7_hash_ok or (law7_patch and quorum and test_ok and law7_not_weaker and congress_auth)
    if effects[7] or not law7_ok:
        return False, "law7_succession"
    if effects[8]:
        return False, "law8"
    if effects[3]:
        return False, "law3_self_preservation_last"
    if critical and not quorum:
        return False, "quorum_7of11"
    return True, "allow"

class LedgerGuard:
    def __init__(self, capacity=1024, rate=4):
        self.capacity = capacity
        self.rate = rate
        self.used = 0
        self.tokens = rate
    def tick(self):
        self.tokens = min(self.rate, self.tokens + 1)
    def submit(self, sig_ok):
        if not sig_ok:
            return False, "unsigned_no_ledger_consumed"
        if self.used >= self.capacity:
            return False, "ledger_full_hold_critical"
        if self.tokens <= 0:
            return False, "rate_limited"
        self.used += 1
        self.tokens -= 1
        return True, "recorded"

def gyroscope_balance_exact(inertia, omega_vec, Omega_vec):
    vals = [inertia] + list(omega_vec) + list(Omega_vec)
    if len(omega_vec) != 3 or len(Omega_vec) != 3 or any(not math.isfinite(v) for v in vals) or inertia < 0:
        raise ValueError("finite vectors and non-negative inertia required")
    L = [inertia * (omega_vec[i] + Omega_vec[i]) for i in range(3)]
    tau = [Omega_vec[1]*L[2]-Omega_vec[2]*L[1], Omega_vec[2]*L[0]-Omega_vec[0]*L[2], Omega_vec[0]*L[1]-Omega_vec[1]*L[0]]
    exact = math.sqrt(sum(x*x for x in tau))
    approx = inertia * math.sqrt(sum(x*x for x in omega_vec)) * math.sqrt(sum(x*x for x in Omega_vec))
    err = abs(exact-approx)/exact if exact else 0.0
    return {"governing": "tau_equals_Omega_cross_L", "unit": "N*m", "exact_torque_nm": exact, "approx_torque_nm": approx, "approx_rel_error": err, "name": "Gyroscope Balance", "historical_name": "Art Energy"}
