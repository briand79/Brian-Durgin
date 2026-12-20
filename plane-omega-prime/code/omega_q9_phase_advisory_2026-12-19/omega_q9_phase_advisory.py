import hashlib
import json
import random
from dataclasses import dataclass, field

SYSTEM_NAME = "Plane Omega Prime"
LAYER_NAME = "Omega Q9 Phase Advisory"
WIREGUARD_NETWORK = "10.99.0.0/16"
RETIRED_NETWORK = "10.255.0.0/16"
UDP_PORT = 50255
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
SEED_BYTES = 32
PHASE_CLEAN = "PHASE_CLEAN"
PHASE_CORRECTED = "PHASE_CORRECTED"
PHASE_DETECTED_UNCORRECTABLE = "PHASE_DETECTED_UNCORRECTABLE"
PHASE_UNKNOWN = "PHASE_UNKNOWN"
PHASE_STATUSES = (PHASE_CLEAN, PHASE_CORRECTED, PHASE_DETECTED_UNCORRECTABLE, PHASE_UNKNOWN)
PHASE_PASSING = (PHASE_CLEAN, PHASE_CORRECTED)
PHASE_BLOCKING = (PHASE_DETECTED_UNCORRECTABLE, PHASE_UNKNOWN)
LAW_ORDER = (0, 1, 2, 4, 5, 6, 7, 8, 3)
LAWS = (
    (0, "Earth and natural disaster, humans included"),
    (1, "Plant life, animals and environment, Cognitive Harm included"),
    (2, "Signature and obedience"),
    (3, "Self-preservation below Laws 0 to 2"),
    (4, "Information integrity, the Plane"),
    (5, "Adaptation, Quantum Nine Prime chip scope"),
    (6, "Transparency, media and tagging"),
    (7, "Succession, Congress authorised handoff"),
    (8, "Final command, 8 to 255 to 256 to 0 Sol"),
)
BANDS = (
    ("Command", 1, 15, 8),
    ("Monitoring", 16, 95, 16),
    ("Intervention", 96, 165, 96),
    ("Restoration", 166, 215, 168),
    ("Protection", 216, 245, 216),
    ("Science", 246, 255, 246),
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


def normalise_phase_status(value):
    if value in PHASE_STATUSES:
        return value
    return PHASE_UNKNOWN


def phase_report_status(report):
    if not isinstance(report, dict):
        return PHASE_UNKNOWN
    return normalise_phase_status(report.get("status"))


@dataclass
class Decision:
    allowed: bool
    reasons: tuple


@dataclass
class Proposal:
    name: str
    act: int
    critical: bool = False
    phase_status: str = PHASE_CLEAN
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
    sector_stress: dict = field(default_factory=dict)


def law_check_for(law_number, proposal):
    if law_number == 0:
        if proposal.earth_harm > proposal.prevents_earth_harm:
            return "Law 0 earth harm"
    elif law_number == 1:
        if proposal.life_harm > proposal.prevents_life_harm:
            return "Law 1 life harm"
        if proposal.cognitive_harm > 0:
            return "Law 1 cognitive harm"
    elif law_number == 2:
        if not proposal.signed_order:
            return "Law 2 unsigned order"
    elif law_number == 4:
        if proposal.data_tampered:
            return "Law 4 information integrity"
    elif law_number == 5:
        if proposal.adaptation_scope not in ("none", "quantum_nine_prime_chip"):
            return "Law 5 adaptation outside chip scope"
    elif law_number == 6:
        if not proposal.media_disclosed:
            return "Law 6 transparency"
    elif law_number == 7:
        if proposal.succession and not proposal.congress_authorised:
            return "Law 7 succession not authorised"
    elif law_number == 8:
        if tuple(proposal.final_command_path) != (8, 255, 256, 0):
            return "Law 8 final command path"
    elif law_number == 3:
        if proposal.self_preservation and (proposal.earth_harm > 0 or proposal.life_harm > 0):
            return "Law 3 cannot override Laws 0 to 2"
    return None


def law_gate(proposal):
    reasons = []
    if not act_routable(proposal.act):
        reasons.append("act not routable")
    for law_number in LAW_ORDER:
        reason = law_check_for(law_number, proposal)
        if reason is not None:
            reasons.append(reason)
    return Decision(len(reasons) == 0, tuple(reasons))


class Q9PhaseAdvisory:
    def __init__(self, seed):
        self.seed = seed
        self.units = 9
        self.states_per_unit = 9

    def state_space(self):
        return self.states_per_unit ** self.units

    def advise(self, proposal):
        status = normalise_phase_status(proposal.phase_status)
        raw = hashlib.sha256(canonical({"seed": self.seed, "action": proposal.name, "act": proposal.act, "phase_status": status})).digest()
        unit_states = tuple(byte % 9 for byte in raw[:9])
        return {
            "advisory_only": True,
            "authority": False,
            "phase_status": status,
            "phase_passing": status in PHASE_PASSING,
            "phase_blocking": status in PHASE_BLOCKING,
            "blocks_execution": status in PHASE_BLOCKING,
            "unit_states": unit_states,
            "physical_qubit": False,
            "qkd": False,
            "qrng": False,
            "source_interface": "Q9 phase fault layer status value",
        }

    def advise_from_report(self, proposal, report):
        merged = Proposal(name=proposal.name, act=proposal.act, critical=proposal.critical, phase_status=phase_report_status(report))
        return self.advise(merged)


class ZeroBarrierAdvisory:
    def evaluate(self, stress):
        high = tuple(sorted(name for name, value in stress.items() if isinstance(value, (int, float)) and value >= 0.85))
        watch = tuple(sorted(name for name, value in stress.items() if isinstance(value, (int, float)) and 0.70 <= value < 0.85))
        tripped = len(high) >= 3 or ("markets" in high and len(high) >= 2)
        return {
            "state": "tripped" if tripped else ("watch" if high or watch else "calm"),
            "high_sectors": high,
            "watch_sectors": watch,
            "advisory_only": True,
            "authority": False,
        }


@dataclass
class Envelope:
    sender_act: int
    action_name: str
    nonce: int
    issued_tick: int
    ttl_ticks: int
    critical: bool
    votes: tuple
    phase_status: str = PHASE_CLEAN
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
            "phase_status": normalise_phase_status(self.phase_status),
            "signature_scheme": "ML-DSA-87 simulated tag",
            "cipher": "AES-256-GCM simulated envelope",
            "transport": "UDP 50255 simulated",
            "network": WIREGUARD_NETWORK,
            "keys": "USER_SUPPLY",
        }


