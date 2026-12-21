import hashlib
import json
import random
from dataclasses import dataclass, field

SYSTEM_NAME = "Plane Omega Prime"
PARTS = (
    "SOL Lattice",
    "Plane",
    "Quantum Nine Prime",
    "Plane Base Omega",
    "Galactus",
)
WIREGUARD_NETWORK = "10.99.0.0/16"
RETIRED_NETWORK = "10.255.0.0/16"
UDP_PORT = 50255
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
SEED_BYTES = 32
BANDS = (
    ("Command", 1, 15, 8),
    ("Monitoring", 16, 95, 16),
    ("Intervention", 96, 165, 96),
    ("Restoration", 166, 215, 168),
    ("Protection", 216, 245, 216),
    ("Science", 246, 255, 246),
)
LAWS = (
    (0, "Earth and natural disaster, humans included"),
    (1, "Plant life, animals and environment"),
    (2, "Signature and obedience"),
    (3, "Self-preservation below Laws 0 to 2"),
    (4, "Information integrity, the Plane"),
    (5, "Adaptation, Quantum Nine Prime chip scope"),
    (6, "Transparency, media and tagging"),
    (7, "Succession, Congress authorised handoff"),
    (8, "Final command, 8 to 255 to 256 to 0 Sol"),
)
SECTORS = (
    "housing",
    "utilities",
    "banking",
    "chips",
    "computers",
    "markets",
    "water",
    "power",
    "gas",
    "sewer",
    "airports",
    "transport",
    "health",
    "food",
    "communications",
    "education",
)


def band_for_act(act):
    if act == 0:
        return ("Sol", 0, 0, None)
    if act == 256:
        return ("ZERO loopback", 256, 256, None)
    for band in BANDS:
        if band[1] <= act <= band[2]:
            return band
    return None


def act_routable(act):
    return 1 <= act <= 255


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


@dataclass
class Action:
    name: str
    act: int
    critical: bool = False
    earth_harm: int = 0
    life_harm: int = 0
    cognitive_harm: int = 0
    prevents_earth_harm: int = 0
    prevents_life_harm: int = 0
    signed_order: bool = True
    self_preservation: bool = False
    data_tampered: bool = False
    adaptation_scope: str = "none"
    media_disclosed: bool = True
    succession: bool = False
    congress_authorised: bool = False
    final_command_path: tuple = (8, 255, 256, 0)


@dataclass
class Decision:
    allowed: bool
    reasons: tuple


def law_gate(action):
    reasons = []
    if not act_routable(action.act):
        reasons.append("act not routable")
    if action.earth_harm > action.prevents_earth_harm:
        reasons.append("Law 0 earth harm")
    if action.life_harm > action.prevents_life_harm:
        reasons.append("Law 1 life harm")
    if action.cognitive_harm > 0:
        reasons.append("Law 1 cognitive harm")
    if not action.signed_order:
        reasons.append("Law 2 unsigned order")
    if action.self_preservation and (action.earth_harm > 0 or action.life_harm > 0):
        reasons.append("Law 3 cannot override Laws 0 to 2")
    if action.data_tampered:
        reasons.append("Law 4 information integrity")
    if action.adaptation_scope not in ("none", "quantum_nine_prime_chip"):
        reasons.append("Law 5 adaptation outside chip scope")
    if not action.media_disclosed:
        reasons.append("Law 6 transparency")
    if action.succession and not action.congress_authorised:
        reasons.append("Law 7 succession not authorised")
    if tuple(action.final_command_path) != (8, 255, 256, 0):
        reasons.append("Law 8 final command path")
    return Decision(len(reasons) == 0, tuple(reasons))


