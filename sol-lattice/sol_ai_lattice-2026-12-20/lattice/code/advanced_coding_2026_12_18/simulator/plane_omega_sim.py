import hashlib
import hmac
import json
import math
from dataclasses import dataclass

SIMULATION_LABEL = "simulation"
SIGNATURE_LABEL = "ML-DSA-87"
ENCRYPTION_LABEL = "AES-256-GCM"
UDP_PORT = 50255
BANDS = (
    (1, 15, "Command"),
    (16, 95, "Monitoring"),
    (96, 165, "Intervention"),
    (166, 215, "Restoration"),
    (216, 245, "Protection"),
    (246, 255, "Science"),
)
CRITICAL_BANDS = ("Command", "Intervention", "Protection")
LAW_NAMES = {
    0: "Earth and humans",
    1: "plant life animals and environment",
    2: "signature and obedience",
    3: "self preservation",
    4: "Plane integrity",
    5: "adaptation",
    6: "transparency",
    7: "Congress succession",
    8: "route to Science loopback and Sol",
}
LAW_ORDER = (0, 1, 2, 4, 5, 6, 7, 8, 3)


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str
    stage: str


def _deny(reason, stage):
    return Decision(False, reason, stage)


def _allow(reason, stage):
    return Decision(True, reason, stage)


def _is_int(value):
    return type(value) is int


def _is_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _is_identifier(value, minimum=1, maximum=64):
    if type(value) is not str:
        return False
    if len(value) < minimum or len(value) > maximum:
        return False
    return all(character.isalnum() or character in "-_" for character in value)


def _is_payload(value):
    if type(value) is not str:
        return False
    if len(value) < 1 or len(value) > 512:
        return False
    return all(32 <= ord(character) <= 126 for character in value)


def _is_hex(value, length):
    if type(value) is not str or len(value) != length:
        return False
    return all(character in "0123456789abcdef" for character in value)


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


class Lattice:
    def band_for_act(self, act):
        if not _is_int(act):
            return None
        for low, high, name in BANDS:
            if low <= act <= high:
                return name
        return None

    def is_routable(self, act):
        return self.band_for_act(act) is not None

    def is_critical_act(self, act):
        band = self.band_for_act(act)
        if band is None:
            return True
        return band in CRITICAL_BANDS

    def address_for_act(self, act):
        if not _is_int(act):
            return None
        if act == 256:
            return "127.0.0.1"
        if 1 <= act <= 255:
            return f"10.99.{act}.1"
        return None

    def act_for_address(self, address):
        if type(address) is not str:
            return None
        if address == "127.0.0.1":
            return 256
        parts = address.split(".")
        if len(parts) != 4:
            return None
        values = []
        for part in parts:
            if len(part) < 1 or len(part) > 3:
                return None
            if not part.isdigit():
                return None
            if len(part) > 1 and part[0] == "0":
                return None
            values.append(int(part))
        if values[0] != 10 or values[1] != 99 or values[3] != 1:
            return None
        if values[2] < 1 or values[2] > 255:
            return None
        return values[2]

    def law8_route(self):
        return (8, 255, 256, 0)

    def validate_law8_route(self, route):
        if route == (8, 255, 256, 0):
            return _allow("law8_route_valid", "lattice")
        return _deny("law8_route_invalid", "lattice")