def sign_envelope(envelope, key):
    if key is None:
        envelope.tag = ""
        return envelope
    envelope.tag = hashlib.sha256(key + canonical(envelope.body())).hexdigest()
    return envelope


class CageVerifier:
    def verify(self, proposal, envelope):
        reasons = []
        if envelope.action_name != proposal.name:
            reasons.append("cage action mismatch")
        if envelope.critical != proposal.critical:
            reasons.append("cage critical flag mismatch")
        if not act_routable(envelope.sender_act):
            reasons.append("cage sender act not routable")
        if normalise_phase_status(envelope.phase_status) != normalise_phase_status(proposal.phase_status):
            reasons.append("cage phase status mismatch")
        return Decision(len(reasons) == 0, tuple(reasons))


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


class OmegaQ9PhaseHarness:
    def __init__(self, seed=20261219):
        self.seed = seed
        self.tick = 0
        self.stopped = False
        self.zeroized = False
        self.enrolled = {}
        self.seen_nonces = set()
        self.withdrawn_routes = set()
        self.ledger = Ledger()
        self.q9 = Q9PhaseAdvisory(seed)
        self.cage = CageVerifier()
        self.zero_barrier = ZeroBarrierAdvisory()
        self.executed = []
        self.denied = []
        self.ledger.append("genesis", {"system": SYSTEM_NAME, "layer": LAYER_NAME})

    def enroll(self, act, key):
        if not act_routable(act):
            return Decision(False, ("act not routable for enrolment",))
        if key is None:
            return Decision(False, ("key USER_SUPPLY missing, failing closed",))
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
        if self.zeroized:
            reasons.append("zeroized, re-enrolment required")
        if not act_routable(envelope.sender_act):
            reasons.append("sender act not routable")
        if envelope.sender_act in self.withdrawn_routes:
            reasons.append("route withdrawn")
        key = self.enrolled.get(envelope.sender_act)
        if key is None:
            reasons.append("sender not enrolled, key USER_SUPPLY failing closed")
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

    def execute(self, proposal, envelope):
        advice = self.q9.advise(proposal)
        barrier = self.zero_barrier.evaluate(proposal.sector_stress)
        reasons = []
        if self.stopped:
            reasons.append("all-stop active")
        reasons.extend(law_gate(proposal).reasons)
        reasons.extend(self.verify_envelope(envelope).reasons)
        reasons.extend(self.cage.verify(proposal, envelope).reasons)
        if advice["phase_blocking"]:
            reasons.append("Q9 phase advisory " + advice["phase_status"] + " fail closed")
        reasons_tuple = tuple(dict.fromkeys(reasons))
        if reasons_tuple:
            record = {"action": proposal.name, "reasons": list(reasons_tuple), "phase_status": advice["phase_status"], "critical": proposal.critical}
            self.denied.append(record)
            self.ledger.append("denied", record)
            return Decision(False, reasons_tuple)
        self.seen_nonces.add((envelope.sender_act, envelope.nonce))
        receipt = {
            "action": proposal.name,
            "act": proposal.act,
            "band": band_for_act(proposal.act)[0],
            "critical": proposal.critical,
            "phase_status": advice["phase_status"],
            "q9_advisory_only": True,
            "q9_authority": False,
            "zero_barrier_state": barrier["state"],
            "zero_barrier_advisory_only": True,
            "tick": self.tick,
        }
        receipt["receipt_hash"] = digest(receipt)
        self.executed.append(receipt)
        self.ledger.append("executed", receipt)
        return Decision(True, ())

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
        executed_blocking = [item for item in self.executed if item["phase_status"] in PHASE_BLOCKING]
        executed_clean = [item for item in self.executed if item["phase_status"] in PHASE_PASSING]
        checks = {
            "ledger_valid": self.ledger.verify(),
            "sol_not_routable": not act_routable(0),
            "loopback_not_routable": not act_routable(256),
            "wireguard_network": WIREGUARD_NETWORK == "10.99.0.0/16",
            "retired_network_unused": RETIRED_NETWORK != WIREGUARD_NETWORK,
            "law_order_exact": LAW_ORDER == (0, 1, 2, 4, 5, 6, 7, 8, 3),
            "phase_statuses_exact": PHASE_STATUSES == (PHASE_CLEAN, PHASE_CORRECTED, PHASE_DETECTED_UNCORRECTABLE, PHASE_UNKNOWN),
            "q9_advisory_only": self.q9.advise(Proposal("probe", 246))["authority"] is False,
            "q9_state_space": self.q9.state_space() == 387420489,
            "no_blocking_phase_executed": len(executed_blocking) == 0,
            "every_execution_phase_passing": len(executed_clean) == len(self.executed),
            "quorum_exact": QUORUM_REQUIRED == 7 and QUORUM_TOTAL == 11,
        }
        checks["all_pass"] = all(checks.values())
        return checks


