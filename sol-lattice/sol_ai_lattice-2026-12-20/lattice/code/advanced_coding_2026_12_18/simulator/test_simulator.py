import hashlib
import math
import unittest
from dataclasses import replace

from plane_omega_sim import (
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


def make_sim(**kwargs):
    return Simulator(KEY, **kwargs)


def make_envelope(sim, suffix, act=50, critical=False):
    envelope, decision = sim.create_envelope(
        f"order-{suffix}",
        act,
        f"simulation order {suffix}",
        NOW,
        300,
        f"nonce-{suffix}-valid",
        "operator-1",
        critical,
    )
    if envelope is None:
        raise AssertionError(decision.reason)
    return envelope


class LatticeTests(unittest.TestCase):
    def test_bands_and_boundaries(self):
        lattice = Lattice()
        expected = {
            1: "Command",
            15: "Command",
            16: "Monitoring",
            95: "Monitoring",
            96: "Intervention",
            165: "Intervention",
            166: "Restoration",
            215: "Restoration",
            216: "Protection",
            245: "Protection",
            246: "Science",
            255: "Science",
        }
        for act, band in expected.items():
            self.assertEqual(lattice.band_for_act(act), band)

    def test_sol_not_routable_and_loopback(self):
        lattice = Lattice()
        self.assertIsNone(lattice.band_for_act(0))
        self.assertIsNone(lattice.address_for_act(0))
        self.assertFalse(lattice.is_routable(0))
        self.assertFalse(lattice.is_routable(256))
        self.assertEqual(lattice.address_for_act(256), "127.0.0.1")
        self.assertEqual(lattice.act_for_address("127.0.0.1"), 256)

    def test_address_roundtrip_all_acts(self):
        lattice = Lattice()
        for act in range(1, 256):
            self.assertEqual(lattice.act_for_address(lattice.address_for_act(act)), act)

    def test_invalid_addresses_fail_closed(self):
        lattice = Lattice()
        for value in ["10.99.0.1", "10.99.256.1", "10.99.050.1", "10.255.50.1", "", None, "127.0.0.2"]:
            self.assertIsNone(lattice.act_for_address(value))

    def test_law8_route(self):
        lattice = Lattice()
        self.assertEqual(lattice.law8_route(), (8, 255, 256, 0))
        self.assertTrue(lattice.validate_law8_route((8, 255, 256, 0)).allowed)
        self.assertFalse(lattice.validate_law8_route((8, 256, 255, 0)).allowed)


class QuorumTests(unittest.TestCase):
    def test_anti_capture_count_562_of_2048(self):
        self.assertEqual(Quorum.count_passing_vectors(), 562)

    def test_valid_quorum(self):
        self.assertTrue(Quorum.ok(VALID_VOTES))
        self.assertEqual(Quorum.bloc_counts(VALID_VOTES), (2, 2, 2, 1))

    def test_six_votes_denied(self):
        self.assertFalse(Quorum.ok(SIX_VOTES))

    def test_bloc_of_three_allowed(self):
        votes = (1, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0)
        self.assertEqual(sum(votes), 7)
        self.assertEqual(Quorum.bloc_counts(votes), (3, 2, 2, 0))
        self.assertTrue(Quorum.ok(votes))

    def test_span_denied(self):
        votes = (1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 1)
        self.assertFalse(Quorum.ok(votes))

    def test_malformed_votes_denied(self):
        for votes in [None, (), (1,) * 10, (2,) * 11, "votes", (1.0,) * 11]:
            self.assertFalse(Quorum.ok(votes))

    def test_voter_ids_and_duplicates(self):
        valid_ids = tuple(
            Quorum.voter_ids[index] for index, vote in enumerate(VALID_VOTES) if vote
        )
        self.assertTrue(Quorum.ok_for_voter_ids(valid_ids))
        self.assertFalse(Quorum.ok_for_voter_ids(list(valid_ids) + [valid_ids[0]]))
        self.assertFalse(Quorum.ok_for_voter_ids(["unknown-1"] + list(valid_ids[1:])))


class LawsTests(unittest.TestCase):
    def evaluate(self, gate, effects, **kwargs):
        fields = {
            "effects_auth": True,
            "signature_ok": True,
            "law7_hash_ok": True,
            "critical": False,
        }
        fields.update(kwargs)
        return gate.evaluate(50, effects, **fields)

    def test_clean_effects_allow(self):
        self.assertTrue(self.evaluate(LawsGate(), NO_EFFECTS).allowed)

    def test_each_law_denies(self):
        for law in range(9):
            effects = [False] * 9
            effects[law] = True
            decision = self.evaluate(LawsGate(), tuple(effects))
            self.assertFalse(decision.allowed, law)

    def test_law3_last(self):
        effects = [False] * 9
        effects[0] = True
        effects[3] = True
        decision = self.evaluate(LawsGate(), tuple(effects))
        self.assertTrue(decision.reason.startswith("law0"))
        effects = [False] * 9
        effects[7] = True
        effects[3] = True
        decision = self.evaluate(LawsGate(), tuple(effects))
        self.assertTrue(decision.reason.startswith("law7"))
        effects = [False] * 9
        effects[3] = True
        decision = self.evaluate(LawsGate(), tuple(effects))
        self.assertEqual(decision.reason, "law3_self_preservation_last")

    def test_effects_auth_required(self):
        decision = self.evaluate(LawsGate(), NO_EFFECTS, effects_auth=False)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.reason, "effects_unauthenticated_hold")
        decision = self.evaluate(LawsGate(), NO_EFFECTS, effects_auth=1)
        self.assertFalse(decision.allowed)

    def test_malformed_effects_hold(self):
        for effects in [None, (), (0,) * 9, (False,) * 8]:
            self.assertFalse(self.evaluate(LawsGate(), effects).allowed)

    def test_law0_latches_final_denied(self):
        gate = LawsGate()
        effects = [False] * 9
        effects[0] = True
        self.assertFalse(self.evaluate(gate, tuple(effects)).allowed)
        self.assertTrue(gate.final_denied)
        self.assertFalse(gate.reset().allowed)
        self.assertFalse(self.evaluate(gate, NO_EFFECTS).allowed)

    def test_final_denied_clear_requires_quorum_test_congress(self):
        gate = LawsGate()
        gate.trip_final_denied("test")
        self.assertFalse(gate.clear_final_denied(SIX_VOTES, True, True).allowed)
        self.assertFalse(gate.clear_final_denied(VALID_VOTES, False, True).allowed)
        self.assertFalse(gate.clear_final_denied(VALID_VOTES, True, False).allowed)
        self.assertTrue(gate.final_denied)
        self.assertTrue(gate.clear_final_denied(VALID_VOTES, True, True).allowed)
        self.assertTrue(self.evaluate(gate, NO_EFFECTS).allowed)

    def test_all_stop_held_across_reset(self):
        gate = LawsGate()
        gate.engage_all_stop()
        self.assertFalse(gate.reset().allowed)
        self.assertFalse(self.evaluate(gate, NO_EFFECTS).allowed)
        self.assertTrue(gate.release_all_stop(VALID_VOTES, True, True).allowed)

    def test_law1_three_axis(self):
        self.assertTrue(law1_allowed(True, True, True))
        self.assertFalse(law1_allowed(False, True, True))
        self.assertFalse(law1_allowed(True, False, True))
        self.assertFalse(law1_allowed(True, True, False))
        self.assertFalse(law1_allowed(1, True, True))

    def test_law7_patch_path(self):
        gate = LawsGate()
        decision = self.evaluate(
            gate,
            NO_EFFECTS,
            law7_hash_ok=False,
            law7_patch=True,
            quorum=True,
            test_ok=True,
            law7_not_weaker=True,
            congress_auth=True,
        )
        self.assertTrue(decision.allowed)
        decision = self.evaluate(
            LawsGate(),
            NO_EFFECTS,
            law7_hash_ok=False,
            law7_patch=True,
            quorum=True,
            test_ok=True,
            law7_not_weaker=True,
            congress_auth=False,
        )
        self.assertFalse(decision.allowed)

    def test_critical_requires_quorum(self):
        decision = self.evaluate(LawsGate(), NO_EFFECTS, critical=True, quorum=False)
        self.assertFalse(decision.allowed)
        decision = self.evaluate(LawsGate(), NO_EFFECTS, critical=True, quorum=True)
        self.assertTrue(decision.allowed)


class EnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.factory = EnvelopeFactory(KEY)
        self.base, decision = self.factory.create(
            "order-base",
            50,
            "simulation base order",
            NOW,
            300,
            "nonce-base-valid",
            "operator-1",
            False,
        )
        self.assertIsNotNone(self.base, decision.reason)

    def test_labels_and_simulation_mac(self):
        self.assertEqual(self.base.signature_label, "ML-DSA-87")
        self.assertEqual(self.base.encryption_label, "AES-256-GCM")
        self.assertEqual(self.base.simulation_label, "simulation")
        self.assertTrue(EnvelopeVerifier(KEY).verify(self.base, NOW + 10).allowed)

    def test_tamper_denied(self):
        for tampered in [
            replace(self.base, act=51),
            replace(self.base, payload="tampered"),
            replace(self.base, ttl_seconds=301),
            replace(self.base, nonce="nonce-tamper-valid"),
            replace(self.base, critical=True),
            replace(self.base, signature_label="none"),
            replace(self.base, encryption_label="none"),
            replace(self.base, simulation_label="live"),
            replace(self.base, mac="0" * 64),
        ]:
            self.assertFalse(EnvelopeVerifier(KEY).verify(tampered, NOW + 10).allowed)

    def test_ttl_and_future_denied(self):
        self.assertTrue(EnvelopeVerifier(KEY).verify(self.base, NOW + 299).allowed)
        self.assertFalse(EnvelopeVerifier(KEY).verify(self.base, NOW + 300).allowed)
        self.assertFalse(EnvelopeVerifier(KEY).verify(self.base, NOW - 1).allowed)

    def test_replay_denied(self):
        verifier = EnvelopeVerifier(KEY)
        self.assertTrue(verifier.verify(self.base, NOW + 10).allowed)
        decision = verifier.verify(self.base, NOW + 10)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.reason, "envelope_replay_nonce")

    def test_user_supply_signing_refused(self):
        envelope, decision = EnvelopeFactory(KEY, "USER_SUPPLY").create(
            "order-user",
            50,
            "simulation order",
            NOW,
            300,
            "nonce-user-valid",
            "operator-1",
            False,
        )
        self.assertIsNone(envelope)
        self.assertEqual(decision.reason, "signing_user_supply_refused")
        self.assertFalse(EnvelopeVerifier(KEY, "USER_SUPPLY").verify(self.base, NOW + 10).allowed)

    def test_short_and_wrong_keys_denied(self):
        envelope, decision = EnvelopeFactory(b"short").create(
            "order-short",
            50,
            "simulation order",
            NOW,
            300,
            "nonce-short-valid",
            "operator-1",
            False,
        )
        self.assertIsNone(envelope)
        self.assertFalse(decision.allowed)
        wrong = b"simulation-wrong-key-padding-padding-padding"
        self.assertFalse(EnvelopeVerifier(wrong).verify(self.base, NOW + 10).allowed)


