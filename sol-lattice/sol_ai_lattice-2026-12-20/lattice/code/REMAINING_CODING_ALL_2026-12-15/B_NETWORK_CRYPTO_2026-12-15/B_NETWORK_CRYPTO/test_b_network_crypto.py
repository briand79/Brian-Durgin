import base64
import hashlib
import json
import os
import tempfile
import time
import unittest

from crypto_layer import (
    AeadService,
    CryptoRefused,
    EnrolledKey,
    SignatureService,
    aes_gcm_known_answer_test,
    probe_backends,
    validate_seed_length,
)
from daemon import NodeDaemon, send_tcp, send_udp
from envelope import (
    FLAG_CRITICAL,
    FLAG_OBSERVATION_ONLY,
    FLAG_SIMULATION,
    MSG_ALL_STOP,
    MSG_ENVELOPE,
    MSG_RECEIPT,
    MSG_REPLICATION_REQUEST,
    MSG_REPLICATION_RESPONSE,
    MSG_TIME_ECHO,
    Frame,
    FrameError,
    decode_frame,
    encode_frame,
)
from fuzz_parser import run_fuzz
from key_ceremony import STEPS, CeremonyError, KeyCeremony, ceremony_instructions
from ledger import Ledger, LedgerError
from mtls import EnrolmentRegistry, MtlsError, build_mtls_context, openssl_config_text
from replay_store import ReplayError, ReplayStore, check_freshness
from sol_core import BANDS, UDP_PORT, LatticeError, band_for_act, law_gate, require_addressable, zero_barrier_record
from time_sync import TimeSync, TimeSyncError, sample_offset_delay
from wireguard import WireGuardError, apply_config, hub_config, peer_config

NOW = int(time.time() * 1000)
FINGERPRINT = hashlib.sha256(b"public").hexdigest()


def make_frame(source=1, destination=168, payload=b'{"observation":true}', nonce=None, approvals=(), flags=FLAG_SIMULATION, msg_type=MSG_ENVELOPE, timestamp_ms=None):
    return Frame(source, destination, "transparency", payload, NOW if timestamp_ms is None else timestamp_ms, nonce or os.urandom(16), approvals=approvals, flags=flags, msg_type=msg_type)


class CoreTests(unittest.TestCase):
    def test_udp_port_and_bands(self):
        self.assertEqual(UDP_PORT, 50255)
        self.assertEqual([band[0] for band in BANDS], ["command", "monitoring", "intervention", "restoration", "protection", "science"])
        self.assertEqual(band_for_act(1)[0], "command")
        self.assertEqual(band_for_act(255)[0], "science")

    def test_sol_and_loopback_refused(self):
        with self.assertRaises(LatticeError):
            require_addressable(0)
        with self.assertRaises(LatticeError):
            require_addressable(256)
        with self.assertRaises(LatticeError):
            require_addressable(True)

    def test_law_gate_and_zero_barrier(self):
        self.assertTrue(law_gate("earth", 168))
        with self.assertRaises(LatticeError):
            law_gate("unknown", 168)
        record = zero_barrier_record("power", "123")
        self.assertTrue(record.observation_only)
        self.assertFalse(record.control)
        self.assertTrue(176 <= record.act <= 183)


class EnvelopeTests(unittest.TestCase):
    def test_round_trip_widened_approvals(self):
        for count in (7, 11, 32, 64):
            frame = make_frame(approvals=tuple(range(1, count + 1)), flags=FLAG_SIMULATION | FLAG_CRITICAL)
            decoded = decode_frame(encode_frame(frame))
            self.assertEqual(len(decoded.approvals), count)
            self.assertEqual(decoded.payload, frame.payload)

    def test_critical_needs_seven(self):
        with self.assertRaises(FrameError):
            encode_frame(make_frame(approvals=(1, 2, 3), flags=FLAG_SIMULATION | FLAG_CRITICAL))

    def test_duplicate_and_excess_approvals_refused(self):
        with self.assertRaises(FrameError):
            encode_frame(make_frame(approvals=(1, 1)))
        with self.assertRaises(FrameError):
            encode_frame(make_frame(approvals=tuple(range(1, 66))))

    def test_sol_destination_refused(self):
        with self.assertRaises(LatticeError):
            encode_frame(make_frame(destination=0))

    def test_tamper_and_trailing_refused(self):
        encoded = bytearray(encode_frame(make_frame()))
        encoded[-5] ^= 1
        with self.assertRaises(FrameError):
            decode_frame(bytes(encoded))
        with self.assertRaises(FrameError):
            decode_frame(encode_frame(make_frame()) + b"x")


