import hashlib
import math
import struct
import time
from typing import Dict, List, Optional, Tuple

try:
    import serial
except ImportError:
    serial = None

REG_ID = 0x00
REG_VERSION = 0x01
REG_NODE = 0x02
REG_STATUS = 0x03
REG_CTRL = 0x04
REG_OPER = 0x05
REG_TIMEBASE_LO = 0x06
REG_TIMEBASE_HI = 0x07

REG_TASK_ID = 0x08
REG_TASK_EFF = 0x09
REG_TASK_PC = 0x0A
REG_TASK_MASK = 0x0B
REG_TASK_Q = 0x0C
REG_TASK_FLAGS = 0x0D
REG_TASK_SUBMIT = 0x0E
REG_GATE_VERDICT = 0x0F
REG_GATE_PASS = 0x10
REG_GATE_DENY = 0x11
REG_GATE_FINAL = 0x12
REG_RESUME_Q = 0x13

REG_IMEM_ADDR = 0x18
REG_IMEM_DATA = 0x19
REG_WAVE_SEL = 0x1A
REG_WAVE_DATA = 0x1B
REG_SEQ_STATUS = 0x1C

REG_CR_CMD = 0x60
REG_CR_STATUS = 0x61
REG_CRAM_ADDR = 0x62
REG_CRAM_DATA = 0x63
REG_OP_CMD = 0x64
REG_SIG_LEN = 0x65
REG_VOTE_MEMBER = 0x66
REG_ROUND_PARAMS = 0x67
REG_VOTES = 0x68
REG_ROUND = 0x69
REG_AUTH_CTR = 0x6A
REG_AUTH_CNT = 0x6B
REG_HASH_OFF = 0x6C
REG_HASH_LEN = 0x6D
REG_DIGEST0 = 0x71
REG_VOTE_CNT = 0x7B
REG_APPROVAL = 0x7C
REG_CRAM_NEXT = 0x7E
REG_CHALLENGE0 = 0x80
REG_ACTION_ID0 = 0x88

CR_CMD_SEAL = 1
CR_CMD_OP_AUTH = 2
CR_CMD_ROUND_OPEN = 3
CR_CMD_VOTE_VERIFY = 4
CR_CMD_PIN_UNLOCK = 5
CR_CMD_HASH = 6
CR_CMD_LMS_RAW = 7
CR_CMD_ZEROIZE = 8

OP_CMD_FREEZE_CLEAR = 0x0001
OP_CMD_ALL_STOP_CLEAR = 0x0002
OP_CMD_CFG_UNLOCK = 0x0005

PURPOSE_TASK_APPROVAL = 1
PURPOSE_ALL_STOP_CLEAR = 2
PURPOSE_PIN_UNLOCK = 3

CRAM_AEAD_KEY_OFF = 0x000
CRAM_PIN_SALT_OFF = 0x020
CRAM_PIN_HASH_OFF = 0x030
CRAM_OP_PK_OFF = 0x060
CRAM_MEMBER_PK_BASE = 0x0A0
CRAM_KEYSTORE_LEN = 0x360
CRAM_MSG_AREA_OFF = 0x400
CRAM_SIG_BUF_OFF = 0x800
CRAM_SIZE = 8192
MAX_SIG_LEN = 6144
PIN_HASH_DOMAIN = b"G255/PIN/v1\x00"
RESULT_OK = 0
RESULT_ABORTED = 6


def _req_int(val, name: str, lo: int, hi: int) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < lo or val > hi:
        raise ValueError(f"{name} must be an integer in {lo}..{hi}")
    return val


def _req_bytes(val, name: str) -> bytes:
    if not isinstance(val, (bytes, bytearray)):
        raise TypeError(f"{name} must be bytes or bytearray")
    return bytes(val)


def _req_timeout(timeout_s) -> float:
    if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or not math.isfinite(timeout_s) or timeout_s <= 0:
        raise ValueError("timeout must be a positive finite number")
    return float(timeout_s)


