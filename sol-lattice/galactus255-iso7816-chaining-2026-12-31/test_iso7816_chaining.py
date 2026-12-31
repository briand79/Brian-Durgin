import ast
import hashlib
import io
from pathlib import Path
import tokenize

import pytest

import slcr1_iso7816_chained_bridge as bridge


HERE = Path(__file__).resolve().parent
SALT = hashlib.sha256(b"G255-ISO7816-TEST-salt").digest()[:16]
PIN = b"20261213"
WRONG_PIN = b"00000000"
OP_CMD = (5).to_bytes(4, "big")
CHALLENGE = hashlib.sha256(b"iso7816-challenge").digest()


def signature_bytes(length):
    return bytes((i * 17 + 31) & 0xFF for i in range(length))


def ready_bridge(card, expected_pin=PIN):
    card.power_on()
    item = bridge.ChainedCardSpiBridge(
        SALT,
        expected_pin=expected_pin,
        expected_binding=bridge.pin_binding(SALT, expected_pin) if expected_pin is not None else None,
    )
    assert item.observe_presence(card.presence_frame()) == 1
    item.power_on(card.power_on())
    return item


def exchange(card, expected_pin=PIN):
    item = ready_bridge(card, expected_pin=expected_pin)
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    return item, item.spi_exchange(request, card)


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


def test_crc_and_slcr1_roundtrip():
    assert bridge.crc16(b"123456789") == 0x29B1
    frame = bridge.encode_frame(bridge.SLCR_START_HOST, bridge.CMD_XFER, b"\x00\xC0\x00\x00\x00")
    assert frame[0] == 0xA5
    assert bridge.decode_frame(frame, bridge.SLCR_START_HOST)[0] == bridge.CMD_XFER
    bad = bytearray(frame)
    bad[-1] ^= 0x01
    with pytest.raises(bridge.BridgeError):
        bridge.decode_frame(bytes(bad), bridge.SLCR_START_HOST)


def test_get_response_apdu_matches_iso7816_4():
    apdu = bridge.get_response_apdu(256)
    assert apdu == bytes([0x00, 0xC0, 0x00, 0x00, 0x00])
    assert bridge.get_response_apdu(16) == bytes([0x00, 0xC0, 0x00, 0x00, 0x10])


def test_full_2512_byte_hss_lms_signature_reassembly():
    sig = signature_bytes(bridge.HSS_LMS_SIG_LEN)
    assert len(sig) == 2512
    card = bridge.MockSmartCard(PIN, sig)
    item, ex = exchange(card)
    parsed = bridge.parse_spi_reply(ex["spi_reply"])
    assert parsed["signature"] == sig
    assert parsed["pin"] == PIN
    assert parsed["siglen"] == 2512
    assert ex["signature"] == sig
    assert ex["frame_count"] == 5
    lengths = [frame["length"] for frame in ex["frames"]]
    assert lengths[0] == 512
    assert lengths[1] == 512
    assert lengths[2] == 512
    assert lengths[3] == 512
    data_lens = [len(frame["payload"]) - 2 for frame in ex["frames"]]
    assert data_lens == [510, 510, 510, 510, 480]
    assert sum(data_lens) == 8 + 2512
    for frame in ex["frames"][:-1]:
        assert frame["payload"][-2] == 0x61
    assert ex["frames"][-1]["payload"][-2:] == b"\x90\x00"
    get_responses = [apdu for apdu in card.apdus if apdu[:4] == bytes([0x00, 0xC0, 0x00, 0x00])]
    assert len(get_responses) == 4
    assert all(len(apdu) == 5 for apdu in get_responses)
    assert ex["pin_binding"] == hashlib.sha256(b"G255/PIN/v1\x00" + SALT + PIN).digest()
    assert item.tok_present == 1
    wire = item.spi_wire_bytes(ex)
    assert wire[:37] == bytes(37)
    assert wire[37:] == ex["spi_reply"]


def test_single_frame_400_byte_backward_compatibility():
    sig = bytes(range(256)) + bytes(range(144))
    assert len(sig) == 400
    card = bridge.MockSmartCard(PIN, sig)
    item, ex = exchange(card)
    parsed = bridge.parse_spi_reply(ex["spi_reply"])
    assert parsed["signature"] == sig
    assert parsed["pin"] == PIN
    assert ex["frame_count"] == 1
    assert ex["frames"][0]["payload"][-2:] == b"\x90\x00"
    assert card.apdus[0][:4] == bytes([0x80, 0xC0, 0x00, 0x00])
    reply = ex["spi_reply"]
    assert reply[0] == 0x5A
    assert reply[1:9] == PIN
    assert reply[9:11] == (400).to_bytes(2, "big")
    assert reply[11:] == sig
    frame = bridge.reader_frame(0, PIN + sig + b"\x90\x00")
    item2 = ready_bridge(bridge.MockSmartCard(PIN, sig))
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    single = item2.spi_exchange_frames(request, frame)
    assert bridge.parse_spi_reply(single["spi_reply"])["signature"] == sig