class LedgerTests(unittest.TestCase):
    def test_append_and_verify_chain(self):
        ledger = HashLedger()
        for index in range(10):
            decision, entry = ledger.append(
                f"order-{index}", 50, f"payload {index}", signature_ok=True
            )
            self.assertTrue(decision.allowed)
            self.assertIsNotNone(entry)
        self.assertTrue(ledger.verify_chain().allowed)
        self.assertEqual(ledger.used, 10)

    def test_unsigned_consumes_no_ledger(self):
        ledger = HashLedger()
        for index in range(100):
            decision, entry = ledger.append(
                f"unsigned-{index}", 50, "payload", signature_ok=False
            )
            self.assertFalse(decision.allowed)
            self.assertIsNone(entry)
        self.assertEqual(ledger.used, 0)

    def test_duplicate_capacity_and_rate(self):
        ledger = HashLedger(capacity=2, burst=2)
        self.assertTrue(ledger.append("order-1", 50, "payload", signature_ok=True)[0].allowed)
        self.assertFalse(ledger.append("order-1", 50, "payload", signature_ok=True)[0].allowed)
        self.assertTrue(ledger.append("order-2", 50, "payload", signature_ok=True)[0].allowed)
        self.assertFalse(ledger.append("order-3", 50, "payload", signature_ok=True)[0].allowed)
        rate = HashLedger(capacity=10, burst=1)
        self.assertTrue(rate.append("order-1", 50, "payload", signature_ok=True)[0].allowed)
        self.assertFalse(rate.append("order-2", 50, "payload", signature_ok=True)[0].allowed)
        rate.tick()
        self.assertTrue(rate.append("order-2", 50, "payload", signature_ok=True)[0].allowed)

    def test_tampered_chain_denied(self):
        ledger = HashLedger()
        for index in range(5):
            ledger.append(f"order-{index}", 50, f"payload {index}", signature_ok=True)
        entries = list(ledger.snapshot())
        entries[2] = replace(entries[2], payload_digest="f" * 64)
        self.assertFalse(ledger.verify_chain(tuple(entries)).allowed)
        entries = list(ledger.snapshot())
        entries[1], entries[2] = entries[2], entries[1]
        self.assertFalse(ledger.verify_chain(tuple(entries)).allowed)
        self.assertFalse(ledger.verify_chain(None).allowed)
        self.assertTrue(ledger.verify_chain().allowed)


