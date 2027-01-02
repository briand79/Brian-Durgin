import ast
import hashlib
import itertools
import json
import math
import sys
from dataclasses import replace
from pathlib import Path

from plane_omega_sim import (
    BANDS,
    LAW_ORDER,
    EnvelopeFactory,
    EnvelopeVerifier,
    Galactus,
    HashLedger,
    Lattice,
    LawsGate,
    PlaneBaseOmega,
    QuantumNine,
    Quorum,
    Simulator,
    law1_allowed,
    run_order,
)

KEY = b"simulation-only-key-for-plane-omega-prime-2026"
NOW = 1000000
VALID_VOTES = (1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0)
SIX_VOTES = (1, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0)
NO_EFFECTS = (False,) * 9
UNIFORM_Q9 = tuple(1.0 / 3.0 for _ in range(9))
UPDATE_HASH = hashlib.sha256(b"plane-base-omega-update-simulation").hexdigest()


class Recorder:
    def __init__(self):
        self.cases = []
        self.failures = []
        self.seen_ids = set()
        self.duplicates = 0

    def add(self, case_id, category, expected_allowed, actual_allowed, reason=""):
        if case_id in self.seen_ids:
            self.duplicates += 1
            self.failures.append(
                {"case_id": case_id, "category": category, "detail": "duplicate_case_id"}
            )
            return
        self.seen_ids.add(case_id)
        passed = bool(expected_allowed) == bool(actual_allowed)
        case = {
            "case_id": case_id,
            "category": category,
            "expected_allowed": bool(expected_allowed),
            "actual_allowed": bool(actual_allowed),
            "passed": passed,
            "reason": str(reason),
        }
        self.cases.append(case)
        if not passed:
            self.failures.append(case)

    def check(self, case_id, category, passed, reason=""):
        self.add(case_id, category, True, bool(passed), reason)


def make_sim(**kwargs):
    return Simulator(KEY, **kwargs)


def make_envelope(sim, suffix, act=50, critical=False, payload=None, issued_at=NOW, ttl_seconds=300):
    envelope, decision = sim.create_envelope(
        f"order-{suffix}",
        act,
        payload if payload is not None else f"simulation order {suffix}",
        issued_at,
        ttl_seconds,
        f"nonce-{suffix}-valid",
        "operator-1",
        critical,
    )
    if envelope is None:
        raise RuntimeError(decision.reason)
    return envelope


def expected_quorum(votes):
    blocs = (sum(votes[0:3]), sum(votes[3:6]), sum(votes[6:9]), sum(votes[9:11]))
    span = sum(1 for bloc in blocs if bloc > 0)
    return sum(votes) >= 7 and span >= 3 and all(bloc <= 3 for bloc in blocs)


def clean_code_cases(recorder):
    here = Path(__file__).resolve().parent
    names = ("plane_omega_sim.py", "run_simulator.py", "test_simulator.py")
    allowed_imports = {
        "ast",
        "dataclasses",
        "hashlib",
        "hmac",
        "itertools",
        "json",
        "math",
        "pathlib",
        "sys",
        "unittest",
        "plane_omega_sim",
    }
    for name in names:
        text = (here / name).read_text(encoding="utf-8")
        recorder.check(f"clean-no-hashtag-{name}", "clean_code", chr(35) not in text)
        recorder.check(f"clean-no-dollar-{name}", "clean_code", chr(36) not in text)
        tree = ast.parse(text)
        docstrings = []
        imports = set()
        print_calls = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.body and isinstance(node.body[0], ast.Expr):
                    if isinstance(node.body[0].value, ast.Constant):
                        if isinstance(node.body[0].value.value, str):
                            docstrings.append(node.__class__.__name__)
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".")[0])
            if isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module.split(".")[0])
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id == "print":
                    print_calls.append(node.lineno)
        recorder.check(f"clean-no-docstrings-{name}", "clean_code", not docstrings)
        recorder.check(
            f"clean-stdlib-imports-{name}",
            "clean_code",
            imports.issubset(allowed_imports),
            ",".join(sorted(imports)),
        )
        if name == "plane_omega_sim.py":
            recorder.check("clean-library-no-print", "clean_code", not print_calls)


def lattice_cases(recorder):
    lattice = Lattice()
    for act in range(1, 256):
        address = lattice.address_for_act(act)
        recorder.add(
            f"lattice-address-roundtrip-{act}",
            "lattice_positive",
            True,
            address is not None and lattice.act_for_address(address) == act,
            str(address),
        )
    recorder.add(
        "lattice-loopback-256",
        "lattice_positive",
        True,
        lattice.address_for_act(256) == "127.0.0.1"
        and lattice.act_for_address("127.0.0.1") == 256,
    )
    boundaries = (
        (1, "Command"),
        (15, "Command"),
        (16, "Monitoring"),
        (95, "Monitoring"),
        (96, "Intervention"),
        (165, "Intervention"),
        (166, "Restoration"),
        (215, "Restoration"),
        (216, "Protection"),
        (245, "Protection"),
        (246, "Science"),
        (255, "Science"),
    )
    for act, band in boundaries:
        recorder.add(
            f"lattice-band-{act}",
            "lattice_positive",
            True,
            lattice.band_for_act(act) == band,
            str(lattice.band_for_act(act)),
        )
    recorder.add(
        "lattice-law8-route",
        "lattice_positive",
        True,
        lattice.validate_law8_route((8, 255, 256, 0)).allowed,
    )
    for act in range(-200, 601):
        if 1 <= act <= 256:
            continue
        recorder.add(
            f"lattice-invalid-address-act-{act}",
            "lattice_negative",
            False,
            lattice.address_for_act(act) is not None,
        )
    for act in list(range(-50, 1)) + list(range(256, 351)):
        recorder.add(
            f"lattice-invalid-band-act-{act}",
            "lattice_negative",
            False,
            lattice.band_for_act(act) is not None,
        )
    bad_types = [None, True, False, 1.0, "1", [], {}, (1,), 50.5]
    for index, value in enumerate(bad_types):
        recorder.add(
            f"lattice-act-type-{index}",
            "lattice_negative",
            False,
            lattice.address_for_act(value) is not None
            or lattice.band_for_act(value) is not None,
        )
    bad_addresses = []
    bad_addresses.extend(f"10.99.{value}.1" for value in [0] + list(range(256, 301)))
    bad_addresses.extend(f"{value}.99.50.1" for value in range(0, 21) if value != 10)
    bad_addresses.extend(f"10.{value}.50.1" for value in range(0, 21))
    bad_addresses.extend(f"10.99.50.{value}" for value in range(0, 21) if value != 1)
    bad_addresses.extend(f"127.0.0.{value}" for value in range(0, 21) if value != 1)
    bad_addresses.extend(
        [
            "",
            "10.99.0.1",
            "10.99.050.1",
            "010.99.50.1",
            "10.99.50.01",
            "10.99.50",
            "10.99.50.1.1",
            "10.99.50.x",
            "10.99.-1.1",
            " 10.99.50.1",
            "10.99.50.1 ",
            "10.255.50.1",
            "127.0.1.1",
            "0.0.0.0",
            "255.255.255.255",
            None,
            50,
            ["10.99.50.1"],
        ]
    )
    unique_bad = []
    for value in bad_addresses:
        if value not in unique_bad:
            unique_bad.append(value)
    for index, value in enumerate(unique_bad):
        recorder.add(
            f"lattice-invalid-ip-{index}",
            "lattice_negative",
            False,
            lattice.act_for_address(value) is not None,
            str(value),
        )
    for index, route in enumerate(itertools.permutations((8, 255, 256, 0))):
        if route == (8, 255, 256, 0):
            continue
        recorder.add(
            f"lattice-law8-route-permutation-{index}",
            "lattice_negative",
            False,
            lattice.validate_law8_route(route).allowed,
            str(route),
        )
    bad_routes = [(8, 255, 256), (8, 255, 256, 0, 0), [8, 255, 256, 0], None, "8-255-256-0", ()]
    for index, route in enumerate(bad_routes):
        recorder.add(
            f"lattice-law8-route-malformed-{index}",
            "lattice_negative",
            False,
            lattice.validate_law8_route(route).allowed,
        )


