import copy
import unittest
from act_lifecycle import BANDS, HardwareKeyInterface, Lattice, Reject, SimulatedSigner, UserSupplyRequired, ZeroBarrier, band_of, build_full_lattice, fedwire_region, wireguard_address


def small():
    lattice = Lattice()
    for act in (1, 8, 16, 96, 168, 216, 246, 255):
        lattice.enrol(act, SimulatedSigner("test-act-" + str(act)))
    return lattice


class TestBandsAndAddressing(unittest.TestCase):
    def test_every_act_band_and_vlan(self):
        for act in range(1, 256):
            name, vlan = band_of(act)
            self.assertIn(name, ("Command", "Monitoring", "Intervention", "Restoration", "Protection", "Science"))
            self.assertIn(vlan, (8, 16, 96, 168, 216, 246))
            self.assertEqual(wireguard_address(act), "10.99.1." + str(act))

    def test_band_counts(self):
        counts = {}
        for act in range(1, 256):
            counts[band_of(act)[0]] = counts.get(band_of(act)[0], 0) + 1
        self.assertEqual(counts, {"Command": 15, "Monitoring": 80, "Intervention": 70, "Restoration": 50, "Protection": 30, "Science": 10})

    def test_band_edges(self):
        edges = [(1, "Command"), (15, "Command"), (16, "Monitoring"), (95, "Monitoring"), (96, "Intervention"), (165, "Intervention"), (166, "Restoration"), (215, "Restoration"), (216, "Protection"), (245, "Protection"), (246, "Science"), (255, "Science")]
        for act, name in edges:
            self.assertEqual(band_of(act)[0], name)

    def test_sol_and_loopback(self):
        self.assertEqual(band_of(0), ("Sol", None))
        self.assertEqual(band_of(256), ("ZERO loopback", None))
        self.assertEqual(wireguard_address(256), "127.0.0.1")
        with self.assertRaises(Reject):
            wireguard_address(0)

    def test_out_of_range(self):
        for act in (-1, 257, 1000):
            with self.assertRaises(Reject):
                band_of(act)

    def test_no_10255_anywhere(self):
        for act in range(1, 256):
            self.assertNotIn("10.255", wireguard_address(act))


class TestEnrolment(unittest.TestCase):
    def test_full_enrolment_255(self):
        lattice = build_full_lattice("full")
        self.assertEqual(len(lattice.enrolled), 255)
        self.assertTrue(lattice.check_invariants())

    def test_sol_cannot_enrol(self):
        with self.assertRaises(Reject):
            Lattice().enrol(0, SimulatedSigner("x"))

    def test_loopback_cannot_enrol(self):
        with self.assertRaises(Reject):
            Lattice().enrol(256, SimulatedSigner("x"))

    def test_duplicate_enrol_rejected(self):
        lattice = small()
        with self.assertRaises(Reject):
            lattice.enrol(1, SimulatedSigner("again"))

    def test_hardware_interface_fails_closed(self):
        interface = HardwareKeyInterface()
        with self.assertRaises(UserSupplyRequired):
            interface.sign(b"message")
        with self.assertRaises(UserSupplyRequired):
            interface.verify(b"message", "signature")

    def test_simulated_identity_labelled(self):
        self.assertTrue(SimulatedSigner("a").public_id.startswith("SIM-ML-DSA-87-INTERFACE-"))

    def test_deterministic_signer(self):
        self.assertEqual(SimulatedSigner("same").sign(b"m"), SimulatedSigner("same").sign(b"m"))
        self.assertNotEqual(SimulatedSigner("same").sign(b"m"), SimulatedSigner("other").sign(b"m"))