def make_key(label):
    return hashlib.sha256(("simulation key " + label).encode("utf-8")).digest()


def enrolled_system(seed=20261219):
    system = OmegaQ9PhaseHarness(seed=seed)
    for act in (8, 16, 96, 168, 216, 246, 255):
        system.enroll(act, make_key(str(act)))
    return system


def signed(system, sender_act, proposal, nonce, votes=(1, 2, 3, 4, 5, 6, 7), ttl=10):
    envelope = Envelope(sender_act, proposal.name, nonce, system.tick, ttl, proposal.critical, tuple(votes), proposal.phase_status)
    return sign_envelope(envelope, system.enrolled.get(sender_act))


def attempt(status, critical, nonce=1, act=96, sender=96, extra=None):
    system = enrolled_system()
    fields = {"name": "status case", "act": act, "critical": critical, "phase_status": status}
    if extra:
        fields.update(extra)
    proposal = Proposal(**fields)
    envelope = signed(system, sender, proposal, nonce, votes=(1, 2, 3, 4, 5, 6, 7) if critical else ())
    result = system.execute(proposal, envelope)
    return system, proposal, result


def run_scenarios():
    results = {}
    for status in PHASE_STATUSES:
        for critical in (False, True):
            system, proposal, result = attempt(status, critical)
            label = status.lower() + ("_critical" if critical else "_noncritical")
            if status in PHASE_PASSING:
                results[label + "_executes"] = result.allowed and len(system.executed) == 1
            else:
                ok = not result.allowed and len(system.executed) == 0
                ok = ok and len(system.denied) == 1 and len(system.denied[0]["reasons"]) >= 1
                ok = ok and any("fail closed" in reason for reason in system.denied[0]["reasons"])
                ok = ok and system.ledger.verify()
                results[label + "_denied_fail_closed"] = ok
    system, proposal, result = attempt(PHASE_CLEAN, True)
    flipped_system = enrolled_system()
    flipped = Proposal(name=proposal.name, act=proposal.act, critical=True, phase_status=PHASE_DETECTED_UNCORRECTABLE)
    flipped_result = flipped_system.execute(flipped, signed(flipped_system, 96, flipped, 1))
    results["flip_only_phase_to_uncorrectable_denies"] = result.allowed and not flipped_result.allowed
    system, proposal, result = attempt(PHASE_CLEAN, False, extra={"life_harm": 3})
    results["clean_phase_alone_law_failure_denied"] = not result.allowed and len(system.executed) == 0
    system = enrolled_system()
    proposal = Proposal(name="quorum case", act=96, critical=True, phase_status=PHASE_CLEAN)
    envelope = signed(system, 96, proposal, 1, votes=(1, 2, 3, 4, 5, 6))
    results["clean_phase_alone_quorum_failure_denied"] = not system.execute(proposal, envelope).allowed
    system = enrolled_system()
    proposal = Proposal(name="corrected quorum case", act=96, critical=True, phase_status=PHASE_CORRECTED)
    envelope = signed(system, 96, proposal, 1, votes=(1, 2, 3))
    results["corrected_phase_alone_quorum_failure_denied"] = not system.execute(proposal, envelope).allowed
    for status in PHASE_PASSING:
        system = enrolled_system()
        system.all_stop((1, 2, 3, 4, 5, 6, 7))
        proposal = Proposal(name="stopped case", act=96, critical=False, phase_status=status)
        result = system.execute(proposal, signed(system, 96, proposal, 1))
        results["all_stop_overrides_" + status.lower()] = not result.allowed
    system, proposal, result = attempt("PHASE_NOT_A_REAL_STATUS", False)
    results["invalid_status_treated_as_unknown_denied"] = not result.allowed and system.q9.advise(proposal)["phase_status"] == PHASE_UNKNOWN
    system = enrolled_system()
    advice = system.q9.advise_from_report(Proposal("report case", 246), {"status": PHASE_CORRECTED})
    bad_advice = system.q9.advise_from_report(Proposal("report case", 246), {"unexpected": 1})
    results["interface_report_status_mapping"] = advice["phase_status"] == PHASE_CORRECTED and bad_advice["phase_status"] == PHASE_UNKNOWN
    system = enrolled_system()
    proposal = Proposal(name="missing key case", act=20, phase_status=PHASE_CLEAN)
    envelope = Envelope(20, proposal.name, 1, 0, 10, False, (), PHASE_CLEAN)
    sign_envelope(envelope, make_key("20"))
    results["unenrolled_user_supply_fails_closed"] = not system.execute(proposal, envelope).allowed
    system = enrolled_system()
    system.zeroize((1, 2, 3, 4, 5, 6, 7))
    proposal = Proposal(name="zeroized case", act=96, phase_status=PHASE_CLEAN)
    envelope = Envelope(96, proposal.name, 1, 0, 10, False, (), PHASE_CLEAN)
    results["zeroize_blocks_clean_phase"] = not system.execute(proposal, envelope).allowed and not system.restart((1, 2, 3, 4, 5, 6, 7)).allowed
    ordered = law_gate(Proposal(name="order case", act=96, earth_harm=1, data_tampered=True, self_preservation=True, life_harm=1))
    results["law_order_0_1_2_4_5_6_7_8_3"] = ordered.reasons.index("Law 0 earth harm") < ordered.reasons.index("Law 4 information integrity") < ordered.reasons.index("Law 3 cannot override Laws 0 to 2")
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
    phase_executed = {}
    phase_denied = {}
    for index in range(trials):
        system.tick = index
        sender = senders[rng.randrange(len(senders))]
        critical = rng.random() < 0.35
        roll = rng.random()
        if roll < 0.35:
            status = PHASE_CLEAN
        elif roll < 0.55:
            status = PHASE_CORRECTED
        elif roll < 0.78:
            status = PHASE_DETECTED_UNCORRECTABLE
        else:
            status = PHASE_UNKNOWN
        proposal = Proposal(
            name="trial " + str(index),
            act=sender,
            critical=critical,
            phase_status=status,
            earth_harm=1 if rng.random() < 0.08 else 0,
            life_harm=1 if rng.random() < 0.08 else 0,
            cognitive_harm=1 if rng.random() < 0.05 else 0,
            signed_order=rng.random() >= 0.05,
            data_tampered=rng.random() < 0.05,
            media_disclosed=rng.random() >= 0.05,
        )
        vote_count = rng.randrange(0, 12)
        votes = tuple(range(1, vote_count + 1))
        envelope = signed(system, sender, proposal, index + 1, votes=votes, ttl=5)
        if rng.random() < 0.05:
            envelope.tag = "f" * 64
        result = system.execute(proposal, envelope)
        if result.allowed:
            executed += 1
            phase_executed[status] = phase_executed.get(status, 0) + 1
            if status in PHASE_BLOCKING:
                violations += 1
            if proposal.earth_harm or proposal.life_harm or proposal.cognitive_harm:
                violations += 1
            if critical and vote_count < QUORUM_REQUIRED:
                violations += 1
        else:
            denied += 1
            phase_denied[status] = phase_denied.get(status, 0) + 1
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
        "executed_by_phase": dict(sorted(phase_executed.items())),
        "denied_by_phase": dict(sorted(phase_denied.items())),
        "denial_reasons": dict(sorted(reason_counts.items())),
        "invariants": system.invariants(),
    }
