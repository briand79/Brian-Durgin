import math
import random

from proofs import BLOCS
from proofs import FinalDeniedLatch
from proofs import LAW_ORDER
from proofs import Ledger
from proofs import MAX_Q9_INPUT
from proofs import RATE_LIMIT
from proofs import act_decision
from proofs import c9
from proofs import envelope_decision
from proofs import law_gate
from proofs import q9_guard_ok
from proofs import quorum_ok

DEFAULT_COUNTS = {"envelope": 25000, "laws": 15000, "quorum": 20000, "acts": 10000, "q9": 20000, "ledger": 20000, "latch": 10000}
DEFAULT_SEED = 20261218


def valid_quorum_mask(rng):
    pattern = [2, 2, 2, 1] if rng.random() < 0.7 else [2, 2, 2, 2]
    rng.shuffle(pattern)
    mask = 0
    for bloc, take in zip(BLOCS, pattern):
        for voter in rng.sample(bloc, take):
            mask |= 1 << voter
    assert quorum_ok(mask)
    return mask


def low_quorum_mask(rng):
    voters = rng.sample(range(11), rng.randint(0, 6))
    mask = sum(1 << voter for voter in voters)
    assert not quorum_ok(mask)
    return mask


def fuzz_envelope(rng, count):
    valid_accepts = 0
    valid_loopbacks = 0
    fault_rejects = 0
    faults = ("aead", "signature", "expired", "replay", "law0", "law3", "effects_auth", "quorum", "final_denied", "act0", "act_high")
    fault_counts = {fault: 0 for fault in faults}
    for index in range(count):
        critical = rng.random() < 0.8
        envelope = {"aead_ok": True, "signature_ok": True, "now": 1000, "expires_at": 2000, "nonce": "nonce-" + str(index), "seen_nonces": set(), "act": rng.randint(1, 255), "violated": set(), "effects_auth": True, "quorum_mask": valid_quorum_mask(rng) if critical else rng.randint(0, 2047), "critical": critical, "final_denied": False}
        if index % 2 == 0:
            if rng.random() < 0.1:
                envelope["act"] = 256
                envelope["critical"] = True
                envelope["quorum_mask"] = valid_quorum_mask(rng)
                decision, reason = envelope_decision(envelope)
                assert decision == "loopback"
                valid_loopbacks += 1
            else:
                decision, reason = envelope_decision(envelope)
                assert decision == "accept"
                valid_accepts += 1
        else:
            fault = rng.choice(faults)
            fault_counts[fault] += 1
            envelope["critical"] = True
            envelope["quorum_mask"] = valid_quorum_mask(rng)
            if fault == "aead":
                envelope["aead_ok"] = False
            elif fault == "signature":
                envelope["signature_ok"] = False
            elif fault == "expired":
                envelope["expires_at"] = 999
            elif fault == "replay":
                envelope["seen_nonces"] = {envelope["nonce"]}
            elif fault == "law0":
                envelope["violated"] = {0, 3}
            elif fault == "law3":
                envelope["violated"] = {3}
            elif fault == "effects_auth":
                envelope["effects_auth"] = False
            elif fault == "quorum":
                envelope["quorum_mask"] = low_quorum_mask(rng)
            elif fault == "final_denied":
                envelope["final_denied"] = True
            elif fault == "act0":
                envelope["act"] = 0
            elif fault == "act_high":
                envelope["act"] = rng.randint(257, 1100)
            decision, reason = envelope_decision(envelope)
            assert decision == "reject"
            fault_rejects += 1
    return {"cases": count, "valid_accepts": valid_accepts, "valid_loopbacks": valid_loopbacks, "fault_rejects": fault_rejects, "fault_counts": fault_counts}