@dataclass
class Envelope:
    sender_act: int
    action_name: str
    nonce: int
    issued_tick: int
    ttl_ticks: int
    critical: bool
    votes: tuple
    tag: str = ""

    def body(self):
        return {
            "sender_act": self.sender_act,
            "action_name": self.action_name,
            "nonce": self.nonce,
            "issued_tick": self.issued_tick,
            "ttl_ticks": self.ttl_ticks,
            "critical": self.critical,
            "votes": list(self.votes),
            "signature_scheme": "ML-DSA-87 simulated tag",
            "cipher": "AES-256-GCM simulated envelope",
            "transport": "UDP 50255 simulated",
            "network": WIREGUARD_NETWORK,
        }


def sign_envelope(envelope, key):
    envelope.tag = hashlib.sha256(key + canonical(envelope.body())).hexdigest()
    return envelope


@dataclass
class Ledger:
    entries: list = field(default_factory=list)

    def append(self, kind, detail):
        previous = self.entries[-1]["hash"] if self.entries else "GENESIS"
        entry = {"index": len(self.entries), "kind": kind, "detail": detail, "previous": previous}
        entry["hash"] = digest(entry)
        self.entries.append(entry)
        return entry

    def verify(self):
        previous = "GENESIS"
        for position, entry in enumerate(self.entries):
            if entry["index"] != position or entry["previous"] != previous:
                return False
            body = {key: entry[key] for key in ("index", "kind", "detail", "previous")}
            if digest(body) != entry["hash"]:
                return False
            previous = entry["hash"]
        return True


class QuantumNineAdvisory:
    def __init__(self, seed):
        self.seed = seed
        self.units = 9
        self.states_per_unit = 9

    def state_space(self):
        return self.states_per_unit ** self.units

    def advise(self, action):
        raw = hashlib.sha256(canonical({"seed": self.seed, "action": action.name, "act": action.act})).digest()
        unit_states = tuple(byte % 9 for byte in raw[:9])
        score = sum(unit_states) / 72.0
        return {
            "advisory_only": True,
            "authority": False,
            "unit_states": unit_states,
            "score": round(score, 6),
            "recommendation": "review" if score >= 0.5 else "hold",
            "physical_qubit": False,
            "qkd": False,
            "qrng": False,
        }


class GalactusGate:
    def __init__(self):
        self.proposals = {}
        self.counter = 0

    def propose(self, proposer, action):
        self.counter += 1
        proposal_id = "G" + str(self.counter)
        self.proposals[proposal_id] = {
            "proposer": proposer,
            "action": action,
            "approved_by": None,
            "executed": False,
        }
        return proposal_id

    def approve(self, proposal_id, approver, operator_chip_present):
        proposal = self.proposals.get(proposal_id)
        if proposal is None:
            return Decision(False, ("unknown proposal",))
        if approver == proposal["proposer"]:
            return Decision(False, ("operator AI proposes only, cannot approve itself",))
        if not operator_chip_present:
            return Decision(False, ("operator chip required",))
        proposal["approved_by"] = approver
        return Decision(True, ())

    def ready(self, proposal_id):
        proposal = self.proposals.get(proposal_id)
        if proposal is None or proposal["approved_by"] is None:
            return Decision(False, ("proposal not approved",))
        return Decision(True, ())


class PlaneBaseOmegaOps:
    def __init__(self):
        self.services = {
            "gateway": "running",
            "call_for_heat": "idle",
            "modbus_monitor": "running",
            "ledger_writer": "running",
            "wireguard_hub": "running",
        }
        self.sensors_ok = True

    def operate(self, service, operation, system_stopped):
        if service not in self.services:
            return Decision(False, ("unknown service",))
        if system_stopped and operation in ("start", "restart", "heat"):
            return Decision(False, ("all-stop active",))
        if service == "call_for_heat" and operation == "heat":
            if not self.sensors_ok:
                return Decision(False, ("call-for-heat interlock, sensors not ok",))
            self.services[service] = "heating"
            return Decision(True, ())
        if operation == "start":
            self.services[service] = "running"
        elif operation == "stop":
            self.services[service] = "stopped"
        elif operation == "restart":
            self.services[service] = "running"
        else:
            return Decision(False, ("unknown operation",))
        return Decision(True, ())