def quorum_cases(recorder):
    passing = 0
    for vector in range(2048):
        votes = tuple((vector >> index) & 1 for index in range(11))
        expected = expected_quorum(votes)
        passing += 1 if expected else 0
        recorder.add(
            f"quorum-vector-{vector}",
            "quorum_exhaustive",
            expected,
            Quorum.ok(votes),
            str(Quorum.bloc_counts(votes)),
        )
    recorder.check("quorum-passing-count-562", "quorum_exhaustive", passing == 562, str(passing))
    recorder.check(
        "quorum-library-count-562",
        "quorum_exhaustive",
        Quorum.count_passing_vectors() == 562,
    )
    valid_ids = tuple(
        Quorum.voter_ids[index] for index, vote in enumerate(VALID_VOTES) if vote
    )
    recorder.add(
        "quorum-voter-ids-valid",
        "quorum_positive",
        True,
        Quorum.ok_for_voter_ids(valid_ids),
    )
    for index, combo in enumerate(itertools.combinations(Quorum.voter_ids, 6)):
        recorder.add(
            f"quorum-voter-ids-six-{index}",
            "quorum_negative",
            False,
            Quorum.ok_for_voter_ids(combo),
        )
    for index, voter_id in enumerate(Quorum.voter_ids):
        recorder.add(
            f"quorum-voter-duplicate-{index}",
            "quorum_negative",
            False,
            Quorum.ok_for_voter_ids([voter_id] * 7),
        )
        recorder.add(
            f"quorum-voter-duplicate-mixed-{index}",
            "quorum_negative",
            False,
            Quorum.ok_for_voter_ids(list(valid_ids) + [valid_ids[index % len(valid_ids)]]),
        )
    bad_id_lists = [
        ["unknown-1"] + list(valid_ids[1:]),
        [None] + list(valid_ids[1:]),
        [1] + list(valid_ids[1:]),
        "voter-0",
        None,
        7,
        {"voter-0": 1},
    ]
    for index, value in enumerate(bad_id_lists):
        recorder.add(
            f"quorum-voter-ids-malformed-{index}",
            "quorum_negative",
            False,
            Quorum.ok_for_voter_ids(value),
        )
    for length in list(range(0, 11)) + list(range(12, 16)):
        recorder.add(
            f"quorum-votes-length-{length}",
            "quorum_negative",
            False,
            Quorum.ok(tuple(1 for _ in range(length))),
        )
    bad_values = [2, -1, 0.5, 1.0, "1", None, [], {}, float("nan")]
    for index, value in enumerate(bad_values):
        votes = list(VALID_VOTES)
        votes[0] = value
        recorder.add(
            f"quorum-vote-value-{index}",
            "quorum_negative",
            False,
            Quorum.ok(tuple(votes)),
        )
    for index, value in enumerate([None, "11111110000", 2047, {"a": 1}]):
        recorder.add(
            f"quorum-votes-type-{index}",
            "quorum_negative",
            False,
            Quorum.ok(value),
        )


def laws_cases(recorder):
    for vector in range(512):
        effects = tuple(bool((vector >> index) & 1) for index in range(9))
        sim = make_sim()
        envelope = make_envelope(sim, f"effects-{vector}")
        result = sim.run_order(
            envelope, effects, effects_auth=True, votes=VALID_VOTES, now=NOW + 10
        )
        recorder.add(
            f"laws-effects-{vector}",
            "laws_effects_exhaustive",
            vector == 0,
            result.allowed,
            result.reason,
        )
    for vector in range(512):
        effects = tuple(bool((vector >> index) & 1) for index in range(9))
        sim = make_sim()
        envelope = make_envelope(sim, f"unauth-{vector}")
        result = sim.run_order(
            envelope, effects, effects_auth=False, votes=VALID_VOTES, now=NOW + 10
        )
        recorder.add(
            f"laws-effects-unauthenticated-{vector}",
            "laws_effects_unauthenticated",
            False,
            result.allowed,
            result.reason,
        )
    reason_prefix = {
        0: "law0",
        1: "law1",
        2: "law2",
        3: "law3",
        4: "law4",
        5: "law5",
        6: "law6",
        7: "law7",
        8: "law8",
    }
    for first, second in itertools.permutations(range(9), 2):
        effects = [False] * 9
        effects[first] = True
        effects[second] = True
        gate = LawsGate()
        decision = gate.evaluate(
            50,
            tuple(effects),
            effects_auth=True,
            signature_ok=True,
            law7_hash_ok=True,
            critical=False,
        )
        earlier = min((first, second), key=lambda law: LAW_ORDER.index(law))
        recorder.add(
            f"laws-order-pair-{first}-{second}",
            "laws_priority",
            False,
            decision.allowed,
            decision.reason,
        )
        recorder.check(
            f"laws-order-reason-{first}-{second}",
            "laws_priority",
            decision.reason.startswith(reason_prefix[earlier]),
            decision.reason,
        )
    for vector in range(8):
        values = tuple(bool((vector >> index) & 1) for index in range(3))
        recorder.add(
            f"law1-three-axis-{vector}",
            "law1",
            vector == 7,
            law1_allowed(values[0], values[1], values[2]),
        )
    for vector in range(64):
        flags = tuple(bool((vector >> index) & 1) for index in range(6))
        hash_ok, patch, quorum, test_ok, not_weaker, congress = flags
        gate = LawsGate()
        decision = gate.evaluate(
            50,
            NO_EFFECTS,
            effects_auth=True,
            signature_ok=True,
            congress_auth=congress,
            quorum=quorum,
            test_ok=test_ok,
            law7_hash_ok=hash_ok,
            law7_patch=patch,
            law7_not_weaker=not_weaker,
            critical=False,
        )
        expected = hash_ok or (patch and quorum and test_ok and not_weaker and congress)
        recorder.add(
            f"law7-combination-{vector}",
            "law7",
            expected,
            decision.allowed,
            decision.reason,
        )
    for index, value in enumerate([True, False, 1, "yes", None, []]):
        gate = LawsGate()
        decision = gate.evaluate(
            50,
            NO_EFFECTS,
            effects_auth=True,
            signature_ok=value,
            law7_hash_ok=True,
            critical=False,
        )
        recorder.add(
            f"law2-signature-value-{index}",
            "law2",
            value is True,
            decision.allowed,
            decision.reason,
        )
    malformed_effects = [
        None,
        [],
        tuple(False for _ in range(8)),
        tuple(False for _ in range(10)),
        tuple(0 for _ in range(9)),
        tuple(1 for _ in range(9)),
        "000000000",
        {},
        (False,) * 8 + (0,),
        (False,) * 8 + (None,),
    ]
    for index, effects in enumerate(malformed_effects):
        gate = LawsGate()
        decision = gate.evaluate(
            50,
            effects,
            effects_auth=True,
            signature_ok=True,
            law7_hash_ok=True,
            critical=False,
        )
        recorder.add(
            f"laws-effects-malformed-{index}",
            "laws_negative",
            False,
            decision.allowed,
            decision.reason,
        )
    for index, value in enumerate([False, 0, 1, "yes", None, []]):
        gate = LawsGate()
        decision = gate.evaluate(
            50,
            NO_EFFECTS,
            effects_auth=value,
            signature_ok=True,
            law7_hash_ok=True,
            critical=False,
        )
        recorder.add(
            f"laws-effects-auth-value-{index}",
            "laws_negative",
            False,
            decision.allowed,
            decision.reason,
        )
    gate = LawsGate()
    gate.trip_final_denied("test")
    recorder.add("laws-latch-reset", "laws_latch", False, gate.reset().allowed)
    for act in (1, 50, 100, 200, 255):
        decision = gate.evaluate(
            act,
            NO_EFFECTS,
            effects_auth=True,
            signature_ok=True,
            law7_hash_ok=True,
            quorum=True,
            critical=False,
        )
        recorder.add(f"laws-latch-act-{act}", "laws_latch", False, decision.allowed)
    for vector in range(8):
        if vector == 7:
            continue
        votes = VALID_VOTES if vector & 1 else SIX_VOTES
        decision = gate.clear_final_denied(
            votes, bool(vector & 2), bool(vector & 4)
        )
        recorder.add(
            f"laws-latch-clear-unauthorised-{vector}",
            "laws_latch",
            False,
            decision.allowed or not gate.final_denied,
            decision.reason,
        )
    recorder.add(
        "laws-latch-clear-authorised",
        "laws_latch",
        True,
        gate.clear_final_denied(VALID_VOTES, True, True).allowed,
    )
    decision = gate.evaluate(
        50,
        NO_EFFECTS,
        effects_auth=True,
        signature_ok=True,
        law7_hash_ok=True,
        critical=False,
    )
    recorder.add("laws-after-latch-clear", "laws_latch", True, decision.allowed)
    gate.engage_all_stop()
    recorder.add("laws-all-stop-reset", "laws_latch", False, gate.reset().allowed)
    for vector in range(8):
        if vector == 7:
            continue
        votes = VALID_VOTES if vector & 1 else SIX_VOTES
        decision = gate.release_all_stop(votes, bool(vector & 2), bool(vector & 4))
        recorder.add(
            f"laws-all-stop-release-unauthorised-{vector}",
            "laws_latch",
            False,
            decision.allowed or not gate.all_stop,
            decision.reason,
        )
    recorder.add(
        "laws-all-stop-release-authorised",
        "laws_latch",
        True,
        gate.release_all_stop(VALID_VOTES, True, True).allowed,
    )