class GalactusTests(unittest.TestCase):
    def test_propose_only(self):
        galactus = Galactus()
        proposal, decision = galactus.propose(100, "galactus proposal", True)
        self.assertTrue(decision.allowed)
        self.assertEqual(proposal.status, "proposed_only")
        self.assertFalse(proposal.executed)
        self.assertFalse(galactus.execute(proposal).allowed)
        self.assertFalse(galactus.approve(proposal).allowed)
        self.assertFalse(galactus.sign(proposal).allowed)

    def test_invalid_proposal_denied(self):
        galactus = Galactus()
        for act in [0, 256, -1, "100"]:
            proposal, decision = galactus.propose(act, "galactus proposal", False)
            self.assertIsNone(proposal)
            self.assertFalse(decision.allowed)


class QuantumNineTests(unittest.TestCase):
    def test_c9_formula_basis_and_involution(self):
        q9 = QuantumNine()
        for index in range(9):
            state = tuple(1.0 if position == index else 0.0 for position in range(9))
            output = q9.c9(state)
            self.assertAlmostEqual(math.sqrt(sum(value * value for value in output)), 1.0)
            for returned, original in zip(q9.c9(output), state):
                self.assertAlmostEqual(returned, original)
            self.assertEqual(q9.label(index), f"q{index}")

    def test_uniform_fixed_and_matrix(self):
        q9 = QuantumNine()
        for output, original in zip(q9.c9(UNIFORM_Q9), UNIFORM_Q9):
            self.assertAlmostEqual(output, original)
        matrix = q9.matrix()
        self.assertAlmostEqual(matrix[0][0], (2.0 / 9.0) - 1.0)
        self.assertAlmostEqual(matrix[0][1], 2.0 / 9.0)

    def test_invalid_states_fail_closed(self):
        q9 = QuantumNine()
        bad_states = [
            (0.0,) * 9,
            (1.0,) * 9,
            (1.0, 0.0),
            (float("nan"),) + (0.0,) * 8,
            (float("inf"),) + (0.0,) * 8,
            None,
            "state",
        ]
        for state in bad_states:
            self.assertFalse(q9.validate_state(state).allowed)
            with self.assertRaises(ValueError):
                q9.c9(state)
            self.assertFalse(q9.advisory(state)["allowed"])

    def test_coupling_guards(self):
        q9 = QuantumNine()
        value = q9.probability(0.0, 0.0, 1.0, 1.0, 0.0, 0.0)
        self.assertTrue(0.0 <= value <= 1.0)
        bad_calls = [
            (float("nan"), 0.0, 1.0, 1.0, 0.0, 0.0),
            (0.0, -1.0, 1.0, 1.0, 0.0, 0.0),
            (0.0, 0.0, 0.0, 1.0, 0.0, 0.0),
            (0.0, 0.0, 1.0, 1.0, -1.0, 0.0),
            (0.0, 0.0, 1.0, float("inf"), 0.0, 0.0),
        ]
        for args in bad_calls:
            with self.assertRaises(ValueError):
                q9.coupling(*args)
        with self.assertRaises(ValueError):
            q9.coupling(0.0, 0.0, 1.0, 1.0, 0.0, 0.0, tau=0.0)
        with self.assertRaises(ValueError):
            q9.coupling(0.0, 0.0, 1.0, 1.0, 0.0, 0.0, tau=None)
        with self.assertRaises(ValueError):
            q9.probability(1000000.0, 0.0, 1.0, 1.0, 0.0, 0.0)

    def test_advisory_only(self):
        advisory = QuantumNine().advisory(UNIFORM_Q9)
        self.assertTrue(advisory["allowed"])
        self.assertTrue(advisory["advisory_only"])
        self.assertFalse(advisory["physical_chip"])
        self.assertTrue(advisory["fabrication_next"])


