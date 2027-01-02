import hashlib
import itertools
import math
from fractions import Fraction

LAW_ORDER = (0, 1, 2, 4, 5, 6, 7, 8, 3)
LAWS = (0, 1, 2, 3, 4, 5, 6, 7, 8)
BLOCS = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10))
QUORUM_THRESHOLD = 7
PER_BLOC_CAP = 3
MIN_SPAN = 3
VOTER_COUNT = 11
RATE_LIMIT = 3
MAX_Q9_INPUT = 10 ** 12
GENESIS_HASH = hashlib.sha256(b"plane-omega-prime-genesis").hexdigest()
EXAMPLE_VALID_QUORUM_MASK = sum(1 << i for i in (0, 1, 3, 4, 6, 7, 9))


def is_int(value):
    return type(value) is int


def quorum_per_bloc(mask):
    return tuple(sum(1 for i in bloc if mask >> i & 1) for bloc in BLOCS)


def quorum_ok(mask):
    if not is_int(mask) or mask < 0 or mask >= 1 << VOTER_COUNT:
        return False
    per_bloc = quorum_per_bloc(mask)
    total = sum(per_bloc)
    span = sum(1 for count in per_bloc if count > 0)
    return total >= QUORUM_THRESHOLD and all(count <= PER_BLOC_CAP for count in per_bloc) and span >= MIN_SPAN


def quorum_ok_votes(votes):
    if type(votes) not in (tuple, list) or len(votes) != VOTER_COUNT:
        return False
    if any(type(vote) is not bool for vote in votes):
        return False
    mask = sum(1 << i for i, vote in enumerate(votes) if vote)
    return quorum_ok(mask)


def act_decision(act):
    if not is_int(act):
        return "reject"
    if 1 <= act <= 255:
        return "accept"
    if act == 256:
        return "loopback"
    return "reject"


def normalize_violated(violated):
    if type(violated) is dict:
        if any(type(value) is not bool for value in violated.values()):
            return None
        result = {law for law, flag in violated.items() if flag}
    elif type(violated) in (set, frozenset, tuple, list):
        result = set(violated)
    else:
        return None
    if any(not is_int(law) or law not in LAWS for law in result):
        return None
    return result


def law_gate(violated, effects_auth):
    if effects_auth is not True:
        return (False, None, "effects_auth_required")
    normalized = normalize_violated(violated)
    if normalized is None:
        return (False, None, "invalid_effects")
    for law in LAW_ORDER:
        if law in normalized:
            return (False, law, "law_violation")
    return (True, None, "accept")


def latch_transition(latched, action, quorum_valid, test_passed, congress_auth):
    if latched is not True and latched is not False:
        return True
    if action == "trip":
        return True
    if action == "hold":
        return latched
    if action == "clear":
        if latched and quorum_valid is True and test_passed is True and congress_auth is True:
            return False
        return latched
    return True


class FinalDeniedLatch:
    def __init__(self):
        self.latched = False

    def trip(self):
        self.latched = latch_transition(self.latched, "trip", False, False, False)
        return self.latched

    def hold(self):
        self.latched = latch_transition(self.latched, "hold", False, False, False)
        return self.latched

    def clear(self, quorum_mask, test_passed, congress_auth):
        self.latched = latch_transition(self.latched, "clear", quorum_ok(quorum_mask), test_passed, congress_auth)
        return not self.latched


def q9_guard_ok(j9, i9):
    for value in (j9, i9):
        if type(value) is bool or type(value) not in (int, float, Fraction):
            return False
        if type(value) is float and not math.isfinite(value):
            return False
        if abs(value) > MAX_Q9_INPUT:
            return False
    return True


def c9(j9, i9):
    if not q9_guard_ok(j9, i9):
        raise ValueError("q9_guard")
    return (2.0 / 9.0) * float(j9) - float(i9)


def c9_exact(j9, i9):
    if type(j9) not in (int, Fraction) or type(i9) not in (int, Fraction):
        raise ValueError("q9_guard")
    if not q9_guard_ok(j9, i9):
        raise ValueError("q9_guard")
    return Fraction(2, 9) * Fraction(j9) - Fraction(i9)


def entry_hash(prev_hash, seq, actor, nonce, payload, window):
    material = "|".join((prev_hash, str(seq), actor, nonce, payload, str(window)))
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


