import json
import os
import re
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
BRIDGE_PY = HERE / "sol_lattice_live_gui_bridge.py"
EVIDENCE = []


def free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def http(method, url, body=None, origin=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if origin is not None:
        req.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers), exc.read()


@pytest.fixture(scope="module")
def bridge(tmp_path_factory):
    http_port = free_port()
    log_path = HERE / "bridge_server_test.log"
    log = open(log_path, "w")
    proc = subprocess.Popen([sys.executable, str(BRIDGE_PY), "--http-port", str(http_port), "--udp-port", "0", "--build-dir", str(tmp_path_factory.mktemp("build"))], cwd=str(HERE), stdout=log, stderr=subprocess.STDOUT, text=True)
    base = "http://127.0.0.1:" + str(http_port)
    deadline = time.monotonic() + 600
    ready = None
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            break
        text = log_path.read_text()
        m = re.search(r"READY (http://\S+) udp=127\.0\.0\.1:(\d+) vvp_pid=(\d+)", text)
        if m:
            ready = m
            break
        time.sleep(0.5)
    log.close()
    assert ready is not None, log_path.read_text()
    info = {"proc": proc, "base": base, "udp_port": int(ready.group(2)), "vvp_pid": int(ready.group(3)), "http_port": http_port}
    yield info
    proc.send_signal(signal.SIGTERM)
    try:
        proc.wait(timeout=120)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=30)


def status(bridge):
    code, headers, body = http("GET", bridge["base"] + "/api/status")
    assert code == 200
    return json.loads(body)


def post(bridge, path, body):
    code, headers, raw = http("POST", bridge["base"] + path, body)
    return code, json.loads(raw)


def record(name, data):
    EVIDENCE.append({"test": name, "data": data})
    print("EVIDENCE " + name + " " + json.dumps(data, sort_keys=True))


def test_live_vvp_chip_process_is_running(bridge):
    os.kill(bridge["vvp_pid"], 0)
    cmdline = Path("/proc/" + str(bridge["vvp_pid"]) + "/cmdline").read_bytes().replace(b"\x00", b" ").decode()
    record("live_vvp_chip_process_is_running", {"vvp_pid": bridge["vvp_pid"], "cmdline": cmdline.strip(), "udp_port": bridge["udp_port"], "http_port": bridge["http_port"]})
    assert "vvp" in cmdline and "galactus255_board_cosim.vvp" in cmdline


def test_get_root_serves_console(bridge):
    code, headers, body = http("GET", bridge["base"] + "/")
    text = body.decode("utf-8")
    assert code == 200
    assert headers.get("Content-Type", "").startswith("text/html")
    assert "Sol Lattice AI Omega Prime" in text
    assert "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok." in text
    for endpoint in ("/api/status", "/api/reg/read", "/api/reg/write", "/api/envelope/send"):
        assert endpoint in text
    assert text == (HERE / "gui_live_bridge_console.html").read_text()
    record("get_root_serves_console", {"status": code, "bytes": len(body)})


def test_cors_headers_for_github_pages_gui(bridge):
    code, headers, body = http("GET", bridge["base"] + "/api/status", origin="https://briand79.github.io")
    assert code == 200
    assert headers.get("Access-Control-Allow-Origin") == "https://briand79.github.io"
    code2, headers2, _ = http("OPTIONS", bridge["base"] + "/api/envelope/send", origin="https://briand79.github.io")
    assert code2 == 204
    assert headers2.get("Access-Control-Allow-Origin") == "https://briand79.github.io"
    assert "POST" in headers2.get("Access-Control-Allow-Methods", "")
    record("cors_headers_for_github_pages_gui", {"get_acao": headers.get("Access-Control-Allow-Origin"), "options_status": code2, "options_methods": headers2.get("Access-Control-Allow-Methods")})



def test_cors_unlisted_origin_gets_no_allow_origin(bridge):
    code, headers, body = http("GET", bridge["base"] + "/api/status", origin="https://evil.example.com")
    assert code == 200
    assert headers.get("Access-Control-Allow-Origin") is None
    code2, headers2, _ = http("OPTIONS", bridge["base"] + "/api/envelope/send", origin="https://evil.example.com")
    assert code2 == 204
    assert headers2.get("Access-Control-Allow-Origin") is None
    record("cors_unlisted_origin_gets_no_allow_origin", {"get_acao": headers.get("Access-Control-Allow-Origin"), "options_acao": headers2.get("Access-Control-Allow-Origin")})


