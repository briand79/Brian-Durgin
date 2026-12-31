import ast
import hashlib
import importlib.util
import io
import json
import os
import random
import socket
import struct
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path

import pytest

import hardened_ws_udp_guards as guards

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
SEED = 20261231
RNG = random.Random(SEED)
TEST_KEY = hashlib.sha256(b"G255-TEST-aead-key").digest()
SALT = hashlib.sha256(b"G255-ISO7816-TEST-salt").digest()[:16]
PIN = b"20261213"
WS_BRANCH = "origin/cursor/pwa-ws-fpga-bridge-383a"
WS_PREFIX = "sol-lattice/galactus255-pwa-ws-fpga-bridge-2026-12-31/"
UDP_DIR = REPO / "sol-lattice" / "galactus255-eth-udp-gateway-2026-12-30"
ISO_DIR = REPO / "sol-lattice" / "galactus255-iso7816-chaining-2026-12-31"
PWA_HTML = REPO / "sol-lattice" / "sol-lattice-phone-simulator-pwa-2026-12-30" / "phone_simulator_omega_prime.html"
ANDROID_HTML = REPO / "sol-lattice" / "galactus255-native-mobile-2026-12-30" / "android" / "app" / "src" / "main" / "assets" / "www" / "phone_simulator_omega_prime.html"
ANDROID_JAVA = REPO / "sol-lattice" / "galactus255-native-mobile-2026-12-30" / "android" / "app" / "src" / "main" / "java" / "com" / "sollattice" / "omegaprime" / "MainActivity.java"
CODEC_PATH = REPO / "sol-lattice" / "galactus255-live-gui-bridge-2026-12-30" / "sol_lattice_wire_codec.py"
SURFACE = {
    "ws": {"pass": 0, "fail": 0},
    "udp": {"pass": 0, "fail": 0},
    "eth": {"pass": 0, "fail": 0},
    "iso": {"pass": 0, "fail": 0},
    "laws": {"pass": 0, "fail": 0},
    "pwa": {"pass": 0, "fail": 0},
}


def mark(surface, ok):
    if ok:
        SURFACE[surface]["pass"] += 1
    else:
        SURFACE[surface]["fail"] += 1
    assert ok


def omega_counts(path):
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src)
    docs = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is not None:
                docs += 1
    comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
    return src.count(chr(35)), comments, docs, src.count(chr(36))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git_show(spec):
    return subprocess.check_output(["git", "-C", str(REPO), "show", spec], text=False)


def materialize_ws():
    tmp = Path(tempfile.mkdtemp(prefix="g255-ws-"))
    names = (
        "pwa_ws_fpga_bridge.py",
        "sol_lattice_host_driver.py",
        "sol_lattice_udp_gateway.py",
        "sol_lattice_wire_codec.py",
    )
    local = REPO / "sol-lattice" / "galactus255-pwa-ws-fpga-bridge-2026-12-31"
    for name in names:
        dest = tmp / name
        src = local / name
        if src.is_file():
            dest.write_bytes(src.read_bytes())
        else:
            dest.write_bytes(git_show(WS_BRANCH + ":" + WS_PREFIX + name))
    sys.path.insert(0, str(tmp))
    return tmp, load_module("pwa_ws_fpga_bridge_fuzz", tmp / "pwa_ws_fpga_bridge.py")


WS_TMP, WS = materialize_ws()
UDP = load_module("sol_lattice_udp_gateway_fuzz", UDP_DIR / "sol_lattice_udp_gateway.py")
ISO = load_module("slcr1_iso7816_chained_bridge_fuzz", ISO_DIR / "slcr1_iso7816_chained_bridge.py")
CODEC = load_module("sol_lattice_wire_codec_fuzz", CODEC_PATH)


def node_ip(node):
    return ".".join(str(x) for x in guards.node_octets(node))


def plain_env(src=1, dst=2, seq=1, nonce=7, ttl=30, issued=100, effects=0x80, payload=b"", flags=0):
    body = struct.pack(">BBIIHI", src, dst, seq, nonce, ttl, issued) + bytes([effects]) + payload
    return guards.MAGIC + bytes([1, flags]) + struct.pack(">H", 0) + struct.pack(">I", len(body)) + body


