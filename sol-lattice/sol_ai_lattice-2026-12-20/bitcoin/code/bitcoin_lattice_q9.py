import base64
import binascii
import json
import math
import re
import secrets
import threading
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from cryptography.hazmat.primitives.asymmetric.mldsa import (
    MLDSA87PrivateKey,
    MLDSA87PublicKey,
)
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ACTS = 255
SOL = 0
SCIENCE = 255
ZERO = 256
UDP_PORT = 50255
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
BTC_SUPPLY_CAP = 21000000
BTC_HALVING_INTERVAL = 210000
BTC_INITIAL_SUBSIDY = 50.0
BTC_TARGET_BLOCK_SECONDS = 600
PROTOCOL_VERSION = 1
SIGNATURE_ALGORITHM = "ML-DSA-87"
ENCRYPTION_ALGORITHM = "AES-256-GCM"
SIGNATURE_CONTEXT = b"sol-ai-lattice-envelope-v1"
AES_KEY_BYTES = 32
GCM_NONCE_BYTES = 12
REPLAY_GUARD_MAX_ENTRIES = 100000
MAX_PAYLOAD_BYTES = 1048576
MAX_SIGNATURE_BASE64_CHARS = 12000
_VERIFIED_TOKEN = object()


class ReplayError(ValueError):
    """Raised when an envelope is repeated or the replay guard is full."""


@dataclass(frozen=True, init=False)
class VerifiedEnvelope:
    header: Mapping
    payload: Mapping
    _used: bool
    _use_lock: object

    def __init__(self, header, payload, *, _token=None):
        if _token is not _VERIFIED_TOKEN:
            raise TypeError("VerifiedEnvelope values are created by open_envelope")
        object.__setattr__(self, "header", _freeze(header))
        object.__setattr__(self, "payload", _freeze(payload))
        object.__setattr__(self, "_used", False)
        object.__setattr__(self, "_use_lock", threading.Lock())

    def _consume(self):
        with self._use_lock:
            if self._used:
                raise ReplayError("verified envelope has already been consumed")
            object.__setattr__(self, "_used", True)


class ReplayGuard:
    """Process-local replay tracking; it deliberately never evicts message IDs."""

    def __init__(self, max_entries=REPLAY_GUARD_MAX_ENTRIES):
        if (
            not isinstance(max_entries, int)
            or isinstance(max_entries, bool)
            or max_entries < 1
        ):
            raise ValueError("max_entries must be a positive integer")
        self._max_entries = max_entries
        self._message_ids = set()
        self._lock = threading.Lock()

    def _record(self, message_id):
        with self._lock:
            if message_id in self._message_ids:
                raise ReplayError("envelope has already been accepted")
            if len(self._message_ids) >= self._max_entries:
                raise ReplayError("replay guard is full; refusing new envelopes")
            self._message_ids.add(message_id)


def _canonical_json(value):
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(_freeze(item) for item in value)
    return value


def _aes_key_bytes(key):
    if not isinstance(key, (bytes, bytearray, memoryview)):
        raise TypeError("AES-256-GCM key must be bytes-like")
    key = bytes(key)
    if len(key) != AES_KEY_BYTES:
        raise ValueError("AES-256-GCM requires a 32-byte key")
    return key


def _decode_base64(value, name):
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a base64 string")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"{name} is not valid base64") from exc
    if base64.b64encode(decoded).decode("ascii") != value:
        raise ValueError(f"{name} must use canonical base64")
    return decoded


def _signature_input(header, nonce, ciphertext):
    return _canonical_json(
        {
            "header": header,
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
        }
    )


def wrap(n):
    return n % 256


def band(act):
    if not isinstance(act, int) or isinstance(act, bool):
        raise ValueError("act outside 0..256")
    if 1 <= act <= 15:
        return "Command"
    if 16 <= act <= 95:
        return "Monitoring"
    if 96 <= act <= 165:
        return "Intervention"
    if 166 <= act <= 215:
        return "Restoration"
    if 216 <= act <= 245:
        return "Protection"
    if 246 <= act <= 255:
        return "Science"
    if act == SOL:
        return "Sol"
    if act == ZERO:
        return "Zero"
    raise ValueError("act outside 0..256")


def subsidy_btc(block_height):
    if (
        not isinstance(block_height, int)
        or isinstance(block_height, bool)
        or block_height < 0
    ):
        raise ValueError("block height must be a non-negative integer")
    era = block_height // BTC_HALVING_INTERVAL
    if era >= 33:
        return 0.0
    return BTC_INITIAL_SUBSIDY / (2 ** era)


