import ast
import hashlib
import io
import json
import tokenize
from pathlib import Path

import pytest

import quorum_fault_soak as soak

HERE = Path(__file__).resolve().parent
REPORT = HERE / "SOAK_REPORT.json"
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."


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


@pytest.fixture(scope="session")
def report():
    live = soak.run_campaign(0)
    assert live["expected_outcomes_met"] is True
    committed = json.loads(REPORT.read_text(encoding="utf-8"))
    assert committed["scenarios_passed"] == 9
    assert committed["frames_authenticated"] >= 200
    return live


def scenario(report, sid):
    found = [s for s in report["scenarios"] if s["id"] == sid]
    assert len(found) == 1
    return found[0]


def test_ip_map_all_255_nodes_and_science():
    assert soak.ip_map_ok()
    assert soak.node_to_ip(1) == "192.168.8.1"
    assert soak.node_to_ip(15) == "192.168.8.15"
    assert soak.node_to_ip(16) == "192.168.16.16"
    assert soak.node_to_ip(95) == "192.168.16.95"
    assert soak.node_to_ip(96) == "192.168.96.96"
    assert soak.node_to_ip(165) == "192.168.96.165"
    assert soak.node_to_ip(166) == "10.168.0.166"
    assert soak.node_to_ip(215) == "10.168.0.215"
    assert soak.node_to_ip(216) == "10.216.0.216"
    assert soak.node_to_ip(245) == "10.216.0.245"
    assert soak.node_to_ip(246) == "10.246.0.246"
    assert soak.node_to_ip(250) == "10.246.0.250"
    assert soak.node_to_ip(255) == "10.246.0.255"
    with pytest.raises(soak.SoakError):
        soak.node_to_ip(0)


def test_pin_binding_domain():
    assert soak.PIN_HASH_DOMAIN == b"G255/PIN/v1\x00"
    salt = soak.PIN_SALT
    pin = soak.PIN_BYTES
    assert soak.pin_binding(salt, pin) == hashlib.sha256(b"G255/PIN/v1\x00" + salt + pin).digest()


def test_quorum_rule_seven_of_eleven_three_blocs():
    assert soak.quorum_ok(range(1, 12))
    assert soak.quorum_ok((1, 2, 3, 4, 5, 6, 7))
    assert soak.quorum_ok((4, 5, 6, 7, 8, 9, 10, 11))
    assert soak.quorum_ok((1, 2, 3, 4, 5, 6, 7, 8, 9))
    assert not soak.quorum_ok((4, 5, 6, 7, 8, 9))
    assert not soak.quorum_ok((1, 2, 3, 4, 5, 6))


def test_wire_format_seventeen_byte_body_and_aead():
    body = soak.build_body(255, 250, 1, 2, 30, 1000, 0x80, b"")
    assert len(body) == 17
    plain = soak.encode_plaintext(255, 250, 1, 2, 30, 1000, 0x80)
    assert len(plain) == 29
    assert plain[0:4] == b"G255"
    nonce = soak.aead_nonce_for(255, 1)
    outer = soak.encode_aead(soak.SEED_KEY, nonce, 255, 250, 1, 2, 30, 1000, 0x80)
    assert outer[5] & soak.FLAG_AEAD
    fields = soak.decode_aead(soak.SEED_KEY, outer)
    assert fields["src"] == 255 and fields["dst"] == 250
    assert len(outer) == 57


def test_scenario_1_nominal_11_and_7(report):
    s = scenario(report, 1)
    assert s["pass"]
    assert s["gate_11"] == 0 and s["gate_7"] == 0
    assert s["votes_11"] == list(range(1, 12))
    assert s["votes_7"] == [1, 2, 3, 4, 5, 6, 7]
    assert s["blocs_7"] == [0, 1, 2]


def test_scenario_2_single_bloc_drop(report):
    s = scenario(report, 2)
    assert s["pass"]
    assert len(s["votes_8"]) == 8 and len(s["votes_9"]) == 9
    assert s["gate_8"] == 0 and s["gate_9"] == 0


def test_scenario_3_dual_bloc_drop_refused(report):
    s = scenario(report, 3)
    assert s["pass"]
    assert s["votes_6"] == [4, 5, 6, 7, 8, 9]
    assert s["gate_6"] == 0x0A
    assert s["quorum_ok"] is False
    assert s["observed"] == "REFUSED"


def test_scenario_4_sol0_refused(report):
    s = scenario(report, 4)
    assert s["pass"]
    assert s["plaintext_code"] == 0x15
    assert s["aead_code"] == 0x15


def test_scenario_5_replay_refused(report):
    s = scenario(report, 5)
    assert s["pass"]
    assert s["first_code"] == 0x00
    assert s["replay_code"] in (0x1B, 0x1C)


def test_scenario_6_tampered_tag_refused(report):
    s = scenario(report, 6)
    assert s["pass"]
    assert s["code"] == 0x17


def test_scenario_7_law0_and_plant_life_latched(report):
    s = scenario(report, 7)
    assert s["pass"]
    assert s["law0_envelope"] == 0x1D
    assert s["plant_envelope"] == 0x1D
    assert s["law0_gate"] == 0x01
    assert s["plant_gate"] == 0x02
    assert s["law0_retry"] == 0x03
    assert s["plant_retry"] == 0x03
    assert s["votes"] == list(range(1, 12))


def test_scenario_8_mid_spi_pull_abort(report):
    s = scenario(report, 8)
    assert s["pass"]
    assert s["held"]["result"] == 0
    assert s["pulled"]["result"] == 6
    assert s["pulled"]["tok_present"] == 0
    assert s["pulled"]["aborted"] is True


def test_scenario_9_node255_telemetry_and_all_stop(report):
    s = scenario(report, 9)
    assert s["pass"]
    assert s["telemetry_code"] == 0x00
    assert s["science_ip"] == "10.246.0.255"
    assert s["board_ip"] == "10.246.0.250"
    assert all(code == 0x01 for code in s["all_stop_codes"])
    assert all(v == 1 for v in s["all_stop_o"].values())
    assert set(s["all_stop_o"]) == set(str(n) for n in soak.ACTIVE_NODES)


def test_report_counts_frames_and_udp(report):
    assert report["scenarios_total"] == 9
    assert report["scenarios_passed"] == 9
    assert report["scenarios_failed"] == 0
    assert report["frames_authenticated"] >= 200
    assert report["frames_tx"] == report["frames_rx"]
    assert report["udp_port"] == 50255
    assert report["expected_outcomes_met"] is True
    assert report["boot_mesh_pass"] is True
    ids = [n["id"] for n in report["nodes"]]
    assert ids == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 250, 255]
    assert report["nodes"][-1]["ip"] == "10.246.0.255"
    assert report["credit"] == CREDIT


def test_omega_clean_python():
    for name in ("quorum_fault_soak.py", "test_quorum_fault_soak.py"):
        counts = omega_counts(HERE / name)
        assert counts["hash_chars"] == 0, name
        assert counts["comment_tokens"] == 0, name
        assert counts["docstrings"] == 0, name
        assert counts["dollar_chars"] == 0, name


def test_credit_line_and_no_obsolete_names():
    text = (HERE / "README.md").read_text(encoding="utf-8")
    assert CREDIT in text
    banned = ("Morad" + "ib", "Quantum" + " 9", "Q" + "9", "six" + "-ring")
    for path in HERE.glob("*"):
        if path.is_file() and path.suffix in (".md", ".py", ".txt", ".json"):
            body = path.read_text(encoding="utf-8", errors="ignore")
            for token in banned:
                assert token not in body, path.name
