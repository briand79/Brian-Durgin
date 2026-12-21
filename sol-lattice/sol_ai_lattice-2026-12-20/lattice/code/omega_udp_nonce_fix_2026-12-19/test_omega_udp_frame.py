import unittest

from omega_udp_frame import FrameReceiver, build_frame, run_localhost_exchange

KEY = bytes(range(32))
SALT = bytes(range(16, 32))


class UdpFrameTests(unittest.TestCase):
    def test_valid_frame_localhost(self):
        frame, nonce = build_frame(KEY, 1, 16, 1, b"hello", salt=SALT)
        results = run_localhost_exchange(KEY, [frame])
        self.assertTrue(results[0][0])
        self.assertEqual(results[0][1], "OK")
        self.assertEqual(results[0][2]["nonce"], nonce.hex())
        self.assertEqual(results[0][2]["payload"], b"hello")

    def test_nonce_mismatch_tamper_rejected(self):
        frame, _ = build_frame(KEY, 1, 16, 1, b"hello", salt=SALT)
        tampered = bytearray(frame)
        tampered[25] ^= 0xFF
        ok, reason, _ = FrameReceiver(KEY).verify(bytes(tampered), "10.99.1.1")
        self.assertFalse(ok)
        self.assertEqual(reason, "NONCE_MISMATCH")

    def test_replay_rejected_localhost(self):
        frame, _ = build_frame(KEY, 1, 16, 1, b"hello", salt=SALT)
        results = run_localhost_exchange(KEY, [frame, frame])
        self.assertTrue(results[0][0])
        self.assertFalse(results[1][0])
        self.assertEqual(results[1][1], "REPLAY_REFUSED")

    def test_subnet_forbidden(self):
        frame, _ = build_frame(KEY, 1, 16, 1, b"hello", salt=SALT)
        ok, reason, _ = FrameReceiver(KEY).verify(frame, "10.255.1.1")
        self.assertFalse(ok)
        self.assertEqual(reason, "SUBNET_FORBIDDEN")
        ok, reason, _ = FrameReceiver(KEY).verify(frame, "8.8.8.8")
        self.assertFalse(ok)
        self.assertEqual(reason, "SUBNET_FORBIDDEN")

    def test_subnet_allowed_wireguard_and_bands(self):
        for index, ip in enumerate(("10.99.1.7", "192.168.8.7", "10.246.0.7")):
            frame, _ = build_frame(KEY, 1, 16, index + 1, b"x", salt=bytes([index]) * 16)
            ok, reason, _ = FrameReceiver(KEY).verify(frame, ip)
            self.assertTrue(ok, reason)

    def test_sol0_rejected(self):
        for src, dst in ((0, 16), (1, 0)):
            frame, _ = build_frame(KEY, src, dst, 1, b"x", salt=SALT)
            ok, reason, _ = FrameReceiver(KEY).verify(frame, "10.99.1.1")
            self.assertFalse(ok)
            self.assertEqual(reason, "SOL_ANCHOR_FORBIDDEN")

    def test_act256_rejected(self):
        for src, dst in ((256, 16), (1, 256)):
            frame, _ = build_frame(KEY, src, dst, 1, b"x", salt=SALT)
            ok, reason, _ = FrameReceiver(KEY).verify(frame, "10.99.1.1")
            self.assertFalse(ok)
            self.assertEqual(reason, "ACT_256_LOOPBACK_FORBIDDEN")

    def test_seq_rollback_rejected(self):
        receiver = FrameReceiver(KEY)
        first, _ = build_frame(KEY, 1, 16, 5, b"a", salt=SALT)
        second, _ = build_frame(KEY, 1, 16, 5, b"b", salt=bytes(16))
        self.assertTrue(receiver.verify(first, "10.99.1.1")[0])
        ok, reason, _ = receiver.verify(second, "10.99.1.1")
        self.assertFalse(ok)
        self.assertEqual(reason, "SEQ_ROLLBACK_REFUSED")

    def test_truncated_rejected(self):
        ok, reason, _ = FrameReceiver(KEY).verify(b"OMG1", "127.0.0.1")
        self.assertFalse(ok)
        self.assertEqual(reason, "TRUNCATED")


if __name__ == "__main__":
    unittest.main()