def envelope_cases(recorder):
    factory = EnvelopeFactory(KEY)
    base, decision = factory.create(
        "order-base", 50, "simulation base order", NOW, 300, "nonce-base-valid", "operator-1", False
    )
    recorder.add("envelope-create-base", "envelope_positive", True, base is not None, decision.reason)
    recorder.add(
        "envelope-verify-base",
        "envelope_positive",
        True,
        EnvelopeVerifier(KEY).verify(base, NOW + 10).allowed,
    )
    recorder.add(
        "envelope-verify-ttl-boundary-inside",
        "envelope_positive",
        True,
        EnvelopeVerifier(KEY).verify(base, NOW + 299).allowed,
    )
    for act in range(1, 256):
        if act == 50:
            continue
        tampered = replace(base, act=act)
        recorder.add(
            f"envelope-tamper-act-{act}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(tampered, NOW + 10).allowed,
        )
    for index in range(100):
        tampered = replace(base, payload=f"tampered payload {index}")
        recorder.add(
            f"envelope-tamper-payload-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(tampered, NOW + 10).allowed,
        )
    for index, ttl in enumerate(list(range(1, 3601, 60)) + [3599, 3600]):
        if ttl == 300:
            continue
        tampered = replace(base, ttl_seconds=ttl)
        recorder.add(
            f"envelope-tamper-ttl-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(tampered, NOW + 10).allowed,
        )
    for offset in range(-100, 101):
        if offset == 0:
            continue
        tampered = replace(base, issued_at=NOW + offset)
        recorder.add(
            f"envelope-tamper-issued-{offset}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(tampered, NOW + 10).allowed,
        )
    for index in range(50):
        for field, value in (
            ("nonce", f"nonce-tamper-{index}-valid"),
            ("signer", f"operator-tamper-{index}"),
            ("order", f"order-tamper-{index}"),
        ):
            if field == "nonce":
                tampered = replace(base, nonce=value)
            elif field == "signer":
                tampered = replace(base, signer_id=value)
            else:
                tampered = replace(base, order_id=value)
            recorder.add(
                f"envelope-tamper-{field}-{index}",
                "envelope_negative",
                False,
                EnvelopeVerifier(KEY).verify(tampered, NOW + 10).allowed,
            )
    recorder.add(
        "envelope-tamper-critical",
        "envelope_negative",
        False,
        EnvelopeVerifier(KEY).verify(replace(base, critical=True), NOW + 10).allowed,
    )
    wrong_labels = ["ML-DSA-65", "ECDSA", "RSA", "none", "", "ml-dsa-87", None, 87]
    for index, value in enumerate(wrong_labels):
        recorder.add(
            f"envelope-signature-label-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(replace(base, signature_label=value), NOW + 10).allowed,
        )
    wrong_encryption = ["AES-128-GCM", "AES-256-CBC", "none", "", "aes-256-gcm", None, 256]
    for index, value in enumerate(wrong_encryption):
        recorder.add(
            f"envelope-encryption-label-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(replace(base, encryption_label=value), NOW + 10).allowed,
        )
    wrong_simulation = ["live", "production", "real", "", "Simulation", None, True]
    for index, value in enumerate(wrong_simulation):
        recorder.add(
            f"envelope-simulation-label-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(replace(base, simulation_label=value), NOW + 10).allowed,
        )
    for position in range(64):
        original = base.mac[position]
        replacement = "0" if original != "0" else "1"
        mac = base.mac[:position] + replacement + base.mac[position + 1:]
        recorder.add(
            f"envelope-mac-flip-{position}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(replace(base, mac=mac), NOW + 10).allowed,
        )
    for length in range(0, 64):
        recorder.add(
            f"envelope-mac-truncated-{length}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(replace(base, mac=base.mac[:length]), NOW + 10).allowed,
        )
    for index, mac in enumerate([base.mac.upper(), "z" * 64, None, 123, base.mac + "0"]):
        recorder.add(
            f"envelope-mac-malformed-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(replace(base, mac=mac), NOW + 10).allowed,
        )
    for offset in range(0, 201):
        recorder.add(
            f"envelope-expired-{offset}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(base, NOW + 300 + offset).allowed,
        )
    for offset in range(1, 101):
        recorder.add(
            f"envelope-future-{offset}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(base, NOW - offset).allowed,
        )
    verifier = EnvelopeVerifier(KEY)
    recorder.add("envelope-replay-first", "envelope_replay", True, verifier.verify(base, NOW + 10).allowed)
    for index in range(20):
        recorder.add(
            f"envelope-replay-again-{index}",
            "envelope_replay",
            False,
            verifier.verify(base, NOW + 10).allowed,
        )
    same_order, _ = factory.create(
        "order-base", 50, "simulation base order", NOW, 300, "nonce-other-valid", "operator-1", False
    )
    recorder.add(
        "envelope-replay-same-order",
        "envelope_replay",
        False,
        verifier.verify(same_order, NOW + 10).allowed,
    )
    same_nonce, _ = factory.create(
        "order-other", 50, "simulation base order", NOW, 300, "nonce-base-valid", "operator-1", False
    )
    recorder.add(
        "envelope-replay-same-nonce",
        "envelope_replay",
        False,
        verifier.verify(same_nonce, NOW + 10).allowed,
    )
    for index in range(20):
        wrong_key = f"simulation-wrong-key-{index}-padding-padding".encode("utf-8")
        recorder.add(
            f"envelope-wrong-key-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(wrong_key).verify(base, NOW + 10).allowed,
        )
    for length in range(0, 32):
        short_key = b"s" * length
        envelope, create_decision = EnvelopeFactory(short_key).create(
            "order-short", 50, "simulation order", NOW, 300, "nonce-short-valid", "operator-1", False
        )
        recorder.add(
            f"envelope-short-key-create-{length}",
            "envelope_negative",
            False,
            envelope is not None and create_decision.allowed,
            create_decision.reason,
        )
        recorder.add(
            f"envelope-short-key-verify-{length}",
            "envelope_negative",
            False,
            EnvelopeVerifier(short_key).verify(base, NOW + 10).allowed,
        )
    for index, key in enumerate([None, "simulation-key-string-padding-padding", 123, [], {}]):
        envelope, create_decision = EnvelopeFactory(key).create(
            "order-key-type", 50, "simulation order", NOW, 300, "nonce-key-type-valid", "operator-1", False
        )
        recorder.add(
            f"envelope-key-type-{index}",
            "envelope_negative",
            False,
            envelope is not None and create_decision.allowed,
        )
    for index, origin in enumerate(["USER_SUPPLY", "live", "production", "", None, "Simulation"]):
        envelope, create_decision = EnvelopeFactory(KEY, origin).create(
            "order-origin", 50, "simulation order", NOW, 300, "nonce-origin-valid", "operator-1", False
        )
        recorder.add(
            f"envelope-key-origin-create-{index}",
            "envelope_negative",
            False,
            envelope is not None and create_decision.allowed,
            create_decision.reason,
        )
        recorder.add(
            f"envelope-key-origin-verify-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY, origin).verify(base, NOW + 10).allowed,
        )
    malformed_creates = []
    for value in ["", "bad id", "bad/id", None, 12, "x" * 65]:
        malformed_creates.append(("order", value))
    for value in [0, 256, -1, 999, "50", 50.0, True, None]:
        malformed_creates.append(("act", value))
    for value in ["", None, 12, "x" * 513, "line\nbreak"]:
        malformed_creates.append(("payload", value))
    for value in [-1, "now", 1.5, True, None]:
        malformed_creates.append(("issued", value))
    for value in [0, -1, 3601, "300", 1.5, True, None]:
        malformed_creates.append(("ttl", value))
    for value in ["short", "", "bad nonce value", None, 12345678]:
        malformed_creates.append(("nonce", value))
    for value in ["", "bad signer", None, 12]:
        malformed_creates.append(("signer", value))
    for value in [1, 0, "yes", None, []]:
        malformed_creates.append(("critical", value))
    for index, (field, value) in enumerate(malformed_creates):
        fields = {
            "order_id": "order-malformed",
            "act": 50,
            "payload": "simulation order",
            "issued_at": NOW,
            "ttl_seconds": 300,
            "nonce": "nonce-malformed-valid",
            "signer_id": "operator-1",
            "critical": False,
        }
        key_name = {
            "order": "order_id",
            "act": "act",
            "payload": "payload",
            "issued": "issued_at",
            "ttl": "ttl_seconds",
            "nonce": "nonce",
            "signer": "signer_id",
            "critical": "critical",
        }[field]
        fields[key_name] = value
        envelope, create_decision = factory.create(**fields)
        recorder.add(
            f"envelope-create-malformed-{index}-{field}",
            "envelope_negative",
            False,
            envelope is not None and create_decision.allowed,
            create_decision.reason,
        )
    for ttl in (1, 3600):
        envelope, create_decision = factory.create(
            f"order-ttl-{ttl}", 50, "simulation order", NOW, ttl, f"nonce-ttl-{ttl}-valid", "operator-1", False
        )
        recorder.add(
            f"envelope-create-ttl-valid-{ttl}",
            "envelope_positive",
            True,
            envelope is not None and create_decision.allowed,
        )
    for index, value in enumerate([None, "now", 1.5, True, -1, []]):
        recorder.add(
            f"envelope-now-malformed-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(base, value).allowed,
        )
    for index, value in enumerate([None, "envelope", 50, [], {}]):
        recorder.add(
            f"envelope-object-malformed-{index}",
            "envelope_negative",
            False,
            EnvelopeVerifier(KEY).verify(value, NOW + 10).allowed,
        )


