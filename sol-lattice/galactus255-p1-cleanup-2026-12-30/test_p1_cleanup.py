import ast
import hashlib
import importlib.util
import io
import subprocess
import sys
import tokenize
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))

import sol_lattice_card_spi_bridge as bridge
import sol_lattice_udp_gateway as gateway

spec = importlib.util.spec_from_file_location("sol_lattice_master_p1", HERE / "SOL_LATTICE_MASTER.py")
master = importlib.util.module_from_spec(spec)
sys.modules["sol_lattice_master_p1"] = master
spec.loader.exec_module(master)

EXPECTED = {}
for n in range(1, 16):
    EXPECTED[n] = "192.168.8.%d" % n
for n in range(16, 96):
    EXPECTED[n] = "192.168.16.%d" % n
for n in range(96, 166):
    EXPECTED[n] = "192.168.96.%d" % n
for n in range(166, 216):
    EXPECTED[n] = "10.168.0.%d" % n
for n in range(216, 246):
    EXPECTED[n] = "10.216.0.%d" % n
for n in range(246, 256):
    EXPECTED[n] = "10.246.0.%d" % n


def omega_counts(path):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    docs = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docs += 1
    comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
    return {"hash_chars": src.count(chr(35)), "comment_tokens": comments, "docstrings": docs, "dollar_chars": src.count(chr(36))}


@pytest.mark.parametrize("node", list(range(1, 256)))
def test_master_ip_matches_gateway_for_every_node(node):
    assert master.lattice_ip(node) == gateway.node_to_ip(node)
    assert master.lattice_ip(node) == EXPECTED[node]
    assert gateway.ip_to_node(master.lattice_ip(node)) == node


def test_all_255_addresses_match_gateway():
    matches = sum(1 for n in range(1, 256) if master.lattice_ip(n) == gateway.node_to_ip(n) == EXPECTED[n])
    assert matches == 255
    assert master.lattice_ip(0) == "0.0.0.0"
    assert master.lattice_ip(256) == "127.0.0.1"
    assert not any(master.lattice_ip(n).startswith("192.168.0.") for n in range(1, 166))


def test_master_self_tests_still_pass():
    proc = subprocess.run([sys.executable, str(HERE / "SOL_LATTICE_MASTER.py"), "--test"], cwd=str(HERE), capture_output=True, text=True, timeout=900)
    (ROOT / "logs" / "master_fixed_test_pytest.log").write_text(proc.stdout + proc.stderr, encoding="utf-8")
    assert proc.returncode == 0
    assert "TOTAL: 110/110 PASS" in proc.stdout


def test_eight_laws_plant_life_is_final_in_software_and_rtl():
    ok, why = master.eight_laws_gate(master.DeclaredEffects(harms_plant_life=True))
    assert ok is False and "Law 1" in why and "final" in why
    rtl = (ROOT / "rtl" / "eight_laws_gate.v").read_text()
    assert "E_PLANT_LIFE = 6" in rtl
    assert "effects[E_PLANT_LIFE]" in rtl
    tb = (ROOT / "logs" / "tb_eight_laws_p1.log").read_text()
    assert "RESULT tb_eight_laws_p1 pass=40 fail=0" in tb
    regmap = (ROOT / "REGISTER_MAP.md").read_text()
    assert "E_PLANT_LIFE" in regmap and "hot-pull abort" in regmap


def test_virtual_board_trace_p1():
    log = (ROOT / "logs" / "tb_virtual_board_trace_p1.log").read_text()
    assert "RESULT tb_virtual_board_trace pass=152 fail=0" in log
    import json
    trace = json.loads((ROOT / "board_sim_trace_v2_p1_2026-12-30.json").read_text())
    assert trace["summary"]["passed"] == 152 and trace["summary"]["failed"] == 0
    codes = [(e["source"], e["code"]) for e in trace["envelope_verdicts"]]
    assert (255, "0x00") in codes
    assert (20, "0x1d") in codes
    assert any(e["code"] == "0x01" for e in trace["envelope_verdicts"])