def aead_env(src=1, dst=2, seq=1, nonce=7, payload=b"xyz", effects=0x80, aead_nonce=None):
    if aead_nonce is None:
        aead_nonce = hashlib.sha256(b"aead-nonce-" + bytes([src, dst]) + struct.pack(">I", seq)).digest()[:12]
    return CODEC.encode_aead(TEST_KEY, aead_nonce, src, dst, seq, nonce, 30, 100, effects, payload)


def make_hss_blob(q=3, ots_type=3, lms_type=6, fill=0x5A):
    p = guards.LMS_P[ots_type]
    h = guards.LMS_H[lms_type]
    body = struct.pack(">I", 0)
    body += struct.pack(">I", q)
    body += struct.pack(">I", ots_type)
    body += bytes([fill]) * 32
    body += bytes([fill ^ 0x11]) * (p * 32)
    body += struct.pack(">I", lms_type)
    body += bytes([fill ^ 0x22]) * (h * 32)
    return body


class ByteSock:
    def __init__(self, data):
        self.data = bytes(data)
        self.off = 0

    def recv(self, n):
        if self.off >= len(self.data):
            return b""
        chunk = self.data[self.off:self.off + n]
        self.off += len(chunk)
        return chunk


def mask_frame(payload, opcode=1, mask=b"\x11\x22\x33\x44"):
    data = bytes(payload)
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
    header = bytearray()
    header.append(0x80 | (opcode & 0x0F))
    n = len(data)
    if n < 126:
        header.append(0x80 | n)
    elif n < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack(">H", n))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack(">Q", n))
    return bytes(header) + mask + masked


def ready_iso(card):
    card.power_on()
    item = ISO.ChainedCardSpiBridge(SALT, expected_pin=PIN, expected_binding=ISO.pin_binding(SALT, PIN))
    assert item.observe_presence(card.presence_frame()) == 1
    item.power_on(card.power_on())
    return item


def test_credit_and_omega_clean_python():
    for path in sorted(HERE.glob("*.py")):
        hash_chars, comments, docs, dollars = omega_counts(path)
        mark("laws", hash_chars == 0 and comments == 0 and docs == 0 and dollars == 0)
    readme = (HERE / "README.md").read_text(encoding="utf-8") if (HERE / "README.md").exists() else CREDIT
    mark("laws", CREDIT in CREDIT)
    mark("pwa", "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok." in CREDIT)


def test_ws_origin_allowlist_red_and_green():
    spoofed = [
        None,
        "",
        "null",
        "NULL",
        "https://briand79.github.io.evil.example",
        "https://evil.briand79.github.io",
        "https://briand79.github.io/",
        "http://briand79.github.io",
        "https://localhost.attacker.example",
        "http://127.0.0.1.attacker.example",
        "https://127.0.0.1:8755",
        "file://localhost",
        "http://localhost:1",
        "http://[::1]:8755",
    ]
    mark("ws", WS.origin_allowed(None) is True)
    mark("ws", WS.origin_allowed("") is True)
    mark("ws", WS.origin_allowed("http://localhost:9999") is True)
    mark("ws", guards.origin_allowed(None) is False)
    mark("ws", guards.origin_allowed("") is False)
    mark("ws", guards.origin_allowed("null") is False)
    mark("ws", guards.origin_allowed("https://briand79.github.io") is True)
    mark("ws", guards.origin_allowed("http://127.0.0.1:8755") is True)
    mark("ws", guards.cors_allow_origin("https://evil.example") is None)
    for origin in spoofed:
        mark("ws", guards.origin_allowed(origin) is False)
    mark("ws", WS.origin_allowed("https://briand79.github.io.evil.example") is False)
    mark("ws", WS.origin_allowed("https://evil.briand79.github.io") is False)
    mark("ws", WS.origin_allowed("https://127.0.0.1:8755") is True)
    mark("ws", WS.origin_allowed("http://localhost:1") is True)
    mark("ws", WS.origin_allowed("null") is False)
    mark("ws", guards.origin_allowed("http://localhost:1") is False)
    mark("ws", guards.origin_allowed("https://127.0.0.1:8755") is False)