def op_cmd_task_approve(task_id: int) -> int:
    _req_int(task_id, "task_id", 0, 0xFF)
    return ((task_id & 0xFF) << 8) | 0x06


class GalactusProtocolError(RuntimeError):
    pass


class SerialTransport:
    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 1.0):
        if serial is None:
            raise ImportError("pyserial is required")
        if not isinstance(port, str) or not port.strip():
            raise ValueError("port must be a non-empty string")
        _req_int(baudrate, "baudrate", 1, 12000000)
        timeout = _req_timeout(timeout)
        self.ser = serial.Serial(port=port, baudrate=baudrate, timeout=timeout)

    def write_reg(self, addr: int, value: int) -> None:
        _req_int(addr, "addr", 0, 0xFF)
        _req_int(value, "value", 0, 0xFFFFFFFF)
        pkt = b"W" + bytes([addr]) + struct.pack(">I", value)
        self.ser.write(pkt)
        ack = self.ser.read(1)
        if ack != b"K":
            raise GalactusProtocolError(f"write ack failed at 0x{addr:02X}")

    def read_reg(self, addr: int) -> int:
        _req_int(addr, "addr", 0, 0xFF)
        self.ser.write(b"R" + bytes([addr]))
        raw = self.ser.read(4)
        if len(raw) != 4:
            raise GalactusProtocolError(f"read timeout at 0x{addr:02X}")
        return struct.unpack(">I", raw)[0]

    def close(self) -> None:
        self.ser.close()