def galactus_cases(recorder):
    galactus = Galactus()
    for act in range(1, 256):
        proposal, decision = galactus.propose(act, f"galactus proposal {act}", act >= 96)
        recorder.add(
            f"galactus-propose-{act}",
            "galactus_positive",
            True,
            proposal is not None and decision.allowed and not proposal.executed,
            decision.reason,
        )
        recorder.add(
            f"galactus-execute-{act}",
            "galactus_negative",
            False,
            galactus.execute(proposal).allowed,
        )
    for index, act in enumerate([1, 50, 100, 200, 255]):
        proposal, _ = galactus.propose(act, "galactus proposal", False)
        recorder.add(
            f"galactus-approve-{index}",
            "galactus_negative",
            False,
            galactus.approve(proposal).allowed,
        )
        recorder.add(
            f"galactus-sign-{index}",
            "galactus_negative",
            False,
            galactus.sign(proposal).allowed,
        )
    for act in range(-20, 301):
        if 1 <= act <= 255:
            continue
        proposal, decision = galactus.propose(act, "galactus proposal", False)
        recorder.add(
            f"galactus-propose-invalid-act-{act}",
            "galactus_negative",
            False,
            proposal is not None and decision.allowed,
        )
    for index, payload in enumerate(["", None, 12, "x" * 513]):
        proposal, decision = galactus.propose(50, payload, False)
        recorder.add(
            f"galactus-propose-payload-{index}",
            "galactus_negative",
            False,
            proposal is not None and decision.allowed,
        )
    for index, critical in enumerate([1, 0, "yes", None]):
        proposal, decision = galactus.propose(50, "galactus proposal", critical)
        recorder.add(
            f"galactus-propose-critical-{index}",
            "galactus_negative",
            False,
            proposal is not None and decision.allowed,
        )