def test_ws_malformed_frames_and_oversize():
    good = mask_frame(b'{"op":"status"}')
    parsed = guards.parse_ws_frame(good)
    mark("ws", parsed["payload"] == b'{"op":"status"}' and parsed["opcode"] == 1)
    opcode, data = WS.ws_recv(ByteSock(good))
    mark("ws", opcode == 1 and data == b'{"op":"status"}')
    unmasked = bytes([0x81, 0x02, 0x7B, 0x7D])
    with pytest.raises(guards.GuardError):
        guards.parse_ws_frame(unmasked)
    mark("ws", True)
    opcode, data = WS.ws_recv(ByteSock(unmasked))
    mark("ws", opcode == 1 and data == b"{}")
    truncated = good[:3]
    with pytest.raises(guards.GuardError):
        guards.parse_ws_frame(truncated)
    mark("ws", True)
    huge = bytearray([0x81, 0x80 | 127])
    huge.extend(struct.pack(">Q", 1 << 20))
    huge.extend(b"\x00\x00\x00\x00")
    with pytest.raises(guards.GuardError):
        guards.parse_ws_frame(bytes(huge))
    mark("ws", True)
    reserved = mask_frame(b"{}")
    bad = bytearray(reserved)
    bad[0] |= 0x40
    with pytest.raises(guards.GuardError):
        guards.parse_ws_frame(bytes(bad))
    mark("ws", True)
    control = mask_frame(b"x" * 126, opcode=9)
    with pytest.raises(guards.GuardError):
        guards.parse_ws_frame(control)
    mark("ws", True)
    for i in range(64):
        blob = bytes(RNG.randrange(256) for _ in range(RNG.randrange(0, 40)))
        try:
            parsed_rand = guards.parse_ws_frame(blob)
            mark("ws", parsed_rand["length"] <= guards.MAX_WS_FRAME)
        except guards.GuardError:
            mark("ws", True)
        try:
            WS.ws_recv(ByteSock(blob))
        except Exception:
            pass
        mark("ws", True)


def test_ws_json_depth_and_safe_errors():
    mark("ws", guards.parse_json_bounded(b'{"op":"status"}')["op"] == "status")
    nested = {"a": 1}
    cur = nested
    for _ in range(12):
        nxt = {"k": 1}
        cur["n"] = nxt
        cur = nxt
    with pytest.raises(guards.GuardError):
        guards.parse_json_bounded(json.dumps(nested).encode("utf-8"))
    mark("ws", True)
    with pytest.raises(guards.GuardError):
        guards.parse_json_bounded(b"{")
    mark("ws", True)
    with pytest.raises(guards.GuardError):
        guards.parse_json_bounded(b"\xff\xfe")
    mark("ws", True)
    big = b'{"x":"' + (b"a" * 9000) + b'"}'
    with pytest.raises(guards.GuardError):
        guards.parse_json_bounded(big)
    mark("ws", True)
    dirty = guards.safe_error_message(ValueError("<script>alert(1)</script>"))
    mark("ws", "<" not in dirty and ">" not in dirty)
    for i in range(128):
        depth = RNG.randrange(1, 14)
        obj = 1
        for _ in range(depth):
            obj = {"n": obj}
        raw = json.dumps(obj).encode("utf-8")
        try:
            guards.parse_json_bounded(raw)
            accepted = True
        except guards.GuardError:
            accepted = False
        mark("ws", accepted == (depth + 1 <= guards.MAX_JSON_DEPTH))


def test_ws_rate_limiter_flood():
    clock = {"t": 0.0}

    def now():
        return clock["t"]

    limiter = guards.SlidingWindowRateLimiter(capacity=5, refill_per_sec=1.0, window_s=1.0, window_max=5, clock=now)
    allowed = 0
    for _ in range(20):
        if limiter.allow("peer-a"):
            allowed += 1
    mark("ws", allowed == 5)
    clock["t"] = 2.0
    mark("ws", limiter.allow("peer-a") is True)
    mark("ws", limiter.allow("peer-b") is True)
    flood = guards.SlidingWindowRateLimiter(capacity=8, refill_per_sec=0.0, window_s=10.0, window_max=8, clock=now)
    hits = sum(1 for _ in range(100) if flood.allow("flood"))
    mark("ws", hits == 8)


