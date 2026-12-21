import hashlib
import json
import os
import socket
import threading
import time

from envelope import (
    FLAG_OBSERVATION_ONLY,
    FLAG_SIMULATION,
    MSG_ALL_STOP,
    MSG_ENVELOPE,
    MSG_RECEIPT,
    MSG_REPLICATION_REQUEST,
    MSG_REPLICATION_RESPONSE,
    MSG_TIME_ECHO,
    Frame,
    decode_frame,
    encode_frame,
)
from ledger import Ledger
from replay_store import ReplayStore
from sol_core import UDP_PORT, LatticeError, law_gate, refuse_control_payload, require_addressable, require_loopback_host
from time_sync import TimeSync


class DaemonError(LatticeError):
    pass


def payload_json(frame):
    try:
        value = json.loads(frame.payload.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    return value if isinstance(value, dict) else None


class NodeDaemon:
    def __init__(self, act, state_directory, host="127.0.0.1", udp_port=UDP_PORT, tcp_port=None):
        self.act = require_addressable(act)
        self.host = require_loopback_host(host)
        self.requested_udp_port = udp_port
        self.requested_tcp_port = tcp_port
        os.makedirs(state_directory, exist_ok=True)
        self.ledger = Ledger(os.path.join(state_directory, "ledger.jsonl"))
        self.replay = ReplayStore(os.path.join(state_directory, "replay.json"))
        self.time_sync = TimeSync()
        self.all_stopped = False
        self.received = []
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._udp_socket = None
        self._tcp_socket = None
        self._threads = []
        self.udp_address = None
        self.tcp_address = None

    def start(self):
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        udp.bind((self.host, self.requested_udp_port))
        udp.settimeout(0.2)
        self._udp_socket = udp
        self.udp_address = udp.getsockname()
        thread = threading.Thread(target=self._udp_loop, daemon=True)
        thread.start()
        self._threads.append(thread)
        if self.requested_tcp_port is not None:
            tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            tcp.bind((self.host, self.requested_tcp_port))
            tcp.listen(8)
            tcp.settimeout(0.2)
            self._tcp_socket = tcp
            self.tcp_address = tcp.getsockname()
            thread = threading.Thread(target=self._tcp_loop, daemon=True)
            thread.start()
            self._threads.append(thread)
        return {"act": self.act, "udp": self.udp_address, "tcp": self.tcp_address, "default_udp_port": UDP_PORT}

    def stop(self):
        self._stop.set()
        for sock in (self._udp_socket, self._tcp_socket):
            if sock is not None:
                try:
                    sock.close()
                except OSError:
                    pass
        for thread in self._threads:
            thread.join(timeout=2)
        self._threads = []

    def _udp_loop(self):
        while not self._stop.is_set():
            try:
                data, address = self._udp_socket.recvfrom(262144)
            except (socket.timeout, OSError):
                continue
            reply = self.handle_bytes(data)
            if reply is not None:
                try:
                    bound = self._udp_socket.getsockname()
                    self._udp_socket.connect(address)
                    self._udp_socket.send(reply)
                    self._udp_socket.close()
                    replacement = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    replacement.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    replacement.bind(bound)
                    replacement.settimeout(0.2)
                    self._udp_socket = replacement
                    self.udp_address = replacement.getsockname()
                except OSError:
                    if self._stop.is_set():
                        break
                    continue

    def _tcp_loop(self):
        while not self._stop.is_set():
            try:
                connection, _address = self._tcp_socket.accept()
            except (socket.timeout, OSError):
                continue
            with connection:
                connection.settimeout(2)
                chunks = []
                try:
                    while True:
                        chunk = connection.recv(65536)
                        if not chunk:
                            break
                        chunks.append(chunk)
                        if len(b"".join(chunks)) > 262144:
                            break
                except OSError:
                    continue
                reply = self.handle_bytes(b"".join(chunks))
                if reply is not None:
                    try:
                        connection.sendall(reply)
                    except OSError:
                        pass

    def _receipt(self, request, status, detail):
        payload = json.dumps({"status": status, "detail": detail, "act": self.act, "ledger_length": len(self.ledger), "head": self.ledger.head}, sort_keys=True).encode("utf-8")
        frame = Frame(
            source_act=self.act,
            destination_act=request.source_act,
            law=request.law,
            payload=payload,
            timestamp_ms=int(time.time() * 1000),
            nonce=os.urandom(16),
            flags=FLAG_SIMULATION,
            msg_type=MSG_RECEIPT,
        )
        return encode_frame(frame)

    def handle_bytes(self, data):
        try:
            frame = decode_frame(data)
        except LatticeError:
            return None
        try:
            return self.handle_frame(frame)
        except LatticeError as exc:
            return self._receipt(frame, "refused", str(exc))

    def handle_frame(self, frame):
        with self._lock:
            law_gate(frame.law, frame.source_act)
            if frame.destination_act != self.act:
                raise DaemonError("frame addressed to another act")
            now_ms = int(time.time() * 1000)
            self.replay.check_and_record(frame.source_act, frame.nonce, frame.timestamp_ms, now_ms=now_ms)
            record = payload_json(frame)
            if record is not None:
                refuse_control_payload(record)
            if frame.observation_only and record is None:
                raise DaemonError("zero barrier observation payload must be a record")
            if frame.msg_type == MSG_ALL_STOP:
                self.all_stopped = True
                self.ledger.append(frame.source_act, self.act, frame.law, frame.nonce.hex(), hashlib.sha256(frame.payload).hexdigest(), kind="all_stop")
                return self._receipt(frame, "all_stopped", "all-stop is a signal, not an act address")
            if self.all_stopped and frame.msg_type == MSG_ENVELOPE:
                raise DaemonError("node is all-stopped")
            if frame.msg_type == MSG_TIME_ECHO:
                body = {"t1": (record or {}).get("t1"), "t2": now_ms, "t3": int(time.time() * 1000)}
                reply = Frame(self.act, frame.source_act, frame.law, json.dumps(body, sort_keys=True).encode("utf-8"), int(time.time() * 1000), os.urandom(16), flags=FLAG_SIMULATION, msg_type=MSG_TIME_ECHO)
                return encode_frame(reply)
            if frame.msg_type == MSG_REPLICATION_REQUEST:
                since = (record or {}).get("since", 0)
                entries = self.ledger.export_since(since)
                body = {"entries": entries, "head": self.ledger.head, "length": len(self.ledger)}
                reply = Frame(self.act, frame.source_act, frame.law, json.dumps(body, sort_keys=True).encode("utf-8"), int(time.time() * 1000), os.urandom(16), flags=FLAG_SIMULATION, msg_type=MSG_REPLICATION_RESPONSE)
                return encode_frame(reply)
            if frame.msg_type == MSG_REPLICATION_RESPONSE:
                entries = (record or {}).get("entries")
                if not isinstance(entries, list):
                    raise DaemonError("replication response needs entries")
                result = self.ledger.apply_replica(entries)
                return self._receipt(frame, "replicated", json.dumps(result, sort_keys=True))
            if frame.msg_type != MSG_ENVELOPE:
                raise DaemonError("unsupported message type for this node")
            entry = self.ledger.append(frame.source_act, self.act, frame.law, frame.nonce.hex(), hashlib.sha256(frame.payload).hexdigest(), timestamp_ms=frame.timestamp_ms)
            self.received.append(frame)
            return self._receipt(frame, "accepted", "ledger index " + str(entry["index"]))


def send_udp(frame_bytes, address, timeout=3.0, attempts=8):
    require_loopback_host(address[0])
    last_error = None
    for attempt in range(attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.settimeout(timeout)
                sock.connect(address)
                sock.send(frame_bytes)
                data, _peer = sock.recvfrom(262144)
                return data
        except (ConnectionRefusedError, ConnectionResetError) as exc:
            last_error = exc
            time.sleep(0.05)
    raise last_error


def send_tcp(frame_bytes, address, timeout=3.0):
    require_loopback_host(address[0])
    with socket.create_connection(address, timeout=timeout) as sock:
        sock.sendall(frame_bytes)
        sock.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