def test_cors_missing_origin_gets_no_allow_origin(bridge):
    code, headers, body = http("GET", bridge["base"] + "/api/status")
    assert code == 200
    assert headers.get("Access-Control-Allow-Origin") is None
    record("cors_missing_origin_gets_no_allow_origin", {"get_acao": headers.get("Access-Control-Allow-Origin")})


def test_cors_loopback_origin_is_echoed(bridge):
    code, headers, body = http("GET", bridge["base"] + "/api/status", origin=bridge["base"])
    assert code == 200
    assert headers.get("Access-Control-Allow-Origin") == bridge["base"]
    assert headers.get("Vary") == "Origin"
    record("cors_loopback_origin_is_echoed", {"get_acao": headers.get("Access-Control-Allow-Origin")})

def test_status_reads_live_registers(bridge):
    s = status(bridge)
    r = s["registers"]
    assert s["system"] == "Sol Lattice AI Omega Prime"
    assert r["ID"] == "0x47323535"
    assert r["VERSION"] == "0x00020000"
    assert r["NODE"] == 250
    assert s["live_chip"]["vvp_alive"] is True
    assert s["live_chip"]["vvp_pid"] == bridge["vvp_pid"]
    assert s["live_chip"]["key_store_sealed"] is True
    assert s["status_bits"]["key_store_sealed"] is True
    assert s["udp_gateway"]["port"] == bridge["udp_port"]
    for key in ("STATUS", "ENV_ACC", "ENV_REF", "GATE", "RT_STATUS", "TIMEBASE"):
        assert key in r
    record("status_reads_live_registers", {"registers": r, "live_chip": s["live_chip"], "udp_gateway": s["udp_gateway"]})


def test_timebase_advances_on_live_chip(bridge):
    a = status(bridge)["registers"]["TIMEBASE"]
    b = status(bridge)["registers"]["TIMEBASE"]
    record("timebase_advances_on_live_chip", {"first": a, "second": b})
    assert b > a


def test_reg_read_id_and_node(bridge):
    code, d = post(bridge, "/api/reg/read", {"addr": "0x00"})
    assert code == 200 and d["value"] == 0x47323535
    code, n = post(bridge, "/api/reg/read", {"addr": 2})
    assert code == 200 and (n["value"] & 0xFF) == 250
    record("reg_read_id_and_node", {"id": d, "node": n})


def test_reg_write_then_read_task_id(bridge):
    code, w = post(bridge, "/api/reg/write", {"addr": "0x08", "value": "0x5A"})
    assert code == 200
    assert w["ack"] == "0x4B"
    assert w["readback_after"] == 0x5A
    code, r = post(bridge, "/api/reg/read", {"addr": "0x08"})
    assert r["value"] == 0x5A
    code, w2 = post(bridge, "/api/reg/write", {"addr": 8, "value": 7})
    assert w2["readback_before"] == 0x5A and w2["readback_after"] == 7
    record("reg_write_then_read_task_id", {"write_5a": w, "read": r, "write_7": w2})


def test_reg_bad_requests_rejected(bridge):
    code, d = post(bridge, "/api/reg/read", {"addr": 999})
    assert code == 400 and "addr" in d["error"]
    code, d = post(bridge, "/api/reg/write", {"addr": 8, "value": -1})
    assert code == 400
    code, d = post(bridge, "/api/reg/read", {"addr": True})
    assert code == 400
    code, _, _ = http("POST", bridge["base"] + "/api/none", {})
    assert code == 404
    record("reg_bad_requests_rejected", {"out_of_range": 400, "negative": 400, "bool": 400, "unknown": 404})


def test_envelope_normal_node_accepted_by_live_chip(bridge):
    code, d = post(bridge, "/api/envelope/send", {"src": 20, "dst": 250, "seq": 1, "effects": 128, "all_stop": False, "aead": True})
    assert code == 200
    assert d["src_ip"] == "192.168.16.20" and d["dst_ip"] == "10.246.0.250"
    assert d["encoded_by"] == "sol_lattice_wire_codec.py"
    assert d["envelope_hex"].startswith("4732353501")
    assert d["gateway"]["forwarded"] is True
    assert d["hardware"]["fed_to_live_chip"] is True
    assert d["hardware"]["accepted"] is True
    assert d["hardware"]["env_last_code"] == "0x00"
    assert d["hardware"]["env_last_src"] == 20 and d["hardware"]["env_last_dst"] == 250
    assert d["delta"] == {"ENV_ACC": 1, "ENV_REF": 0}
    record("envelope_normal_node_accepted_by_live_chip", d)