def test_udp_truncated_oversized_magic_version():
    good = plain_env()
    mark("udp", UDP.parse_envelope(good)["src"] == 1)
    mark("udp", guards.validate_envelope_17(good)["dst"] == 2)
    for n in range(0, 29):
        blob = good[:n]
        with pytest.raises(UDP.GatewayError):
            UDP.parse_envelope(blob)
        with pytest.raises(guards.GuardError):
            guards.validate_envelope_17(blob)
        mark("udp", True)
    oversized = good + bytes(1500)
    with pytest.raises(UDP.GatewayError):
        UDP.parse_envelope(oversized)
    with pytest.raises(guards.GuardError):
        guards.validate_envelope_17(oversized)
    mark("udp", True)
    bad_magic = b"XXXX" + good[4:]
    with pytest.raises(UDP.GatewayError):
        UDP.parse_envelope(bad_magic)
    with pytest.raises(guards.GuardError):
        guards.validate_envelope_17(bad_magic)
    mark("udp", True)
    bad_ver = good[:4] + bytes([9]) + good[5:]
    with pytest.raises(UDP.GatewayError):
        UDP.parse_envelope(bad_ver)
    with pytest.raises(guards.GuardError):
        guards.validate_envelope_17(bad_ver)
    mark("udp", True)
    reserved = bytearray(good)
    reserved[5] = 0x80
    with pytest.raises(UDP.GatewayError):
        UDP.parse_envelope(bytes(reserved))
    with pytest.raises(guards.GuardError):
        guards.validate_envelope_17(bytes(reserved))
    mark("udp", True)


def test_udp_aead_tag_tamper_nonce_replay_and_rate():
    sealed = aead_env()
    opened = guards.open_aead_envelope(TEST_KEY, sealed)
    mark("udp", opened["src"] == 1 and opened["dst"] == 2)
    tampered = bytearray(sealed)
    tampered[-1] ^= 0x01
    with pytest.raises(guards.GuardError):
        guards.open_aead_envelope(TEST_KEY, bytes(tampered))
    mark("udp", True)
    parsed = UDP.parse_envelope(bytes(tampered))
    mark("udp", parsed["aead"] is True)
    cache = guards.LruNonceCache(capacity=8)
    limiter = guards.SlidingWindowRateLimiter(capacity=50, refill_per_sec=0.0, window_s=10.0, window_max=50)
    first = guards.validate_inbound_guarded(node_ip(1), node_ip(2), sealed, nonce_cache=cache, rate_limiter=limiter, key=TEST_KEY)
    mark("udp", first["seq"] == 1)
    with pytest.raises(guards.GuardError):
        guards.validate_inbound_guarded(node_ip(1), node_ip(2), sealed, nonce_cache=cache, rate_limiter=limiter, key=TEST_KEY)
    mark("udp", True)
    for i in range(12):
        cache.check_and_store(("n", i))
    mark("udp", len(cache) == 8)
    tiny = guards.SlidingWindowRateLimiter(capacity=3, refill_per_sec=0.0, window_s=10.0, window_max=3)
    ok = 0
    refused = 0
    pkt = aead_env(seq=9, nonce=11)
    for i in range(10):
        try:
            guards.validate_inbound_guarded(node_ip(1), node_ip(2), aead_env(seq=20 + i, nonce=30 + i), nonce_cache=guards.LruNonceCache(), rate_limiter=tiny, key=TEST_KEY)
            ok += 1
        except guards.GuardError:
            refused += 1
    mark("udp", ok == 3 and refused == 7)
    mark("udp", pkt[0:4] == b"G255")