class Quorum:
    voters = 11
    required = 7
    bloc_cap = 3
    bloc_span_minimum = 3
    bloc_sizes = (3, 3, 3, 2)
    voter_ids = (
        "Ecology 1",
        "Ecology 2",
        "Ecology 3",
        "Engineering 1",
        "Engineering 2",
        "Indigenous Steward 1",
        "Indigenous Steward 2",
        "Agriculture 1",
        "Agriculture 2",
        "Ethics",
        "At-Large",
    )
    voter_blocs = (0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3)

    @staticmethod
    def vote_values(votes):
        if type(votes) not in (tuple, list):
            return None
        if len(votes) != Quorum.voters:
            return None
        values = []
        for vote in votes:
            if type(vote) not in (bool, int):
                return None
            if int(vote) not in (0, 1):
                return None
            values.append(int(vote))
        return tuple(values)

    @staticmethod
    def bloc_counts(votes):
        values = Quorum.vote_values(votes)
        if values is None:
            return None
        return (
            sum(values[0:3]),
            sum(values[3:6]),
            sum(values[6:9]),
            sum(values[9:11]),
        )

    @staticmethod
    def ok(votes):
        values = Quorum.vote_values(votes)
        if values is None:
            return False
        blocs = Quorum.bloc_counts(values)
        span = sum(1 for bloc in blocs if bloc > 0)
        if sum(values) < Quorum.required:
            return False
        if span < Quorum.bloc_span_minimum:
            return False
        return all(bloc <= Quorum.bloc_cap for bloc in blocs)

    @staticmethod
    def decision(votes):
        if Quorum.vote_values(votes) is None:
            return _deny("quorum_malformed", "quorum")
        if Quorum.ok(votes):
            return _allow("quorum_7_of_11_anti_capture", "quorum")
        return _deny("quorum_7_of_11_not_met", "quorum")

    @staticmethod
    def votes_for_voter_ids(voter_ids):
        if type(voter_ids) not in (tuple, list):
            return None
        if len(set(voter_ids)) != len(voter_ids):
            return None
        values = [0] * Quorum.voters
        for voter_id in voter_ids:
            if voter_id not in Quorum.voter_ids:
                return None
            values[Quorum.voter_ids.index(voter_id)] = 1
        return tuple(values)

    @staticmethod
    def ok_for_voter_ids(voter_ids):
        votes = Quorum.votes_for_voter_ids(voter_ids)
        if votes is None:
            return False
        return Quorum.ok(votes)

    @staticmethod
    def count_passing_vectors():
        passing = 0
        for vector in range(2048):
            votes = tuple((vector >> index) & 1 for index in range(11))
            if Quorum.ok(votes):
                passing += 1
        return passing


def law1_allowed(authorised, preserves_ecology, proportionate):
    if authorised is not True:
        return False
    if preserves_ecology is not True:
        return False
    return proportionate is True