class Ledger:
    def __init__(self):
        self.entries = []
        self.seen = set()
        self.rate = {}

    def snapshot(self):
        return (tuple(entry["entry_hash"] for entry in self.entries), frozenset(self.seen), tuple(sorted(self.rate.items())))

    def append(self, actor, nonce, payload, signed, window=0):
        if type(actor) is not str or not actor or type(nonce) is not str or not nonce:
            return (False, "invalid")
        if type(payload) is not str or not payload or not is_int(window) or window < 0:
            return (False, "invalid")
        if signed is not True:
            return (False, "unsigned")
        if (actor, nonce) in self.seen:
            return (False, "replay")
        if self.rate.get((actor, window), 0) >= RATE_LIMIT:
            return (False, "rate_limited")
        seq = len(self.entries)
        prev_hash = self.entries[-1]["entry_hash"] if self.entries else GENESIS_HASH
        digest = entry_hash(prev_hash, seq, actor, nonce, payload, window)
        self.entries.append({"seq": seq, "actor": actor, "nonce": nonce, "payload": payload, "window": window, "prev_hash": prev_hash, "entry_hash": digest})
        self.seen.add((actor, nonce))
        self.rate[(actor, window)] = self.rate.get((actor, window), 0) + 1
        return (True, "accepted")

    def verify(self):
        return verify_entries(self.entries)


def verify_entries(entries):
    if type(entries) not in (list, tuple):
        return False
    prev_hash = GENESIS_HASH
    seen = set()
    rate = {}
    for seq, entry in enumerate(entries):
        if type(entry) is not dict:
            return False
        try:
            actor = entry["actor"]
            nonce = entry["nonce"]
            payload = entry["payload"]
            window = entry["window"]
            stored_prev = entry["prev_hash"]
            stored_hash = entry["entry_hash"]
            stored_seq = entry["seq"]
        except KeyError:
            return False
        if stored_seq != seq or stored_prev != prev_hash:
            return False
        if type(actor) is not str or not actor or type(nonce) is not str or not nonce:
            return False
        if type(payload) is not str or not payload or not is_int(window) or window < 0:
            return False
        if (actor, nonce) in seen:
            return False
        if rate.get((actor, window), 0) >= RATE_LIMIT:
            return False
        if stored_hash != entry_hash(prev_hash, seq, actor, nonce, payload, window):
            return False
        seen.add((actor, nonce))
        rate[(actor, window)] = rate.get((actor, window), 0) + 1
        prev_hash = stored_hash
    return True


def envelope_decision(envelope):
    if type(envelope) is not dict:
        return ("reject", "invalid_envelope")
    if envelope.get("final_denied", False) is True:
        return ("reject", "final_denied")
    if envelope.get("final_denied", False) is not False:
        return ("reject", "invalid_final_denied")
    if envelope.get("aead_ok") is not True:
        return ("reject", "aead_required")
    if envelope.get("signature_ok") is not True:
        return ("reject", "signature_required")
    now = envelope.get("now")
    expires_at = envelope.get("expires_at")
    if not is_int(now) or not is_int(expires_at) or now > expires_at:
        return ("reject", "expired")
    nonce = envelope.get("nonce")
    seen_nonces = envelope.get("seen_nonces", set())
    if type(seen_nonces) not in (set, frozenset, tuple, list):
        return ("reject", "invalid_seen_nonces")
    if type(nonce) is not str or not nonce or nonce in seen_nonces:
        return ("reject", "replay")
    act = envelope.get("act")
    if act_decision(act) == "reject":
        return ("reject", "act_rejected")
    allowed, blocker, reason = law_gate(envelope.get("violated", set()), envelope.get("effects_auth"))
    if not allowed:
        return ("reject", reason)
    critical = envelope.get("critical", True)
    if critical is not True and critical is not False:
        return ("reject", "invalid_critical")
    if critical and not quorum_ok(envelope.get("quorum_mask")):
        return ("reject", "quorum")
    if act == 256:
        return ("loopback", "loopback")
    return ("accept", "accept")


