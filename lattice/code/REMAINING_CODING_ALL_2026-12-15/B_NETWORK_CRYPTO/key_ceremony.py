import hashlib
import time

from mtls import require_fingerprint
from persist import atomic_write_json, canonical, read_json_with_recovery
from sol_core import USER_SUPPLY, LatticeError, require_addressable

STEPS = (
    "confirm_hardware_present",
    "confirm_air_gap",
    "witnesses_present",
    "generate_on_hardware",
    "record_public_fingerprint",
    "backup_on_hardware",
    "enrol_public_key",
    "close_ceremony",
)
FORBIDDEN_FIELDS = ("private_key", "secret_key", "seed", "seed_phrase", "password", "pin")


class CeremonyError(LatticeError):
    pass


def refuse_private_material(record):
    if isinstance(record, dict):
        for key in record:
            if key.lower() in FORBIDDEN_FIELDS:
                raise CeremonyError("private material is never accepted, it stays on Brian hardware as USER_SUPPLY")
    return True


class KeyCeremony:
    def __init__(self, path, act, algorithm="ML-DSA-87"):
        require_addressable(act)
        if algorithm not in ("ML-DSA-87", "AES-256-GCM", "WireGuard", "mTLS"):
            raise CeremonyError("unknown ceremony algorithm")
        self.path = path
        self.act = act
        self.algorithm = algorithm
        value, recovered = read_json_with_recovery(path, None)
        if isinstance(value, dict) and value.get("act") == act:
            self.state = value
        else:
            self.state = {"act": act, "algorithm": algorithm, "step_index": 0, "witnesses": [], "transcript": [], "public_fingerprint": None, "closed": False}
        self.recovered_from_backup = recovered

    def _persist(self):
        atomic_write_json(self.path, self.state)

    def _append_transcript(self, event):
        previous = self.state["transcript"][-1]["hash"] if self.state["transcript"] else "0" * 64
        entry = {"event": event, "timestamp_ms": int(time.time() * 1000), "prev_hash": previous}
        entry["hash"] = hashlib.sha256(canonical(entry)).hexdigest()
        self.state["transcript"].append(entry)
        return entry

    def current_step(self):
        if self.state["step_index"] >= len(STEPS):
            return "complete"
        return STEPS[self.state["step_index"]]

    def advance(self, step, witnesses=(), record=None):
        refuse_private_material(record or {})
        if self.state["closed"]:
            raise CeremonyError("ceremony is closed")
        expected = self.current_step()
        if step != expected:
            raise CeremonyError("ceremony step out of order, expected " + expected)
        distinct = sorted(set(witnesses))
        for witness in distinct:
            require_addressable(witness)
        if step in ("witnesses_present", "generate_on_hardware", "close_ceremony") and len(distinct) < 3:
            raise CeremonyError("this ceremony step needs at least 3 distinct witnesses")
        if step == "record_public_fingerprint":
            fingerprint = (record or {}).get("public_fingerprint")
            self.state["public_fingerprint"] = require_fingerprint(fingerprint, "public fingerprint")
        if step == "generate_on_hardware":
            attestation = (record or {}).get("hardware_attestation")
            if attestation != "GENERATED_ON_BRIAN_HARDWARE":
                raise CeremonyError("generation happens only on Brian hardware, attestation required, no key is generated here")
        self.state["witnesses"] = sorted(set(self.state["witnesses"]) | set(distinct))
        self._append_transcript(step)
        self.state["step_index"] += 1
        if step == "close_ceremony":
            self.state["closed"] = True
        self._persist()
        return {"act": self.act, "algorithm": self.algorithm, "next_step": self.current_step(), "closed": self.state["closed"], "key_source": USER_SUPPLY}

    def verify_transcript(self):
        previous = "0" * 64
        for entry in self.state["transcript"]:
            body = {key: entry[key] for key in entry if key != "hash"}
            if entry["prev_hash"] != previous:
                return False
            if entry["hash"] != hashlib.sha256(canonical(body)).hexdigest():
                return False
            previous = entry["hash"]
        return True


def ceremony_instructions(act, algorithm="ML-DSA-87"):
    require_addressable(act)
    lines = [
        "Key ceremony for Act " + str(act) + ", " + algorithm + ".",
        "Generate the key only on Brian hardware, offline. This tool generates no private key.",
        "Private key, seed and PIN stay on the hardware as USER_SUPPLY and are never typed into this package.",
        "Record only the SHA-256 fingerprint of the public key, with at least 3 witnesses present.",
        "Back up only on hardware media Brian controls, then enrol the public fingerprint.",
        "Endpoint, certificate and key paths remain USER_SUPPLY until Brian supplies them.",
    ]
    return "\n".join(lines) + "\n"