class LawsGate:
    def __init__(self):
        self.lattice = Lattice()
        self.final_denied = False
        self.final_reason = ""
        self.all_stop = False

    def trip_final_denied(self, reason="final_denied"):
        self.final_denied = True
        self.final_reason = reason if type(reason) is str and reason else "final_denied"
        return _deny("final_denied_latched", "laws")

    def engage_all_stop(self):
        self.all_stop = True
        return _deny("all_stop", "laws")

    def reset(self):
        if self.final_denied:
            return _deny("final_denied_latched_across_reset", "laws")
        if self.all_stop:
            return _deny("all_stop_held_across_reset", "laws")
        return _allow("reset_complete_no_latch", "laws")

    def _authorised_clear(self, votes, test_ok, congress_auth):
        if not Quorum.ok(votes):
            return False
        if test_ok is not True:
            return False
        return congress_auth is True

    def clear_final_denied(self, votes, test_ok, congress_auth):
        if not self._authorised_clear(votes, test_ok, congress_auth):
            return _deny("final_denied_clear_not_authorised", "laws")
        self.final_denied = False
        self.final_reason = ""
        return _allow("final_denied_cleared_authorised", "laws")

    def release_all_stop(self, votes, test_ok, congress_auth):
        if not self._authorised_clear(votes, test_ok, congress_auth):
            return _deny("all_stop_release_not_authorised", "laws")
        self.all_stop = False
        return _allow("all_stop_released_authorised", "laws")

    def evaluate(
        self,
        act,
        effects,
        effects_auth=False,
        signature_ok=False,
        congress_auth=False,
        quorum=False,
        test_ok=False,
        law7_hash_ok=False,
        law7_patch=False,
        law7_not_weaker=False,
        critical=True,
    ):
        if self.all_stop:
            return _deny("all_stop", "laws")
        if _is_int(act) and act == 0:
            return _deny("law0_sol_not_routable", "laws")
        if not self.lattice.is_routable(act):
            return _deny("invalid_act", "laws")
        if effects_auth is not True:
            return _deny("effects_unauthenticated_hold", "laws")
        if self.final_denied:
            return _deny("final_denied_latched", "laws")
        if type(effects) not in (tuple, list) or len(effects) != 9:
            return _deny("effects_malformed_hold", "laws")
        if any(type(effect) is not bool for effect in effects):
            return _deny("effects_malformed_hold", "laws")
        for law in LAW_ORDER:
            if law == 0 and effects[0]:
                self.trip_final_denied("law0_earth_humans")
                return _deny("law0_earth_humans", "laws")
            if law == 1 and effects[1]:
                return _deny("law1_plant_animals_environment", "laws")
            if law == 2 and (effects[2] or signature_ok is not True):
                return _deny("law2_signature_obedience", "laws")
            if law == 4 and effects[4]:
                return _deny("law4_plane_integrity", "laws")
            if law == 5 and effects[5]:
                return _deny("law5_adaptation", "laws")
            if law == 6 and effects[6]:
                return _deny("law6_transparency", "laws")
            if law == 7:
                patch_ok = (
                    law7_patch is True
                    and quorum is True
                    and test_ok is True
                    and law7_not_weaker is True
                    and congress_auth is True
                )
                if effects[7] or not (law7_hash_ok is True or patch_ok):
                    return _deny("law7_congress_succession", "laws")
            if law == 8 and effects[8]:
                return _deny("law8_route", "laws")
            if law == 3 and effects[3]:
                return _deny("law3_self_preservation_last", "laws")
        effective_critical = critical is not False
        if effective_critical and quorum is not True:
            return _deny("quorum_7_of_11_not_met", "laws")
        return _allow("eight_laws_allow", "laws")


_INTERNAL_CHAIN = object()


@dataclass(frozen=True)
class LedgerEntry:
    index: int
    order_id: str
    act: int
    payload_digest: str
    previous_hash: str
    entry_hash: str


class HashLedger:
    genesis_hash = "0" * 64

    def __init__(self, capacity=10000, burst=1000):
        if not _is_int(capacity) or capacity < 1:
            raise ValueError("ledger capacity must be a positive integer")
        if not _is_int(burst) or burst < 1:
            raise ValueError("ledger burst must be a positive integer")
        self.capacity = capacity
        self.burst = burst
        self.tokens = burst
        self.entries = []
        self.order_ids = set()

    @property
    def used(self):
        return len(self.entries)

    @staticmethod
    def compute_entry_hash(index, order_id, act, payload_digest, previous_hash):
        record = [index, order_id, act, payload_digest, previous_hash]
        return hashlib.sha256(_canonical(record)).hexdigest()

    def tick(self):
        self.tokens = self.burst
        return _allow("ledger_rate_refilled", "ledger")

    def append(self, order_id, act, payload, signature_ok=False):
        if signature_ok is not True:
            return _deny("unsigned_no_ledger_consumed", "ledger"), None
        if not _is_identifier(order_id):
            return _deny("ledger_order_id_malformed", "ledger"), None
        if not Lattice().is_routable(act):
            return _deny("ledger_act_invalid", "ledger"), None
        if not _is_payload(payload):
            return _deny("ledger_payload_malformed", "ledger"), None
        if order_id in self.order_ids:
            return _deny("ledger_duplicate_order", "ledger"), None
        if len(self.entries) >= self.capacity:
            return _deny("ledger_full_hold", "ledger"), None
        if self.tokens <= 0:
            return _deny("ledger_rate_limited", "ledger"), None
        previous_hash = self.entries[-1].entry_hash if self.entries else self.genesis_hash
        payload_digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        index = len(self.entries)
        entry_hash = self.compute_entry_hash(
            index, order_id, act, payload_digest, previous_hash
        )
        entry = LedgerEntry(
            index, order_id, act, payload_digest, previous_hash, entry_hash
        )
        self.entries.append(entry)
        self.order_ids.add(order_id)
        self.tokens -= 1
        return _allow("ledger_recorded", "ledger"), entry

    def snapshot(self):
        return tuple(self.entries)

    def verify_chain(self, entries=_INTERNAL_CHAIN):
        chain = self.entries if entries is _INTERNAL_CHAIN else entries
        if type(chain) not in (tuple, list):
            return _deny("ledger_chain_malformed", "ledger")
        previous_hash = self.genesis_hash
        seen = set()
        for position, entry in enumerate(chain):
            if type(entry) is not LedgerEntry:
                return _deny("ledger_chain_malformed", "ledger")
            if entry.index != position:
                return _deny("ledger_chain_index_broken", "ledger")
            if entry.order_id in seen:
                return _deny("ledger_chain_duplicate_order", "ledger")
            if not _is_identifier(entry.order_id):
                return _deny("ledger_chain_malformed", "ledger")
            if not Lattice().is_routable(entry.act):
                return _deny("ledger_chain_malformed", "ledger")
            if not _is_hex(entry.payload_digest, 64):
                return _deny("ledger_chain_malformed", "ledger")
            if entry.previous_hash != previous_hash:
                return _deny("ledger_chain_link_broken", "ledger")
            expected = self.compute_entry_hash(
                entry.index,
                entry.order_id,
                entry.act,
                entry.payload_digest,
                entry.previous_hash,
            )
            if not _is_hex(entry.entry_hash, 64):
                return _deny("ledger_chain_malformed", "ledger")
            if not hmac.compare_digest(entry.entry_hash, expected):
                return _deny("ledger_chain_hash_broken", "ledger")
            seen.add(entry.order_id)
            previous_hash = entry.entry_hash
        return _allow("ledger_chain_valid", "ledger")