def check_quorum():
    passed = 0
    distribution = {}
    for mask in range(1 << VOTER_COUNT):
        per_bloc = quorum_per_bloc(mask)
        total = sum(per_bloc)
        span = sum(1 for count in per_bloc if count > 0)
        expected = total >= QUORUM_THRESHOLD and all(count <= PER_BLOC_CAP for count in per_bloc) and span >= MIN_SPAN
        assert quorum_ok(mask) == expected
        votes = tuple(bool(mask >> i & 1) for i in range(VOTER_COUNT))
        assert quorum_ok_votes(votes) == expected
        if expected:
            passed += 1
            distribution[str(total)] = distribution.get(str(total), 0) + 1
            assert 7 <= total <= VOTER_COUNT
            assert all(count <= PER_BLOC_CAP for count in per_bloc)
            assert span >= MIN_SPAN
        if total < QUORUM_THRESHOLD:
            assert not quorum_ok(mask)
        if any(count > PER_BLOC_CAP for count in per_bloc):
            assert not quorum_ok(mask)
        if span < MIN_SPAN:
            assert not quorum_ok(mask)
    assert passed == 562
    assert distribution == {"7": 330, "8": 165, "9": 55, "10": 11, "11": 1}
    invalid = (-1, 2048, None, "7", True, 1.5, [], {})
    for mask in invalid:
        assert not quorum_ok(mask)
    return {"checked": 4096 + len(invalid), "masks_checked": 2048, "votes_equivalence_checked": 2048, "invalid_checked": len(invalid), "passed": passed, "failed": 2048 - passed, "distribution_by_size": distribution, "blocs": [list(bloc) for bloc in BLOCS], "threshold": QUORUM_THRESHOLD, "per_bloc_cap": PER_BLOC_CAP, "min_span": MIN_SPAN}


def check_laws():
    checked = 0
    accepted = 0
    auth_denied = 0
    law3_override_cases = 0
    law3_blocks = 0
    for bits in range(1 << len(LAWS)):
        violated = {law for law in LAWS if bits >> law & 1}
        for effects_auth in (False, True):
            checked += 1
            allowed, blocker, reason = law_gate(violated, effects_auth)
            if not effects_auth:
                auth_denied += 1
                assert not allowed and blocker is None and reason == "effects_auth_required"
                continue
            expected_blocker = None
            for law in LAW_ORDER:
                if law in violated:
                    expected_blocker = law
                    break
            assert blocker == expected_blocker
            assert allowed == (expected_blocker is None)
            if allowed:
                accepted += 1
                assert not violated
            if 3 in violated and violated.intersection((0, 1, 2)):
                law3_override_cases += 1
                assert blocker in (0, 1, 2)
            if blocker == 3:
                law3_blocks += 1
                assert violated == {3}
    assert checked == 1024
    assert accepted == 1
    assert auth_denied == 512
    assert law3_blocks == 1
    assert law3_override_cases == 224
    return {"checked": checked, "effects_combinations": 512, "accepted": accepted, "effects_auth_denied": auth_denied, "law_order": list(LAW_ORDER), "law3_never_overrides_012_cases": law3_override_cases, "law3_blocks_only_when_sole_violation": law3_blocks}


def check_acts():
    checked = 0
    accepted = 0
    loopback = 0
    rejected = 0
    for act in range(-10, 1101):
        checked += 1
        decision = act_decision(act)
        if 1 <= act <= 255:
            assert decision == "accept"
            accepted += 1
        elif act == 256:
            assert decision == "loopback"
            loopback += 1
        else:
            assert decision == "reject"
            rejected += 1
    invalid = (None, "1", 1.0, True, False, [], {}, (1,))
    for act in invalid:
        assert act_decision(act) == "reject"
    assert checked == 1111
    assert accepted == 255 and loopback == 1 and rejected == 855
    return {"checked": checked + len(invalid), "range_checked": checked, "range_min": -10, "range_max": 1100, "accepted": accepted, "loopback": loopback, "rejected": rejected, "invalid_checked": len(invalid)}