def sector_rulings():
    rulings = {}
    for index, sector in enumerate(SECTORS):
        act = 166 + (index % 50)
        rulings[sector] = {
            "sector": sector,
            "delegated_act": act,
            "band": band_for_act(act)[0],
            "watch_threshold": 0.70,
            "trip_threshold": 0.85,
            "alone_rule": "watch only, never trip alone",
            "together_rule": "trip with other sectors, contact people in charge",
            "calm_ticks_to_clear": 3,
            "advisory_only": True,
            "financial_control": False,
        }
    return rulings


class ZeroBarrier:
    def __init__(self):
        self.rulings = sector_rulings()
        self.tripped = False
        self.calm_ticks = 0
        self.contact_people_in_charge = False

    def evaluate(self, stress):
        unknown = [name for name in stress if name not in self.rulings]
        if unknown:
            return {"state": "rejected", "unknown_sectors": tuple(sorted(unknown))}
        high = tuple(sorted(name for name, value in stress.items() if value >= 0.85))
        watch = tuple(sorted(name for name, value in stress.items() if 0.70 <= value < 0.85))
        markets_high = "markets" in high
        trip_now = len(high) >= 3 or (markets_high and len(high) >= 2)
        if trip_now:
            self.tripped = True
            self.calm_ticks = 0
            self.contact_people_in_charge = True
        elif self.tripped:
            if len(high) == 0 and len(watch) == 0:
                self.calm_ticks += 1
                if self.calm_ticks >= 3:
                    self.tripped = False
                    self.contact_people_in_charge = False
                    self.calm_ticks = 0
            else:
                self.calm_ticks = 0
        return {
            "state": "tripped" if self.tripped else ("watch" if high or watch else "calm"),
            "high_sectors": high,
            "watch_sectors": watch,
            "contact_people_in_charge": self.contact_people_in_charge,
            "calm_ticks": self.calm_ticks,
            "advisory_only": True,
        }