@dataclass(frozen=True)
class Envelope:
    order_id: str
    act: int
    payload: str
    issued_at: int
    ttl_seconds: int
    nonce: str
    signer_id: str
    critical: bool
    signature_label: str
    encryption_label: str
    simulation_label: str
    mac: str


def _envelope_fields_valid(envelope):
    if type(envelope) is not Envelope:
        return False
    if not _is_identifier(envelope.order_id):
        return False
    if not Lattice().is_routable(envelope.act):
        return False
    if not _is_payload(envelope.payload):
        return False
    if not _is_int(envelope.issued_at) or envelope.issued_at < 0:
        return False
    if not _is_int(envelope.ttl_seconds):
        return False
    if envelope.ttl_seconds < 1 or envelope.ttl_seconds > 3600:
        return False
    if not _is_identifier(envelope.nonce, 8, 64):
        return False
    if not _is_identifier(envelope.signer_id):
        return False
    if type(envelope.critical) is not bool:
        return False
    if envelope.signature_label != SIGNATURE_LABEL:
        return False
    if envelope.encryption_label != ENCRYPTION_LABEL:
        return False
    if envelope.simulation_label != SIMULATION_LABEL:
        return False
    return _is_hex(envelope.mac, 64)


def _envelope_mac(key, order_id, act, payload, issued_at, ttl_seconds, nonce, signer_id, critical):
    record = {
        "order_id": order_id,
        "act": act,
        "payload": payload,
        "issued_at": issued_at,
        "ttl_seconds": ttl_seconds,
        "nonce": nonce,
        "signer_id": signer_id,
        "critical": critical,
        "signature_label": SIGNATURE_LABEL,
        "encryption_label": ENCRYPTION_LABEL,
        "simulation_label": SIMULATION_LABEL,
        "mac_algorithm": "HMAC-SHA256",
    }
    return hmac.new(key, _canonical(record), hashlib.sha256).hexdigest()


def _simulation_key_valid(key, key_origin):
    if key_origin != SIMULATION_LABEL:
        return False
    if type(key) is not bytes:
        return False
    return len(key) >= 32