def fuzz_laws(rng, count):
    accepted = 0
    denied = 0
    law3_cases = 0
    for index in range(count):
        if index % 10 == 0:
            violated = set()
            effects_auth = True
        else:
            violated = {law for law in range(9) if rng.random() < 0.3}
            effects_auth = rng.random() < 0.8
        allowed, blocker, reason = law_gate(violated, effects_auth)
        if not effects_auth:
            assert not allowed and blocker is None
            denied += 1
            continue
        expected = None
        for law in LAW_ORDER:
            if law in violated:
                expected = law
                break
        assert blocker == expected
        assert allowed == (expected is None)
        if allowed:
            assert not violated
            accepted += 1
        else:
            denied += 1
        if 3 in violated and violated.intersection((0, 1, 2)):
            law3_cases += 1
            assert blocker in (0, 1, 2)
        if blocker == 3:
            assert violated == {3}
    return {"cases": count, "accepted": accepted, "denied": denied, "law3_never_overrides_012_cases": law3_cases}


def fuzz_quorum(rng, count):
    passed = 0
    failed = 0
    constructed_valid = 0
    for index in range(count):
        if index % 4 == 0:
            mask = valid_quorum_mask(rng)
            constructed_valid += 1
            assert quorum_ok(mask)
            passed += 1
            continue
        mask = rng.randint(0, 2047)
        per_bloc = tuple(sum(1 for voter in bloc if mask >> voter & 1) for bloc in BLOCS)
        total = sum(per_bloc)
        span = sum(1 for value in per_bloc if value > 0)
        expected = total >= 7 and all(value <= 3 for value in per_bloc) and span >= 3
        assert quorum_ok(mask) == expected
        if total < 7:
            assert not quorum_ok(mask)
        if any(value > 3 for value in per_bloc):
            assert not quorum_ok(mask)
        if span < 3:
            assert not quorum_ok(mask)
        if expected:
            passed += 1
        else:
            failed += 1
    return {"cases": count, "passed": passed, "failed": failed, "constructed_valid": constructed_valid}


def fuzz_acts(rng, count):
    accepted = 0
    loopbacks = 0
    rejected = 0
    for index in range(count):
        if index % 5 == 0:
            act = rng.choice((0, 256, 257, -1, 1100))
        elif index % 5 == 1:
            act = rng.randint(1, 255)
        else:
            act = rng.randint(-100, 1200)
        decision = act_decision(act)
        if 1 <= act <= 255:
            assert decision == "accept"
            accepted += 1
        elif act == 256:
            assert decision == "loopback"
            loopbacks += 1
        else:
            assert decision == "reject"
            rejected += 1
    return {"cases": count, "accepted": accepted, "loopbacks": loopbacks, "rejected": rejected}


def fuzz_q9(rng, count):
    valid = 0
    guard_rejects = 0
    bad_values = (None, True, "1", float("nan"), float("inf"), float("-inf"), MAX_Q9_INPUT + 1, -MAX_Q9_INPUT - 1)
    for index in range(count):
        if index % 10 == 9:
            bad = rng.choice(bad_values)
            pair = (bad, 0) if rng.random() < 0.5 else (0, bad)
            assert not q9_guard_ok(pair[0], pair[1])
            try:
                c9(pair[0], pair[1])
            except ValueError:
                guard_rejects += 1
            else:
                raise AssertionError("q9 guard accepted bad input")
            continue
        if rng.random() < 0.5:
            j9 = rng.randint(-1000000, 1000000)
            i9 = rng.randint(-1000000, 1000000)
        else:
            j9 = rng.uniform(-1000000, 1000000)
            i9 = rng.uniform(-1000000, 1000000)
        assert q9_guard_ok(j9, i9)
        value = c9(j9, i9)
        expected = (2.0 / 9.0) * j9 - i9
        assert math.isfinite(value)
        assert abs(value - expected) <= 1e-6 + 1e-12 * abs(expected)
        assert abs(c9(j9 + 9, i9) - value - 2.0) <= 1e-6
        assert abs(c9(j9, i9 + 1) - value + 1.0) <= 1e-6
        valid += 1
    return {"cases": count, "valid": valid, "guard_rejects": guard_rejects}