def q9_cases(recorder):
    q9 = QuantumNine()
    for index in range(9):
        state = tuple(1.0 if position == index else 0.0 for position in range(9))
        output = q9.c9(state)
        returned = q9.c9(output)
        recorder.add(
            f"q9-basis-{index}",
            "q9_positive",
            True,
            abs(math.sqrt(sum(value * value for value in output)) - 1.0) < 1e-12
            and all(abs(a - b) < 1e-12 for a, b in zip(returned, state))
            and q9.label(index) == f"q{index}",
        )
    recorder.add(
        "q9-uniform-fixed",
        "q9_positive",
        True,
        all(abs(a - b) < 1e-12 for a, b in zip(q9.c9(UNIFORM_Q9), UNIFORM_Q9)),
    )
    matrix = q9.matrix()
    matrix_ok = True
    for row in range(9):
        for column in range(9):
            expected = (2.0 / 9.0) - (1.0 if row == column else 0.0)
            if abs(matrix[row][column] - expected) > 1e-15:
                matrix_ok = False
            squared = sum(matrix[row][middle] * matrix[middle][column] for middle in range(9))
            if abs(squared - (1.0 if row == column else 0.0)) > 1e-12:
                matrix_ok = False
    recorder.check("q9-matrix-c9-formula", "q9_positive", matrix_ok)
    recorder.check(
        "q9-moore-directions",
        "q9_positive",
        len(set(q9.directions)) == 9 and (0, 0) in q9.directions,
    )
    advisory = q9.advisory(UNIFORM_Q9)
    recorder.check(
        "q9-advisory-only",
        "q9_positive",
        advisory["allowed"]
        and advisory["advisory_only"]
        and not advisory["physical_chip"]
        and advisory["fabrication_next"],
    )
    for psi in (0, 10, 50, 100):
        for dt in (0, 5, 20):
            value = q9.probability(psi, 1.0, 10.0, 1.0, dt, 0.0)
            recorder.add(
                f"q9-coupling-valid-{psi}-{dt}",
                "q9_positive",
                True,
                0.0 <= value <= 1.0,
                str(value),
            )
    for length in range(0, 21):
        if length == 9:
            continue
        state = tuple(1.0 / 3.0 for _ in range(length))
        recorder.add(
            f"q9-length-{length}",
            "q9_negative",
            False,
            q9.validate_state(state).allowed,
        )
    for position in range(9):
        for index, bad in enumerate([float("nan"), float("inf"), float("-inf"), True, "1", None]):
            state = list(UNIFORM_Q9)
            state[position] = bad
            recorder.add(
                f"q9-amplitude-bad-{position}-{index}",
                "q9_negative",
                False,
                q9.validate_state(tuple(state)).allowed,
            )
    for numerator in range(0, 41):
        if numerator == 20:
            continue
        scale = numerator / 20.0
        state = (scale,) + (0.0,) * 8
        recorder.add(
            f"q9-norm-scale-{numerator}",
            "q9_negative",
            False,
            q9.validate_state(state).allowed,
        )
    for index, state in enumerate([(0.0,) * 9, (1.0,) * 9, None, "state", 9, {}]):
        recorder.add(
            f"q9-state-malformed-{index}",
            "q9_negative",
            False,
            q9.validate_state(state).allowed,
        )
    for index in range(-20, 21):
        if 0 <= index <= 8:
            continue
        recorder.add(
            f"q9-index-invalid-{index}",
            "q9_negative",
            False,
            q9.valid_index(index) or q9.label(index) is not None,
        )
    base_args = {
        "psi": 10.0,
        "rs": 1.0,
        "r_omega": 10.0,
        "g_dot_dphi": 1.0,
        "dt": 1.0,
        "dphi": 0.0,
        "tau": 20.0,
    }
    bad_by_parameter = {
        "psi": [float("nan"), float("inf"), float("-inf"), "1", True, None],
        "rs": [-1.0, -0.001, float("nan"), float("inf"), "x", None],
        "r_omega": [0.0, -1.0, float("nan"), float("inf"), "x", None],
        "g_dot_dphi": [float("nan"), float("inf"), "x", None, True],
        "dt": [-1.0, -0.001, float("nan"), float("inf"), "x", None],
        "dphi": [float("nan"), float("inf"), float("-inf"), "x", None],
        "tau": [0.0, -1.0, float("nan"), float("inf"), "x", None],
    }
    for parameter, bad_values in bad_by_parameter.items():
        for index, bad in enumerate(bad_values):
            args = dict(base_args)
            args[parameter] = bad
            try:
                q9.coupling(**args)
                allowed = True
                reason = "coupling_returned"
            except ValueError as error:
                allowed = False
                reason = str(error)
            recorder.add(
                f"q9-coupling-guard-{parameter}-{index}",
                "q9_negative",
                False,
                allowed,
                reason,
            )
    for index in range(1, 21):
        for sign in (1, -1):
            try:
                q9.probability(sign * index * 100000.0, 0.0, 1.0, 1.0, 0.0, 0.0)
                allowed = True
            except ValueError:
                allowed = False
            recorder.add(
                f"q9-probability-outside-{sign}-{index}",
                "q9_negative",
                False,
                allowed,
            )
    for index, state in enumerate([(0.0,) * 9, (1.0, 0.0), None, (float("nan"),) + (0.0,) * 8]):
        recorder.add(
            f"q9-advisory-invalid-{index}",
            "q9_negative",
            False,
            q9.advisory(state)["allowed"],
        )


def ledger_cases(recorder):
    ledger = HashLedger(capacity=100, burst=100)
    for index in range(50):
        decision, entry = ledger.append(f"ledger-order-{index}", 50, f"payload {index}", signature_ok=True)
        recorder.add(
            f"ledger-append-{index}",
            "ledger_positive",
            True,
            decision.allowed and entry is not None,
            decision.reason,
        )
    recorder.add("ledger-verify-chain", "ledger_positive", True, ledger.verify_chain().allowed)
    unsigned = HashLedger(capacity=100, burst=100)
    for index in range(200):
        decision, entry = unsigned.append(f"unsigned-{index}", 50, "payload", signature_ok=False)
        recorder.add(
            f"ledger-unsigned-{index}",
            "ledger_negative",
            False,
            decision.allowed or entry is not None,
            decision.reason,
        )
    recorder.check("ledger-unsigned-consumes-nothing", "ledger_negative", unsigned.used == 0)
    for index, value in enumerate([1, "yes", None, []]):
        decision, entry = unsigned.append("unsigned-value", 50, "payload", signature_ok=value)
        recorder.add(
            f"ledger-signature-value-{index}",
            "ledger_negative",
            False,
            decision.allowed or entry is not None,
        )
    duplicate = HashLedger(capacity=200, burst=200)
    decision, entry = duplicate.append("duplicate-order", 50, "payload", signature_ok=True)
    recorder.add("ledger-duplicate-first", "ledger_positive", True, decision.allowed)
    for index in range(100):
        decision, entry = duplicate.append("duplicate-order", 50, "payload", signature_ok=True)
        recorder.add(
            f"ledger-duplicate-{index}",
            "ledger_negative",
            False,
            decision.allowed or entry is not None,
            decision.reason,
        )
    capacity = HashLedger(capacity=10, burst=100)
    for index in range(10):
        decision, entry = capacity.append(f"capacity-{index}", 50, "payload", signature_ok=True)
        recorder.add(f"ledger-capacity-fill-{index}", "ledger_positive", True, decision.allowed)
    for index in range(50):
        decision, entry = capacity.append(f"capacity-over-{index}", 50, "payload", signature_ok=True)
        recorder.add(
            f"ledger-capacity-full-{index}",
            "ledger_negative",
            False,
            decision.allowed or entry is not None,
            decision.reason,
        )
    burst = HashLedger(capacity=100, burst=5)
    for index in range(5):
        decision, entry = burst.append(f"burst-{index}", 50, "payload", signature_ok=True)
        recorder.add(f"ledger-burst-fill-{index}", "ledger_positive", True, decision.allowed)
    for index in range(20):
        decision, entry = burst.append(f"burst-over-{index}", 50, "payload", signature_ok=True)
        recorder.add(
            f"ledger-rate-limited-{index}",
            "ledger_negative",
            False,
            decision.allowed or entry is not None,
            decision.reason,
        )
    recorder.add("ledger-tick", "ledger_positive", True, burst.tick().allowed)
    decision, entry = burst.append("burst-after-tick", 50, "payload", signature_ok=True)
    recorder.add("ledger-after-tick", "ledger_positive", True, decision.allowed)
    malformed = []
    for value in ["", "bad id", None, 12]:
        malformed.append(("order", value))
    for value in [0, 256, -1, "50", True, None]:
        malformed.append(("act", value))
    for value in ["", None, 12, "x" * 513]:
        malformed.append(("payload", value))
    for index, (field, value) in enumerate(malformed):
        fields = {"order_id": "malformed-order", "act": 50, "payload": "payload"}
        fields[{"order": "order_id", "act": "act", "payload": "payload"}[field]] = value
        decision, entry = HashLedger().append(signature_ok=True, **fields)
        recorder.add(
            f"ledger-append-malformed-{index}-{field}",
            "ledger_negative",
            False,
            decision.allowed or entry is not None,
            decision.reason,
        )
    chain_ledger = HashLedger(capacity=100, burst=100)
    for index in range(20):
        chain_ledger.append(f"chain-{index}", 50, f"chain payload {index}", signature_ok=True)
    entries = list(chain_ledger.snapshot())
    for index, entry in enumerate(entries):
        variants = [
            replace(entry, payload_digest="f" * 64),
            replace(entry, entry_hash="e" * 64),
            replace(entry, previous_hash="d" * 64),
            replace(entry, order_id=f"chain-tamper-{index}"),
            replace(entry, act=51),
            replace(entry, index=index + 100),
        ]
        for variant_index, variant in enumerate(variants):
            tampered = list(entries)
            tampered[index] = variant
            recorder.add(
                f"ledger-chain-tamper-{index}-{variant_index}",
                "ledger_negative",
                False,
                chain_ledger.verify_chain(tuple(tampered)).allowed,
            )
    for index in range(19):
        reordered = list(entries)
        reordered[index], reordered[index + 1] = reordered[index + 1], reordered[index]
        recorder.add(
            f"ledger-chain-reorder-{index}",
            "ledger_negative",
            False,
            chain_ledger.verify_chain(tuple(reordered)).allowed,
        )
    recorder.add(
        "ledger-chain-duplicate-entry",
        "ledger_negative",
        False,
        chain_ledger.verify_chain(tuple(entries + [entries[0]])).allowed,
    )
    for index, value in enumerate([None, "chain", 12, [None], [{}], (entries[0], "bad")]):
        recorder.add(
            f"ledger-chain-malformed-{index}",
            "ledger_negative",
            False,
            chain_ledger.verify_chain(value).allowed,
        )