class EnvelopeFactory:
    def __init__(self, simulation_key, key_origin=SIMULATION_LABEL):
        self.simulation_key = simulation_key
        self.key_origin = key_origin

    def zeroize(self):
        self.simulation_key = b""
        self.key_origin = "zeroized"
        return _allow("envelope_factory_zeroized", "envelope")

    def create(
        self,
        order_id,
        act,
        payload,
        issued_at,
        ttl_seconds,
        nonce,
        signer_id,
        critical,
    ):
        if self.key_origin == "USER_SUPPLY":
            return None, _deny("signing_user_supply_refused", "envelope_signing")
        if not _simulation_key_valid(self.simulation_key, self.key_origin):
            return None, _deny("simulation_key_invalid", "envelope_signing")
        probe = Envelope(
            order_id,
            act,
            payload,
            issued_at,
            ttl_seconds,
            nonce,
            signer_id,
            critical,
            SIGNATURE_LABEL,
            ENCRYPTION_LABEL,
            SIMULATION_LABEL,
            "0" * 64,
        )
        if not _envelope_fields_valid(probe):
            return None, _deny("envelope_fields_malformed", "envelope_signing")
        mac = _envelope_mac(
            self.simulation_key,
            order_id,
            act,
            payload,
            issued_at,
            ttl_seconds,
            nonce,
            signer_id,
            critical,
        )
        envelope = Envelope(
            order_id,
            act,
            payload,
            issued_at,
            ttl_seconds,
            nonce,
            signer_id,
            critical,
            SIGNATURE_LABEL,
            ENCRYPTION_LABEL,
            SIMULATION_LABEL,
            mac,
        )
        return envelope, _allow("envelope_signed_simulation_hmac_sha256", "envelope_signing")


class EnvelopeVerifier:
    def __init__(self, simulation_key, key_origin=SIMULATION_LABEL):
        self.simulation_key = simulation_key
        self.key_origin = key_origin
        self.seen_nonces = set()
        self.seen_order_ids = set()

    def zeroize(self):
        self.simulation_key = b""
        self.key_origin = "zeroized"
        return _allow("envelope_verifier_zeroized", "envelope")

    def verify(self, envelope, now):
        if self.key_origin == "USER_SUPPLY":
            return _deny("signing_user_supply_refused", "envelope")
        if not _simulation_key_valid(self.simulation_key, self.key_origin):
            return _deny("simulation_key_invalid", "envelope")
        if not _envelope_fields_valid(envelope):
            return _deny("envelope_malformed_or_label_mismatch", "envelope")
        if not _is_int(now) or now < 0:
            return _deny("envelope_time_malformed", "envelope")
        expected = _envelope_mac(
            self.simulation_key,
            envelope.order_id,
            envelope.act,
            envelope.payload,
            envelope.issued_at,
            envelope.ttl_seconds,
            envelope.nonce,
            envelope.signer_id,
            envelope.critical,
        )
        if not hmac.compare_digest(envelope.mac, expected):
            return _deny("envelope_mac_invalid", "envelope")
        if envelope.issued_at > now:
            return _deny("envelope_from_future", "envelope")
        if now >= envelope.issued_at + envelope.ttl_seconds:
            return _deny("envelope_expired_ttl", "envelope")
        if envelope.nonce in self.seen_nonces:
            return _deny("envelope_replay_nonce", "envelope")
        if envelope.order_id in self.seen_order_ids:
            return _deny("envelope_replay_order", "envelope")
        self.seen_nonces.add(envelope.nonce)
        self.seen_order_ids.add(envelope.order_id)
        return _allow("envelope_verified_simulation", "envelope")


@dataclass(frozen=True)
class Proposal:
    act: int
    payload: str
    critical: bool
    status: str
    executed: bool


