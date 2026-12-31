import hashlib
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import sol_lattice_host_driver as slhd
import galactus255_host_driver as ghd
import sol_lattice_wire_codec as wc


def find_tool(name):
    override = os.environ.get("GALACTUS_EDA_BIN")
    if override:
        candidate = Path(override) / name
        if candidate.is_file():
            return str(candidate)
    found = shutil.which(name)
    if found:
        return found
    return name


IVERILOG = find_tool("iverilog")
VVP = find_tool("vvp")


def find_root():
    env = os.environ.get("GALACTUS_ROOT")
    if env:
        return Path(env).resolve()
    if (HERE / "rtl").is_dir() and (HERE / "tb" / "vec" / "op").is_dir():
        return HERE
    sibling = HERE.parent / "galactus255-selfcontained-ci-2026-12-30"
    if (sibling / "rtl").is_dir() and (sibling / "tb" / "vec" / "op").is_dir():
        return sibling
    return HERE


ROOT = find_root()
VEC = ROOT / "tb" / "vec" / "op"


def find_cosim_tb():
    for candidate in (
        HERE / "tb_galactus255_cosim_bridge.v",
        ROOT / "tb" / "tb_galactus255_cosim_bridge.v",
        ROOT / "tb_galactus255_cosim_bridge.v",
    ):
        if candidate.is_file():
            return candidate
    return HERE / "tb_galactus255_cosim_bridge.v"


COSIM_TB = find_cosim_tb()


def rtl_sources():
    overlay = HERE / "sol_lattice_envelope.v"
    sources = []
    for path in sorted((ROOT / "rtl").glob("*.v")):
        if path.name == "sol_lattice_envelope.v" and overlay.is_file():
            sources.append(str(overlay))
        else:
            sources.append(str(path))
    return sources


def find_alignment_log():
    for candidate in (
        HERE / "tb_p0_alignment.log",
        HERE / "results" / "tb_p0_alignment.log",
        ROOT / "results" / "tb_p0_alignment.log",
        ROOT / "tb_p0_alignment.log",
    ):
        if candidate.is_file():
            return candidate
    return HERE / "tb_p0_alignment.log"
KEY = hashlib.sha256(b"G255-TEST-aead-key").digest()
SALT = hashlib.sha256(b"G255-TEST-salt").digest()[:16]
PIN = b"20261213"
NOW = 100000
DECL = 0x80


def load_hex(path):
    return bytes(int(x, 16) for x in Path(path).read_text().split())