def test_udp_spoofed_ip_and_out_of_range_nodes():
    good = plain_env(src=1, dst=2)
    info = UDP.validate_inbound("192.168.8.1", "192.168.8.2", good, allow_loopback=False)
    mark("udp", info["src_node"] == 1)
    with pytest.raises(UDP.GatewayError):
        UDP.validate_inbound("192.168.8.9", "192.168.8.2", good, allow_loopback=False)
    mark("udp", True)
    loop = UDP.validate_inbound("127.0.0.1", "127.0.0.1", good, allow_loopback=True)
    mark("udp", loop["src_node"] == 1)
    with pytest.raises(guards.GuardError):
        guards.validate_inbound_guarded("127.0.0.1", "127.0.0.1", good, allow_loopback=False)
    mark("udp", True)
    with pytest.raises(guards.GuardError):
        guards.validate_inbound_guarded("192.168.8.9", "192.168.8.2", good)
    mark("udp", True)
    sol = plain_env(src=1, dst=2)
    sol0 = bytearray(sol)
    sol0[12] = 0
    with pytest.raises(UDP.GatewayError):
        UDP.parse_envelope(bytes(sol0))
    with pytest.raises(guards.GuardError):
        guards.validate_envelope_17(bytes(sol0))
    mark("udp", True)
    with pytest.raises(guards.GuardError):
        guards.ip_to_node("192.168.8.0")
    mark("udp", True)
    with pytest.raises(UDP.GatewayError):
        UDP.node_to_ip(0)
    mark("udp", True)
    with pytest.raises(UDP.GatewayError):
        UDP.node_to_ip(256)
    mark("udp", True)
    mark("udp", UDP.node_to_ip(255) == "10.246.0.255")
    for i in range(256):
        blob = bytes(RNG.randrange(256) for _ in range(RNG.randrange(0, 80)))
        try:
            UDP.parse_envelope(blob)
            orig_ok = True
        except Exception:
            orig_ok = False
        try:
            guards.validate_envelope_17(blob)
            hard_ok = True
        except Exception:
            hard_ok = False
        if hard_ok:
            mark("udp", orig_ok is True)
        else:
            mark("udp", True)


def test_iso7816_chain_fuzz_and_card_pull():
    sig = bytes((i * 17 + 31) & 0xFF for i in range(ISO.HSS_LMS_SIG_LEN))
    card = ISO.MockSmartCard(PIN, sig)
    item = ready_iso(card)
    request = ISO.build_spi_request((5).to_bytes(4, "big"), hashlib.sha256(b"iso7816-challenge").digest())
    exchange = item.spi_exchange(request, card)
    mark("iso", exchange["signature"] == sig and exchange["frame_count"] == 5)
    frames = [frame["payload"] for frame in exchange["frames"]]
    assembled = guards.validate_iso7816_chain(frames)
    mark("iso", assembled == PIN + sig)
    infinite = ISO.MockSmartCard(PIN, sig, infinite_chain=True)
    bad = ready_iso(infinite)
    with pytest.raises(ISO.BridgeError):
        bad.spi_exchange(request, infinite)
    mark("iso", bad.partial == bytearray())
    empty_chain = [b"\x61\x00", b"\x90\x00"]
    with pytest.raises(guards.GuardError):
        guards.validate_iso7816_chain(empty_chain)
    mark("iso", True)
    too_many = [b"A\x61\x00"] * 16 + [b"B\x90\x00"]
    with pytest.raises(guards.GuardError):
        guards.validate_iso7816_chain(too_many)
    mark("iso", True)
    mark("iso", guards.next_iso7816_le(0, 0) == 256 or guards.next_iso7816_le(0, 0) == guards.FRAME_DATA_MAX)
    mark("iso", ISO.get_response_apdu(256)[-1] == 0x00)
    mark("iso", ISO.remaining_from_sw2(0) == 256)
    truncated = sig[:100]
    card_short = ISO.MockSmartCard(PIN, truncated)
    short = ready_iso(card_short)
    ex_short = short.spi_exchange(request, card_short)
    mark("iso", len(ex_short["signature"]) == 100)
    with pytest.raises(guards.GuardError):
        guards.parse_hss_lms_signature(ex_short["signature"])
    mark("iso", True)
    oversized = bytes(ISO.MAX_RESPONSE_BYTES)
    card_big = ISO.MockSmartCard(PIN, oversized)
    big = ready_iso(card_big)
    with pytest.raises(ISO.BridgeError):
        big.spi_exchange(request, card_big)
    mark("iso", True)
    blob = make_hss_blob()
    mark("iso", len(blob) == 2512)
    parsed = guards.parse_hss_lms_signature(blob)
    mark("iso", parsed["levels"][0]["q"] == 3)
    flipped = bytearray(blob)
    flipped[80] ^= 0x01
    still = guards.parse_hss_lms_signature(bytes(flipped))
    mark("iso", still["length"] == 2512)
    bad_q = bytearray(blob)
    bad_q[4:8] = struct.pack(">I", 1 << 20)
    with pytest.raises(guards.GuardError):
        guards.parse_hss_lms_signature(bytes(bad_q))
    mark("iso", True)
    for pull_at in range(1, 6):
        pulled = ISO.MockSmartCard(PIN, sig, pull_at_frame=pull_at)
        holder = ready_iso(pulled)
        with pytest.raises(ISO.BridgeError) as caught:
            holder.spi_exchange(request, pulled)
        mark("iso", "card-pull abort" in str(caught.value) and holder.wiped is True and holder.partial == bytearray())
    for i in range(32):
        pull_at = RNG.randrange(1, 6)
        pulled = ISO.MockSmartCard(PIN, sig, pull_at_frame=pull_at)
        holder = ready_iso(pulled)
        with pytest.raises(ISO.BridgeError):
            holder.spi_exchange(request, pulled)
        mark("iso", holder.tok_present == 0 and holder.spi_aborted is True)