@pytest.mark.parametrize("pull_at", [1, 2, 3, 4, 5])
def test_mid_chain_card_pull_aborts_and_zeroes_partial_buffer(pull_at):
    sig = signature_bytes(2512)
    card = bridge.MockSmartCard(PIN, sig, pull_at_frame=pull_at)
    item = ready_bridge(card)
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    with pytest.raises(bridge.BridgeError) as caught:
        item.spi_exchange(request, card)
    assert "card-pull abort" in str(caught.value)
    assert "tok_present=0" in str(caught.value)
    assert item.tok_present == 0
    assert item.spi_aborted is True
    assert item.wiped is True
    assert item.partial == bytearray()
    assert item.sessions == 0
    assert card.tok_present() == 0


def test_pin_hash_binding_and_wrong_pin_refusal():
    sig = signature_bytes(2512)
    card = bridge.MockSmartCard(PIN, sig)
    item, ex = exchange(card)
    expected = hashlib.sha256(bridge.PIN_HASH_DOMAIN + SALT + PIN).digest()
    assert ex["pin_binding"] == expected
    assert item.last_binding == expected
    bad_card = bridge.MockSmartCard(WRONG_PIN, sig)
    bad = ready_bridge(bad_card, expected_pin=PIN)
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    with pytest.raises(bridge.BridgeError) as caught:
        bad.spi_exchange(request, bad_card)
    assert "wrong PIN refused" in str(caught.value)
    mismatch = bridge.MockSmartCard(PIN, sig, expected_pin=WRONG_PIN)
    refused = ready_bridge(mismatch, expected_pin=PIN)
    with pytest.raises(bridge.BridgeError):
        refused.spi_exchange(request, mismatch)


def test_corrupted_frame_is_rejected():
    sig = signature_bytes(2512)
    card = bridge.MockSmartCard(PIN, sig, corrupt_at_frame=2)
    item = ready_bridge(card)
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    with pytest.raises(bridge.BridgeError) as caught:
        item.spi_exchange(request, card)
    assert "CRC" in str(caught.value) or "bad SLCR-1" in str(caught.value)
    assert item.partial == bytearray()
    assert item.sessions == 0


def test_bad_status_word_is_rejected():
    sig = signature_bytes(400)
    card = bridge.MockSmartCard(PIN, sig, bad_sw=(0x6A, 0x82))
    item = ready_bridge(card)
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    with pytest.raises(bridge.BridgeError) as caught:
        item.spi_exchange(request, card)
    assert "refused" in str(caught.value)
    assert item.sessions == 0


def test_max_chain_limit_rejects_infinite_61xx_loop():
    sig = signature_bytes(2512)
    card = bridge.MockSmartCard(PIN, sig, infinite_chain=True)
    item = ready_bridge(card)
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    with pytest.raises(bridge.BridgeError) as caught:
        item.spi_exchange(request, card)
    assert "max-chain-limit" in str(caught.value)
    assert item.partial == bytearray()
    assert card.frame_index <= bridge.MAX_CHAIN_FRAMES + 1


def test_oversized_payload_is_rejected():
    sig = signature_bytes(bridge.MAX_RESPONSE_BYTES)
    card = bridge.MockSmartCard(PIN, sig)
    item = ready_bridge(card)
    request = bridge.build_spi_request(OP_CMD, CHALLENGE)
    with pytest.raises(bridge.BridgeError) as caught:
        item.spi_exchange(request, card)
    assert "oversized payload rejected" in str(caught.value)
    assert item.partial == bytearray()


def test_select_reader_falls_back_to_mock_without_pcsc():
    card = bridge.MockSmartCard(PIN, signature_bytes(400))
    chosen = bridge.select_reader(card)
    assert chosen is card or hasattr(chosen, "transceive")


def test_demo_main_reports_pass():
    assert bridge.run_demo(2512) == 0
    assert bridge.main([]) == 0


def test_omega_cleanliness_on_all_python_files():
    py_files = sorted(HERE.glob("*.py"))
    assert py_files
    for path in py_files:
        hash_chars, comments, docs, dollars = omega_counts(path)
        assert hash_chars == 0, path.name
        assert comments == 0, path.name
        assert docs == 0, path.name
        assert dollars == 0, path.name


def test_credit_line_and_forbidden_terms_absent():
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    assert "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok." in readme
    blob = readme
    for path in HERE.glob("*"):
        if path.is_file() and path.suffix in (".py", ".md", ".txt"):
            blob += path.read_text(encoding="utf-8")
    banned = (
        "Quantum" + " 9",
        "Q" + "9",
        "six" + "-ring",
        "Mora" + "dib",
    )
    for term in banned:
        assert term not in blob