class TestLifecycle(unittest.TestCase):
    def test_representative_each_band(self):
        lattice = small()
        pairs = [(1, 8), (16, 96), (96, 168), (168, 216), (216, 246), (246, 255)]
        for index, pair in enumerate(pairs):
            envelope = lattice.make_envelope(pair[0], pair[1], "STATUS", "ok", "n" + str(index), 10, 5)
            receipt = lattice.submit(envelope, 11)
            self.assertEqual(receipt["payload"], "ok")
        self.assertEqual(lattice.accepted, 6)
        self.assertTrue(lattice.verify_ledger())

    def test_all_255_acts_send(self):
        lattice = build_full_lattice("all-send")
        for act in range(1, 256):
            destination = act % 255 + 1
            envelope = lattice.make_envelope(act, destination, "REPORT", "act " + str(act), "nonce-" + str(act), 0, 10)
            lattice.submit(envelope, 1)
        self.assertEqual(lattice.accepted, 255)
        self.assertEqual(len(lattice.ledger), 255)
        self.assertTrue(lattice.check_invariants())

    def test_loopback_256(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 256, "STATUS", "loop", "loop1", 0, 5)
        receipt = lattice.submit(envelope, 1)
        self.assertTrue(receipt["loopback"])

    def test_sol_destination_rejected(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 0, "STATUS", "x", "sol1", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)
        self.assertEqual(lattice.routed_to_sol, 0)

    def test_unenrolled_source_and_destination(self):
        lattice = small()
        with self.assertRaises(Reject):
            lattice.make_envelope(2, 8, "STATUS", "x", "u1", 0, 5)
        envelope = lattice.make_envelope(8, 2, "STATUS", "x", "u2", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_replay_rejected(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "same", 0, 5)
        lattice.submit(envelope, 1)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_bad_signature_rejected(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "sig1", 0, 5)
        envelope.signature = "0" * 64
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_tampered_ciphertext_rejected(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "tam1", 0, 5)
        envelope.ciphertext = "ff"
        envelope.signature = lattice.enrolled[8].sign(__import__("act_lifecycle").canonical(envelope.body()))
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_ttl_expired_and_early(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "ttl1", 10, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 16)
        envelope2 = lattice.make_envelope(8, 16, "STATUS", "x", "ttl2", 10, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope2, 9)

    def test_ttl_boundary_accepted(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "ttlb", 10, 5)
        self.assertEqual(lattice.submit(envelope, 15)["payload"], "x")

    def test_each_law_violation_blocked(self):
        for law in range(0, 9):
            lattice = small()
            envelope = lattice.make_envelope(8, 16, "STATUS", "x", "law" + str(law), 0, 5, law_violations=(law,))
            with self.assertRaises(Reject):
                lattice.submit(envelope, 1)

    def test_cage_blocks_unknown_command(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "LAUNCH", "x", "cage1", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_oversize_payload_blocked(self):
        lattice = small()
        with self.assertRaises(Reject):
            lattice.make_envelope(8, 16, "STATUS", "x" * 4097, "big1", 0, 5)

    def test_quorum_short_and_exact_and_over(self):
        for votes in (0, 6, 12):
            lattice = small()
            envelope = lattice.make_envelope(8, 16, "INTERVENE", "x", "q" + str(votes), 0, 5, critical=True)
            with self.assertRaises(Reject):
                lattice.submit(envelope, 1, quorum_votes=votes)
        for votes in (7, 11):
            lattice = small()
            envelope = lattice.make_envelope(8, 16, "INTERVENE", "x", "qok" + str(votes), 0, 5, critical=True)
            self.assertEqual(lattice.submit(envelope, 1, quorum_votes=votes)["payload"], "x")

    def test_noncritical_needs_no_quorum(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "nc1", 0, 5)
        self.assertEqual(lattice.submit(envelope, 1)["payload"], "x")

    def test_withdrawal_then_blocked_nonce(self):
        lattice = small()
        withdraw = lattice.make_envelope(8, 16, "WITHDRAW", "future-nonce", "w1", 0, 5)
        lattice.submit(withdraw, 1)
        blocked = lattice.make_envelope(8, 16, "STATUS", "x", "future-nonce", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(blocked, 1)

    def test_ledger_tamper_detected(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "led1", 0, 5)
        lattice.submit(envelope, 1)
        lattice.ledger[0]["entry"]["command"] = "INTERVENE"
        self.assertFalse(lattice.verify_ledger())

    def test_ledger_chain_links(self):
        lattice = small()
        for index in range(5):
            envelope = lattice.make_envelope(8, 16, "STATUS", "x", "chain" + str(index), 0, 5)
            lattice.submit(envelope, 1)
        for index in range(1, 5):
            self.assertEqual(lattice.ledger[index]["previous"], lattice.ledger[index - 1]["hash"])

    def test_all_stop_requires_quorum_and_zeroizes(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "ALL_STOP", "stop", "stop1", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1, quorum_votes=6)
        envelope2 = lattice.make_envelope(8, 16, "ALL_STOP", "stop", "stop2", 0, 5)
        lattice.submit(envelope2, 1, quorum_votes=7)
        self.assertTrue(lattice.stopped)
        for signer in lattice.enrolled.values():
            self.assertTrue(signer.zeroized)
            self.assertEqual(bytes(signer.secret), bytes(32))

    def test_after_all_stop_only_loopback_path_checked(self):
        lattice = small()
        envelope = lattice.make_envelope(16, 96, "STATUS", "x", "after1", 0, 5)
        stop = lattice.make_envelope(8, 16, "ALL_STOP", "stop", "s1", 0, 5)
        lattice.submit(stop, 1, quorum_votes=11)
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)

    def test_rejected_does_not_consume_nonce_or_ledger(self):
        lattice = small()
        envelope = lattice.make_envelope(8, 16, "STATUS", "x", "retry1", 0, 5, law_violations=(1,))
        with self.assertRaises(Reject):
            lattice.submit(envelope, 1)
        self.assertEqual(len(lattice.ledger), 0)
        good = lattice.make_envelope(8, 16, "STATUS", "x", "retry1", 0, 5)
        self.assertEqual(lattice.submit(good, 1)["payload"], "x")


class TestZeroBarrier(unittest.TestCase):
    def test_each_sector_alone_never_trips(self):
        for sector in ("markets", "banking", "chips", "computers", "housing", "utilities"):
            barrier = ZeroBarrier()
            for tick in range(10):
                result = barrier.tick((sector,))
                self.assertFalse(result["tripped"])
                self.assertEqual(result["u_t"], 0)

    def test_every_pair_trips(self):
        sectors = ("markets", "banking", "chips", "computers", "housing", "utilities")
        pairs = 0
        for first in range(len(sectors)):
            for second in range(first + 1, len(sectors)):
                barrier = ZeroBarrier()
                self.assertTrue(barrier.tick((sectors[first], sectors[second]))["tripped"])
                pairs += 1
        self.assertEqual(pairs, 15)

    def test_three_calm_ticks_clear(self):
        barrier = ZeroBarrier()
        barrier.tick(("markets", "banking"))
        self.assertTrue(barrier.tick(())["tripped"])
        self.assertTrue(barrier.tick(("markets",))["tripped"])
        self.assertFalse(barrier.tick(())["tripped"])

    def test_stress_resets_calm_count(self):
        barrier = ZeroBarrier()
        barrier.tick(("markets", "banking"))
        barrier.tick(())
        barrier.tick(())
        barrier.tick(("chips", "computers"))
        self.assertTrue(barrier.tick(())["tripped"])
        self.assertTrue(barrier.tick(())["tripped"])
        self.assertFalse(barrier.tick(())["tripped"])

    def test_unknown_sector_rejected(self):
        with self.assertRaises(Reject):
            ZeroBarrier().tick(("markets", "unknown"))

    def test_tripped_blocks_sector_control_only(self):
        lattice = small()
        lattice.barrier.tick(("markets", "banking"))
        control = lattice.make_envelope(8, 16, "SECTOR_CONTROL", "trade", "zb1", 0, 5)
        with self.assertRaises(Reject):
            lattice.submit(control, 1)
        status = lattice.make_envelope(8, 16, "STATUS", "observe", "zb2", 0, 5)
        self.assertEqual(lattice.submit(status, 1)["payload"], "observe")

    def test_fedwire_region_only(self):
        self.assertEqual(fedwire_region("01"), "Boston region")
        self.assertEqual(fedwire_region("12"), "San Francisco region")
        self.assertEqual(fedwire_region("99"), "unknown region")


class TestAdversarialSweep(unittest.TestCase):
    def test_deterministic_mixed_sweep(self):
        lattice = build_full_lattice("sweep-seed-2026-12-19")
        accepted = 0
        rejected = 0
        for index in range(2550):
            source = index % 255 + 1
            destination = (index * 37) % 255 + 1
            mode = index % 10
            if mode == 0:
                destination = 0
            law = (index % 9,) if mode == 1 else ()
            envelope = lattice.make_envelope(source, destination, "STATUS", "payload-" + str(index), "sweep-" + str(index), 0, 100, critical=(mode == 2), law_violations=law)
            if mode == 3:
                envelope.signature = "f" * 64
            try:
                lattice.submit(envelope, 50, quorum_votes=6 if mode == 2 else 0)
                accepted += 1
            except Reject:
                rejected += 1
        self.assertEqual(accepted + rejected, 2550)
        self.assertEqual(accepted, lattice.accepted)
        self.assertEqual(rejected, lattice.rejected)
        self.assertTrue(lattice.check_invariants())
        self.assertGreater(accepted, 1500)
        self.assertGreater(rejected, 900)


if __name__ == "__main__":
    unittest.main(verbosity=2)