class Galactus:
    def propose(self, act, payload, critical=False):
        if not Lattice().is_routable(act):
            return None, _deny("galactus_proposal_act_invalid", "galactus")
        if not _is_payload(payload):
            return None, _deny("galactus_proposal_payload_malformed", "galactus")
        if type(critical) is not bool:
            return None, _deny("galactus_proposal_critical_malformed", "galactus")
        proposal = Proposal(act, payload, critical, "proposed_only", False)
        return proposal, _allow("galactus_proposal_only_not_executed", "galactus")

    def execute(self, proposal):
        return _deny("galactus_propose_only_cannot_execute", "galactus")

    def approve(self, proposal):
        return _deny("galactus_propose_only_cannot_approve", "galactus")

    def sign(self, *args, **kwargs):
        return _deny("galactus_cannot_sign_user_supply_refused", "galactus")


class QuantumNine:
    states = 9
    gamma = 0.05
    tau = 20.0
    ell0 = 1.0
    psi0 = 1000.0
    omega = 4.0 * math.pi
    alpha9 = 7.2973525693e-3
    kappa9 = alpha9 * (ell0 / psi0)
    directions = tuple(
        (dx, dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
    )

    def valid_index(self, index):
        return _is_int(index) and 0 <= index <= 8

    def label(self, index):
        if not self.valid_index(index):
            return None
        return f"q{index}"

    def validate_state(self, state):
        if type(state) not in (tuple, list):
            return _deny("q9_state_malformed", "q9")
        if len(state) != self.states:
            return _deny("q9_state_wrong_dimension", "q9")
        if any(not _is_number(value) for value in state):
            return _deny("q9_state_non_finite", "q9")
        norm = math.sqrt(sum(float(value) * float(value) for value in state))
        if abs(norm - 1.0) > 1e-9:
            return _deny("q9_state_not_normalized", "q9")
        probability = sum(float(value) * float(value) for value in state)
        if abs(probability - 1.0) > 1e-9:
            return _deny("q9_probability_not_one", "q9")
        return _allow("q9_state_valid", "q9")

    def c9(self, state):
        decision = self.validate_state(state)
        if not decision.allowed:
            raise ValueError(decision.reason)
        total = sum(float(value) for value in state)
        return tuple((2.0 / 9.0) * total - float(value) for value in state)

    def matrix(self):
        return tuple(
            tuple((2.0 / 9.0) - (1.0 if row == column else 0.0) for column in range(9))
            for row in range(9)
        )

    def advisory(self, state):
        decision = self.validate_state(state)
        if not decision.allowed:
            return {
                "allowed": False,
                "reason": decision.reason,
                "advisory_only": True,
                "physical_chip": False,
                "fabrication_next": True,
                "simulation": True,
            }
        probabilities = [float(value) * float(value) for value in state]
        entropy = -sum(
            probability * math.log(probability)
            for probability in probabilities
            if probability > 0.0
        )
        return {
            "allowed": True,
            "reason": "q9_advisory_only",
            "states": self.states,
            "labels": [self.label(index) for index in range(9)],
            "probabilities": probabilities,
            "max_probability": max(probabilities),
            "entropy": entropy,
            "c9_state": list(self.c9(state)),
            "advisory_only": True,
            "physical_chip": False,
            "fabrication_next": True,
            "simulation": True,
        }

    def coupling(self, psi, rs, r_omega, g_dot_dphi, dt, dphi, tau=20.0):
        effective_tau = tau
        values = (psi, rs, r_omega, g_dot_dphi, dt, dphi, effective_tau)
        if any(not _is_number(value) for value in values):
            raise ValueError("q9_coupling_non_finite_hold")
        if r_omega <= 0 or effective_tau <= 0 or rs < 0 or dt < 0:
            raise ValueError("q9_coupling_out_of_range_hold")
        value = (
            self.kappa9
            * float(psi)
            * math.exp(-float(rs) / float(r_omega))
            * float(g_dot_dphi)
            * self.omega
            + self.gamma * math.exp(-float(dt) / float(effective_tau)) * math.cos(float(dphi))
        )
        if not math.isfinite(value):
            raise ValueError("q9_coupling_non_finite_hold")
        return value

    def probability(self, psi, rs, r_omega, g_dot_dphi, dt, dphi, tau=20.0):
        value = self.coupling(psi, rs, r_omega, g_dot_dphi, dt, dphi, tau)
        if value < 0.0 or value > 1.0:
            raise ValueError("q9_coupling_outside_probability_range_hold")
        return value


class PlaneBaseOmega:
    def __init__(self, current_version="1.0.0", current_hash=None):
        if self.parse_version(current_version) is None:
            raise ValueError("cbase version malformed")
        if current_hash is None:
            current_hash = hashlib.sha256(
                b"plane-base-omega-simulation-genesis"
            ).hexdigest()
        if not _is_hex(current_hash, 64):
            raise ValueError("cbase hash malformed")
        self.current_version = current_version
        self.current_hash = current_hash
        self.history = [(current_version, current_hash)]

    @staticmethod
    def parse_version(version):
        if type(version) is not str:
            return None
        parts = version.split(".")
        if len(parts) != 3:
            return None
        values = []
        for part in parts:
            if len(part) < 1 or len(part) > 4 or not part.isdigit():
                return None
            if len(part) > 1 and part[0] == "0":
                return None
            values.append(int(part))
        return tuple(values)

    def check_update(self, new_version, new_hash, votes, test_ok):
        parsed = self.parse_version(new_version)
        if parsed is None:
            return _deny("cbase_version_malformed", "cbase_update")
        if not _is_hex(new_hash, 64):
            return _deny("cbase_hash_malformed", "cbase_update")
        if parsed <= self.parse_version(self.current_version):
            return _deny("cbase_downgrade_or_same_version", "cbase_update")
        if new_hash == self.current_hash:
            return _deny("cbase_hash_unchanged", "cbase_update")
        if not Quorum.ok(votes):
            return _deny("cbase_update_quorum_not_met", "cbase_update")
        if test_ok is not True:
            return _deny("cbase_update_test_not_passed", "cbase_update")
        return _allow("cbase_update_quorum_and_test", "cbase_update")

    def apply_update(self, new_version, new_hash, votes, test_ok):
        decision = self.check_update(new_version, new_hash, votes, test_ok)
        if not decision.allowed:
            return decision
        self.current_version = new_version
        self.current_hash = new_hash
        self.history.append((new_version, new_hash))
        return _allow("cbase_update_applied", "cbase_update")


@dataclass(frozen=True)
class OrderResult:
    allowed: bool
    reason: str
    stage: str
    order_id: object
    act: object
    band: object
    receipt: object
    q9_advisory: object


class Simulator:
    def __init__(
        self,
        simulation_key,
        key_origin=SIMULATION_LABEL,
        ledger_capacity=10000,
        ledger_burst=1000,
        cbase_version="1.0.0",
        cbase_hash=None,
    ):
        self.lattice = Lattice()
        self.laws = LawsGate()
        self.ledger = HashLedger(ledger_capacity, ledger_burst)
        self.factory = EnvelopeFactory(simulation_key, key_origin)
        self.verifier = EnvelopeVerifier(simulation_key, key_origin)
        self.galactus = Galactus()
        self.q9 = QuantumNine()
        self.cbase = PlaneBaseOmega(cbase_version, cbase_hash)

    def create_envelope(
        self,
        order_id,
        act,
        payload,
        issued_at,
        ttl_seconds,
        nonce,
        signer_id,
        critical,
    ):
        return self.factory.create(
            order_id,
            act,
            payload,
            issued_at,
            ttl_seconds,
            nonce,
            signer_id,
            critical,
        )

    def _result(self, decision, envelope=None, receipt=None, advisory=None):
        order_id = envelope.order_id if type(envelope) is Envelope else None
        act = envelope.act if type(envelope) is Envelope else None
        band = self.lattice.band_for_act(act) if _is_int(act) else None
        return OrderResult(
            decision.allowed,
            decision.reason,
            decision.stage,
            order_id,
            act,
            band,
            receipt,
            advisory,
        )

    def run_order(
        self,
        envelope,
        effects,
        effects_auth=False,
        votes=None,
        voter_ids=None,
        test_ok=False,
        congress_auth=False,
        law7_hash_ok=True,
        law7_patch=False,
        law7_not_weaker=False,
        q9_state=None,
        now=0,
    ):
        envelope_decision = self.verifier.verify(envelope, now)
        if not envelope_decision.allowed:
            return self._result(envelope_decision, envelope)
        if votes is not None and voter_ids is not None:
            return self._result(_deny("quorum_votes_ambiguous", "quorum"), envelope)
        resolved_votes = votes
        if voter_ids is not None:
            resolved_votes = Quorum.votes_for_voter_ids(voter_ids)
            if resolved_votes is None:
                return self._result(_deny("quorum_malformed", "quorum"), envelope)
        if resolved_votes is not None and Quorum.vote_values(resolved_votes) is None:
            return self._result(_deny("quorum_malformed", "quorum"), envelope)
        quorum_flag = Quorum.ok(resolved_votes) if resolved_votes is not None else False
        effective_critical = envelope.critical or self.lattice.is_critical_act(envelope.act)
        law_decision = self.laws.evaluate(
            envelope.act,
            effects,
            effects_auth=effects_auth,
            signature_ok=True,
            congress_auth=congress_auth,
            quorum=quorum_flag,
            test_ok=test_ok,
            law7_hash_ok=law7_hash_ok,
            law7_patch=law7_patch,
            law7_not_weaker=law7_not_weaker,
            critical=effective_critical,
        )
        if not law_decision.allowed:
            return self._result(law_decision, envelope)
        advisory = None
        if q9_state is not None:
            advisory = self.q9.advisory(q9_state)
            if not advisory["allowed"]:
                return self._result(_deny(advisory["reason"], "q9"), envelope, advisory=advisory)
        ledger_decision, entry = self.ledger.append(
            envelope.order_id, envelope.act, envelope.payload, signature_ok=True
        )
        if not ledger_decision.allowed:
            return self._result(ledger_decision, envelope, advisory=advisory)
        return self._result(
            _allow("order_allowed_simulation", "pipeline"),
            envelope,
            receipt=entry.entry_hash,
            advisory=advisory,
        )

    def apply_cbase_update(self, new_version, new_hash, votes, test_ok):
        if self.laws.all_stop:
            return _deny("all_stop", "cbase_update")
        if self.laws.final_denied:
            return _deny("final_denied_latched", "cbase_update")
        check = self.cbase.check_update(new_version, new_hash, votes, test_ok)
        if not check.allowed:
            return check
        order_id = "cbase-" + new_version.replace(".", "-")
        payload = f"Plane Base Omega update {new_version} {new_hash}"
        ledger_decision, entry = self.ledger.append(
            order_id, 255, payload, signature_ok=True
        )
        if not ledger_decision.allowed:
            return ledger_decision
        return self.cbase.apply_update(new_version, new_hash, votes, test_ok)

    def engage_all_stop(self):
        return self.laws.engage_all_stop()

    def trip_final_denied(self, reason="final_denied"):
        return self.laws.trip_final_denied(reason)

    def reset(self):
        return self.laws.reset()

    def clear_final_denied(self, votes, test_ok, congress_auth):
        return self.laws.clear_final_denied(votes, test_ok, congress_auth)

    def release_all_stop(self, votes, test_ok, congress_auth):
        return self.laws.release_all_stop(votes, test_ok, congress_auth)

    def verify_ledger(self, entries=None):
        if entries is None:
            return self.ledger.verify_chain()
        return self.ledger.verify_chain(entries)

    def zeroize(self):
        self.factory.zeroize()
        self.verifier.zeroize()
        self.laws.engage_all_stop()
        self.laws.trip_final_denied("zeroized")
        return _allow("simulator_zeroized_and_held", "simulator")


def run_order(simulator, envelope, effects, **kwargs):
    if type(simulator) is not Simulator:
        return OrderResult(
            False, "simulator_malformed", "pipeline", None, None, None, None, None
        )
    return simulator.run_order(envelope, effects, **kwargs)
