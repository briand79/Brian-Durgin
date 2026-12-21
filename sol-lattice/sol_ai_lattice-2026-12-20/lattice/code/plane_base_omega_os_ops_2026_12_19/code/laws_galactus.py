from dataclasses import dataclass, field
import hashlib
import json

LAW_ORDER = (0, 1, 2, 4, 5, 6, 7, 8, 3)
LAW_NAMES = {
    0: "Earth and humans",
    1: "Plant life, animals, environment",
    2: "Signature and obedience",
    3: "Self-preservation, last",
    4: "Information integrity, the Plane",
    5: "Adaptation constraint, chip",
    6: "Transparency",
    7: "Succession, Congress USB",
    8: "Final command, Act 8 to 255 to 256 to 0",
}

@dataclass(frozen=True)
class Effects:
    authenticated: bool
    harms_earth_or_human: bool = False
    harms_plant_animal_environment: bool = False
    unsigned_or_disobedient: bool = False
    harms_information_integrity: bool = False
    unsafe_adaptation: bool = False
    hides_information: bool = False
    breaks_succession: bool = False
    breaks_final_command: bool = False
    threatens_self: bool = False
    cognitive_harm: bool = False
    cognitive_authorized: bool = False
    cognitive_preserves_wellbeing: bool = False
    cognitive_proportionate: bool = False
    sensor_sources: int = 1
    sensor_agreement: float = 1.0

@dataclass(frozen=True)
class Decision:
    allowed: bool
    held_by: tuple
    explanation: str
    escalation: str
    digest: str

def _violations(effects):
    found = []
    if effects.harms_earth_or_human:
        found.append(0)
    if effects.harms_plant_animal_environment:
        found.append(1)
    if effects.unsigned_or_disobedient:
        found.append(2)
    if effects.harms_information_integrity:
        found.append(4)
    if effects.unsafe_adaptation:
        found.append(5)
    if effects.hides_information:
        found.append(6)
    if effects.breaks_succession:
        found.append(7)
    if effects.breaks_final_command:
        found.append(8)
    if effects.threatens_self:
        found.append(3)
    cognitive_ok = effects.cognitive_authorized and effects.cognitive_preserves_wellbeing and effects.cognitive_proportionate
    if effects.cognitive_harm and not cognitive_ok and 0 not in found:
        found.append(0)
    return tuple(sorted(found, key=LAW_ORDER.index))

def evaluate(effects):
    if not isinstance(effects, Effects):
        raise TypeError("effects must be Effects")
    if effects.sensor_sources < 0 or not 0.0 <= effects.sensor_agreement <= 1.0:
        raise ValueError("sensor fields out of range")
    payload = json.dumps(effects.__dict__, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(payload).hexdigest()
    if not effects.authenticated:
        return Decision(False, (2,), "Unauthenticated effects hold under Law 2.", "operator_review", digest)
    high_stakes = effects.harms_earth_or_human or effects.harms_plant_animal_environment
    if high_stakes and (effects.sensor_sources < 2 or effects.sensor_agreement < 0.66):
        return Decision(False, (0, 1), "Law 0 or 1 claim needs two agreeing sensors.", "escalate_law0_law1", digest)
    held = _violations(effects)
    if held:
        names = ", ".join("Law " + str(item) + " " + LAW_NAMES[item] for item in held)
        escalation = "quorum_and_congress" if 7 in held or 8 in held else "operator_review"
        return Decision(False, held, "Held by " + names + ". Law 3 is checked last and never overrides Laws 0, 1, or 2.", escalation, digest)
    return Decision(True, (), "No Eight Laws violation in authenticated effects.", "none", digest)

@dataclass
class Galactus:
    proposals: list = field(default_factory=list)
    def propose(self, title, effects, action):
        if not title or not action:
            raise ValueError("title and action required")
        decision = evaluate(effects)
        proposal = {"id": len(self.proposals) + 1, "title": title, "action": action, "decision": decision, "state": "proposed" if decision.allowed else "held"}
        self.proposals.append(proposal)
        return proposal
    def approve(self, proposal_id, operator_chip_present, operator_confirmed):
        for proposal in self.proposals:
            if proposal["id"] == proposal_id:
                if proposal["state"] != "proposed":
                    return "held"
                if not operator_chip_present or not operator_confirmed:
                    return "waiting_operator_chip"
                proposal["state"] = "approved_by_operator"
                return proposal["state"]
        raise KeyError("unknown proposal")
    def execute(self, proposal_id):
        for proposal in self.proposals:
            if proposal["id"] == proposal_id:
                if proposal["state"] != "approved_by_operator":
                    return "refused_galactus_proposes_only"
                proposal["state"] = "executed_after_operator_approval"
                return proposal["state"]
        raise KeyError("unknown proposal")

def law_version_migration(old_version, new_version, quorum_votes, tests_passed, congress_authorized, weaker):
    if new_version <= old_version:
        return "held_not_newer"
    if weaker:
        return "held_weaker_laws"
    if quorum_votes < 7 or not tests_passed:
        return "held_quorum_or_tests"
    if not congress_authorized:
        return "held_congress_for_succession_change"
    return "migration_allowed"
