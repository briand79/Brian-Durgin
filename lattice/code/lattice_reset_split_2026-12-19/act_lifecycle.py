import hashlib
import hmac
import json
from dataclasses import dataclass, field

BANDS = (
    (1, 15, "Command", 8),
    (16, 95, "Monitoring", 16),
    (96, 165, "Intervention", 96),
    (166, 215, "Restoration", 168),
    (216, 245, "Protection", 216),
    (246, 255, "Science", 246),
)
COMMANDS = frozenset(("STATUS", "SENSE", "REPORT", "INTERVENE", "RESTORE", "PROTECT", "SCIENCE", "SECTOR_CONTROL", "ALL_STOP", "WITHDRAW"))
SECTORS = ("markets", "banking", "chips", "computers", "housing", "utilities")
FEDWIRE_REGION_PREFIXES = {"01": "Boston region", "02": "New York region", "03": "Philadelphia region", "04": "Cleveland region", "05": "Richmond region", "06": "Atlanta region", "07": "Chicago region", "08": "St Louis region", "09": "Minneapolis region", "10": "Kansas City region", "11": "Dallas region", "12": "San Francisco region"}
MAX_PAYLOAD = 4096
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
UDP_PORT = 50255
WIREGUARD_PORT = 51820
WIREGUARD_HUB = "10.99.0.1"
SEED_BYTES = 32


class Reject(Exception):
    pass


class UserSupplyRequired(Exception):
    pass


def band_of(act):
    if act == 0:
        return ("Sol", None)
    if act == 256:
        return ("ZERO loopback", None)
    for low, high, name, vlan in BANDS:
        if low <= act <= high:
            return (name, vlan)
    raise Reject("act out of range")


def wireguard_address(act):
    if act == 0:
        raise Reject("Sol 0 is never routable")
    if act == 256:
        return "127.0.0.1"
    band_of(act)
    return "10.99.1." + str(act)


def fedwire_region(prefix):
    return FEDWIRE_REGION_PREFIXES.get(str(prefix)[:2], "unknown region")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


class HardwareKeyInterface:
    def sign(self, message):
        raise UserSupplyRequired("USER_SUPPLY hardware-born key required")

    def verify(self, message, signature):
        raise UserSupplyRequired("USER_SUPPLY hardware-born key required")


class SimulatedSigner:
    def __init__(self, label):
        self.label = label
        self.secret = bytearray(hashlib.sha256(("SIMULATION ONLY " + label).encode("utf-8")).digest())
        self.public_id = "SIM-ML-DSA-87-INTERFACE-" + hashlib.sha256(bytes(self.secret)).hexdigest()[:16]
        self.zeroized = False

    def sign(self, message):
        if self.zeroized:
            raise Reject("signer zeroized")
        return hmac.new(bytes(self.secret), message, hashlib.sha256).hexdigest()

    def verify(self, message, signature):
        if self.zeroized:
            return False
        return hmac.compare_digest(self.sign(message), signature)

    def zeroize(self):
        for index in range(len(self.secret)):
            self.secret[index] = 0
        self.zeroized = True

    def reprovision(self):
        fresh = hashlib.sha256(("SIMULATION ONLY " + self.label).encode("utf-8")).digest()
        for index in range(len(self.secret)):
            self.secret[index] = fresh[index]
        self.zeroized = False


def simulated_seal(signer, plaintext, nonce):
    keystream = bytearray()
    counter = 0
    while len(keystream) < len(plaintext):
        keystream.extend(hashlib.sha256(bytes(signer.secret) + nonce.encode("utf-8") + counter.to_bytes(4, "big")).digest())
        counter += 1
    ciphertext = bytes(a ^ b for a, b in zip(plaintext, keystream))
    tag = hmac.new(bytes(signer.secret), nonce.encode("utf-8") + ciphertext, hashlib.sha256).hexdigest()
    return ciphertext.hex(), tag


def simulated_open(signer, ciphertext_hex, tag, nonce):
    ciphertext = bytes.fromhex(ciphertext_hex)
    expected = hmac.new(bytes(signer.secret), nonce.encode("utf-8") + ciphertext, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, tag):
        raise Reject("simulated AES-256-GCM interface tag mismatch")
    keystream = bytearray()
    counter = 0
    while len(keystream) < len(ciphertext):
        keystream.extend(hashlib.sha256(bytes(signer.secret) + nonce.encode("utf-8") + counter.to_bytes(4, "big")).digest())
        counter += 1
    return bytes(a ^ b for a, b in zip(ciphertext, keystream))


@dataclass
class Envelope:
    source_act: int
    destination_act: int
    command: str
    nonce: str
    issued_tick: int
    ttl_ticks: int
    critical: bool
    law_violations: tuple
    ciphertext: str
    tag: str
    signature: str = ""

    def body(self):
        return {"source_act": self.source_act, "destination_act": self.destination_act, "command": self.command, "nonce": self.nonce, "issued_tick": self.issued_tick, "ttl_ticks": self.ttl_ticks, "critical": self.critical, "law_violations": list(self.law_violations), "ciphertext": self.ciphertext, "tag": self.tag}