class Bridge:
    def __init__(self):
        self.workdir = Path(tempfile.mkdtemp(prefix="galactus_cosim_"))
        shutil.copy(str(COSIM_TB), str(self.workdir / "tb_galactus255_cosim_bridge.v"))
        subprocess.run([IVERILOG, "-g2005", "-I", str(ROOT / "rtl"), "-o", "cosim.vvp", "tb_galactus255_cosim_bridge.v"] + rtl_sources(), cwd=str(self.workdir), check=True)
        self.proc = subprocess.Popen([VVP, "-n", "cosim.vvp"], cwd=str(self.workdir), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        self.read_until("READY")

    def read_until(self, tag):
        lines = []
        while True:
            line = self.proc.stdout.readline()
            if line == "":
                raise RuntimeError("vvp closed")
            line = line.rstrip("\n")
            if line.startswith("R "):
                lines.append(line)
                if line.split()[1] == tag:
                    return lines

    def cmd(self, text, tag):
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()
        return self.read_until(tag)

    def status(self, command="STATUS"):
        out = {}
        for key, value in __import__("re").findall(r"(\w+)=(\S+)", self.cmd(command, command.split()[0])[-1]):
            out[key] = value
        return out

    def close(self):
        try:
            self.cmd("QUIT", "QUIT")
        finally:
            self.proc.stdin.close()
            self.proc.wait(timeout=120)


class BridgeTransport:
    def __init__(self, bridge):
        self.b = bridge
        self.acks = []

    def write_reg(self, addr, value):
        line = self.b.cmd("WR %02x %08x" % (addr, value), "WR")[-1]
        ack = int(line.split()[4], 16)
        self.acks.append(ack)
        if ack != 0x4B:
            raise RuntimeError("write not acknowledged with K")

    def read_reg(self, addr):
        line = self.b.cmd("RD %02x" % addr, "RD")[-1]
        return int(line.split()[3], 16)


def boot(bridge):
    bridge.status("COLD")
    bridge.status("RSTN 1")
    bridge.status("PLL 1")
    bridge.cmd("RUN 8", "RUN")


def cram_load(tx, data, base):
    tx.write_reg(0x62, base)
    for byte in data:
        tx.write_reg(0x63, byte)


def provision(bridge, tx, driver):
    bridge.cmd("ENTROPY 0123456789abcdef0011223344556677", "ENTROPY")
    keys = load_hex(VEC / "keystore.hex")
    sig = load_hex(VEC / "prov_sig.hex")
    if isinstance(driver, slhd.SolLatticeHostDriver):
        driver.load_cram(0x000, keys)
        driver.load_cram(0x800, sig)
    else:
        driver.load_cram(0x000, keys)
        driver.load_cram(0x800, sig)
    tx.write_reg(0x65, len(sig))
    tx.write_reg(0x60, 1)
    st = bridge.status("WAITCRYPTO")
    return st


@pytest.fixture(scope="module")
def board():
    b = Bridge()
    yield b
    b.close()


def expected_keystore_pin_hash():
    ks = load_hex(VEC / "keystore.hex")
    return ks[0x20:0x30], ks[0x30:0x50]


def test_pin_hash_domain_prefix_matches_keystore_and_rtl():
    salt, stored = expected_keystore_pin_hash()
    assert salt == SALT
    assert stored == hashlib.sha256(b"G255/PIN/v1\x00" + salt + PIN).digest()
    assert stored != hashlib.sha256(salt + PIN).digest()
    assert ghd.PIN_HASH_DOMAIN == b"G255/PIN/v1\x00"
    rtl = (ROOT / "rtl" / "galactus_crypto.v").read_text()
    assert 'S_PIN  = {"G255/PIN/v1", 8\'h00}' in rtl


def test_sol_lattice_driver_protocol_constants():
    assert (slhd.REG_ID, slhd.REG_NODE, slhd.REG_STATUS) == (0x00, 0x02, 0x03)
    assert (slhd.REG_CR_CMD, slhd.REG_CR_STATUS, slhd.REG_OP_CMD, slhd.REG_SIG_LEN) == (0x60, 0x61, 0x64, 0x65)
    assert slhd.CRAM_SIG_BUF_OFF == 0x800
    assert slhd.ACK_OK == 0x4B
    frame = b"W" + bytes([0x55]) + struct.pack(">I", 100000)
    assert frame == bytes.fromhex("5755000186a0")


def run_driver_auth_flow(board, driver_cls):
    boot(board)
    tx = BridgeTransport(board)
    drv = driver_cls(tx)
    ident = drv.verify_identity()
    assert ident[0] == "G255"
    sealed = provision(board, tx, drv)
    assert sealed["sealed"] == "1" and sealed["cr_result"] == "0"
    board.status("PIN token 1")
    board.status("RUN 6")
    ctr = int(board.status()["auth_ctr"])
    sigfile = VEC / ("op_c%d_m00000005.hex" % (ctr + 1))
    board.cmd("TOKLOAD %s 2512" % sigfile, "TOKLOAD")
    res = drv.run_op_auth(0x0005, 2512)
    st = board.status()
    return tx, drv, res, st


def test_sol_lattice_driver_op_auth_success_and_cfg_unlock(board):
    tx, drv, res, st = run_driver_auth_flow(board, slhd.SolLatticeHostDriver)
    assert tx.acks and all(a == 0x4B for a in tx.acks)
    assert res["verified"] is True and res["result"] == 0
    assert res["cfg_unlock_pending"] is True
    assert st["cfg_unlock"] == "1" and st["cr_result"] == "0"


def test_galactus_driver_op_auth_with_domain_pin_hash_success(board):
    tx, drv, res, st = run_driver_auth_flow(board, ghd.Galactus255HostDriver)
    assert tx.acks and all(a == 0x4B for a in tx.acks)
    assert res["ok"] is True and res["result"] == 0 and res["aborted"] is False
    assert res["cfg_unlock_pending"] is True
    assert st["cfg_unlock"] == "1"


def hot_pull(board, driver_cls):
    boot(board)
    tx = BridgeTransport(board)
    drv = driver_cls(tx)
    sealed = provision(board, tx, drv)
    assert sealed["sealed"] == "1"
    board.status("PIN token 1")
    board.status("RUN 6")
    ctr = int(board.status()["auth_ctr"])
    sigfile = VEC / ("op_c%d_m00000005.hex" % (ctr + 1))
    board.cmd("TOKLOAD %s 2512" % sigfile, "TOKLOAD")
    tx.write_reg(0x64, 0x0005)
    tx.write_reg(0x65, 2512)
    board.cmd("PULLAT 150", "PULLAT")
    tx.write_reg(0x60, 2)
    st = board.status("WAITCRYPTO")
    cr = tx.read_reg(0x61)
    pulled = board.cmd("PULLDONE", "PULLDONE")[-1]
    return cr, st, pulled


def test_sol_lattice_driver_reads_result_6_after_hot_pull(board):
    cr, st, pulled = hot_pull(board, slhd.SolLatticeHostDriver)
    assert "PULLDONE 1" in pulled
    assert (cr & 1) == 0 and ((cr >> 4) & 0xF) == 6
    assert board.status()["cfg_unlock"] == "0"
    tx = BridgeTransport(board)
    drv = slhd.SolLatticeHostDriver(tx)
    board.status("PIN token 1")
    board.status("RUN 6")
    ctr = int(board.status()["auth_ctr"])
    sigfile = VEC / ("op_c%d_m00000005.hex" % (ctr + 1))
    board.cmd("TOKLOAD %s 2512" % sigfile, "TOKLOAD")
    res = drv.run_op_auth(0x0005, 2512)
    assert res["result"] == 0 and res["cfg_unlock_pending"] is True


def test_galactus_driver_reports_result_6_after_hot_pull(board):
    boot(board)
    tx = BridgeTransport(board)
    drv = ghd.Galactus255HostDriver(tx)
    sealed = provision(board, tx, drv)
    assert sealed["sealed"] == "1"
    board.status("PIN token 1")
    board.status("RUN 6")
    ctr = int(board.status()["auth_ctr"])
    sigfile = VEC / ("op_c%d_m00000005.hex" % (ctr + 1))
    board.cmd("TOKLOAD %s 2512" % sigfile, "TOKLOAD")
    tx.write_reg(0x64, 0x0005)
    tx.write_reg(0x65, 2512)
    board.cmd("PULLAT 150", "PULLAT")
    tx.write_reg(0x60, 2)
    board.status("WAITCRYPTO")
    pulled = board.cmd("PULLDONE", "PULLDONE")[-1]
    assert "PULLDONE 1" in pulled
    cr = drv._read_u32(ghd.REG_CR_STATUS)
    appr = drv._read_u32(ghd.REG_APPROVAL)
    result = (cr >> 4) & 0xF
    assert (cr & 1) == 0 and result == ghd.RESULT_ABORTED
    assert ((appr >> 8) & 1) == 0
    assert board.status()["cfg_unlock"] == "0"


def sol_send(board, data):
    info = board.cmd("SOL " + data.hex(), "SOLST")
    status = {}
    import re
    for key, value in re.findall(r"(\w+)=(\S+)", info[-1]):
        status[key] = value
    board.cmd("RD 31", "RD")
    last = board.cmd("RD 31", "RD")
    return status


def env_last(board):
    line = board.cmd("RD 50", "RD")[-1]
    return int(line.split()[3], 16)


def setup_envelope_board(board):
    boot(board)
    tx = BridgeTransport(board)
    drv = ghd.Galactus255HostDriver(tx)
    sealed = provision(board, tx, drv)
    assert sealed["sealed"] == "1"
    tx.write_reg(0x55, NOW)
    return tx


def test_codec_layout_matches_rtl_reference_vector():
    plain = wc.encode_plaintext(20, 250, 7, 0x6A, 30, NOW, DECL, b"")
    assert plain.hex() == "47323535010000000000001114fa000000070000006a001e000186a080"
    aead = wc.encode_aead(KEY, (1).to_bytes(12, "big"), 20, 250, 1, 0x1111, 30, NOW, DECL, bytes((j ^ 0x5A) & 0xFF for j in range(4)))
    ref = load_hex(VEC / "pkt_t_ok.hex")
    assert aead == ref
    plain_dec, fields = wc.decode_aead(KEY, aead)
    assert fields["src"] == 20 and fields["dst"] == 250 and fields["seq"] == 1


def test_codec_refuses_sol0_act256_and_bounds():
    for bad in (0, 256):
        with pytest.raises(wc.SolLatticeWireError):
            wc.encode_plaintext(bad, 250, 1, 1, 30, NOW, DECL)
        with pytest.raises(wc.SolLatticeWireError):
            wc.encode_plaintext(20, bad, 1, 1, 30, NOW, DECL)
    with pytest.raises(wc.SolLatticeWireError):
        wc.encode_plaintext(20, 250, 1, 1, 30, NOW, DECL, bytes(1472 - 29 + 1))
    ok = wc.encode_plaintext(255, 255, 1, 1, 30, NOW, DECL, bytes(1472 - 29))
    assert len(ok) == 1472
    d = wc.from_master_dict({"src": 255, "dst": 250, "seq": 3, "nonce": 4, "ttl": 30, "issued": NOW, "effects": DECL, "payload": b"ab"}, aead=False)
    f = wc.parse_plaintext(d)
    assert f["src"] == 255 and f["dst"] == 250 and f["payload"] == b"ab"
    s = wc.from_master_dict({"src": 20, "dst": 250, "seq": 3, "all_stop": True}, aead=False)
    assert wc.parse_plaintext(s)["all_stop"] is True and s[5] == 0x04


def test_codec_wire_bytes_on_live_board(board):
    tx = setup_envelope_board(board)
    results = {}
    pkt = wc.encode_aead(KEY, (11).to_bytes(12, "big"), 20, 250, 1, 0x3001, 30, NOW, DECL, b"abcd")
    sol_send(board, pkt)
    results["aead_ok"] = env_last(board)
    pkt = wc.encode_aead(KEY, (12).to_bytes(12, "big"), 255, 250, 1, 0x3002, 30, NOW, DECL, b"abcd")
    sol_send(board, pkt)
    results["aead_src255"] = env_last(board)
    pkt = wc.encode_aead(KEY, (13).to_bytes(12, "big"), 20, 17, 1, 0x3003, 30, NOW, DECL, b"abcd")
    sol_send(board, pkt)
    results["aead_other"] = env_last(board)
    pkt = wc.encode_aead(KEY, (14).to_bytes(12, "big"), 30, 250, 1, 0x3004, 30, NOW, DECL, b"", all_stop=True)
    sol_send(board, pkt)
    results["aead_allstop"] = env_last(board)
    st = board.status()
    results["all_stop_o"] = st["all_stop"]
    for name, word in results.items():
        print(name, hex(word) if isinstance(word, int) else word)
    assert results["aead_ok"] & 0xFF == 0x00
    assert (results["aead_ok"] >> 8) & 0xFF == 20
    assert (results["aead_ok"] >> 16) & 0xFF == 250
    assert results["aead_src255"] & 0xFF == 0x00
    assert (results["aead_src255"] >> 8) & 0xFF == 255
    assert results["aead_other"] & 0xFF == 0x02
    assert results["aead_allstop"] & 0xFF == 0x01
    assert results["all_stop_o"] == "1"


def test_codec_sol0_refused_on_live_board(board):
    tx = setup_envelope_board(board)
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    def raw(src, dst, n, nonce):
        body = struct.pack(">BBIIHI", src, dst, 9, nonce, 30, NOW) + bytes([DECL]) + b"abcd"
        hdr = b"G255" + bytes([1, 1]) + struct.pack(">H", 0) + struct.pack(">I", 12 + len(body) + 16)
        an = n.to_bytes(12, "big")
        return hdr + an + ChaCha20Poly1305(KEY).encrypt(an, body, hdr)
    sol_send(board, raw(0, 250, 21, 0x4001))
    src0 = env_last(board)
    sol_send(board, raw(20, 0, 22, 0x4002))
    dst0 = env_last(board)
    assert src0 & 0xFF == 0x15
    assert dst0 & 0xFF == 0x16


def test_plaintext_codec_bytes_accepted_by_envelope_rtl():
    log = find_alignment_log().read_text()
    assert "RESULT tb_p0_alignment" in log
    assert "fail=0" in log.split("RESULT tb_p0_alignment")[-1]
    assert "PASS codec plaintext src=255" in log
    assert "PASS codec plaintext dst=255 at Node 255 Science" in log
