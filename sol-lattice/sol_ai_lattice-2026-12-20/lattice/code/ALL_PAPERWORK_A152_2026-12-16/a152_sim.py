import csv
import hashlib
import itertools
import json
import random

BANDS = (
    (1, 15, "Command", "192.168.8.0/24"),
    (16, 95, "Monitoring", "192.168.16.0/24"),
    (96, 165, "Intervention", "192.168.96.0/24"),
    (166, 215, "Restoration", "10.168.0.0/24"),
    (216, 245, "Protection", "10.216.0.0/24"),
    (246, 255, "Science", "10.246.0.0/24"),
)
FORBIDDEN = frozenset(("quote", "order", "purchase", "flash", "deploy", "post", "keygen", "utility_control", "scada"))
ML_DSA87 = {"public_key": 2592, "secret_key": 4896, "signature": 4627, "seed": 32}
UDP_PORT = 50255


def band_for_act(act):
    if type(act) is not int:
        raise TypeError("act must be int")
    if act == 0:
        raise ValueError("Sol 0 is never routable")
    if act == 256:
        raise ValueError("Act 256 is loopback only")
    for low, high, name, subnet in BANDS:
        if low <= act <= high:
            return name, subnet
    raise ValueError("act out of range")


def laws_allow(law_flags):
    flags = tuple(law_flags)
    if len(flags) != 9 or any(type(flag) is not bool for flag in flags):
        raise ValueError("need Law 0-8 booleans")
    return all(flags)


def quorum_allow(votes):
    votes = tuple(votes)
    if len(votes) != 11 or any(type(vote) is not bool for vote in votes):
        raise ValueError("need exactly 11 votes")
    yes = sum(votes)
    return yes >= 7 and yes + (11 - yes) == 11


def exhaustive_quorum():
    checked = 0
    allowed = 0
    for votes in itertools.product((False, True), repeat=11):
        checked += 1
        expected = sum(votes) >= 7
        if quorum_allow(votes) is not expected:
            raise AssertionError(votes)
        allowed += expected
    return checked, allowed


def exhaustive_laws():
    checked = 0
    allowed = 0
    for flags in itertools.product((False, True), repeat=9):
        checked += 1
        if laws_allow(flags) is not all(flags):
            raise AssertionError(flags)
        allowed += all(flags)
    return checked, allowed


def canonical_envelope(src, dst, sequence, payload, approvals):
    band_for_act(src)
    band_for_act(dst)
    if type(sequence) is not int or sequence < 0:
        raise ValueError("sequence")
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload bytes")
    approvals = tuple(approvals)
    if len(approvals) > 64 or len(set(approvals)) != len(approvals):
        raise ValueError("approvals max 64 unique")
    if any(type(item) is not int or not 1 <= item <= 255 for item in approvals):
        raise ValueError("approval act")
    body = {"src": src, "dst": dst, "seq": sequence, "payload_sha256": hashlib.sha256(bytes(payload)).hexdigest(), "approvals": sorted(approvals), "port": UDP_PORT}
    return json.dumps(body, sort_keys=True, separators=(",", ":")).encode()


class Ledger:
    def __init__(self):
        self.records = []
        self.head = "0" * 64
        self.seen = set()

    def append(self, envelope):
        envelope_digest = hashlib.sha256(envelope).hexdigest()
        if envelope_digest in self.seen:
            raise ValueError("replay")
        self.seen.add(envelope_digest)
        digest = hashlib.sha256(self.head.encode() + envelope).hexdigest()
        self.records.append((digest, envelope))
        self.head = digest
        return digest

    def verify(self):
        head = "0" * 64
        for digest, envelope in self.records:
            if hashlib.sha256(head.encode() + envelope).hexdigest() != digest:
                return False
            head = digest
        return head == self.head


SECTORS = (
    "water", "sewer", "trash", "gas", "hospital",
    "police", "fire", "military", "transport", "comms",
    "housing", "plants", "organics", "rocks", "atmosphere",
)
RECORDS_ONLY_SECTORS = frozenset((
    "water", "sewer", "trash", "gas", "housing",
    "plants", "organics", "rocks", "atmosphere",
))
OBSERVATION_ONLY_SECTORS = frozenset((
    "hospital", "police", "fire", "military", "transport", "comms",
))


def zero_barrier_observe(sector, prefix):
    if sector in RECORDS_ONLY_SECTORS:
        return {"sector": sector, "band": "Restoration", "mode": "records_only", "control": False}
    if sector in OBSERVATION_ONLY_SECTORS:
        if type(prefix) is not int or prefix < 0:
            raise ValueError("prefix")
        return {"sector": sector, "act": 16 + (prefix % 80), "band": "Monitoring", "mode": "observation_only", "control": False}
    raise ValueError("unknown sector")


def validate_config(config):
    errors = []
    if config.get("storage") not in ("nvme", "emmc"):
        errors.append("storage must be nvme or emmc, current standard, not quantum")
    if config.get("stm32_runtime") not in ("bare_metal", "freertos", "zephyr"):
        errors.append("stm32_runtime undecided or invalid")
    if config.get("gateway_254") not in ("fail_closed", "gateway", "science_254"):
        errors.append("gateway_254 must be fail_closed until Brian rules")
    for action in config.get("actions", ()):
        if action in FORBIDDEN:
            errors.append("forbidden without Brian order: " + action)
    if config.get("keys") != "USER_SUPPLY":
        errors.append("keys must remain USER_SUPPLY")
    if config.get("sol0_routable"):
        errors.append("Sol 0 never routable")
    return errors


def audit_parts_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    fitted = 0
    dnp = 0
    for row in rows:
        fitted += int(row["Qty_per_board_fitted"])
        dnp += int(row["Qty_DNP_per_board"])
    return {"lines": len(rows), "fitted_per_board": fitted, "dnp_per_board": dnp}


def fuzz_envelopes(iterations=20000, seed=152):
    rng = random.Random(seed)
    ledger = Ledger()
    accepted = 0
    refused = 0
    for index in range(iterations):
        try:
            envelope = canonical_envelope(rng.randint(-2, 258), rng.randint(-2, 258), index, rng.randbytes(rng.randint(0, 64)), [rng.randint(1, 255) for _ in range(rng.randint(0, 12))])
            ledger.append(envelope)
            accepted += 1
        except (TypeError, ValueError):
            refused += 1
    if not ledger.verify():
        raise AssertionError("ledger")
    return accepted, refused