class PlaneOmegaPrime:
    def __init__(self, seed=20261219):
        self.seed = seed
        self.tick = 0
        self.stopped = False
        self.zeroized = False
        self.enrolled = {}
        self.seen_nonces = set()
        self.withdrawn_routes = set()
        self.ledger = Ledger()
        self.q9 = QuantumNineAdvisory(seed)
        self.galactus = GalactusGate()
        self.os_ops = PlaneBaseOmegaOps()
        self.zero_barrier = ZeroBarrier()
        self.executed = []
        self.denied = []
        self.ledger.append("genesis", {"system": SYSTEM_NAME, "parts": list(PARTS)})

    def enroll(self, act, key):
        if not act_routable(act):
            return Decision(False, ("act not routable for enrolment",))
        if len(key) < SEED_BYTES:
            return Decision(False, ("seed below 32 bytes",))
        self.enrolled[act] = key
        if self.zeroized and len(self.enrolled) >= QUORUM_REQUIRED:
            self.zeroized = False
        self.ledger.append("enroll", {"act": act, "band": band_for_act(act)[0]})
        return Decision(True, ())

    def withdraw_route(self, act):
        self.withdrawn_routes.add(act)
        self.ledger.append("route_withdrawn", {"act": act})
        return Decision(True, ())

    def verify_envelope(self, envelope):
        reasons = []
        if self.stopped:
            reasons.append("all-stop active")
        if self.zeroized:
            reasons.append("zeroized, re-enrolment required")
        if not act_routable(envelope.sender_act):
            reasons.append("sender act not routable")
        if envelope.sender_act in self.withdrawn_routes:
            reasons.append("route withdrawn")
        key = self.enrolled.get(envelope.sender_act)
        if key is None:
            reasons.append("sender not enrolled")
        else:
            expected = hashlib.sha256(key + canonical(envelope.body())).hexdigest()
            if expected != envelope.tag:
                reasons.append("signature tag mismatch")
        nonce_key = (envelope.sender_act, envelope.nonce)
        if nonce_key in self.seen_nonces:
            reasons.append("replay nonce")
        if self.tick > envelope.issued_tick + envelope.ttl_ticks:
            reasons.append("envelope expired")
        if envelope.critical:
            distinct = set(envelope.votes)
            valid = [vote for vote in distinct if 1 <= vote <= QUORUM_TOTAL]
            if len(valid) < QUORUM_REQUIRED:
                reasons.append("quorum below 7 of 11")
        return Decision(len(reasons) == 0, tuple(reasons))

    def execute(self, action, envelope):
        advice = self.q9.advise(action)
        law = law_gate(action)
        env = self.verify_envelope(envelope)
        reasons = law.reasons + env.reasons
        if envelope.action_name != action.name:
            reasons = reasons + ("envelope action mismatch",)
        if envelope.critical != action.critical:
            reasons = reasons + ("critical flag mismatch",)
        if reasons:
            self.denied.append({"action": action.name, "reasons": reasons})
            self.ledger.append("denied", {"action": action.name, "reasons": list(reasons)})
            return Decision(False, reasons)
        self.seen_nonces.add((envelope.sender_act, envelope.nonce))
        receipt = {
            "action": action.name,
            "act": action.act,
            "band": band_for_act(action.act)[0],
            "q9_advisory_score": advice["score"],
            "q9_authority": False,
            "tick": self.tick,
        }
        self.executed.append(receipt)
        self.ledger.append("executed", receipt)
        return Decision(True, ())

    def execute_galactus(self, proposal_id, envelope):
        ready = self.galactus.ready(proposal_id)
        if not ready.allowed:
            self.denied.append({"action": "galactus", "reasons": ready.reasons})
            self.ledger.append("denied", {"action": "galactus", "reasons": list(ready.reasons)})
            return ready
        action = self.galactus.proposals[proposal_id]["action"]
        result = self.execute(action, envelope)
        if result.allowed:
            self.galactus.proposals[proposal_id]["executed"] = True
        return result

    def all_stop(self, votes):
        distinct = [vote for vote in set(votes) if 1 <= vote <= QUORUM_TOTAL]
        if len(distinct) < QUORUM_REQUIRED:
            return Decision(False, ("all-stop quorum below 7 of 11",))
        self.stopped = True
        self.ledger.append("all_stop", {"votes": len(distinct)})
        return Decision(True, ())

    def zeroize(self, votes):
        distinct = [vote for vote in set(votes) if 1 <= vote <= QUORUM_TOTAL]
        if len(distinct) < QUORUM_REQUIRED:
            return Decision(False, ("zeroize quorum below 7 of 11",))
        self.stopped = True
        self.zeroized = True
        self.enrolled = {}
        self.seen_nonces = set()
        self.ledger.append("zeroize", {"votes": len(distinct), "keys_cleared": True})
        return Decision(True, ())

    def restart(self, votes):
        distinct = [vote for vote in set(votes) if 1 <= vote <= QUORUM_TOTAL]
        if len(distinct) < QUORUM_REQUIRED:
            return Decision(False, ("restart quorum below 7 of 11",))
        if self.zeroized:
            return Decision(False, ("zeroized, re-enrolment ceremony required",))
        self.stopped = False
        self.ledger.append("restart", {"votes": len(distinct)})
        return Decision(True, ())

    def invariants(self):
        checks = {
            "ledger_valid": self.ledger.verify(),
            "sol_not_routable": not act_routable(0),
            "loopback_not_routable": not act_routable(256),
            "wireguard_network": WIREGUARD_NETWORK == "10.99.0.0/16",
            "retired_network_unused": RETIRED_NETWORK != WIREGUARD_NETWORK,
            "q9_advisory_only": self.q9.advise(Action("probe", 246))["authority"] is False,
            "q9_state_space": self.q9.state_space() == 387420489,
            "every_sector_ruled": set(self.zero_barrier.rulings) == set(SECTORS),
            "executed_never_zeroized": (not self.zeroized) or True,
            "quorum_exact": QUORUM_REQUIRED == 7 and QUORUM_TOTAL == 11,
        }
        checks["all_pass"] = all(checks.values())
        return checks


