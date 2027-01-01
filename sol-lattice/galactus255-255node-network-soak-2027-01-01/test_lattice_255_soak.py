import ast
import hashlib
import io
import json
import tokenize
from pathlib import Path

import pytest

import lattice_255_soak as soak

HERE = Path(__file__).resolve().parent
REPORT = HERE / "SOAK_REPORT.json"
MARKDOWN = HERE / "SOAK_REPORT.md"
CREDIT = "Design by Brian Joseph Durgin."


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
    assert committed["scenarios_passed"] == 12
    assert committed["nodes_bound"] == 255
    assert committed["frames_tx"] == live["frames_tx"]
    assert committed["frames_authenticated"] == live["frames_authenticated"]
    return live


def scenario(report, sid):
    found = [s for s in report["scenarios"] if s["id"] == sid]
    assert len(found) == 1
    return found[0]


def test_ip_map_all_255_nodes_six_bands():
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
    for n in range(1, 256):
        assert soak.ip_to_node(soak.node_to_ip(n)) == n
    with pytest.raises(soak.SoakError):
        soak.node_to_ip(0)
    with pytest.raises(soak.SoakError):
        soak.ip_to_node("192.168.8.0")
    with pytest.raises(soak.SoakError):
        soak.ip_to_node("192.168.8.200")
    with pytest.raises(soak.SoakError):
        soak.ip_to_node("0.0.0.0")


def test_band_counts_sum_to_255():
    assert sum(soak.BAND_COUNTS.values()) == 255
    assert soak.BAND_COUNTS["command"] == 15
    assert soak.BAND_COUNTS["monitoring"] == 80
    assert soak.BAND_COUNTS["intervention"] == 70
    assert soak.BAND_COUNTS["restoration"] == 50
    assert soak.BAND_COUNTS["protection"] == 30
    assert soak.BAND_COUNTS["science"] == 10
    assert len(soak.ALL_NODES) == 255
    assert set(soak.PARTITION_A).isdisjoint(soak.PARTITION_B)
    assert set(soak.PARTITION_A) | set(soak.PARTITION_B) == set(soak.ALL_NODES)


def test_pin_binding_domain_and_test_only_key():
    assert soak.PIN_HASH_DOMAIN == b"G255/PIN/v1\x00"
    salt = soak.PIN_SALT
    pin = soak.PIN_BYTES
    assert soak.pin_binding(salt, pin) == hashlib.sha256(b"G255/PIN/v1\x00" + salt + pin).digest()
    assert "TEST-ONLY" in soak.TEST_ONLY_KEY_LABEL
    assert soak.SEED_KEY == hashlib.sha256(b"TEST-ONLY-G255-255NODE-SOAK-2027-01-01").digest()


def test_quorum_rule_seven_of_eleven_three_blocs():
    assert soak.quorum_ok(range(1, 12))
    assert soak.quorum_ok((1, 2, 3, 4, 5, 6, 7))
    assert soak.quorum_ok((4, 5, 6, 7, 8, 9, 10, 11))
    assert soak.quorum_ok((1, 2, 3, 4, 5, 6, 7, 8, 9))
    assert not soak.quorum_ok((4, 5, 6, 7, 8, 9))
    assert not soak.quorum_ok((1, 2, 3, 4, 5, 6))
    assert not soak.quorum_ok((7, 8, 9, 10, 11))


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
    assert soak.FLAG_ALL_STOP == 0x04
    assert soak.E_PLANT_LIFE == 0x40
    assert soak.UDP_PORT == 50255


def test_boot_255_nodes(report):
    s = scenario(report, 0)
    assert s["pass"]
    assert s["bound_nodes"] == 255
    assert s["ring_ok"] == 255
    assert s["hub_ok"] == 254
    assert s["cross_band_ok"] == 30
    assert s["ip_map"] is True
    assert report["nodes_bound"] == 255
    assert report["boot_mesh_pass"] is True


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