@dataclass
class ZeroBarrier:
    tripped: bool = False
    calm_ticks: int = 0
    stressed: tuple = ()

    def tick(self, stressed):
        unknown = set(stressed) - set(SECTORS)
        if unknown:
            raise Reject("unknown sector")
        self.stressed = tuple(sorted(set(stressed)))
        if len(self.stressed) >= 2:
            self.tripped = True
            self.calm_ticks = 0
        elif self.tripped:
            self.calm_ticks += 1
            if self.calm_ticks >= 3:
                self.tripped = False
                self.calm_ticks = 0
        return {"tripped": self.tripped, "calm_ticks": self.calm_ticks, "stressed": list(self.stressed), "u_t": 0, "mode": "advisory only"}


@dataclass
class Lattice:
    enrolled: dict = field(default_factory=dict)
    seen_nonces: set = field(default_factory=set)
    ledger: list = field(default_factory=list)
    receipts: dict = field(default_factory=dict)
    withdrawn: set = field(default_factory=set)
    barrier: ZeroBarrier = field(default_factory=ZeroBarrier)
    sticky_faults: dict = field(default_factory=dict)
    session: dict = field(default_factory=dict)
    zeroized: bool = False
    stopped: bool = False
    routed_to_sol: int = 0
    accepted: int = 0
    rejected: int = 0

    def enrol(self, act, signer):
        if act == 0:
            raise Reject("Sol 0 cannot enrol as a routable node")
        if act == 256:
            raise Reject("ZERO 256 is loopback, not an enrolled node")
        band_of(act)
        if act in self.enrolled:
            raise Reject("act already enrolled")
        self.enrolled[act] = signer
        self.check_invariants()
        return {"act": act, "band": band_of(act)[0], "vlan": band_of(act)[1], "wireguard": wireguard_address(act), "identity": signer.public_id, "seed_bits": SEED_BYTES * 8}

    def make_envelope(self, source_act, destination_act, command, payload, nonce, issued_tick, ttl_ticks, critical=False, law_violations=()):
        if source_act not in self.enrolled:
            raise Reject("source not enrolled")
        if len(payload.encode("utf-8")) > MAX_PAYLOAD:
            raise Reject("payload too large")
        signer = self.enrolled[source_act]
        ciphertext, tag = simulated_seal(signer, payload.encode("utf-8"), nonce)
        envelope = Envelope(source_act, destination_act, command, nonce, issued_tick, ttl_ticks, critical, tuple(law_violations), ciphertext, tag)
        envelope.signature = signer.sign(canonical(envelope.body()))
        return envelope

    def ledger_append(self, entry):
        previous = self.ledger[-1]["hash"] if self.ledger else "0" * 64
        record = {"index": len(self.ledger), "previous": previous, "entry": entry}
        record["hash"] = digest(record)
        self.ledger.append(record)
        return record

    def verify_ledger(self):
        previous = "0" * 64
        for index, record in enumerate(self.ledger):
            if record["index"] != index or record["previous"] != previous:
                return False
            body = {"index": record["index"], "previous": record["previous"], "entry": record["entry"]}
            if digest(body) != record["hash"]:
                return False
            previous = record["hash"]
        return True

    def check_invariants(self):
        assert self.routed_to_sol == 0
        assert 0 not in self.enrolled
        assert 256 not in self.enrolled
        if self.ledger:
            last = self.ledger[-1]
            body = {"index": last["index"], "previous": last["previous"], "entry": last["entry"]}
            assert digest(body) == last["hash"]
            if len(self.ledger) > 1:
                assert last["previous"] == self.ledger[-2]["hash"]
        assert len(self.seen_nonces) == self.accepted
        assert len(self.receipts) == self.accepted
        assert len(self.ledger) == self.accepted
        assert self.barrier.calm_ticks in (0, 1, 2)
        for fault_act, fault_laws in self.sticky_faults.items():
            assert fault_act in self.enrolled
            assert fault_laws
            assert all(law in (0, 1) for law in fault_laws)
        for session_act in self.session:
            assert session_act in self.enrolled
        if self.zeroized:
            assert all(signer.zeroized for signer in self.enrolled.values())
        if self.stopped:
            assert self.zeroized
        for act in self.enrolled:
            assert 1 <= act <= 255
            assert wireguard_address(act) == "10.99.1." + str(act)
        return True

    def submit(self, envelope, now_tick, quorum_votes=0):
        try:
            result = self.submit_checked(envelope, now_tick, quorum_votes)
        except Reject:
            self.rejected += 1
            self.check_invariants()
            raise
        self.check_invariants()
        return result

    def submit_checked(self, envelope, now_tick, quorum_votes):
        if envelope.destination_act == 0 or envelope.source_act == 0:
            raise Reject("Sol 0 is never routable")
        band_of(envelope.source_act)
        band_of(envelope.destination_act)
        if envelope.source_act not in self.enrolled:
            raise Reject("source not enrolled")
        if envelope.source_act in self.sticky_faults:
            raise Reject("sticky Law 0/1 fault latched on act " + str(envelope.source_act) + ", steward quorum reset required")
        if envelope.destination_act != 256 and envelope.destination_act not in self.enrolled:
            raise Reject("destination not enrolled")
        if self.stopped and envelope.destination_act != 256:
            raise Reject("all-stop active")
        if envelope.ttl_ticks <= 0 or now_tick < envelope.issued_tick or now_tick > envelope.issued_tick + envelope.ttl_ticks:
            raise Reject("TTL expired or not yet valid")
        nonce_key = (envelope.source_act, envelope.nonce)
        if nonce_key in self.seen_nonces:
            raise Reject("replay rejected")
        if nonce_key in self.withdrawn:
            raise Reject("route withdrawn")
        signer = self.enrolled[envelope.source_act]
        if not signer.verify(canonical(envelope.body()), envelope.signature):
            raise Reject("simulated ML-DSA-87 interface signature mismatch")
        payload = simulated_open(signer, envelope.ciphertext, envelope.tag, envelope.nonce)
        if envelope.law_violations:
            raise Reject("Eight Laws gate blocked law " + str(min(envelope.law_violations)))
        if envelope.command not in COMMANDS:
            raise Reject("Cage Verifier blocked command")
        if len(payload) > MAX_PAYLOAD:
            raise Reject("Cage Verifier blocked payload size")
        critical = envelope.critical or envelope.command == "ALL_STOP"
        if critical and not QUORUM_REQUIRED <= quorum_votes <= QUORUM_TOTAL:
            raise Reject("quorum short of 7-of-11")
        if self.barrier.tripped and envelope.command == "SECTOR_CONTROL":
            raise Reject("Zero Barrier tripped, u_t=0, advisory only, no sector control")
        self.seen_nonces.add(nonce_key)
        self.session[envelope.source_act] = now_tick
        entry = {"source_act": envelope.source_act, "destination_act": envelope.destination_act, "command": envelope.command, "nonce": envelope.nonce, "payload_sha256": hashlib.sha256(payload).hexdigest(), "tick": now_tick, "critical": critical, "quorum_votes": quorum_votes if critical else 0, "udp_port": UDP_PORT, "wireguard_port": WIREGUARD_PORT}
        record = self.ledger_append(entry)
        receipt = {"receipt_id": record["hash"][:16], "ledger_index": record["index"], "ledger_hash": record["hash"], "source_act": envelope.source_act, "destination_act": envelope.destination_act, "loopback": envelope.destination_act == 256, "payload": payload.decode("utf-8")}
        self.receipts[record["hash"]] = receipt
        self.accepted += 1
        if envelope.command == "WITHDRAW":
            self.withdrawn.add((envelope.source_act, payload.decode("utf-8")))
        if envelope.command == "ALL_STOP":
            self.stopped = True
            self.zeroized = True
            for enrolled_signer in self.enrolled.values():
                enrolled_signer.zeroize()
        return receipt

    def register_fault(self, act, law):
        if law not in (0, 1):
            raise Reject("only Law 0 and Law 1 faults are sticky")
        if act not in self.enrolled:
            raise Reject("fault act not enrolled")
        latched = tuple(sorted(set(self.sticky_faults.get(act, ())) | {law}))
        self.sticky_faults[act] = latched
        self.check_invariants()
        return {"act": act, "sticky_faults": list(latched), "clears_on": "steward quorum reset only"}

    def operator_reset(self):
        cleared = {"session_acts": len(self.session), "barrier_tripped": self.barrier.tripped}
        self.session = {}
        self.barrier = ZeroBarrier()
        self.check_invariants()
        return {"reset": "operator", "cleared_transient": cleared, "sticky_faults_held": {act: list(laws) for act, laws in self.sticky_faults.items()}, "all_stop_held": self.stopped, "zeroized_held": self.zeroized, "ledger_entries_held": len(self.ledger)}

    def quorum_reset(self, steward_approvals):
        approvals = list(steward_approvals)
        for steward in approvals:
            if not isinstance(steward, int) or isinstance(steward, bool) or not 1 <= steward <= QUORUM_TOTAL:
                raise Reject("steward approval outside 1.." + str(QUORUM_TOTAL))
        distinct = set(approvals)
        if len(distinct) < QUORUM_REQUIRED:
            raise Reject("steward quorum short of 7-of-11 for reset")
        cleared_faults = {act: list(laws) for act, laws in self.sticky_faults.items()}
        was_stopped = self.stopped
        was_zeroized = self.zeroized
        self.sticky_faults = {}
        self.stopped = False
        if self.zeroized:
            for signer in self.enrolled.values():
                if signer.zeroized:
                    signer.reprovision()
            self.zeroized = False
        self.check_invariants()
        return {"reset": "steward quorum", "approvals": len(distinct), "cleared_sticky_faults": cleared_faults, "all_stop_cleared": was_stopped, "zeroize_cleared": was_zeroized, "ledger_entries_held": len(self.ledger)}


def build_full_lattice(seed_label):
    lattice = Lattice()
    for act in range(1, 256):
        lattice.enrol(act, SimulatedSigner(seed_label + "-act-" + str(act)))
    lattice.check_invariants()
    return lattice
