import base64
import copy
import unittest
from concurrent.futures import ThreadPoolExecutor

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA87PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from bitcoin_lattice_q9 import (
    BTC_HALVING_INTERVAL,
    MAX_PAYLOAD_BYTES,
    ReplayError,
    ReplayGuard,
    VerifiedEnvelope,
    band,
    decide,
    envelope,
    issued_btc,
    open_envelope,
    q9_score,
    subsidy_btc,
    wrap,
)


class BitcoinLatticeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.signing_key = MLDSA87PrivateKey.generate()
        cls.encryption_key = AESGCM.generate_key(bit_length=256)

    def seal(self, payload=None, act=255):
        if payload is None:
            payload = {"act": act, "harms_earth": False}
        return envelope(
            act,
            payload,
            encryption_key=self.encryption_key,
            signing_key=self.signing_key,
        )

    def open(self, packet, replay_guard=None, key=None, verification_key=None):
        return open_envelope(
            packet,
            encryption_key=key or self.encryption_key,
            verification_key=verification_key or self.signing_key.public_key(),
            replay_guard=replay_guard or ReplayGuard(),
        )

    def test_round_trip_encrypts_and_authenticates_order(self):
        packet = self.seal()
        self.assertNotIn("act", packet)
        verified = self.open(packet)
        self.assertEqual(verified.payload["act"], 255)
        self.assertEqual(verified.header["encryption_algorithm"], "AES-256-GCM")
        self.assertEqual(verified.header["signature_algorithm"], "ML-DSA-87")

    def test_decision_requires_verified_envelope(self):
        verified = self.open(self.seal())
        self.assertIsInstance(verified, VerifiedEnvelope)
        result = decide(verified, 7)
        self.assertEqual(result["decision"], "ACT")
        self.assertTrue(result["signature_verified"])
        self.assertTrue(result["simulation_only"])
        with self.assertRaises(TypeError):
            decide({"act": 255, "signed": True}, 11)

    def test_verified_envelope_can_drive_only_one_decision(self):
        verified = self.open(self.seal())
        self.assertEqual(decide(verified, 7)["decision"], "ACT")
        with self.assertRaises(ReplayError):
            decide(verified, 7)

    def test_policy_or_quorum_failure_holds(self):
        self.assertEqual(decide(self.open(self.seal()), 6)["decision"], "HOLD")
        harmful = self.seal({"act": 255, "harms_earth": True})
        self.assertEqual(decide(self.open(harmful), 11)["decision"], "HOLD")
        funded = self.seal({"act": 255, "mainnet_funds": True})
        self.assertEqual(decide(self.open(funded), 11)["decision"], "HOLD")
        malformed = self.seal({"act": 255, "information_intact": "false"})
        self.assertEqual(decide(self.open(malformed), 11)["decision"], "HOLD")

    def test_tampered_ciphertext_fails_signature_verification(self):
        packet = self.seal()
        ciphertext = bytearray(base64.b64decode(packet["ciphertext"]))
        ciphertext[0] ^= 1
        packet["ciphertext"] = base64.b64encode(ciphertext).decode("ascii")
        with self.assertRaises(InvalidSignature):
            self.open(packet)

    def test_wrong_signer_is_rejected(self):
        packet = self.seal()
        other_key = MLDSA87PrivateKey.generate()
        with self.assertRaises(InvalidSignature):
            self.open(packet, verification_key=other_key.public_key())

    def test_wrong_encryption_key_fails_authentication(self):
        packet = self.seal()
        with self.assertRaises(InvalidTag):
            self.open(packet, key=AESGCM.generate_key(bit_length=256))

    def test_replay_is_rejected_by_shared_guard(self):
        packet = self.seal()
        guard = ReplayGuard()
        self.open(packet, replay_guard=guard)
        with self.assertRaises(ReplayError):
            self.open(packet, replay_guard=guard)

    def test_concurrent_replays_only_accept_once(self):
        packet = self.seal()
        guard = ReplayGuard()

        def consume(_):
            try:
                self.open(packet, replay_guard=guard)
                return "accepted"
            except ReplayError:
                return "rejected"

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(consume, range(2)))
        self.assertCountEqual(results, ["accepted", "rejected"])

    def test_invalid_packet_does_not_consume_replay_capacity(self):
        guard = ReplayGuard(max_entries=1)
        packet = self.seal()
        tampered = copy.deepcopy(packet)
        ciphertext = bytearray(base64.b64decode(tampered["ciphertext"]))
        ciphertext[0] ^= 1
        tampered["ciphertext"] = base64.b64encode(ciphertext).decode("ascii")
        with self.assertRaises(InvalidSignature):
            self.open(tampered, replay_guard=guard)
        self.open(packet, replay_guard=guard)
        with self.assertRaises(ReplayError):
            self.open(self.seal(), replay_guard=guard)

    def test_malformed_header_is_rejected(self):
        packet = self.seal()
        packet["header"]["version"] = True
        with self.assertRaises(ValueError):
            self.open(packet)

    def test_verified_envelope_is_immutable_and_not_publicly_constructible(self):
        verified = self.open(self.seal({"act": 255, "nested": {"value": 1}}))
        with self.assertRaises(TypeError):
            VerifiedEnvelope({}, {})
        with self.assertRaises(TypeError):
            verified.payload["act"] = 1
        with self.assertRaises(TypeError):
            verified.payload["nested"]["value"] = 2

    def test_payload_act_must_match_signed_header(self):
        with self.assertRaises(ValueError):
            self.seal({"act": 1}, act=255)

    def test_invalid_envelope_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            envelope(999, {"act": 999}, encryption_key=self.encryption_key,
                     signing_key=self.signing_key)
        with self.assertRaises(ValueError):
            envelope(255, {"not-json": float("nan")},
                     encryption_key=self.encryption_key,
                     signing_key=self.signing_key)
        with self.assertRaises(ValueError):
            envelope(255, {}, encryption_key=b"short", signing_key=self.signing_key)
        with self.assertRaises(TypeError):
            envelope(255, [], encryption_key=self.encryption_key,
                     signing_key=self.signing_key)
        with self.assertRaises(ValueError):
            envelope(255, {"data": "x" * MAX_PAYLOAD_BYTES},
                     encryption_key=self.encryption_key,
                     signing_key=self.signing_key)

    def test_invalid_nonce_encoding_is_rejected(self):
        packet = self.seal()
        packet["nonce"] = "AA"
        with self.assertRaises(ValueError):
            self.open(packet)

    def test_quorum_count_is_validated(self):
        verified = self.open(self.seal())
        for value in (-1, 12, 7.5, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                decide(verified, value)


class BitcoinMathTests(unittest.TestCase):
    def test_existing_protocol_basics(self):
        self.assertEqual(wrap(256), 0)
        self.assertEqual(band(1), "Command")
        self.assertEqual(band(255), "Science")
        self.assertEqual(subsidy_btc(0), 50.0)
        self.assertEqual(subsidy_btc(840000), 3.125)
        self.assertEqual(issued_btc(840000), 19687500.0)

    def test_halving_boundaries(self):
        self.assertEqual(subsidy_btc(BTC_HALVING_INTERVAL - 1), 50.0)
        self.assertEqual(subsidy_btc(BTC_HALVING_INTERVAL), 25.0)
        self.assertEqual(subsidy_btc(BTC_HALVING_INTERVAL * 33), 0.0)

    def test_block_height_validation(self):
        for height in (-1, 1.5, True):
            with self.subTest(height=height), self.assertRaises(ValueError):
                subsidy_btc(height)
            with self.subTest(height=height), self.assertRaises(ValueError):
                issued_btc(height)

    def test_q9_scores_require_finite_candidates(self):
        self.assertEqual(q9_score([0.1, 0.5, 0.9])["best"], 0.9)
        for candidates in ([], [float("nan")], [True]):
            with self.subTest(candidates=candidates), self.assertRaises(ValueError):
                q9_score(candidates)


if __name__ == "__main__":
    unittest.main()