def check_latch():
    checked = 0
    abstract_clears = 0
    for latched in (False, True):
        for action in ("trip", "hold", "clear"):
            for quorum_valid in (False, True):
                for test_passed in (False, True):
                    for congress_auth in (False, True):
                        checked += 1
                        result = latch_transition(latched, action, quorum_valid, test_passed, congress_auth)
                        if action == "trip":
                            assert result is True
                        elif action == "hold":
                            assert result == latched
                        elif latched and quorum_valid and test_passed and congress_auth:
                            assert result is False
                            abstract_clears += 1
                        else:
                            assert result == latched
                        if latched and result is False:
                            assert action == "clear" and quorum_valid and test_passed and congress_auth
    assert checked == 48
    assert abstract_clears == 1
    clear_checked = 0
    clears = 0
    for mask in range(1 << VOTER_COUNT):
        for test_passed in (False, True):
            for congress_auth in (False, True):
                clear_checked += 1
                latch = FinalDeniedLatch()
                latch.trip()
                cleared = latch.clear(mask, test_passed, congress_auth)
                expected = quorum_ok(mask) and test_passed and congress_auth
                assert cleared == expected
                assert latch.latched == (not expected)
                if cleared:
                    clears += 1
    assert clear_checked == 8192
    assert clears == 562
    return {"checked": checked + clear_checked, "abstract_transitions": checked, "abstract_qualifying_clears": abstract_clears, "clear_attempts_checked": clear_checked, "qualifying_clears": clears}


def check_ledger():
    ops = (
        ("alice", "n1", "p1", True, 0),
        ("alice", "n2", "p2", True, 0),
        ("alice", "n3", "p3", True, 0),
        ("alice", "n4", "p4", True, 0),
        ("alice", "n5", "p5", False, 0),
        ("bob", "n1", "p6", True, 0),
        ("alice", "n1", "p7", True, 1),
    )
    sequences = 0
    steps = 0
    accepted = 0
    rejected = 0
    unsigned_rejected = 0
    replay_rejected = 0
    rate_rejected = 0
    for length in range(0, 6):
        for sequence in itertools.product(range(len(ops)), repeat=length):
            sequences += 1
            ledger = Ledger()
            assert ledger.verify()
            for op_index in sequence:
                actor, nonce, payload, signed, window = ops[op_index]
                before = ledger.snapshot()
                before_seen = set(ledger.seen)
                before_rate = dict(ledger.rate)
                expected = signed is True and (actor, nonce) not in before_seen and before_rate.get((actor, window), 0) < RATE_LIMIT
                result, reason = ledger.append(actor, nonce, payload, signed, window)
                steps += 1
                assert result == expected
                assert ledger.verify()
                assert len(ledger.entries) == len(ledger.seen)
                assert sum(ledger.rate.values()) == len(ledger.entries)
                assert all(count <= RATE_LIMIT for count in ledger.rate.values())
                if result:
                    accepted += 1
                    assert reason == "accepted"
                    assert ledger.entries[-1]["seq"] == len(ledger.entries) - 1
                else:
                    rejected += 1
                    assert ledger.snapshot() == before
                    if reason == "unsigned":
                        unsigned_rejected += 1
                        assert signed is not True
                    elif reason == "replay":
                        replay_rejected += 1
                        assert (actor, nonce) in before_seen
                    elif reason == "rate_limited":
                        rate_rejected += 1
                        assert before_rate.get((actor, window), 0) >= RATE_LIMIT
                    else:
                        raise AssertionError(reason)
    assert sequences == 19608
    assert unsigned_rejected > 0 and replay_rejected > 0 and rate_rejected > 0
    tamper_ledger = Ledger()
    for actor, nonce, payload, signed, window in (("alice", "a1", "x1", True, 0), ("alice", "a2", "x2", True, 0), ("bob", "b1", "x3", True, 0), ("alice", "a3", "x4", True, 1)):
        result, reason = tamper_ledger.append(actor, nonce, payload, signed, window)
        assert result
    assert tamper_ledger.verify()
    tamper_checked = 0
    for index in range(len(tamper_ledger.entries)):
        for field in ("seq", "actor", "nonce", "payload", "window", "prev_hash", "entry_hash"):
            copied = [dict(entry) for entry in tamper_ledger.entries]
            if field in ("seq", "window"):
                copied[index][field] = copied[index][field] + 1
            elif field in ("prev_hash", "entry_hash"):
                first = copied[index][field][0]
                copied[index][field] = ("0" if first != "0" else "1") + copied[index][field][1:]
            else:
                copied[index][field] = copied[index][field] + "x"
            tamper_checked += 1
            assert not verify_entries(copied)
    assert tamper_checked == 28
    assert verify_entries([])
    return {"checked": steps + tamper_checked, "sequences_checked": sequences, "steps_checked": steps, "accepted_steps": accepted, "rejected_steps": rejected, "unsigned_rejected": unsigned_rejected, "replay_rejected": replay_rejected, "rate_limited_rejected": rate_rejected, "tamper_cases_checked": tamper_checked, "rate_limit_per_actor_window": RATE_LIMIT}