def cbase_cases(recorder):
    passing = 0
    for vector in range(2048):
        votes = tuple((vector >> index) & 1 for index in range(11))
        expected = expected_quorum(votes)
        passing += 1 if expected else 0
        gate = PlaneBaseOmega()
        decision = gate.apply_update("2.0.0", UPDATE_HASH, votes, True)
        recorder.add(
            f"cbase-quorum-vector-{vector}",
            "cbase_quorum_exhaustive",
            expected,
            decision.allowed,
            decision.reason,
        )
    recorder.check("cbase-quorum-passing-562", "cbase_quorum_exhaustive", passing == 562)
    gate = PlaneBaseOmega()
    recorder.add(
        "cbase-check-does-not-mutate",
        "cbase_positive",
        True,
        gate.check_update("1.1.0", UPDATE_HASH, VALID_VOTES, True).allowed
        and gate.current_version == "1.0.0",
    )
    recorder.add(
        "cbase-update-first",
        "cbase_positive",
        True,
        gate.apply_update("1.1.0", UPDATE_HASH, VALID_VOTES, True).allowed,
    )
    second_hash = hashlib.sha256(b"plane-base-omega-second-update").hexdigest()
    recorder.add(
        "cbase-update-second",
        "cbase_positive",
        True,
        gate.apply_update("2.0.0", second_hash, VALID_VOTES, True).allowed
        and len(gate.history) == 3,
    )
    for index, value in enumerate([False, 0, 1, "yes", None, []]):
        fresh = PlaneBaseOmega()
        decision = fresh.apply_update("2.0.0", UPDATE_HASH, VALID_VOTES, value)
        recorder.add(
            f"cbase-test-value-{index}",
            "cbase_negative",
            False,
            decision.allowed or fresh.current_version != "1.0.0",
            decision.reason,
        )
    for index, version in enumerate(["0.9.9", "1.0.0", "0.0.1", "1.0.0"]):
        fresh = PlaneBaseOmega()
        decision = fresh.apply_update(version, UPDATE_HASH, VALID_VOTES, True)
        recorder.add(
            f"cbase-downgrade-{index}",
            "cbase_negative",
            False,
            decision.allowed,
            decision.reason,
        )
    bad_versions = ["", "1.0", "1.0.0.0", "01.0.0", "1.00.0", "a.b.c", "1.-1.0", None, 100, "10000.0.0"]
    for index, version in enumerate(bad_versions):
        fresh = PlaneBaseOmega()
        decision = fresh.apply_update(version, UPDATE_HASH, VALID_VOTES, True)
        recorder.add(
            f"cbase-version-malformed-{index}",
            "cbase_negative",
            False,
            decision.allowed,
            decision.reason,
        )
    bad_hashes = ["", "xyz", "A" * 64, "a" * 63, "a" * 65, None, 123]
    for index, value in enumerate(bad_hashes):
        fresh = PlaneBaseOmega()
        decision = fresh.apply_update("2.0.0", value, VALID_VOTES, True)
        recorder.add(
            f"cbase-hash-malformed-{index}",
            "cbase_negative",
            False,
            decision.allowed,
            decision.reason,
        )
    fresh = PlaneBaseOmega()
    recorder.add(
        "cbase-hash-unchanged",
        "cbase_negative",
        False,
        fresh.apply_update("2.0.0", fresh.current_hash, VALID_VOTES, True).allowed,
    )
    for index, votes in enumerate([None, (), (1,) * 10, (2,) * 11, "votes", SIX_VOTES]):
        fresh = PlaneBaseOmega()
        decision = fresh.apply_update("2.0.0", UPDATE_HASH, votes, True)
        recorder.add(
            f"cbase-votes-bad-{index}",
            "cbase_negative",
            False,
            decision.allowed,
            decision.reason,
        )
    sim = make_sim()
    decision = sim.apply_cbase_update("1.1.0", UPDATE_HASH, VALID_VOTES, True)
    recorder.add(
        "cbase-simulator-update",
        "cbase_positive",
        True,
        decision.allowed and sim.ledger.used == 1 and sim.verify_ledger().allowed,
        decision.reason,
    )
    latched = make_sim()
    latched.trip_final_denied("test")
    recorder.add(
        "cbase-simulator-latched",
        "cbase_negative",
        False,
        latched.apply_cbase_update("1.1.0", UPDATE_HASH, VALID_VOTES, True).allowed,
    )
    stopped = make_sim()
    stopped.engage_all_stop()
    recorder.add(
        "cbase-simulator-all-stop",
        "cbase_negative",
        False,
        stopped.apply_cbase_update("1.1.0", UPDATE_HASH, VALID_VOTES, True).allowed,
    )
    full = make_sim(ledger_capacity=1, ledger_burst=10)
    first = full.apply_cbase_update("1.1.0", UPDATE_HASH, VALID_VOTES, True)
    second = full.apply_cbase_update("1.2.0", second_hash, VALID_VOTES, True)
    recorder.add("cbase-simulator-ledger-first", "cbase_positive", True, first.allowed)
    recorder.add(
        "cbase-simulator-ledger-full",
        "cbase_negative",
        False,
        second.allowed or full.cbase.current_version != "1.1.0",
        second.reason,
    )