def fuzz_ledger(rng, count):
    operations = 0
    accepted = 0
    rejected = 0
    unsigned_rejected = 0
    replay_rejected = 0
    rate_rejected = 0
    for case in range(count):
        ledger = Ledger()
        steps = rng.randint(1, 12)
        for step in range(steps):
            actor = rng.choice(("alice", "bob", "carol"))
            nonce = "n" + str(rng.randint(0, 5))
            payload = "p" + str(rng.randint(0, 1000000))
            signed = rng.random() < 0.8
            window = rng.randint(0, 1)
            before = ledger.snapshot()
            before_seen = set(ledger.seen)
            before_rate = dict(ledger.rate)
            expected = signed and (actor, nonce) not in before_seen and before_rate.get((actor, window), 0) < RATE_LIMIT
            result, reason = ledger.append(actor, nonce, payload, signed, window)
            operations += 1
            assert result == expected
            assert ledger.verify()
            assert len(ledger.entries) == len(ledger.seen)
            assert sum(ledger.rate.values()) == len(ledger.entries)
            assert all(value <= RATE_LIMIT for value in ledger.rate.values())
            if result:
                accepted += 1
                assert signed
            else:
                rejected += 1
                assert ledger.snapshot() == before
                if reason == "unsigned":
                    unsigned_rejected += 1
                    assert not signed
                elif reason == "replay":
                    replay_rejected += 1
                    assert (actor, nonce) in before_seen
                elif reason == "rate_limited":
                    rate_rejected += 1
                    assert before_rate.get((actor, window), 0) >= RATE_LIMIT
                else:
                    raise AssertionError(reason)
    return {"cases": count, "operations": operations, "accepted": accepted, "rejected": rejected, "unsigned_rejected": unsigned_rejected, "replay_rejected": replay_rejected, "rate_limited_rejected": rate_rejected}


def fuzz_latch(rng, count):
    transitions = 0
    trips = 0
    clears = 0
    held_latched = 0
    for case in range(count):
        latch = FinalDeniedLatch()
        steps = rng.randint(1, 20)
        for step in range(steps):
            before = latch.latched
            action = rng.choice(("trip", "clear", "hold"))
            mask = valid_quorum_mask(rng) if rng.random() < 0.3 else rng.randint(0, 2047)
            test_passed = rng.random() < 0.5
            congress_auth = rng.random() < 0.5
            transitions += 1
            if action == "trip":
                latch.trip()
                trips += 1
                assert latch.latched
            elif action == "hold":
                latch.hold()
                assert latch.latched == before
            else:
                cleared = latch.clear(mask, test_passed, congress_auth)
                expected_clear = before and quorum_ok(mask) and test_passed and congress_auth
                if before:
                    assert cleared == expected_clear
                if cleared and before:
                    clears += 1
                    assert quorum_ok(mask) and test_passed and congress_auth
            if before and not latch.latched:
                assert action == "clear" and quorum_ok(mask) and test_passed and congress_auth
            if before and latch.latched:
                held_latched += 1
    return {"cases": count, "transitions": transitions, "trips": trips, "qualifying_clears": clears, "held_latched_transitions": held_latched}


def run_fuzz(seed=DEFAULT_SEED, counts=None):
    merged = dict(DEFAULT_COUNTS)
    if counts is not None:
        merged.update(counts)
    rng = random.Random(seed)
    sections = {"envelope": fuzz_envelope(rng, merged["envelope"]), "laws": fuzz_laws(rng, merged["laws"]), "quorum": fuzz_quorum(rng, merged["quorum"]), "acts": fuzz_acts(rng, merged["acts"]), "q9": fuzz_q9(rng, merged["q9"]), "ledger": fuzz_ledger(rng, merged["ledger"]), "latch": fuzz_latch(rng, merged["latch"])}
    total = sum(merged.values())
    assert total == sum(section["cases"] for section in sections.values())
    return {"seed": seed, "total_cases": total, "counts": merged, "sections": sections}