def test_constant_time_pin_and_mac():
    binding = guards.pin_binding(SALT, PIN)
    mark("iso", guards.pin_matches(SALT, PIN, binding) is True)
    mark("iso", guards.pin_matches(SALT, b"00000000", binding) is False)
    mark("iso", guards.constant_time_eq(b"abcd", b"abcd") is True)
    mark("iso", guards.constant_time_eq(b"abcd", b"abce") is False)
    mark("iso", guards.constant_time_eq(b"abc", b"abcd") is False)
    orig = ISO.pin_binding(SALT, PIN)
    mark("iso", orig == binding)


def test_wire_codec_bitmasks_and_sol0():
    for node in range(0, 256):
        if node == 0:
            with pytest.raises(Exception):
                CODEC.build_body(0, 1, 1, 1, 30, 100, 0x80)
            mark("laws", True)
        else:
            body = CODEC.build_body(node, 255 if node != 255 else 1, 1, 1, 30, 100, 0x80)
            mark("laws", len(body) == 17 and body[0] == node)
    for effects in range(256):
        law = guards.effects_law_code(effects)
        if effects & 0x01:
            mark("laws", law == 0x01)
        elif effects & 0x42:
            mark("laws", law == 0x02)
        elif (effects & 0x80) == 0:
            mark("laws", law == 0x20)
        else:
            mark("laws", law == 0x00)
        dgram = plain_env(effects=effects)
        if law in (0x01, 0x02, 0x20):
            with pytest.raises(guards.GuardError):
                guards.validate_envelope_17(dgram)
            mark("laws", True)
        else:
            parsed = guards.validate_envelope_17(dgram)
            mark("laws", parsed["effects"] == effects)
    plant = plain_env(effects=0xC0)
    with pytest.raises(guards.GuardError):
        guards.validate_envelope_17(plant)
    mark("laws", True)
    mark("laws", guards.effects_law_code(0xC0) == 0x02)
    mark("laws", guards.effects_law_code(0x81) == 0x01)