class Galactus255HostDriver:
    def __init__(self, transport):
        self.tx = transport

    def _read_u32(self, reg: int) -> int:
        val = self.tx.read_reg(reg)
        if isinstance(val, bool) or not isinstance(val, int) or val < 0 or val > 0xFFFFFFFF:
            raise GalactusProtocolError(f"invalid 32-bit register response at 0x{reg:02X}")
        return val

    def verify_identity(self) -> Tuple[str, int]:
        dev_id = struct.pack(">I", self._read_u32(REG_ID)).decode("ascii", errors="replace")
        ver = self._read_u32(REG_VERSION)
        if dev_id != "G255":
            raise GalactusProtocolError(f"unexpected device id: {dev_id!r}")
        return dev_id, ver

    def load_cram(self, offset: int, data: bytes) -> None:
        _req_int(offset, "offset", 0, CRAM_SIZE - 1)
        raw = _req_bytes(data, "data")
        if not raw:
            raise ValueError("cram data must not be empty")
        if offset + len(raw) > CRAM_SIZE:
            raise ValueError("cram write out of bounds")
        self.tx.write_reg(REG_CRAM_ADDR, offset)
        for b in raw:
            self.tx.write_reg(REG_CRAM_DATA, b)

    def read_cram(self, offset: int, length: int) -> bytes:
        _req_int(offset, "offset", 0x060, CRAM_SIZE - 1)
        _req_int(length, "length", 0, CRAM_SIZE - offset)
        self.tx.write_reg(REG_CRAM_ADDR, offset)
        out = bytearray()
        for _ in range(length):
            out.append(self._read_u32(REG_CRAM_DATA) & 0xFF)
            self.tx.write_reg(REG_CRAM_NEXT, 1)
        return bytes(out)

    def _wait_crypto_done(self, timeout_s: float = 120.0, allow_results: Tuple[int, ...] = ()) -> int:
        timeout_s = _req_timeout(timeout_s)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            st = self._read_u32(REG_CR_STATUS)
            if (st & 0x1) == 0:
                res_code = (st >> 4) & 0xF
                lms_code = (st >> 8) & 0xF
                if res_code != 0 and res_code not in allow_results:
                    raise GalactusProtocolError(f"crypto error {res_code} lms {lms_code}")
                return st
            time.sleep(0.002)
        raise TimeoutError("crypto completion timeout")

    def _read_256bit(self, base_reg: int) -> bytes:
        words = [self._read_u32(base_reg + i) for i in range(8)]
        return b"".join(struct.pack(">I", w) for w in words)

    def provision_and_seal(
        self,
        aead_key: bytes,
        pin_salt: bytes,
        pin_8bytes: bytes,
        operator_pk: bytes,
        member_pks: List[bytes],
        anchor_lms_sig: bytes,
    ) -> bytes:
        aead_key = _req_bytes(aead_key, "aead_key")
        pin_salt = _req_bytes(pin_salt, "pin_salt")
        pin_8bytes = _req_bytes(pin_8bytes, "pin_8bytes")
        operator_pk = _req_bytes(operator_pk, "operator_pk")
        anchor_lms_sig = _req_bytes(anchor_lms_sig, "anchor_lms_sig")
        if not isinstance(member_pks, (list, tuple)):
            raise TypeError("member_pks must be a sequence of bytes")
        clean_pks = [_req_bytes(pk, "member_pk") for pk in member_pks]
        if len(aead_key) != 32 or len(pin_salt) != 16 or len(pin_8bytes) != 8:
            raise ValueError("invalid key or pin material length")
        if len(operator_pk) != 60 or len(clean_pks) != 11 or any(len(pk) != 60 for pk in clean_pks):
            raise ValueError("invalid lms public key table")
        if len(anchor_lms_sig) == 0 or len(anchor_lms_sig) > MAX_SIG_LEN:
            raise ValueError("invalid signature length")

        pin_hash = hashlib.sha256(PIN_HASH_DOMAIN + pin_salt + pin_8bytes).digest()
        keystore = bytearray(CRAM_KEYSTORE_LEN)
        keystore[0x000:0x020] = aead_key
        keystore[0x020:0x030] = pin_salt
        keystore[0x030:0x050] = pin_hash
        keystore[0x060:0x09C] = operator_pk
        for idx, mpk in enumerate(clean_pks):
            off = CRAM_MEMBER_PK_BASE + 64 * idx
            keystore[off : off + 60] = mpk

        ks_digest = hashlib.sha256(keystore).digest()
        self.load_cram(0x000, bytes(keystore))
        self.load_cram(CRAM_SIG_BUF_OFF, anchor_lms_sig)
        self.tx.write_reg(REG_SIG_LEN, len(anchor_lms_sig))
        self.tx.write_reg(REG_CR_CMD, CR_CMD_SEAL)
        st = self._wait_crypto_done()
        if ((st >> 12) & 0x1) == 0:
            raise GalactusProtocolError("seal flag not asserted")
        return ks_digest

    def run_op_auth(self, op_cmd: int, sig_len: int) -> Dict[str, object]:
        _req_int(op_cmd, "op_cmd", 0, 0xFFFF)
        _req_int(sig_len, "sig_len", 1, MAX_SIG_LEN)
        self.tx.write_reg(REG_OP_CMD, op_cmd)
        self.tx.write_reg(REG_SIG_LEN, sig_len)
        self.tx.write_reg(REG_CR_CMD, CR_CMD_OP_AUTH)
        st = self._wait_crypto_done(allow_results=(RESULT_ABORTED,))
        challenge = self._read_256bit(REG_CHALLENGE0)
        ctr = self._read_u32(REG_AUTH_CTR)
        appr = self._read_u32(REG_APPROVAL)
        return {
            "cr_status": st,
            "auth_ctr": ctr,
            "challenge_hex": challenge.hex(),
            "cfg_unlock_pending": bool((appr >> 8) & 0x1),
            "task_approval_valid": bool((appr >> 9) & 0x1),
            "approved_task_id": appr & 0xFF,
            "result": (st >> 4) & 0xF,
            "ok": ((st >> 4) & 0xF) == RESULT_OK,
            "aborted": ((st >> 4) & 0xF) == RESULT_ABORTED,
        }

    def open_quorum_round(self, purpose: int, task_id: int = 0, effects: int = 0) -> Tuple[int, bytes]:
        _req_int(purpose, "purpose", 1, 3)
        _req_int(task_id, "task_id", 0, 0xFF)
        _req_int(effects, "effects", 0, 0xFF)
        params = (purpose << 16) | (task_id << 8) | effects
        self.tx.write_reg(REG_ROUND_PARAMS, params)
        self.tx.write_reg(REG_CR_CMD, CR_CMD_ROUND_OPEN)
        self._wait_crypto_done()
        return self._read_u32(REG_ROUND), self._read_256bit(REG_ACTION_ID0)

    def verify_quorum_votes(self, member_sigs: Dict[int, bytes]) -> Dict[str, object]:
        if not isinstance(member_sigs, dict):
            raise TypeError("member_sigs must be a dict")
        if not member_sigs:
            raise ValueError("member_sigs must not be empty")
        cleaned = []
        for member_id, sig in member_sigs.items():
            _req_int(member_id, "member_id", 1, 11)
            raw_sig = _req_bytes(sig, "sig")
            if len(raw_sig) == 0 or len(raw_sig) > MAX_SIG_LEN:
                raise ValueError("vote signature length out of bounds")
            cleaned.append((member_id, raw_sig))
        for member_id, raw_sig in sorted(cleaned):
            self.load_cram(CRAM_SIG_BUF_OFF, raw_sig)
            self.tx.write_reg(REG_VOTE_MEMBER, member_id)
            self.tx.write_reg(REG_SIG_LEN, len(raw_sig))
            self.tx.write_reg(REG_CR_CMD, CR_CMD_VOTE_VERIFY)
            self._wait_crypto_done()
        votes_reg = self._read_u32(REG_VOTES)
        return {
            "quorum_met": bool((votes_reg >> 20) & 0x1),
            "vote_count": (votes_reg >> 16) & 0xF,
            "bitmap": votes_reg & 0x7FF,
        }

    def submit_gated_task(
        self,
        task_id: int,
        effects: int,
        entry_pc: int,
        ch_mask: int,
        critical: bool,
        op_sig_len: int,
        member_sigs: Optional[Dict[int, bytes]] = None,
    ) -> Dict[str, object]:
        _req_int(task_id, "task_id", 0, 0xFF)
        _req_int(effects, "effects", 0, 0xFF)
        _req_int(entry_pc, "entry_pc", 0, 0xFF)
        _req_int(ch_mask, "ch_mask", 0, 0xFFFF)
        if not isinstance(critical, bool):
            raise TypeError("critical must be bool")
        _req_int(op_sig_len, "op_sig_len", 1, MAX_SIG_LEN)
        if (effects & 0x20) or critical:
            if not isinstance(member_sigs, dict) or len(member_sigs) < 7:
                raise ValueError("at least 7 member signatures required")
            self.open_quorum_round(PURPOSE_TASK_APPROVAL, task_id=task_id, effects=effects)
            q_res = self.verify_quorum_votes(member_sigs)
            if not q_res["quorum_met"]:
                raise GalactusProtocolError("quorum not met across 3 blocs")

        self.run_op_auth(op_cmd_task_approve(task_id), sig_len=op_sig_len)
        self.tx.write_reg(REG_TASK_ID, task_id)
        self.tx.write_reg(REG_TASK_EFF, effects)
        self.tx.write_reg(REG_TASK_PC, entry_pc)
        self.tx.write_reg(REG_TASK_MASK, ch_mask)
        self.tx.write_reg(REG_TASK_FLAGS, 1 if critical else 0)
        self.tx.write_reg(REG_TASK_SUBMIT, 1)

        gv = self._read_u32(REG_GATE_VERDICT)
        return {
            "passed": bool((gv >> 31) & 0x1),
            "quorum_count": (gv >> 24) & 0xF,
            "effects": (gv >> 16) & 0xFF,
            "task_id": (gv >> 8) & 0xFF,
            "verdict_code": gv & 0xFF,
        }