def test_cosim_p1_live():
    import json
    res = json.loads((ROOT / "cosim" / "cosim_soak_v2_p1_results_2026-12-30.json").read_text())
    assert res["checks_failed"] == 0 and res["checks_passed"] == res["checks_total"]
    names = [c["name"] for c in res["checks"] if c["phase"] == "f" and c["pass"]]
    assert any("timeout" in n for n in names)
    assert any("hot-pull" in n for n in names)
    assert any("Node 255" in n for n in names)
    assert any("plant" in n for n in names)
    assert any("All-Stop" in n for n in names)


def reader_frame(status, payload):
    return bridge.encode_frame(bridge.SLCR_START_READER, status, payload)


def test_slcr1_crc_check_value_and_roundtrip():
    assert bridge.crc16(b"123456789") == 0x29B1
    frame = bridge.encode_frame(bridge.SLCR_START_HOST, bridge.CMD_PRESENCE)
    assert frame[0] == 0xA5
    assert bridge.decode_frame(frame, bridge.SLCR_START_HOST) == (bridge.CMD_PRESENCE, b"")
    bad = bytearray(frame)
    bad[-1] ^= 0x01
    with pytest.raises(bridge.BridgeError):
        bridge.decode_frame(bytes(bad), bridge.SLCR_START_HOST)


def test_card_bridge_builds_exact_spi_mode0_reply():
    salt = hashlib.sha256(b"G255-TEST-salt").digest()[:16]
    pin = b"20261213"
    sig = bytes(range(256)) + bytes(range(144))
    assert len(sig) == 400
    b = bridge.CardSpiBridge(salt)
    assert b.observe_presence(reader_frame(0, b"\x01")) == 1
    b.power_on(reader_frame(0, bytes.fromhex("3B00")))
    op_cmd = (5).to_bytes(4, "big")
    challenge = hashlib.sha256(b"challenge").digest()
    req = bridge.build_spi_request(op_cmd, challenge)
    assert len(req) == 37 and req[0] == 0xA5
    ex = b.spi_exchange(req, reader_frame(0, pin + sig + b"\x90\x00"))
    reply = ex["spi_reply"]
    assert reply[0] == 0x5A
    assert reply[1:9] == pin
    assert reply[9:11] == (400).to_bytes(2, "big")
    assert reply[11:] == sig
    parsed = bridge.parse_spi_reply(reply)
    assert parsed["pin"] == pin and parsed["signature"] == sig
    wire = b.spi_wire_bytes(ex)
    assert wire[:37] == bytes(37) and wire[37:] == reply
    assert ex["pin_binding"] == hashlib.sha256(b"G255/PIN/v1\x00" + salt + pin).digest()
    assert ex["apdu"][:4] == bytes([0x80, 0xC0, 0x00, 0x00])
    assert ex["apdu"][5:9] == op_cmd and ex["apdu"][9:41] == challenge


def test_card_removal_drops_tok_present_immediately():
    salt = bytes(16)
    b = bridge.CardSpiBridge(salt)
    b.observe_presence(reader_frame(0, b"\x01"))
    assert b.tok_present == 1
    assert b.observe_presence(reader_frame(0, b"\x00")) == 0
    assert b.tok_present == 0 and b.hot_pulls == 1
    req = bridge.build_spi_request(bytes(4), bytes(32))
    with pytest.raises(bridge.BridgeError):
        b.spi_exchange(req, reader_frame(0, b"20261213" + b"sig" + b"\x90\x00"))
    b.observe_presence(reader_frame(0, b"\x01"))
    with pytest.raises(bridge.BridgeError):
        b.spi_exchange(req, reader_frame(bridge.ST_NO_CARD, b""))
    assert b.tok_present == 0


def test_card_bridge_rejects_bad_spi_request():
    with pytest.raises(bridge.BridgeError):
        bridge.parse_spi_request(b"\xA4" + bytes(36))
    with pytest.raises(bridge.BridgeError):
        bridge.parse_spi_request(b"\xA5" + bytes(10))


def test_omega_clean_new_python():
    for name in ["sol_lattice_card_spi_bridge.py", "test_p1_cleanup.py", "../cosim/galactus255_cosim_soak_v2_p1.py"]:
        counts = omega_counts(HERE / name)
        assert counts["hash_chars"] == 0, (name, counts)
        assert counts["comment_tokens"] == 0, (name, counts)
        assert counts["docstrings"] == 0, (name, counts)
        assert counts["dollar_chars"] == 0, (name, counts)
