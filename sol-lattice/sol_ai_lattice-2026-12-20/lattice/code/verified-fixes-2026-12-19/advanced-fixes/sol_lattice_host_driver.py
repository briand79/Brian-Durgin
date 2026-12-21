import math
import struct
import time
from typing import Tuple

try:
    import serial
except ImportError:
    serial = None

CRAM_KEYSTORE_LEN = 0x360
CRAM_MEMBER_PK_BASE = 0x0A0
CRAM_SIG_BUF_OFF = 0x400
CRAM_SIZE = 8192
MAX_SIG_LEN = 6144

REG_STATUS = 0x00
REG_NODE = 0x04
REG_OPER = 0x08
REG_SIG_LEN = 0x10
REG_CR_CMD = 0x20
REG_CR_STATUS = 0x24
REG_CRAM_ADDR = 0x60
REG_CRAM_DATA = 0x61
REG_CRAM_RD_ADDR = 0x62
REG_CRAM_RD_DATA = 0x63

CR_CMD_SEAL = 0x01
OP_CMD_CFG_UNLOCK = 0x02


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
        frame = struct.pack("<BBI", 0x57, addr, value)
        self._ser.write(frame)
        ack = self._ser.read(1)
        if ack != b"\x06":
            raise SolLatticeProtocolError(f"write_reg NACK at 0x{addr:02X}")

    def read_reg(self, addr: int) -> int:
        _req_int(addr, "addr", 0, 0xFF)
        frame = struct.pack("<BB", 0x52, addr)
        self._ser.write(frame)
        resp = self._ser.read(4)
        if len(resp) != 4:
            raise SolLatticeProtocolError(f"read_reg timeout at 0x{addr:02X}")
        return struct.unpack("<I", resp)[0]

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
        status = self._read_u32(REG_STATUS)
        version = (status >> 16) & 0xFFFF
        flags = status & 0xFFFF
        if version == 0 or version == 0xFFFF or (flags & 0xFFF0) != 0:
            raise SolLatticeProtocolError(f"invalid device status register: 0x{status:08X}")
        return ("SOL_LATTICE_255", version)

    def load_cram(self, base_offset: int, payload: bytes) -> None:
        _req_int(base_offset, "base_offset", 0, CRAM_SIZE - 1)
        raw = _req_bytes(payload, "payload")
        padded = raw + (b"\x00" * ((4 - (len(raw) % 4)) % 4))
        if base_offset + len(padded) > CRAM_SIZE:
            raise ValueError("cram write out of bounds")
        if base_offset < CRAM_KEYSTORE_LEN and base_offset + len(padded) > CRAM_KEYSTORE_LEN:
            raise ValueError("cram write crosses keystore boundary")
        for idx in range(0, len(padded), 4):
            word = struct.unpack("<I", padded[idx : idx + 4])[0]
            self.tx.write_reg(REG_CRAM_ADDR, base_offset + idx)
            self.tx.write_reg(REG_CRAM_DATA, word)

    def _wait_crypto_done(self, timeout_s: float = 3.0) -> int:
        timeout_s = _req_timeout(timeout_s)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            cr_st = self._read_u32(REG_CR_STATUS)
            busy = cr_st & 0x1
            done = (cr_st >> 1) & 0x1
            if done == 1 and busy == 0:
                return cr_st
            time.sleep(0.005)
        raise SolLatticeProtocolError("crypto engine timed out waiting for done")

    def run_op_auth(self, op_cmd: int, sig_len: int) -> dict:
        _req_int(op_cmd, "op_cmd", 1, 0xFF)
        _req_int(sig_len, "sig_len", 1, MAX_SIG_LEN)
        self.tx.write_reg(REG_SIG_LEN, sig_len)
        self.tx.write_reg(REG_CR_CMD, op_cmd)
        cr_st = self._wait_crypto_done(timeout_s=3.0)
        verified = (cr_st >> 16) & 0x1
        if verified != 1:
            raise SolLatticeProtocolError(f"operator auth failed: CR_STATUS=0x{cr_st:08X}")
        return {"op_cmd": hex(op_cmd), "verified": True, "cr_status": hex(cr_st)}