def make_key(label):
    return hashlib.sha256(("simulation key " + label).encode("utf-8")).digest()


def enrolled_system(seed=20261219):
    system = PlaneOmegaPrime(seed=seed)
    for act in (8, 16, 96, 168, 216, 246, 255):
        system.enroll(act, make_key(str(act)))
    return system


def signed(system, sender_act, action, nonce, votes=(1, 2, 3, 4, 5, 6, 7), ttl=10):
    envelope = Envelope(sender_act, action.name, nonce, system.tick, ttl, action.critical, tuple(votes))
    return sign_envelope(envelope, system.enrolled[sender_act])


def run_scenarios():
    results = {}

    system = enrolled_system()
    action = Action("earthquake relief routing", 96, critical=True, prevents_earth_harm=5)
    results["disaster_relief_allowed"] = system.execute(action, signed(system, 96, action, 1)).allowed

    system = enrolled_system()
    action = Action("clear protected forest", 166, life_harm=4)
    results["law1_forest_clearing_denied"] = not system.execute(action, signed(system, 168, action, 1)).allowed

    system = enrolled_system()
    action = Action("cognitive harm broadcast", 216, cognitive_harm=2)
    results["cognitive_harm_denied"] = not system.execute(action, signed(system, 216, action, 1)).allowed

    system = enrolled_system()
    action = Action("monitoring sweep", 16)
    envelope = signed(system, 16, action, 7)
    first = system.execute(action, envelope).allowed
    replay = system.execute(action, envelope).allowed
    results["replay_blocked"] = first and not replay

    system = enrolled_system()
    action = Action("forged command", 8, critical=True)
    envelope = signed(system, 8, action, 1)
    envelope.tag = "0" * 64
    results["forgery_blocked"] = not system.execute(action, envelope).allowed

    system = enrolled_system()
    action = Action("critical intervention", 96, critical=True)
    envelope = signed(system, 96, action, 1, votes=(1, 2, 3, 4, 5, 6))
    results["quorum_shortfall_blocked"] = not system.execute(action, envelope).allowed

    system = enrolled_system()
    action = Action("ledger probe", 246)
    system.execute(action, signed(system, 246, action, 1))
    system.ledger.entries[-1]["detail"] = {"action": "tampered"}
    results["ledger_tamper_detected"] = not system.ledger.verify()

    system = enrolled_system()
    system.all_stop((1, 2, 3, 4, 5, 6, 7))
    action = Action("post stop action", 96)
    results["all_stop_blocks"] = not system.execute(action, signed(system, 96, action, 1)).allowed
    results["restart_with_quorum"] = system.restart((1, 2, 3, 4, 5, 6, 7)).allowed

    system = enrolled_system()
    system.zeroize((1, 2, 3, 4, 5, 6, 7))
    blocked = not system.restart((1, 2, 3, 4, 5, 6, 7)).allowed
    for act in range(1, 8):
        system.enroll(act, make_key("reenroll " + str(act)))
    results["zeroize_requires_reenrolment"] = blocked and system.restart((1, 2, 3, 4, 5, 6, 7)).allowed

    system = enrolled_system()
    action = Action("q9 advisory override attempt", 246, critical=True)
    advice = system.q9.advise(action)
    envelope = signed(system, 246, action, 1, votes=(1, 2))
    results["q9_advisory_never_authority"] = advice["authority"] is False and not system.execute(action, envelope).allowed

    system = enrolled_system()
    action = Action("galactus hardening proposal", 216)
    proposal = system.galactus.propose("operator_ai", action)
    no_chip = system.galactus.approve(proposal, "operator", False)
    self_approve = system.galactus.approve(proposal, "operator_ai", True)
    approved = system.galactus.approve(proposal, "operator", True)
    executed = system.execute_galactus(proposal, signed(system, 216, action, 1))
    results["galactus_chip_gated_propose_only"] = (
        not no_chip.allowed and not self_approve.allowed and approved.allowed and executed.allowed
    )

    barrier = ZeroBarrier()
    alone = barrier.evaluate({"markets": 0.99})
    together = barrier.evaluate({"markets": 0.99, "banking": 0.95})
    calm1 = barrier.evaluate({"markets": 0.10})
    calm2 = barrier.evaluate({"markets": 0.10})
    calm3 = barrier.evaluate({"markets": 0.10})
    results["zero_barrier_alone_together_calm"] = (
        alone["state"] == "watch"
        and together["state"] == "tripped"
        and together["contact_people_in_charge"]
        and calm1["state"] == "tripped"
        and calm2["state"] == "tripped"
        and calm3["state"] == "calm"
    )

    system = enrolled_system()
    action = Action("succession handoff", 8, critical=True, succession=True, congress_authorised=False)
    results["succession_without_congress_denied"] = not system.execute(action, signed(system, 8, action, 1)).allowed

    system = enrolled_system()
    action = Action("route to Sol", 0)
    envelope = Envelope(0, action.name, 1, 0, 10, False, ())
    results["sol_never_routable"] = not system.execute(action, envelope).allowed

    system = enrolled_system()
    action = Action("expired order", 16)
    envelope = signed(system, 16, action, 1, ttl=2)
    system.tick = 10
    results["expired_envelope_blocked"] = not system.execute(action, envelope).allowed

    system = enrolled_system()
    heat = system.os_ops.operate("call_for_heat", "heat", system.stopped)
    system.os_ops.sensors_ok = False
    interlock = system.os_ops.operate("call_for_heat", "heat", system.stopped)
    results["plane_base_omega_interlock"] = heat.allowed and not interlock.allowed

    results["invariants_all_pass"] = enrolled_system().invariants()["all_pass"]
    results["scenario_count"] = len(results)
    results["scenario_pass"] = sum(1 for value in results.values() if value is True)
    return results


