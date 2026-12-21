import hashlib
import json
import math

ACTS = 255
SOL = 0
SCIENCE = 255
ZERO = 256
UDP_PORT = 50255
SEED_BYTES = 32
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
BTC_SUPPLY_CAP = 21000000
BTC_HALVING_INTERVAL = 210000
BTC_INITIAL_SUBSIDY = 50.0
BTC_TARGET_BLOCK_SECONDS = 600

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
    if act == 0:
        return "Sol"
    if act == ZERO:
        return "Zero"
    raise ValueError("act outside 0..256")

def subsidy_btc(block_height):
    era = block_height // BTC_HALVING_INTERVAL
    if era >= 33:
        return 0.0
    return BTC_INITIAL_SUBSIDY / (2 ** era)

def issued_btc(block_height):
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
    if not values or any(not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x) for x in values):
        raise ValueError("finite amplitudes required")
    return 1.0 - math.sqrt(max(0.0, (16.0 * sum(x * x for x in values) - 1.0) / 15.0))

def q9_score(candidates):
    q = [1.0 / 3.0] * 9
    return {"states": 9, "i16": i16(q), "best": max(candidates), "advisory_only": True}

def eight_laws(order):
    checks = [
        not order.get("harms_earth", False),
        not order.get("harms_plant_life", False),
        bool(order.get("signed", False)),
        not order.get("self_reset", False),
        bool(order.get("information_intact", True)),
        bool(order.get("adaptation_allowed", True)),
        bool(order.get("transparent", True)),
        not order.get("law7_handoff", False),
    ]
    return all(checks), checks

def envelope(act, payload):
    try:
        band_name = band(act)
    except ValueError:
        band_name = "HOLD"
    body = json.dumps(payload, sort_keys=True).encode()
    return {
        "act": act,
        "band": band_name,
        "udp_port": UDP_PORT,
        "signature": "ML-DSA-87 USER_SUPPLY",
        "encryption": "AES-256-GCM",
        "seed_bytes": SEED_BYTES,
        "sha256": hashlib.sha256(body).hexdigest(),
        "replay_protection": True,
    }

def decide(order, quorum_votes):
    laws_ok, checks = eight_laws(order)
    quorum_ok = quorum_votes >= QUORUM_REQUIRED
    act = order.get("act", SCIENCE)
    allowed = laws_ok and quorum_ok and 1 <= act <= ACTS and not order.get("mainnet_funds", False)
    return {
        "decision": "ACT" if allowed else "HOLD",
        "laws": checks,
        "quorum": f"{quorum_votes}-of-{QUORUM_TOTAL}",
        "envelope": envelope(act, order),
        "q9": q9_score([0.1, 0.5, 0.9]),
        "bitcoin": {
            "supply_cap_btc": BTC_SUPPLY_CAP,
            "subsidy_btc": subsidy_btc(840000),
            "issued_at_840000_btc": issued_btc(840000),
            "target_block_seconds": BTC_TARGET_BLOCK_SECONDS,
        },
        "keys": "USER_SUPPLY hardware-born only",
        "funds": "none",
        "mainnet": False,
        "simulation_only": True,
    }