class ReplayLedgerTimeTests(unittest.TestCase):
    def test_replay_persisted_and_freshness(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "replay.json")
            store = ReplayStore(path)
            nonce = bytes(range(16))
            self.assertTrue(store.check_and_record(1, nonce, NOW, now_ms=NOW))
            reopened = ReplayStore(path)
            with self.assertRaises(ReplayError):
                reopened.check_and_record(1, nonce, NOW, now_ms=NOW)
            with self.assertRaises(ReplayError):
                check_freshness(NOW - 999999, NOW)

    def test_replay_backup_recovery(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "replay.json")
            store = ReplayStore(path)
            store.check_and_record(1, bytes(16), NOW, now_ms=NOW)
            store.check_and_record(1, bytes([1]) * 16, NOW, now_ms=NOW)
            with open(path, "wb") as handle:
                handle.write(b"torn")
            recovered = ReplayStore(path)
            self.assertTrue(recovered.recovered_from_backup)
            self.assertTrue(recovered.seen(1, bytes(16)))

    def test_ledger_replication_and_fork(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Ledger(os.path.join(directory, "a.jsonl"))
            replica = Ledger(os.path.join(directory, "b.jsonl"))
            for index in range(3):
                source.append(1, 168, "transparency", hashlib.sha256(bytes([index])).hexdigest()[:32], hashlib.sha256(b"p").hexdigest())
            result = replica.apply_replica(source.export_since(0))
            self.assertEqual(result["applied"], 3)
            self.assertEqual(replica.apply_replica(source.export_since(0))["skipped"], 3)
            self.assertTrue(replica.verify())
            self.assertEqual(replica.head, source.head)
            fork = Ledger(os.path.join(directory, "c.jsonl"))
            fork.append(2, 168, "transparency", "00" * 16, hashlib.sha256(b"other").hexdigest())
            with self.assertRaises(LedgerError):
                replica.apply_replica(fork.export_since(0))

    def test_ledger_crash_recovery_torn_tail(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "ledger.jsonl")
            ledger = Ledger(path)
            ledger.append(1, 168, "transparency", "00" * 16, hashlib.sha256(b"p").hexdigest())
            with open(path, "ab") as handle:
                handle.write(b'{"index":1,"prev_ha')
            recovered = Ledger(path)
            self.assertTrue(recovered.recovered_torn_tail)
            self.assertEqual(len(recovered), 1)
            recovered.append(1, 168, "transparency", "11" * 16, hashlib.sha256(b"q").hexdigest())
            self.assertTrue(Ledger(path).verify())

    def test_time_sync(self):
        offset, delay = sample_offset_delay(1000, 1010, 1012, 1004)
        self.assertEqual((offset, delay), (9.0, 2.0))
        sync = TimeSync()
        sync.add_sample(1000, 1010, 1012, 1004)
        self.assertTrue(sync.check()["synchronised"])
        with self.assertRaises(TimeSyncError):
            TimeSync().check()
        bad = TimeSync()
        bad.add_sample(0, 100000, 100000, 0)
        with self.assertRaises(TimeSyncError):
            bad.check()


class CryptoTests(unittest.TestCase):
    def test_backend_probe_and_aes_kat(self):
        report = probe_backends()
        self.assertTrue(report.aes_256_gcm_available)
        self.assertIn("OpenSSL", report.openssl_version)
        result = aes_gcm_known_answer_test()
        self.assertTrue(result["matches_published_vector"])

    def test_real_sign_and_seal_refused_user_supply(self):
        with self.assertRaises(CryptoRefused):
            SignatureService().sign(b"message")
        with self.assertRaises(CryptoRefused):
            AeadService().seal(b"message")
        with self.assertRaises(CryptoRefused):
            AeadService().open(b"message")
        self.assertFalse(SignatureService().verify(b"message", b"short"))

    def test_hardware_ready_still_needs_attached_token(self):
        key = EnrolledKey("ML-DSA-87", source="HARDWARE", public_key=bytes(2592), hardware_attestation="test attestation record")
        with self.assertRaises(CryptoRefused):
            SignatureService(key).sign(b"message")

    def test_seed_length(self):
        self.assertTrue(validate_seed_length(bytes(32)))
        with self.assertRaises(CryptoRefused):
            validate_seed_length(bytes(16))


class MtlsWireGuardCeremonyTests(unittest.TestCase):
    def test_enrolment_revocation_flow(self):
        with tempfile.TemporaryDirectory() as directory:
            registry = EnrolmentRegistry(os.path.join(directory, "mtls.json"))
            registry.enrol_request(168, FINGERPRINT, FINGERPRINT)
            with self.assertRaises(MtlsError):
                registry.approve_request(168, (1, 2))
            registry.approve_request(168, (1, 2, 3))
            with self.assertRaises(MtlsError):
                registry.issue_certificate(168)
            registry.record_issued_certificate(168, "A1B2C3D4", FINGERPRINT, NOW + 86400000)
            self.assertTrue(registry.verify_peer("A1B2C3D4", 168, now_ms=NOW))
            registry.revoke("A1B2C3D4", "test revocation", (1, 2, 3))
            self.assertTrue(registry.is_revoked("A1B2C3D4"))
            with self.assertRaises(MtlsError):
                registry.verify_peer("A1B2C3D4", 168, now_ms=NOW)
            self.assertIn("A1B2C3D4", registry.revocation_list_text())
            self.assertIn("sol-act-168", openssl_config_text(168))

    def test_mtls_context_refuses_user_supply(self):
        with self.assertRaises(MtlsError):
            build_mtls_context()

    def test_wireguard_generation_only(self):
        public = base64.b64encode(bytes(32)).decode("ascii")
        hub = hub_config([{"act": 168, "public_key": public}, {"act": 255}])
        self.assertIn("PrivateKey = USER_SUPPLY", hub)
        self.assertIn("AllowedIPs = 10.255.1.168/32", hub)
        peer = peer_config(168)
        self.assertIn("Endpoint = USER_SUPPLY", peer)
        self.assertIn("ListenPort = 51820", peer)
        with self.assertRaises(WireGuardError):
            apply_config(peer)
        with self.assertRaises(LatticeError):
            hub_config([{"act": 0}])
        with self.assertRaises(WireGuardError):
            peer_config(168, hub_public_key="not-base64")

    def test_key_ceremony_generates_no_key(self):
        with tempfile.TemporaryDirectory() as directory:
            ceremony = KeyCeremony(os.path.join(directory, "ceremony.json"), 168)
            with self.assertRaises(CeremonyError):
                ceremony.advance("air_gap_wrong")
            with self.assertRaises(CeremonyError):
                ceremony.advance(STEPS[0], record={"private_key": "never"})
            ceremony.advance(STEPS[0])
            ceremony.advance(STEPS[1])
            ceremony.advance(STEPS[2], witnesses=(1, 2, 3))
            with self.assertRaises(CeremonyError):
                ceremony.advance(STEPS[3], witnesses=(1, 2, 3))
            ceremony.advance(STEPS[3], witnesses=(1, 2, 3), record={"hardware_attestation": "GENERATED_ON_BRIAN_HARDWARE"})
            ceremony.advance(STEPS[4], record={"public_fingerprint": FINGERPRINT})
            ceremony.advance(STEPS[5])
            ceremony.advance(STEPS[6])
            result = ceremony.advance(STEPS[7], witnesses=(1, 2, 3))
            self.assertTrue(result["closed"])
            self.assertTrue(ceremony.verify_transcript())
            self.assertIn("generates no private key", ceremony_instructions(168))


class DaemonTests(unittest.TestCase):
    def test_udp_tcp_loopback_replay_control_and_replication(self):
        with tempfile.TemporaryDirectory() as directory:
            daemon = NodeDaemon(168, os.path.join(directory, "node"), udp_port=0, tcp_port=0)
            replica = NodeDaemon(169, os.path.join(directory, "replica"), udp_port=0)
            try:
                daemon.start()
                replica.start()
                self.assertEqual(daemon.udp_address[0], "127.0.0.1")
                frame = make_frame(destination=168, flags=FLAG_SIMULATION | FLAG_OBSERVATION_ONLY)
                receipt = decode_frame(send_udp(encode_frame(frame), daemon.udp_address))
                self.assertEqual(receipt.msg_type, MSG_RECEIPT)
                self.assertIn(b"accepted", receipt.payload)
                replay_receipt = decode_frame(send_udp(encode_frame(frame), daemon.udp_address))
                self.assertIn(b"replayed", replay_receipt.payload)
                control = make_frame(destination=168, payload=b'{"control":true,"scada":true}')
                control_receipt = decode_frame(send_tcp(encode_frame(control), daemon.tcp_address))
                self.assertIn(b"observation only", control_receipt.payload)
                stale = make_frame(destination=168, timestamp_ms=NOW - 999999)
                stale_receipt = decode_frame(send_udp(encode_frame(stale), daemon.udp_address))
                self.assertIn(b"freshness", stale_receipt.payload)
                request = make_frame(source=169, destination=168, payload=b'{"since":0}', msg_type=MSG_REPLICATION_REQUEST)
                response = decode_frame(send_udp(encode_frame(request), daemon.udp_address))
                self.assertEqual(response.msg_type, MSG_REPLICATION_RESPONSE)
                entries = json.loads(response.payload.decode("utf-8"))["entries"]
                push = make_frame(source=168, destination=169, payload=json.dumps({"entries": entries}).encode("utf-8"), msg_type=MSG_REPLICATION_RESPONSE)
                push_receipt = decode_frame(send_udp(encode_frame(push), replica.udp_address))
                self.assertIn(b"replicated", push_receipt.payload)
                self.assertEqual(replica.ledger.head, daemon.ledger.head)
                echo = make_frame(destination=168, payload=json.dumps({"t1": NOW}).encode("utf-8"), msg_type=MSG_TIME_ECHO)
                echo_reply = decode_frame(send_udp(encode_frame(echo), daemon.udp_address))
                self.assertEqual(echo_reply.msg_type, MSG_TIME_ECHO)
            finally:
                daemon.stop()
                replica.stop()

    def test_non_loopback_bind_refused_and_all_stop(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(LatticeError):
                NodeDaemon(168, os.path.join(directory, "bad"), host="0.0.0.0", udp_port=0)
            daemon = NodeDaemon(168, os.path.join(directory, "node"), udp_port=0)
            try:
                daemon.start()
                stop_frame = make_frame(destination=168, payload=b'{"signal":"all_stop"}', msg_type=MSG_ALL_STOP)
                receipt = decode_frame(send_udp(encode_frame(stop_frame), daemon.udp_address))
                self.assertIn(b"all_stopped", receipt.payload)
                refused = decode_frame(send_udp(encode_frame(make_frame(destination=168)), daemon.udp_address))
                self.assertIn(b"all-stopped", refused.payload)
            finally:
                daemon.stop()

    def test_daemon_state_survives_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            state = os.path.join(directory, "node")
            daemon = NodeDaemon(168, state, udp_port=0)
            frame = make_frame(destination=168)
            try:
                daemon.start()
                send_udp(encode_frame(frame), daemon.udp_address)
            finally:
                daemon.stop()
            restarted = NodeDaemon(168, state, udp_port=0)
            try:
                restarted.start()
                self.assertEqual(len(restarted.ledger), 1)
                receipt = decode_frame(send_udp(encode_frame(frame), restarted.udp_address))
                self.assertIn(b"replayed", receipt.payload)
            finally:
                restarted.stop()


class FuzzTests(unittest.TestCase):
    def test_bounded_fuzz(self):
        result = run_fuzz(iterations=3000, seed=7)
        self.assertEqual(result["iterations"], 3000)
        self.assertEqual(result["accepted"] + result["refused"], 3000)
        self.assertEqual(result["crashes"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