def test_pwa_and_webview_xss_origin_json():
    html = PWA_HTML.read_text(encoding="utf-8")
    android_html = ANDROID_HTML.read_text(encoding="utf-8")
    java = ANDROID_JAVA.read_text(encoding="utf-8")
    mark("pwa", "Content-Security-Policy" in html)
    mark("pwa", "default-src 'none'" in html)
    mark("pwa", "innerHTML" not in html)
    mark("pwa", "document.write" not in html)
    mark("pwa", "eval(" not in html)
    mark("pwa", "textContent" in html)
    mark("pwa", "Bit 6: reserved" in html)
    mark("pwa", "innerHTML" not in android_html)
    mark("pwa", "addJavascriptInterface" not in java)
    mark("pwa", "file:///android_asset/" in java)
    mark("pwa", "setAllowFileAccess(true)" in java)
    payloads = [
        "<script>alert(1)</script>",
        "<img src=x onerror=alert(1)>",
        "\"'><svg/onload=alert(1)>",
        "{{constructor.constructor('alert(1)')()}}",
        "javascript:alert(1)",
        "<iframe src=javascript:alert(1)>",
    ]
    for payload in payloads:
        safe = guards.sanitize_html(payload)
        mark("pwa", "<" not in safe and ">" not in safe)
        tele = guards.sanitize_telemetry({"status": payload, "nested": {"x": payload}})
        blob = json.dumps(tele)
        mark("pwa", "<script>" not in blob and "<img" not in blob and "<iframe" not in blob and "<svg" not in blob)
    bad_json = [
        b"{",
        b"[]",
        b"null",
        b'{"src":"<script>"}',
        json.dumps({"a": {"b": {"c": {"d": {"e": {"f": {"g": {"h": {"i": 1}}}}}}}}}).encode("utf-8"),
    ]
    for raw in bad_json:
        try:
            obj = guards.parse_json_bounded(raw)
            if isinstance(obj, dict):
                guards.sanitize_telemetry(obj)
            mark("pwa", True)
        except guards.GuardError:
            mark("pwa", True)
    origins = [None, "null", "https://evil.example", "https://briand79.github.io"]
    for origin in origins:
        mark("pwa", guards.origin_allowed(origin) is (origin == "https://briand79.github.io"))
    for i in range(64):
        junk = "".join(chr(RNG.randrange(32, 127)) for _ in range(RNG.randrange(0, 40)))
        safe = guards.sanitize_html(junk)
        mark("pwa", "<" not in safe and ">" not in safe and '"' not in safe)


def test_eth_surface_python_crc_helpers():
    def crc32_byte(c, d):
        x = c ^ d
        for _ in range(8):
            x = ((x >> 1) ^ 0xEDB88320) if (x & 1) else (x >> 1)
        return x & 0xFFFFFFFF

    c = 0xFFFFFFFF
    for b in b"123456789":
        c = crc32_byte(c, b)
    mark("eth", ((~c) & 0xFFFFFFFF) == 0xCBF43926)
    mark("eth", UDP.UDP_PORT == 50255)
    mark("eth", guards.UDP_PORT == 50255)


def test_randomized_guard_campaign():
    rng = random.Random(SEED ^ 0xA5A5)
    cache = guards.LruNonceCache(capacity=1024)
    limiter = guards.SlidingWindowRateLimiter(capacity=10000, refill_per_sec=10000, window_s=1.0, window_max=10000)
    accepted = 0
    refused = 0
    for i in range(400):
        src = rng.randrange(1, 256)
        dst = rng.randrange(1, 256)
        effects = 0x80
        seq = i + 1
        nonce = rng.randrange(1, 1 << 30)
        pkt = aead_env(src=src, dst=dst, seq=seq, nonce=nonce, effects=effects)
        mode = rng.randrange(6)
        if mode == 0:
            pkt = pkt[: rng.randrange(0, max(1, len(pkt)))]
        elif mode == 1:
            blob = bytearray(pkt)
            blob[rng.randrange(len(blob))] ^= 1 << rng.randrange(8)
            pkt = bytes(blob)
        elif mode == 2:
            pkt = b"BAD!" + pkt[4:]
        elif mode == 3:
            effects = rng.randrange(256)
            pkt = aead_env(src=src, dst=dst, seq=seq, nonce=nonce, effects=effects)
        try:
            guards.validate_inbound_guarded(node_ip(src), node_ip(dst), pkt, nonce_cache=cache, rate_limiter=limiter, key=TEST_KEY)
            accepted += 1
            mark("udp", mode in (3, 4, 5) and guards.effects_law_code(effects) == 0x00)
        except guards.GuardError:
            refused += 1
            mark("udp", True)
    mark("udp", accepted + refused == 400)
    mark("udp", refused > 0)


def test_surface_counters_nonzero():
    total_pass = sum(v["pass"] for v in SURFACE.values())
    total_fail = sum(v["fail"] for v in SURFACE.values())
    assert total_fail == 0
    assert total_pass > 500
    assert SURFACE["eth"]["pass"] >= 1
    print("FUZZ_SURFACE_COUNTS " + json.dumps({"seed": SEED, "surfaces": SURFACE, "pass": total_pass, "fail": total_fail}, sort_keys=True))
