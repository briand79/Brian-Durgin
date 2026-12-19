
import hashlib
import unittest
from crypto_complete import *

class CryptoCompleteTests(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual(ML_DSA_87_PUBLIC_KEY_BYTES, 2592)
        self.assertEqual(ML_KEM_1024_PUBLIC_KEY_BYTES, 1568)
        self.assertEqual(AES_256_KEY_BYTES, 32)
    def test_hkdf(self):
        left = hkdf_sha384(b"a" * 32, b"salt", b"info", 64)
        right = hkdf_sha384(b"a" * 32, b"salt", b"info", 64)
        self.assertEqual(left, right)
        self.assertEqual(len(left), 64)
    def test_kmac_domain(self):
        self.assertNotEqual(kmac256(b"k", b"data", 32, b"A"), kmac256(b"k", b"data", 32, b"B"))
    def test_drbg(self):
        drbg = HashDrbg(b"e" * 32, b"n" * 16, b"SOL")
        self.assertNotEqual(drbg.generate(32), drbg.generate(32))
    def test_kem_simulation(self):
        kem = SimulationKem(b"s" * 32)
        ciphertext, shared = kem.encapsulate(b"r" * 32)
        self.assertEqual(len(ciphertext), 1568)
        self.assertEqual(kem.decapsulate(ciphertext, b"r" * 32), shared)
        self.assertNotEqual(kem.decapsulate(bytes(1568), b"r" * 32), shared)
    def test_certificate_and_revocation(self):
        body = certificate_body(8, bytes(2592), "SOL", 100, 200, 42)
        self.assertTrue(verify_certificate(body, bytes(4627), lambda b, s: True))
        self.assertFalse(verify_certificate(body, bytes(10), lambda b, s: True))
        revoked = RevocationList()
        self.assertFalse(revoked.revoke(42, 6, True))
        self.assertTrue(revoked.revoke(42, 7, True))
        self.assertTrue(revoked.is_revoked(42))
    def test_rotation(self):
        rotation = KeyRotation(1, 100, 50)
        self.assertTrue(rotation.due(150))
        self.assertFalse(rotation.propose(2, 6, True))
        self.assertTrue(rotation.propose(2, 7, True))
        self.assertTrue(rotation.activate(150))
        self.assertEqual(rotation.current_serial, 2)
    def test_secure_boot_zeroize_replay(self):
        firmware = b"firmware"
        self.assertTrue(secure_boot_measure(firmware, hashlib.sha3_512(firmware).digest()))
        buffer = bytearray(b"secret")
        self.assertTrue(zeroize(buffer))
        seen = set()
        self.assertTrue(replay_window_accept(seen, 10))
        self.assertFalse(replay_window_accept(seen, 10))
    def test_session_keys(self):
        self.assertEqual(len(session_keys(b"s" * 32, b"transcript")), 64)
    def test_all_acts_certificate(self):
        for act in range(1, 256):
            self.assertTrue(certificate_body(act, bytes(2592), "SOL", 1, 2, act))

if __name__ == "__main__":
    unittest.main(verbosity=2)