def test_envelope_node255_science_accepted_by_live_chip(bridge):
    code, d = post(bridge, "/api/envelope/send", {"src": 255, "dst": 250, "seq": 1, "effects": 128, "all_stop": False, "aead": True})
    assert code == 200
    assert d["src_ip"] == "10.246.0.255" and d["src_band"] == "science"
    assert d["gateway"]["forwarded"] is True
    assert d["hardware"]["accepted"] is True
    assert d["hardware"]["env_last_code"] == "0x00"
    assert d["hardware"]["env_last_src"] == 255
    assert d["delta"] == {"ENV_ACC": 1, "ENV_REF": 0}
    record("envelope_node255_science_accepted_by_live_chip", d)


def test_envelope_replayed_sequence_refused_by_live_chip(bridge):
    code, d = post(bridge, "/api/envelope/send", {"src": 20, "dst": 250, "seq": 1, "effects": 128, "aead": True})
    assert code == 200
    assert d["hardware"]["accepted"] is False
    assert d["hardware"]["env_last_code"] == "0x1C"
    assert d["delta"] == {"ENV_ACC": 0, "ENV_REF": 1}
    record("envelope_replayed_sequence_refused_by_live_chip", d)


def test_envelope_sol0_aead_refused_by_live_chip(bridge):
    code, d = post(bridge, "/api/envelope/send", {"src": 0, "dst": 250, "seq": 9, "effects": 128, "aead": True})
    assert code == 200
    assert d["src_ip"] is None
    assert d["codec_refusal"] == "src Sol 0 is refused"
    assert d["gateway"]["forwarded"] is True
    assert d["hardware"]["fed_to_live_chip"] is True
    assert d["hardware"]["accepted"] is False
    assert d["hardware"]["env_last_code"] == "0x15"
    assert d["delta"] == {"ENV_ACC": 0, "ENV_REF": 1}
    record("envelope_sol0_aead_refused_by_live_chip", d)


def test_envelope_sol0_plaintext_refused_by_gateway(bridge):
    before = status(bridge)["registers"]
    code, d = post(bridge, "/api/envelope/send", {"src": 20, "dst": 0, "seq": 9, "effects": 128, "aead": False})
    assert code == 200
    assert d["gateway"]["forwarded"] is False
    assert d["gateway"]["reason"] == "envelope names Sol 0"
    assert d["hardware"]["fed_to_live_chip"] is False
    assert d["hardware"]["accepted"] is False
    assert d["delta"] == {"ENV_ACC": 0, "ENV_REF": 0}
    after = status(bridge)["registers"]
    assert after["ENV_ACC"] == before["ENV_ACC"] and after["ENV_REF"] == before["ENV_REF"]
    assert d["gateway"]["stats"]["sol0_dropped"] >= 1
    record("envelope_sol0_plaintext_refused_by_gateway", d)


def test_envelope_all_stop_flag_bit2(bridge):
    code, d = post(bridge, "/api/envelope/send", {"src": 30, "dst": 250, "seq": 2, "effects": 128, "all_stop": True, "aead": True})
    assert code == 200
    assert d["envelope_flags"] == "0x05"
    assert d["all_stop_flag_bit2"] is True
    assert d["gateway"]["forwarded"] is True
    assert d["gateway"]["stats"]["all_stop_forwarded"] >= 1
    assert d["hardware"]["accepted"] is True
    assert d["hardware"]["env_last_code"] == "0x01"
    assert d["delta"]["ENV_ACC"] == 1
    assert d["hardware"]["all_stop_status_bit3"] is True
    assert d["hardware"]["all_stop_o"] == "1"
    s = status(bridge)
    assert s["status_bits"]["all_stop"] is True
    record("envelope_all_stop_flag_bit2", {"response": d, "status_after": s["registers"], "status_bits": s["status_bits"]})


def test_final_counters_and_clean_shutdown(bridge):
    s = status(bridge)
    record("final_counters_and_clean_shutdown", {"registers": s["registers"], "bridge_counters": s["bridge_counters"], "udp_gateway": s["udp_gateway"]})
    assert s["bridge_counters"]["envelopes_fed_to_chip"] >= 5
    assert s["bridge_counters"]["gateway_refused"] >= 1
    (HERE / "live_bridge_evidence.json").write_text(json.dumps(EVIDENCE, indent=2) + "\n")
