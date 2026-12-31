import hashlib
import importlib.util
from pathlib import Path
import struct
import sys

import pytest

import operator_token as token


HERE = Path(__file__).resolve().parent
BRIDGE_PATH = HERE.parent / "galactus255-iso7816-chaining-2026-12-31" / "slcr1_iso7816_chained_bridge.py"
SALT = hashlib.sha256(b"G255-OPERATOR-TOKEN-MODEL-salt").digest()[:16]
OP_CMD = (5).to_bytes(4, "big")
BOOT_NONCE = bytes(range(16, 32))


def load_bridge():
    spec = importlib.util.spec_from_file_location("slcr1_iso7816_chained_bridge", BRIDGE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


bridge = load_bridge()


def ready_pair(card):
    adapter = token.TokenReaderAdapter(card)
    item = bridge.ChainedCardSpiBridge(
        SALT,
        expected_pin=token.TEST_PIN,
        expected_binding=bridge.pin_binding(SALT, token.TEST_PIN),
    )
    assert item.observe_presence(adapter.presence_frame()) == 1
    atr = item.power_on(adapter.power_on())
    assert atr == token.ATR
    return item, adapter


def fpga_side_check(card, exchange):
    parsed = bridge.parse_spi_reply(exchange["spi_reply"])
    pin_ok = parsed["pin"] == token.TEST_PIN
    binding_ok = bridge.pin_binding(SALT, parsed["pin"]) == exchange["pin_binding"]
    sig_ok = token.verify_operator_auth(card.public_key(), exchange["challenge"], exchange["op_cmd"], parsed["signature"])
    return pin_ok and binding_ok and sig_ok


def test_bridge_file_is_the_unmodified_sibling_package():
    assert BRIDGE_PATH.is_file()
    assert bridge.HSS_LMS_SIG_LEN == 2512
    assert bridge.token_apdu(OP_CMD, b"\x00" * 32)[:4] == bytes([0x80, 0xC0, 0x00, 0x00])


def test_op_auth_exchange_succeeds_end_to_end():
    card = token.OperatorTokenCard()
    item, adapter = ready_pair(card)
    challenge = token.build_challenge(BOOT_NONCE, 1)
    request = bridge.build_spi_request(OP_CMD, challenge)
    exchange = item.spi_exchange(request, adapter)
    assert exchange["sw"] == 0x9000
    assert exchange["frame_count"] == 5
    assert exchange["pin"] == token.TEST_PIN
    assert len(exchange["signature"]) == 2512
    assert exchange["pin_binding"] == hashlib.sha256(b"G255/PIN/v1\x00" + SALT + token.TEST_PIN).digest()
    assert exchange["apdu"] == bridge.token_apdu(OP_CMD, challenge)
    assert fpga_side_check(card, exchange) is True
    assert item.sessions == 1
    assert item.tok_present == 1


def test_op_auth_exchange_succeeds_with_card_side_pin_verification_first():
    card = token.OperatorTokenCard()
    card.power_on()
    verify = bytes([0x00, 0x20, 0x00, 0x80, 0x08]) + token.TEST_PIN
    assert card.transceive_apdu(verify) == b"\x90\x00"
    assert card.verified is True
    card.power_off()
    item, adapter = ready_pair(card)
    challenge = token.build_challenge(BOOT_NONCE, 2)
    exchange = item.spi_exchange(bridge.build_spi_request(OP_CMD, challenge), adapter)
    assert fpga_side_check(card, exchange) is True


def test_op_auth_fails_with_wrong_pin():
    card = token.OperatorTokenCard(pin=b"87654321")
    adapter = token.TokenReaderAdapter(card)
    item = bridge.ChainedCardSpiBridge(
        SALT,
        expected_pin=token.TEST_PIN,
        expected_binding=bridge.pin_binding(SALT, token.TEST_PIN),
    )
    assert item.observe_presence(adapter.presence_frame()) == 1
    item.power_on(adapter.power_on())
    challenge = token.build_challenge(BOOT_NONCE, 3)
    request = bridge.build_spi_request(OP_CMD, challenge)
    with pytest.raises(bridge.BridgeError) as caught:
        item.spi_exchange(request, adapter)
    assert "wrong PIN refused" in str(caught.value)
    assert item.sessions == 0


def test_op_auth_fails_with_malformed_signature():
    card = token.OperatorTokenCard()
    item, adapter = ready_pair(card)
    challenge = token.build_challenge(BOOT_NONCE, 4)
    exchange = item.spi_exchange(bridge.build_spi_request(OP_CMD, challenge), adapter)
    assert fpga_side_check(card, exchange) is True
    parsed = bridge.parse_spi_reply(exchange["spi_reply"])
    bad = bytearray(parsed["signature"])
    bad[500] ^= 0x40
    assert token.verify_operator_auth(card.public_key(), challenge, OP_CMD, bytes(bad)) is False
    bad_len = bytearray(parsed["signature"])
    assert token.verify_operator_auth(card.public_key(), challenge, OP_CMD, bytes(bad_len[:-8])) is False


def test_tampered_signature_in_transit_fails_fpga_side_check():
    class TamperingAdapter(token.TokenReaderAdapter):
        def transceive(self, apdu):
            frame = super().transceive(apdu)
            if bytes(apdu)[:2] == bytes([0x80, 0xC0]):
                raw = bytearray(frame)
                raw[4 + 100] ^= 0x01
                body = bytes(raw[1:-2])
                raw[-2:] = struct.pack(">H", token.crc16(body))
                return bytes(raw)
            return frame

    card = token.OperatorTokenCard()
    adapter = TamperingAdapter(card)
    item = bridge.ChainedCardSpiBridge(
        SALT,
        expected_pin=token.TEST_PIN,
        expected_binding=bridge.pin_binding(SALT, token.TEST_PIN),
    )
    assert item.observe_presence(adapter.presence_frame()) == 1
    item.power_on(adapter.power_on())
    challenge = token.build_challenge(BOOT_NONCE, 5)
    exchange = item.spi_exchange(bridge.build_spi_request(OP_CMD, challenge), adapter)
    assert token.verify_operator_auth(card.public_key(), challenge, OP_CMD, exchange["signature"]) is False


def test_card_pull_mid_chain_aborts_bridge_exchange():
    card = token.OperatorTokenCard()
    item, adapter = ready_pair(card)
    challenge = token.build_challenge(BOOT_NONCE, 6)
    request = bridge.build_spi_request(OP_CMD, challenge)
    original = adapter.transceive
    calls = []

    def pulling(apdu):
        calls.append(apdu)
        if len(calls) == 3:
            adapter.pull()
            return bridge.reader_frame(bridge.ST_NO_CARD, b"")
        return original(apdu)

    adapter.transceive = pulling
    with pytest.raises(bridge.BridgeError) as caught:
        item.spi_exchange(request, adapter)
    assert "card-pull abort" in str(caught.value)
    assert item.tok_present == 0
    assert item.partial == bytearray()
    assert item.sessions == 0


def test_two_sequential_exchanges_use_fresh_leaves_and_both_verify():
    card = token.OperatorTokenCard()
    item, adapter = ready_pair(card)
    seen_q = []
    for counter in (10, 11):
        challenge = token.build_challenge(BOOT_NONCE, counter)
        exchange = item.spi_exchange(bridge.build_spi_request(OP_CMD, challenge), adapter)
        assert fpga_side_check(card, exchange) is True
        seen_q.append(struct.unpack(">I", exchange["signature"][4:8])[0])
    assert seen_q[1] == seen_q[0] + 1
    assert item.sessions == 2
