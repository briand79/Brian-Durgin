import math
import struct
import time
from typing import Tuple

try:
    import serial
except ImportError:
    serial = None

REG_ID = 0x00
REG_VERSION = 0x01
REG_NODE = 0x02
REG_STATUS = 0x03
REG_OPER = 0x05
REG_CR_CMD = 0x60
REG_CR_STATUS = 0x61
REG_CRAM_ADDR = 0x62
REG_CRAM_DATA = 0x63
REG_OP_CMD = 0x64
REG_SIG_LEN = 0x65
REG_AUTH_CTR = 0x6A
REG_CRAM_NEXT = 0x7E
REG_APPROVAL = 0x7C

CRAM_KEYSTORE_LEN = 0x360
CRAM_MEMBER_PK_BASE = 0x0A0
CRAM_SIG_BUF_OFF = 0x800
CRAM_SIZE = 8192
MAX_SIG_LEN = 6144

CR_CMD_SEAL = 1
CR_CMD_OP_AUTH = 2
OP_CMD_CFG_UNLOCK = 0x0005

ACK_OK = 0x4B
RESULT_OK = 0
RESULT_ABORTED = 6

RESULT_NAMES = {
    0: "ok",
    1: "not sealed",
    2: "no token",
    3: "PIN locked",
    4: "bad PIN",
    5: "bad signature",
    6: "aborted (glitch or mid-SPI token hot-pull)",
    7: "protocol error",
}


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


class SolLatticeProtocolError(RuntimeError):
    pass


class SerialTransport:
    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 2.0) -> None:
        if serial is None:
            raise SolLatticeProtocolError("pyserial is required for hardware transport")
        if not isinstance(port, str) or not port.strip():
            raise ValueError("port must be a non-empty string")
        _req_int(baudrate, "baudrate", 1, 12000000)
        timeout = _req_timeout(timeout)
        self._ser = serial.Serial(port=port, baudrate=baudrate, timeout=timeout)

    def write_reg(self, addr: int, value: int) -> None:
        _req_int(addr, "addr", 0, 0xFF)
        _req_int(value, "value", 0, 0xFFFFFFFF)
        frame = b"W" + bytes([addr]) + struct.pack(">I", value)
        self._ser.write(frame)
        ack = self._ser.read(1)
        if ack != bytes([ACK_OK]):
            raise SolLatticeProtocolError(f"write_reg NACK at 0x{addr:02X}")

    def read_reg(self, addr: int) -> int:
        _req_int(addr, "addr", 0, 0xFF)
        frame = b"R" + bytes([addr])
        self._ser.write(frame)
        resp = self._ser.read(4)
        if len(resp) != 4:
            raise SolLatticeProtocolError(f"read_reg timeout at 0x{addr:02X}")
        return struct.unpack(">I", resp)[0]

    def close(self) -> None:
        if self._ser and self._ser.is_open:
            self._ser.close()


class SolLatticeHostDriver:
    def __init__(self, transport: object) -> None:
        self.tx = transport

    def _read_u32(self, reg: int) -> int:
        val = self.tx.read_reg(reg)
        if isinstance(val, bool) or not isinstance(val, int) or val < 0 or val > 0xFFFFFFFF:
            raise SolLatticeProtocolError(f"invalid 32-bit register response at 0x{reg:02X}")
        return val

    def verify_identity(self) -> Tuple[str, int]:
        dev_id = struct.pack(">I", self._read_u32(REG_ID)).decode("ascii", errors="replace")
        ver = self._read_u32(REG_VERSION)
        if dev_id != "G255":
            raise SolLatticeProtocolError(f"unexpected device id: {dev_id!r}")
        return (dev_id, ver)

    def read_node(self) -> int:
        return self._read_u32(REG_NODE) & 0xFF

    def read_status(self) -> int:
        return self._read_u32(REG_STATUS)

    def load_cram(self, base_offset: int, payload: bytes) -> None:
        _req_int(base_offset, "base_offset", 0, CRAM_SIZE - 1)
        raw = _req_bytes(payload, "payload")
        if not raw:
            raise ValueError("cram payload must not be empty")
        if base_offset + len(raw) > CRAM_SIZE:
            raise ValueError("cram write out of bounds")
        self.tx.write_reg(REG_CRAM_ADDR, base_offset)
        for b in raw:
            self.tx.write_reg(REG_CRAM_DATA, b)

    def _wait_crypto_done(self, timeout_s: float = 120.0) -> int:
        timeout_s = _req_timeout(timeout_s)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            cr_st = self._read_u32(REG_CR_STATUS)
            if (cr_st & 0x1) == 0:
                return cr_st
            time.sleep(0.002)
        raise SolLatticeProtocolError("crypto engine timed out waiting for busy to clear")

    def run_op_auth(self, op_cmd: int, sig_len: int) -> dict:
        _req_int(op_cmd, "op_cmd", 1, 0xFFFF)
        _req_int(sig_len, "sig_len", 1, MAX_SIG_LEN)
        self.tx.write_reg(REG_OP_CMD, op_cmd)
        self.tx.write_reg(REG_SIG_LEN, sig_len)
        self.tx.write_reg(REG_CR_CMD, CR_CMD_OP_AUTH)
        cr_st = self._wait_crypto_done(timeout_s=120.0)
        result = (cr_st >> 4) & 0xF
        appr = self._read_u32(REG_APPROVAL)
        if result != RESULT_OK and result != RESULT_ABORTED:
            raise SolLatticeProtocolError(f"operator auth failed: result {result} ({RESULT_NAMES.get(result, 'unknown')}) CR_STATUS=0x{cr_st:08X}")
        return {
            "op_cmd": hex(op_cmd),
            "verified": result == RESULT_OK,
            "result": result,
            "result_name": RESULT_NAMES.get(result, "unknown"),
            "aborted": result == RESULT_ABORTED,
            "cfg_unlock_pending": bool((appr >> 8) & 0x1),
            "cr_status": hex(cr_st),
        }