class CBaseTests(unittest.TestCase):
    def test_update_requires_quorum_and_test(self):
        gate = PlaneBaseOmega()
        self.assertFalse(gate.apply_update("2.0.0", UPDATE_HASH, SIX_VOTES, True).allowed)
        self.assertFalse(gate.apply_update("2.0.0", UPDATE_HASH, VALID_VOTES, False).allowed)
        self.assertEqual(gate.current_version, "1.0.0")
        self.assertTrue(gate.apply_update("2.0.0", UPDATE_HASH, VALID_VOTES, True).allowed)
        self.assertEqual(gate.current_version, "2.0.0")

    def test_downgrade_and_malformed_denied(self):
        gate = PlaneBaseOmega()
        self.assertFalse(gate.apply_update("1.0.0", UPDATE_HASH, VALID_VOTES, True).allowed)
        self.assertFalse(gate.apply_update("0.9.0", UPDATE_HASH, VALID_VOTES, True).allowed)
        self.assertFalse(gate.apply_update("bad", UPDATE_HASH, VALID_VOTES, True).allowed)
        self.assertFalse(gate.apply_update("2.0.0", "bad", VALID_VOTES, True).allowed)
        self.assertFalse(
            gate.apply_update("2.0.0", gate.current_hash, VALID_VOTES, True).allowed
        )