def issued_btc(block_height):
    if (
        not isinstance(block_height, int)
        or isinstance(block_height, bool)
        or block_height < 0
    ):
        raise ValueError("block height must be a non-negative integer")
    total = 0.0
    remaining = block_height
    era = 0
    while remaining > 0 and era < 33:
        blocks = min(remaining, BTC_HALVING_INTERVAL)
        total += blocks * BTC_INITIAL_SUBSIDY / (2 ** era)
        remaining -= blocks
        era += 1
    return min(total, BTC_SUPPLY_CAP)


def i16(q):
    values = list(q)
    if not values or any(
        not isinstance(x, (int, float))
        or isinstance(x, bool)
        or not math.isfinite(x)
        for x in values
    ):
        raise ValueError("finite amplitudes required")
    return 1.0 - math.sqrt(
        max(0.0, (16.0 * sum(x * x for x in values) - 1.0) / 15.0)
    )


def q9_score(candidates):
    values = list(candidates)
    if not values or any(
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not math.isfinite(value)
        for value in values
    ):
        raise ValueError("finite candidate scores required")
    q = [1.0 / 3.0] * 9
    return {
        "states": 9,
        "i16": i16(q),
        "best": max(values),
        "advisory_only": True,
    }


def eight_laws(order, signature_verified=False):
    if not isinstance(order, Mapping):
        raise TypeError("order must be a mapping")
    checks = [
        order.get("harms_earth", False) is False,
        order.get("harms_plant_life", False) is False,
        signature_verified is True,
        order.get("self_reset", False) is False,
        order.get("information_intact", True) is True,
        order.get("adaptation_allowed", True) is True,
        order.get("transparent", True) is True,
        order.get("law7_handoff", False) is False,
    ]
    return all(checks), checks


def envelope(act, payload, *, encryption_key, signing_key):
    """Encrypt and sign a JSON mapping with caller-supplied AES and ML-DSA keys."""
    if not isinstance(signing_key, MLDSA87PrivateKey):
        raise TypeError("signing_key must be an ML-DSA-87 private key")
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    if "act" in payload and (
        not isinstance(payload["act"], int)
        or isinstance(payload["act"], bool)
        or payload["act"] != act
    ):
        raise ValueError("payload act must match the envelope act")
    band_name = band(act)
    key = _aes_key_bytes(encryption_key)
    plaintext = _canonical_json(dict(payload))
    if len(plaintext) > MAX_PAYLOAD_BYTES:
        raise ValueError("payload exceeds the 1 MiB protocol limit")
    header = {
        "version": PROTOCOL_VERSION,
        "act": act,
        "band": band_name,
        "udp_port": UDP_PORT,
        "signature_algorithm": SIGNATURE_ALGORITHM,
        "encryption_algorithm": ENCRYPTION_ALGORITHM,
        "message_id": secrets.token_hex(16),
    }
    nonce = secrets.token_bytes(GCM_NONCE_BYTES)
    associated_data = _canonical_json(header)
    ciphertext = AESGCM(key).encrypt(
        nonce,
        plaintext,
        associated_data,
    )
    signature = signing_key.sign(
        _signature_input(header, nonce, ciphertext),
        context=SIGNATURE_CONTEXT,
    )
    return {
        "header": header,
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
        "signature": base64.b64encode(signature).decode("ascii"),
    }