def check_envelope():
    checked = 0
    accepted = 0
    loopbacks = 0
    rejected = 0
    valid_mask = EXAMPLE_VALID_QUORUM_MASK
    invalid_mask = sum(1 << i for i in (0, 1, 3))
    assert quorum_ok(valid_mask)
    assert not quorum_ok(invalid_mask)
    for aead_ok, signature_ok in itertools.product((False, True), repeat=2):
        for expired in (False, True):
            for replay in (False, True):
                for effects_auth in (False, True):
                    for law_violated in (False, True):
                        for quorum_valid in (False, True):
                            for final_denied in (False, True):
                                for critical in (False, True):
                                    for act in (0, 1, 255, 256, 257):
                                        checked += 1
                                        envelope = {"aead_ok": aead_ok, "signature_ok": signature_ok, "now": 100, "expires_at": 99 if expired else 200, "nonce": "n1", "seen_nonces": {"n1"} if replay else set(), "act": act, "violated": {0} if law_violated else set(), "effects_auth": effects_auth, "quorum_mask": valid_mask if quorum_valid else invalid_mask, "critical": critical, "final_denied": final_denied}
                                        decision, reason = envelope_decision(envelope)
                                        all_good = aead_ok and signature_ok and not expired and not replay and effects_auth and not law_violated and (not critical or quorum_valid) and not final_denied
                                        if all_good and act in (1, 255):
                                            assert decision == "accept"
                                            accepted += 1
                                        elif all_good and act == 256:
                                            assert decision == "loopback"
                                            loopbacks += 1
                                        else:
                                            assert decision == "reject"
                                            rejected += 1
    assert checked == 2560
    return {"checked": checked, "accepted": accepted, "loopbacks": loopbacks, "rejected": rejected}


def check_q9():
    grid_checked = 0
    monotonic_checked = 0
    for j9 in range(-45, 46):
        for i9 in range(-45, 46):
            grid_checked += 1
            exact = c9_exact(j9, i9)
            assert exact == Fraction(2 * j9, 9) - i9
            assert abs(c9(j9, i9) - float(exact)) < 1e-12
            assert q9_guard_ok(j9, i9)
            if j9 < 45:
                assert c9_exact(j9 + 1, i9) - exact == Fraction(2, 9)
                monotonic_checked += 1
            if i9 < 45:
                assert c9_exact(j9, i9 + 1) - exact == Fraction(-1, 1)
                monotonic_checked += 1
    linearity_checked = 0
    values = tuple(range(-30, 31, 15))
    for a in values:
        for b in values:
            for c in values:
                for d in values:
                    linearity_checked += 1
                    assert c9_exact(a + b, c + d) == c9_exact(a, c) + c9_exact(b, d)
    assert c9_exact(9, 0) == Fraction(2, 1)
    assert c9_exact(0, 1) == Fraction(-1, 1)
    assert c9_exact(0, 0) == Fraction(0, 1)
    bad_values = (None, True, False, "1", float("nan"), float("inf"), float("-inf"), MAX_Q9_INPUT + 1, -MAX_Q9_INPUT - 1, [], {})
    guard_checked = 0
    for bad in bad_values:
        for pair in ((bad, 0), (0, bad)):
            guard_checked += 1
            assert not q9_guard_ok(pair[0], pair[1])
            try:
                c9(pair[0], pair[1])
            except ValueError:
                pass
            else:
                raise AssertionError("q9 guard accepted bad input")
    assert q9_guard_ok(MAX_Q9_INPUT, -MAX_Q9_INPUT)
    assert q9_guard_ok(-MAX_Q9_INPUT, MAX_Q9_INPUT)
    return {"checked": grid_checked + monotonic_checked + linearity_checked + guard_checked, "grid_checked": grid_checked, "monotonic_checked": monotonic_checked, "linearity_checked": linearity_checked, "guard_rejections_checked": guard_checked, "formula": "C9=(2/9)J9-I9", "max_abs_input": MAX_Q9_INPUT}


def run_all_proofs():
    sections = {"quorum": check_quorum(), "laws": check_laws(), "acts": check_acts(), "latch": check_latch(), "ledger": check_ledger(), "envelope": check_envelope(), "q9": check_q9()}
    total = sum(section["checked"] for section in sections.values())
    return {"sections": sections, "total_checked": total}