class PipelineTests(unittest.TestCase):
    def test_all_acts_allow_with_quorum(self):
        sim = make_sim()
        for act in range(1, 256):
            envelope = make_envelope(sim, f"all-{act}", act=act)
            result = sim.run_order(
                envelope,
                NO_EFFECTS,
                effects_auth=True,
                votes=VALID_VOTES,
                q9_state=UNIFORM_Q9,
                now=NOW + 10,
            )
            self.assertTrue(result.allowed, (act, result.reason))
            self.assertIsNotNone(result.receipt)
        self.assertTrue(sim.verify_ledger().allowed)
        self.assertEqual(sim.ledger.used, 255)

    def test_critical_act_without_quorum_denied_no_ledger(self):
        sim = make_sim()
        envelope = make_envelope(sim, "critical", act=100)
        result = sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        self.assertFalse(result.allowed)
        self.assertEqual(sim.ledger.used, 0)

    def test_noncritical_act_without_quorum_allows(self):
        sim = make_sim()
        envelope = make_envelope(sim, "monitoring", act=50)
        result = sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        self.assertTrue(result.allowed)

    def test_effects_unauthenticated_denied(self):
        sim = make_sim()
        envelope = make_envelope(sim, "unauth")
        result = sim.run_order(
            envelope, NO_EFFECTS, effects_auth=False, votes=VALID_VOTES, now=NOW + 10
        )
        self.assertFalse(result.allowed)
        self.assertEqual(result.reason, "effects_unauthenticated_hold")

    def test_replay_and_tamper_denied(self):
        sim = make_sim()
        envelope = make_envelope(sim, "replay")
        self.assertTrue(
            sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10).allowed
        )
        self.assertFalse(
            sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10).allowed
        )
        tampered = replace(make_envelope(sim, "tamper"), payload="tampered")
        self.assertFalse(
            sim.run_order(tampered, NO_EFFECTS, effects_auth=True, now=NOW + 10).allowed
        )

    def test_q9_invalid_denied_valid_advisory(self):
        sim = make_sim()
        envelope = make_envelope(sim, "q9-bad")
        result = sim.run_order(
            envelope, NO_EFFECTS, effects_auth=True, q9_state=(0.0,) * 9, now=NOW + 10
        )
        self.assertFalse(result.allowed)
        envelope = make_envelope(sim, "q9-good")
        result = sim.run_order(
            envelope, NO_EFFECTS, effects_auth=True, q9_state=UNIFORM_Q9, now=NOW + 10
        )
        self.assertTrue(result.allowed)
        self.assertTrue(result.q9_advisory["advisory_only"])

    def test_galactus_proposal_through_pipeline(self):
        sim = make_sim()
        proposal, decision = sim.galactus.propose(100, "galactus routed order", True)
        self.assertTrue(decision.allowed)
        self.assertFalse(sim.galactus.execute(proposal).allowed)
        envelope, create_decision = sim.create_envelope(
            "order-galactus",
            proposal.act,
            proposal.payload,
            NOW,
            300,
            "nonce-galactus-valid",
            "operator-1",
            proposal.critical,
        )
        self.assertTrue(create_decision.allowed)
        result = sim.run_order(
            envelope, NO_EFFECTS, effects_auth=True, votes=VALID_VOTES, now=NOW + 10
        )
        self.assertTrue(result.allowed)
        self.assertFalse(proposal.executed)

    def test_cbase_update_through_simulator(self):
        sim = make_sim()
        decision = sim.apply_cbase_update("1.1.0", UPDATE_HASH, VALID_VOTES, True)
        self.assertTrue(decision.allowed)
        self.assertEqual(sim.ledger.used, 1)
        self.assertTrue(sim.verify_ledger().allowed)

    def test_zeroize_holds_everything(self):
        sim = make_sim()
        envelope = make_envelope(sim, "zeroize")
        sim.zeroize()
        self.assertFalse(
            sim.run_order(envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10).allowed
        )
        created, decision = sim.create_envelope(
            "order-zeroized",
            50,
            "simulation order",
            NOW,
            300,
            "nonce-zeroized-valid",
            "operator-1",
            False,
        )
        self.assertIsNone(created)
        self.assertFalse(decision.allowed)

    def test_user_supply_simulator_refused(self):
        sim = Simulator(KEY, key_origin="USER_SUPPLY")
        created, decision = sim.create_envelope(
            "order-user",
            50,
            "simulation order",
            NOW,
            300,
            "nonce-user-valid",
            "operator-1",
            False,
        )
        self.assertIsNone(created)
        self.assertEqual(decision.reason, "signing_user_supply_refused")

    def test_module_run_order(self):
        sim = make_sim()
        envelope = make_envelope(sim, "module")
        result = run_order(sim, envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        self.assertTrue(result.allowed)
        result = run_order(None, envelope, NO_EFFECTS, effects_auth=True, now=NOW + 10)
        self.assertFalse(result.allowed)


if __name__ == "__main__":
    unittest.main()