def open_envelope(packet, *, encryption_key, verification_key, replay_guard):
    """Verify, decrypt, and reject previously accepted message IDs."""
    if not isinstance(verification_key, MLDSA87PublicKey):
        raise TypeError("verification_key must be an ML-DSA-87 public key")
    if not isinstance(replay_guard, ReplayGuard):
        raise TypeError("replay_guard must be a ReplayGuard")
    key = _aes_key_bytes(encryption_key)
    if not isinstance(packet, Mapping) or set(packet) != {
        "header",
        "nonce",
        "ciphertext",
        "signature",
    }:
        raise ValueError("invalid envelope fields")

    header = packet["header"]
    nonce_encoded = packet["nonce"]
    ciphertext_encoded = packet["ciphertext"]
    signature_encoded = packet["signature"]
    required_header_fields = {
        "version",
        "act",
        "band",
        "udp_port",
        "signature_algorithm",
        "encryption_algorithm",
        "message_id",
    }
    if not isinstance(header, Mapping) or set(header) != required_header_fields:
        raise ValueError("invalid envelope header")
    header = dict(header)
    act = header["act"]
    if not isinstance(act, int) or isinstance(act, bool):
        raise ValueError("envelope act must be an integer")
    if (
        not isinstance(header["version"], int)
        or isinstance(header["version"], bool)
        or header["version"] != PROTOCOL_VERSION
        or not isinstance(header["udp_port"], int)
        or isinstance(header["udp_port"], bool)
        or header["udp_port"] != UDP_PORT
        or header["signature_algorithm"] != SIGNATURE_ALGORITHM
        or header["encryption_algorithm"] != ENCRYPTION_ALGORITHM
        or header["band"] != band(act)
    ):
        raise ValueError("unsupported or inconsistent envelope header")
    message_id = header["message_id"]
    if (
        not isinstance(message_id, str)
        or re.fullmatch(r"[0-9a-f]{32}", message_id) is None
    ):
        raise ValueError("invalid envelope message ID")

    if not isinstance(nonce_encoded, str) or len(nonce_encoded) != 16:
        raise ValueError("AES-GCM nonce must be a base64-encoded 12-byte value")
    if not isinstance(ciphertext_encoded, str) or len(ciphertext_encoded) > (
        (MAX_PAYLOAD_BYTES + 16 + 2) // 3
    ) * 4:
        raise ValueError("ciphertext exceeds the 1 MiB protocol limit")
    if (
        not isinstance(signature_encoded, str)
        or len(signature_encoded) > MAX_SIGNATURE_BASE64_CHARS
    ):
        raise ValueError("signature exceeds the protocol limit")
    nonce = _decode_base64(nonce_encoded, "nonce")
    ciphertext = _decode_base64(ciphertext_encoded, "ciphertext")
    signature = _decode_base64(signature_encoded, "signature")
    if len(nonce) != GCM_NONCE_BYTES:
        raise ValueError("AES-GCM nonce must be 12 bytes")
    verification_key.verify(
        signature,
        _signature_input(header, nonce, ciphertext),
        context=SIGNATURE_CONTEXT,
    )
    plaintext = AESGCM(key).decrypt(
        nonce,
        ciphertext,
        _canonical_json(dict(header)),
    )
    if len(plaintext) > MAX_PAYLOAD_BYTES:
        raise ValueError("decrypted payload exceeds the 1 MiB protocol limit")
    try:
        payload = json.loads(plaintext.decode("utf-8"))
        canonical_payload = _canonical_json(payload)
    except (
        UnicodeDecodeError,
        json.JSONDecodeError,
        TypeError,
        ValueError,
        RecursionError,
    ) as exc:
        raise ValueError("decrypted payload is not canonical UTF-8 JSON") from exc
    if canonical_payload != plaintext:
        raise ValueError("decrypted payload is not canonical JSON")
    if not isinstance(payload, dict):
        raise ValueError("decrypted payload must be a JSON object")
    if "act" in payload and (
        not isinstance(payload["act"], int)
        or isinstance(payload["act"], bool)
        or payload["act"] != header["act"]
    ):
        raise ValueError("payload act does not match the signed header")

    replay_guard._record(message_id)
    return VerifiedEnvelope(header, payload, _token=_VERIFIED_TOKEN)


def decide(verified_order, quorum_votes):
    if not isinstance(verified_order, VerifiedEnvelope):
        raise TypeError("decide requires an envelope returned by open_envelope")
    if (
        not isinstance(quorum_votes, int)
        or isinstance(quorum_votes, bool)
        or not 0 <= quorum_votes <= QUORUM_TOTAL
    ):
        raise ValueError("quorum_votes must be an integer from 0 through 11")
    verified_order._consume()
    order = verified_order.payload
    laws_ok, checks = eight_laws(order, signature_verified=True)
    quorum_ok = quorum_votes >= QUORUM_REQUIRED
    act = verified_order.header["act"]
    act_ok = (
        isinstance(act, int)
        and not isinstance(act, bool)
        and 1 <= act <= ACTS
    )
    allowed = (
        laws_ok
        and quorum_ok
        and act_ok
        and order.get("mainnet_funds", False) is False
    )
    return {
        "decision": "ACT" if allowed else "HOLD",
        "laws": checks,
        "quorum": f"{quorum_votes}-of-{QUORUM_TOTAL}",
        "signature_verified": True,
        "q9": q9_score([0.1, 0.5, 0.9]),
        "bitcoin": {
            "supply_cap_btc": BTC_SUPPLY_CAP,
            "subsidy_btc": subsidy_btc(840000),
            "issued_at_840000_btc": issued_btc(840000),
            "target_block_seconds": BTC_TARGET_BLOCK_SECONDS,
        },
        "keys": "caller-supplied; not stored or provisioned",
        "funds": "none",
        "mainnet": False,
        "simulation_only": True,
    }