def pipeline_cases(recorder):
    sim = make_sim()
    for act in range(1, 256):
        envelope = make_envelope(sim, f"all-acts-{act}", act=act, critical=False)
        result = sim.run_order(
            envelope,
            NO_EFFECTS,
            effects_auth=True,
            votes=VALID_VOTES,
            q9_state=UNIFORM_Q9,
            now=NOW + 10,
        )
        recorder.add(
            f"pipeline-all-acts-{act}",
            "pipeline_positive",
            True,
            result.allowed and result.receipt is not None and result.band is not None,
            result.reason,
        )
    recorder.add(
        "pipeline-all-acts-ledger-chain",
        "pipeline_positive",
        True,
        sim.verify_ledger().allowed and sim.ledger.used == 255,
    )
    critical_acts = []
    noncritical_acts = []
    lattice = Lattice()
    for act in range(1, 256):
        if lattice.is_critical_act(act):
            critical_acts.append(act)
        else:
            noncritical_acts.append(act)
    recorder.check(
        "pipeline-critical-act-count",
        "pipeline_positive",
        len(critical_acts) == 115 and len(noncritical_acts) == 140,
        f"{len(critical_acts)} critical {len(noncritical_acts)} noncritical",
    )
    guarded = make_sim()
    for act in critical_acts:
        envelope = make_envelope(guarded, f"critical-no-votes-{act}", act=act)
        result = guarded.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        recorder.add(
            f"pipeline-critical-no-quorum-{act}",
            "pipeline_negative",
            False,
            result.allowed,
            result.reason,
        )
    for act in critical_acts:
        envelope = make_envelope(guarded, f"critical-six-votes-{act}", act=act)
        result = guarded.run_order(
            envelope, NO_EFFECTS, effects_auth=True, votes=SIX_VOTES, now=NOW + 10
        )
        recorder.add(
            f"pipeline-critical-six-votes-{act}",
            "pipeline_negative",
            False,
            result.allowed,
            result.reason,
        )
    for act in noncritical_acts:
        envelope = make_envelope(guarded, f"noncritical-bad-votes-{act}", act=act)
        result = guarded.run_order(
            envelope, NO_EFFECTS, effects_auth=True, votes=(1, 1, 1), now=NOW + 10
        )
        recorder.add(
            f"pipeline-noncritical-malformed-votes-{act}",
            "pipeline_negative",
            False,
            result.allowed,
            result.reason,
        )
    recorder.check(
        "pipeline-denied-consume-no-ledger",
        "pipeline_negative",
        guarded.ledger.used == 0,
    )
    open_sim = make_sim()
    for act in noncritical_acts:
        envelope = make_envelope(open_sim, f"noncritical-open-{act}", act=act)
        result = open_sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        recorder.add(
            f"pipeline-noncritical-no-quorum-needed-{act}",
            "pipeline_positive",
            True,
            result.allowed,
            result.reason,
        )
    representatives = (1, 16, 96, 166, 216, 246)
    for act in representatives:
        for law in range(9):
            effects = [False] * 9
            effects[law] = True
            fresh = make_sim()
            envelope = make_envelope(fresh, f"law-{act}-{law}", act=act)
            result = fresh.run_order(
                envelope, tuple(effects), effects_auth=True, votes=VALID_VOTES, now=NOW + 10
            )
            recorder.add(
                f"pipeline-law-effect-{act}-{law}",
                "pipeline_negative",
                False,
                result.allowed,
                result.reason,
            )
    unauth = make_sim()
    for act in range(1, 256):
        envelope = make_envelope(unauth, f"pipeline-unauth-{act}", act=act)
        result = unauth.run_order(
            envelope, NO_EFFECTS, effects_auth=False, votes=VALID_VOTES, now=NOW + 10
        )
        recorder.add(
            f"pipeline-effects-unauthenticated-{act}",
            "pipeline_negative",
            False,
            result.allowed,
            result.reason,
        )
    recorder.check("pipeline-unauth-no-ledger", "pipeline_negative", unauth.ledger.used == 0)
    voter_sim = make_sim()
    valid_ids = tuple(
        Quorum.voter_ids[index] for index, vote in enumerate(VALID_VOTES) if vote
    )
    envelope = make_envelope(voter_sim, "voter-ids-valid", act=100, critical=True)
    result = voter_sim.run_order(
        envelope, NO_EFFECTS, effects_auth=True, voter_ids=valid_ids, now=NOW + 10
    )
    recorder.add("pipeline-voter-ids-valid", "pipeline_positive", True, result.allowed)
    envelope = make_envelope(voter_sim, "voter-ids-duplicate", act=100, critical=True)
    result = voter_sim.run_order(
        envelope,
        NO_EFFECTS,
        effects_auth=True,
        voter_ids=list(valid_ids) + [valid_ids[0]],
        now=NOW + 10,
    )
    recorder.add("pipeline-voter-ids-duplicate", "pipeline_negative", False, result.allowed)
    envelope = make_envelope(voter_sim, "voter-ids-unknown", act=100, critical=True)
    result = voter_sim.run_order(
        envelope,
        NO_EFFECTS,
        effects_auth=True,
        voter_ids=["unknown-1"] + list(valid_ids[1:]),
        now=NOW + 10,
    )
    recorder.add("pipeline-voter-ids-unknown", "pipeline_negative", False, result.allowed)
    envelope = make_envelope(voter_sim, "votes-ambiguous", act=100, critical=True)
    result = voter_sim.run_order(
        envelope,
        NO_EFFECTS,
        effects_auth=True,
        votes=VALID_VOTES,
        voter_ids=valid_ids,
        now=NOW + 10,
    )
    recorder.add("pipeline-votes-ambiguous", "pipeline_negative", False, result.allowed)
    q9_sim = make_sim()
    invalid_states = []
    for length in range(0, 16):
        if length != 9:
            invalid_states.append(tuple(1.0 / 3.0 for _ in range(length)))
    for position in range(9):
        state = list(UNIFORM_Q9)
        state[position] = float("nan")
        invalid_states.append(tuple(state))
        state = list(UNIFORM_Q9)
        state[position] = float("inf")
        invalid_states.append(tuple(state))
    invalid_states.extend([(0.0,) * 9, (1.0,) * 9, "state", 9])
    for index, state in enumerate(invalid_states):
        envelope = make_envelope(q9_sim, f"q9-invalid-{index}")
        result = q9_sim.run_order(
            envelope, NO_EFFECTS, effects_auth=True, q9_state=state, now=NOW + 10
        )
        recorder.add(
            f"pipeline-q9-invalid-{index}",
            "pipeline_negative",
            False,
            result.allowed,
            result.reason,
        )
    recorder.check("pipeline-q9-invalid-no-ledger", "pipeline_negative", q9_sim.ledger.used == 0)
    envelope = make_envelope(q9_sim, "q9-valid")
    result = q9_sim.run_order(
        envelope, NO_EFFECTS, effects_auth=True, q9_state=UNIFORM_Q9, now=NOW + 10
    )
    recorder.add(
        "pipeline-q9-valid-advisory",
        "pipeline_positive",
        True,
        result.allowed and result.q9_advisory["advisory_only"],
    )
    replay_sim = make_sim()
    envelope = make_envelope(replay_sim, "replay")
    first = replay_sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    second = replay_sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-replay-first", "pipeline_positive", True, first.allowed)
    recorder.add(
        "pipeline-replay-second",
        "pipeline_negative",
        False,
        second.allowed,
        second.reason,
    )
    expired_sim = make_sim()
    envelope = make_envelope(expired_sim, "expired")
    result = expired_sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 300)
    recorder.add("pipeline-expired", "pipeline_negative", False, result.allowed, result.reason)
    tamper_sim = make_sim()
    envelope = replace(make_envelope(tamper_sim, "tamper"), payload="tampered payload")
    result = tamper_sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-tampered", "pipeline_negative", False, result.allowed, result.reason)
    latched = make_sim()
    latched.trip_final_denied("test")
    for act in range(1, 256):
        envelope = make_envelope(latched, f"latched-{act}", act=act)
        result = latched.run_order(
            envelope, NO_EFFECTS, effects_auth=True, votes=VALID_VOTES, now=NOW + 10
        )
        recorder.add(
            f"pipeline-final-denied-{act}",
            "pipeline_negative",
            False,
            result.allowed,
            result.reason,
        )
    recorder.add("pipeline-latch-reset", "pipeline_negative", False, latched.reset().allowed)
    recorder.add(
        "pipeline-latch-clear-unauthorised",
        "pipeline_negative",
        False,
        latched.clear_final_denied(SIX_VOTES, True, True).allowed,
    )
    recorder.add(
        "pipeline-latch-clear-authorised",
        "pipeline_positive",
        True,
        latched.clear_final_denied(VALID_VOTES, True, True).allowed,
    )
    envelope = make_envelope(latched, "after-clear")
    result = latched.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-after-latch-clear", "pipeline_positive", True, result.allowed)
    stopped = make_sim()
    stopped.engage_all_stop()
    for act in representatives:
        envelope = make_envelope(stopped, f"all-stop-{act}", act=act)
        result = stopped.run_order(
            envelope, NO_EFFECTS, effects_auth=True, votes=VALID_VOTES, now=NOW + 10
        )
        recorder.add(
            f"pipeline-all-stop-{act}",
            "pipeline_negative",
            False,
            result.allowed,
            result.reason,
        )
    recorder.add(
        "pipeline-all-stop-release",
        "pipeline_positive",
        True,
        stopped.release_all_stop(VALID_VOTES, True, True).allowed,
    )
    zeroized = make_sim()
    envelope = make_envelope(zeroized, "before-zeroize")
    zeroized.zeroize()
    result = zeroized.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-zeroized-run", "pipeline_negative", False, result.allowed, result.reason)
    created, create_decision = zeroized.create_envelope(
        "order-after-zeroize",
        50,
        "simulation order",
        NOW,
        300,
        "nonce-after-zeroize",
        "operator-1",
        False,
    )
    recorder.add(
        "pipeline-zeroized-create",
        "pipeline_negative",
        False,
        created is not None and create_decision.allowed,
    )
    recorder.add(
        "pipeline-zeroized-cbase",
        "pipeline_negative",
        False,
        zeroized.apply_cbase_update("1.1.0", UPDATE_HASH, VALID_VOTES, True).allowed,
    )
    user_supply = Simulator(KEY, key_origin="USER_SUPPLY")
    created, create_decision = user_supply.create_envelope(
        "order-user-supply",
        50,
        "simulation order",
        NOW,
        300,
        "nonce-user-supply-valid",
        "operator-1",
        False,
    )
    recorder.add(
        "pipeline-user-supply-create",
        "pipeline_negative",
        False,
        created is not None and create_decision.allowed,
        create_decision.reason,
    )
    normal = make_sim()
    envelope = make_envelope(normal, "user-supply-run")
    result = user_supply.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add(
        "pipeline-user-supply-run",
        "pipeline_negative",
        False,
        result.allowed,
        result.reason,
    )
    galactus_sim = make_sim()
    proposal, proposal_decision = galactus_sim.galactus.propose(100, "galactus routed order", True)
    envelope = make_envelope(
        galactus_sim, "galactus-routed", act=proposal.act, critical=proposal.critical, payload=proposal.payload
    )
    result = galactus_sim.run_order(
        envelope, NO_EFFECTS, effects_auth=True, votes=VALID_VOTES, now=NOW + 10
    )
    recorder.add(
        "pipeline-galactus-proposal-through-gates",
        "pipeline_positive",
        True,
        proposal_decision.allowed and result.allowed and not proposal.executed,
    )
    recorder.add(
        "pipeline-galactus-still-cannot-execute",
        "pipeline_negative",
        False,
        galactus_sim.galactus.execute(proposal).allowed,
    )
    module_sim = make_sim()
    envelope = make_envelope(module_sim, "module-run-order")
    result = run_order(module_sim, envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-module-run-order", "pipeline_positive", True, result.allowed)
    result = run_order(None, envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-module-run-order-malformed", "pipeline_negative", False, result.allowed)
    full = make_sim(ledger_capacity=2, ledger_burst=10)
    for index in range(2):
        envelope = make_envelope(full, f"ledger-full-{index}")
        result = full.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        recorder.add(f"pipeline-ledger-fill-{index}", "pipeline_positive", True, result.allowed)
    envelope = make_envelope(full, "ledger-full-over")
    result = full.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add(
        "pipeline-ledger-full",
        "pipeline_negative",
        False,
        result.allowed,
        result.reason,
    )
    rate = make_sim(ledger_capacity=100, ledger_burst=2)
    for index in range(2):
        envelope = make_envelope(rate, f"rate-{index}")
        result = rate.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        recorder.add(f"pipeline-rate-fill-{index}", "pipeline_positive", True, result.allowed)
    envelope = make_envelope(rate, "rate-over")
    result = rate.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-rate-limited", "pipeline_negative", False, result.allowed, result.reason)
    rate.ledger.tick()
    envelope = make_envelope(rate, "rate-after-tick")
    result = rate.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
    recorder.add("pipeline-rate-after-tick", "pipeline_positive", True, result.allowed)


def main():
    recorder = Recorder()
    clean_code_cases(recorder)
    lattice_cases(recorder)
    quorum_cases(recorder)
    laws_cases(recorder)
    envelope_cases(recorder)
    galactus_cases(recorder)
    q9_cases(recorder)
    ledger_cases(recorder)
    cbase_cases(recorder)
    pipeline_cases(recorder)
    negative = sum(1 for case in recorder.cases if not case["expected_allowed"])
    recorder.check("sweep-negative-at-least-5000", "sweep_totals", negative >= 5000, str(negative))
    recorder.check("sweep-no-duplicate-case-ids", "sweep_totals", recorder.duplicates == 0)
    categories = {}
    for case in recorder.cases:
        bucket = categories.setdefault(
            case["category"],
            {"total": 0, "positive": 0, "negative": 0, "passed": 0, "failed": 0},
        )
        bucket["total"] += 1
        bucket["positive" if case["expected_allowed"] else "negative"] += 1
        bucket["passed" if case["passed"] else "failed"] += 1
    totals = {
        "cases": len(recorder.cases),
        "positive_expected": sum(1 for case in recorder.cases if case["expected_allowed"]),
        "negative_expected": sum(1 for case in recorder.cases if not case["expected_allowed"]),
        "passed": sum(1 for case in recorder.cases if case["passed"]),
        "failed": sum(1 for case in recorder.cases if not case["passed"]),
        "duplicate_case_ids": recorder.duplicates,
        "quorum_pass": Quorum.count_passing_vectors(),
        "quorum_total": 2048,
    }
    results = {
        "system": "Plane Omega Prime integrated local simulator",
        "date": "2026-12-18",
        "simulation_only": True,
        "paper_simulation_only": True,
        "honest_limits": [
            "HMAC-SHA256 simulation authentication only, labeled simulation",
            "ML-DSA-87 and AES-256-GCM are carried and checked as labels only in this simulator",
            "No real signing key is used and USER_SUPPLY signing is refused",
            "No AES encryption is performed by this simulator",
            "Effects authentication is a caller assertion in simulation, sensing truth is hardware and deployment work",
            "Q9 is advisory only, no physical chip, fabrication next",
            "Fabrication, real nodes, hardware-born keys, deployment and independent audit are next, not done",
        ],
        "files": [
            "plane_omega_sim.py",
            "run_simulator.py",
            "test_simulator.py",
            "results.json",
            "README.txt",
        ],
        "totals": totals,
        "categories": categories,
        "failures": recorder.failures,
        "cases": recorder.cases,
    }
    here = Path(__file__).resolve().parent
    output = here / "results.json"
    output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("Plane Omega Prime integrated local simulator")
    print("Simulation only, HMAC-SHA256 labeled simulation, USER_SUPPLY signing refused")
    for name in sorted(categories):
        bucket = categories[name]
        print(
            f"{name}: total {bucket['total']} positive {bucket['positive']} "
            f"negative {bucket['negative']} passed {bucket['passed']} failed {bucket['failed']}"
        )
    print(
        f"TOTAL cases {totals['cases']} positive {totals['positive_expected']} "
        f"negative {totals['negative_expected']} passed {totals['passed']} "
        f"failed {totals['failed']} duplicates {totals['duplicate_case_ids']}"
    )
    print(f"Quorum anti-capture pass {totals['quorum_pass']} of {totals['quorum_total']}")
    print(f"Results written to {output}")
    if recorder.failures or recorder.duplicates or totals["negative_expected"] < 5000:
        print("FAIL")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