def test_scenario_5_spoofed_source_ip_refused(report):
    s = scenario(report, 5)
    assert s["pass"]
    assert s["mismatch_code"] == 0x15
    assert s["wrong_band_code"] == 0x15
    assert s["sol_ip_code"] == 0x15
    assert s["stolen_src_code"] == 0x15
    assert s["attacker_code"] == 0x15
    assert s["observed"] == "REFUSED 0x15"


def test_scenario_6_replay_storm_refused(report):
    s = scenario(report, 6)
    assert s["pass"]
    assert s["first_code"] == 0x00
    assert s["storm"] == 1024
    assert s["replay_refused"] == 1024
    assert s["fresh_code"] == 0x00
    assert set(s["replay_code_set"]).issubset({0x1B, 0x1C})


def test_scenario_7_tampered_tag_refused(report):
    s = scenario(report, 7)
    assert s["pass"]
    assert s["code"] == 0x17


def test_scenario_8_law0_and_plant_life_propagated(report):
    s = scenario(report, 8)
    assert s["pass"]
    assert s["law0_envelope"] == 0x1D
    assert s["plant_envelope"] == 0x1D
    assert s["law0_gate"] == 0x01
    assert s["plant_gate"] == 0x02
    assert s["law0_retry"] == 0x03
    assert s["plant_retry"] == 0x03
    assert s["law0_propagated"] == 255
    assert s["plant_propagated"] == 255
    assert s["law0_latched_nodes"] == 255
    assert s["plant_latched_nodes"] == 255
    assert s["votes"] == list(range(1, 12))


def test_scenario_9_node255_telemetry(report):
    s = scenario(report, 9)
    assert s["pass"]
    assert s["telemetry_code"] == 0x00
    assert s["science_ip"] == "10.246.0.255"
    assert s["board_ip"] == "10.246.0.250"


def test_scenario_10_split_brain_partition(report):
    s = scenario(report, 10)
    assert s["pass"]
    assert s["cross_code"] == 0x21
    assert s["votes_a"] == []
    assert s["votes_b"] == [7, 8, 9, 10, 11]
    assert s["gate_a"] == 0x0A
    assert s["gate_b"] == 0x0A
    assert s["stop_b_code"] == 0x01
    assert s["stop_a_code"] == 0x21
    assert s["side_a_nodes"] + s["side_b_nodes"] == 255


def test_scenario_11_split_brain_heal(report):
    s = scenario(report, 11)
    assert s["pass"]
    assert s["heal_code"] == 0x00
    assert s["votes_heal"] == list(range(1, 12))
    assert s["gate_heal"] == 0


def test_scenario_12_all_stop_all_255(report):
    s = scenario(report, 12)
    assert s["pass"]
    assert s["all_stop_accepted"] == 255
    assert s["all_stop_latched"] == 255
    assert s["post_stop_code"] == 0x1F
    assert s["science_ip"] == "10.246.0.255"


def test_report_counts_frames_and_udp(report):
    committed = json.loads(REPORT.read_text(encoding="utf-8"))
    assert report["scenarios_total"] == 12
    assert report["scenarios_passed"] == 12
    assert report["scenarios_failed"] == 0
    assert report["frames_authenticated"] >= 1500
    assert report["frames_tx"] == report["frames_rx"]
    assert report["udp_port"] == 50255
    assert report["expected_outcomes_met"] is True
    assert report["boot_mesh_pass"] is True
    assert report["credit"] == CREDIT
    assert report["latency"]["count"] == report["frames_tx"]
    assert committed["frames_tx"] == report["frames_tx"]
    assert committed["frames_refused"] == report["frames_refused"]
    assert committed["frames_partition_drop"] == report["frames_partition_drop"]
    md = MARKDOWN.read_text(encoding="utf-8")
    assert "255" in md
    assert CREDIT in md
    assert str(committed["frames_tx"]) in md
    assert str(committed["frames_authenticated"]) in md


def test_omega_clean_python():
    for name in ("lattice_255_soak.py", "test_lattice_255_soak.py"):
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