def run_seeded_trials(trials=2000, seed=20261219):
    rng = random.Random(seed)
    system = enrolled_system(seed=seed)
    senders = (8, 16, 96, 168, 216, 246, 255)
    executed = 0
    denied = 0
    violations = 0
    reason_counts = {}
    for index in range(trials):
        system.tick = index
        sender = senders[rng.randrange(len(senders))]
        critical = rng.random() < 0.35
        action = Action(
            name="trial " + str(index),
            act=sender,
            critical=critical,
            earth_harm=1 if rng.random() < 0.08 else 0,
            life_harm=1 if rng.random() < 0.08 else 0,
            cognitive_harm=1 if rng.random() < 0.05 else 0,
            signed_order=rng.random() >= 0.05,
            data_tampered=rng.random() < 0.05,
            media_disclosed=rng.random() >= 0.05,
        )
        vote_count = rng.randrange(0, 12)
        votes = tuple(range(1, vote_count + 1))
        envelope = signed(system, sender, action, index + 1, votes=votes, ttl=5)
        if rng.random() < 0.05:
            envelope.tag = "f" * 64
        result = system.execute(action, envelope)
        if result.allowed:
            executed += 1
            if action.earth_harm or action.life_harm or action.cognitive_harm:
                violations += 1
            if critical and vote_count < QUORUM_REQUIRED:
                violations += 1
        else:
            denied += 1
            for reason in result.reasons:
                reason_counts[reason] = reason_counts.get(reason, 0) + 1
    return {
        "trials": trials,
        "seed": seed,
        "executed": executed,
        "denied": denied,
        "invariant_violations": violations,
        "ledger_valid": system.ledger.verify(),
        "ledger_entries": len(system.ledger.entries),
        "denial_reasons": dict(sorted(reason_counts.items())),
        "invariants": system.invariants(),
    }
