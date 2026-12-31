import ast
import hashlib
import io
from pathlib import Path
import struct
import tokenize

import pytest

import operator_token as token


HERE = Path(__file__).resolve().parent
OP_CMD = (5).to_bytes(4, "big")
CHALLENGE = hashlib.sha256(b"operator-token-model-challenge").digest()
WRONG_PIN = b"00000000"


def select_apdu(aid=token.AID):
    return bytes([0x00, 0xA4, 0x04, 0x00, len(aid)]) + aid


def verify_apdu(pin):
    return bytes([0x00, 0x20, 0x00, 0x80, len(pin)]) + pin


def status_apdu():
    return bytes([0x80, 0xF2, 0x00, 0x00, 0x00])


def get_token_apdu(op_cmd=OP_CMD, challenge=CHALLENGE):
    data = op_cmd + challenge
    return bytes([0x80, 0xC0, 0x00, 0x00, len(data)]) + data + bytes([0x00])


def get_response_apdu(le=0):
    return bytes([0x00, 0xC0, 0x00, 0x00, le])


def powered_card(pin=token.TEST_PIN):
    card = token.OperatorTokenCard(pin=pin)
    assert card.power_on() == token.ATR
    return card


def collect_body(card, first_response):
    body = bytearray()
    response = first_response
    while True:
        assert len(response) >= 2
        body.extend(response[:-2])
        sw = response[-2:]
        if sw == b"\x90\x00":
            return bytes(body)
        assert sw[0] == 0x61
        response = card.transceive_apdu(get_response_apdu())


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


def test_test_key_structure_matches_fpga_expectations():
    key = token.shared_test_key()
    assert len(key.public_key) == 60
    levels, lms_type, ots_type = struct.unpack(">III", key.public_key[:12])
    assert levels == 1
    assert lms_type == 6
    assert ots_type == 3
    assert key.public_key[12:28] == token.TEST_I
    assert key.public_key[28:60] == key.root


def test_challenge_derivation_matches_galactus_crypto_formula():
    nonce = bytes(range(16))
    expected = hashlib.sha256(b"G255/CHALLENGE/v1\x00" + nonce + (7).to_bytes(8, "big")).digest()
    assert token.build_challenge(nonce, 7) == expected
    assert token.build_challenge(nonce, 7) != token.build_challenge(nonce, 8)


def test_pin_binding_matches_bridge_formula():
    salt = bytes(range(16))
    expected = hashlib.sha256(b"G255/PIN/v1\x00" + salt + token.TEST_PIN).digest()
    assert token.pin_binding(salt, token.TEST_PIN) == expected


def test_op_auth_message_layout_is_58_bytes():
    message = token.op_auth_message(CHALLENGE, OP_CMD)
    assert len(message) == 58
    assert message[:22] == b"G255/OPERATOR-AUTH/v1\x00"
    assert message[22:54] == CHALLENGE
    assert message[54:] == OP_CMD


def test_select_accepts_aid_and_rejects_unknown_aid():
    card = powered_card()
    response = card.transceive_apdu(select_apdu())
    assert response[-2:] == b"\x90\x00"
    assert response[:-2].startswith(token.AID)
    assert card.selected is True
    rejected = card.transceive_apdu(select_apdu(b"\xF0\x01\x02\x03"))
    assert rejected == b"\x6A\x82"
    assert card.selected is False


def test_status_reports_selection_pin_and_leaf_state():
    card = powered_card()
    card.transceive_apdu(verify_apdu(token.TEST_PIN))
    response = card.transceive_apdu(status_apdu())
    assert response[-2:] == b"\x90\x00"
    body = response[:-2]
    assert body[:4] == b"G255"
    assert body[4] == 1
    assert body[5] == 1
    assert body[6] == token.PIN_TRIES_MAX
    assert body[7] == 0
    q, sig_len, remaining = struct.unpack(">IHH", body[8:16])
    assert sig_len == 2512
    assert q + remaining == token.LEAF_COUNT


def test_verify_pin_success_sets_verified_state():
    card = powered_card()
    assert card.verified is False
    assert card.transceive_apdu(verify_apdu(token.TEST_PIN)) == b"\x90\x00"
    assert card.verified is True
    assert card.tries == token.PIN_TRIES_MAX


def test_verify_wrong_pin_counts_down_and_blocks():
    card = powered_card()
    assert card.transceive_apdu(verify_apdu(WRONG_PIN)) == bytes([0x63, 0xC2])
    assert card.transceive_apdu(verify_apdu(WRONG_PIN)) == bytes([0x63, 0xC1])
    assert card.transceive_apdu(verify_apdu(WRONG_PIN)) == bytes([0x63, 0xC0])
    assert card.blocked is True
    assert card.transceive_apdu(verify_apdu(token.TEST_PIN)) == b"\x69\x83"
    assert card.verified is False


def test_verify_rejects_short_pin_data():
    card = powered_card()
    assert card.transceive_apdu(verify_apdu(b"1234")) == b"\x67\x00"


def test_get_token_returns_pin_and_verifiable_2512_byte_signature():
    card = powered_card()
    body = collect_body(card, card.transceive_apdu(get_token_apdu()))
    assert len(body) == 8 + 2512
    assert body[:8] == token.TEST_PIN
    signature = body[8:]
    assert len(signature) == token.HSS_LMS_SIG_LEN
    assert token.verify_operator_auth(card.public_key(), CHALLENGE, OP_CMD, signature) is True


def test_get_token_chaining_uses_61xx_until_final_9000():
    card = powered_card()
    response = card.transceive_apdu(get_token_apdu())
    frames = 1
    while response[-2:] != b"\x90\x00":
        assert response[-2] == 0x61
        assert len(response) - 2 == token.CHUNK_MAX
        response = card.transceive_apdu(get_response_apdu())
        frames += 1
    assert frames == 5
    assert len(response) - 2 == 2520 - 4 * token.CHUNK_MAX


def test_each_signature_uses_a_fresh_leaf():
    card = powered_card()
    first = collect_body(card, card.transceive_apdu(get_token_apdu()))
    second = collect_body(card, card.transceive_apdu(get_token_apdu()))
    first_q = struct.unpack(">I", first[8 + 4:8 + 8])[0]
    second_q = struct.unpack(">I", second[8 + 4:8 + 8])[0]
    assert second_q == first_q + 1
    assert first[8:] != second[8:]
    assert token.verify_operator_auth(card.public_key(), CHALLENGE, OP_CMD, second[8:]) is True


def test_signature_fails_for_other_challenge_or_op_cmd():
    card = powered_card()
    body = collect_body(card, card.transceive_apdu(get_token_apdu()))
    signature = body[8:]
    other_challenge = hashlib.sha256(b"other challenge").digest()
    assert token.verify_operator_auth(card.public_key(), other_challenge, OP_CMD, signature) is False
    assert token.verify_operator_auth(card.public_key(), CHALLENGE, (9).to_bytes(4, "big"), signature) is False


@pytest.mark.parametrize("offset", [0, 5, 100, 1200, 2511])
def test_malformed_signature_is_rejected(offset):
    card = powered_card()
    body = collect_body(card, card.transceive_apdu(get_token_apdu()))
    bad = bytearray(body[8:])
    bad[offset] ^= 0x01
    assert token.verify_operator_auth(card.public_key(), CHALLENGE, OP_CMD, bytes(bad)) is False


def test_truncated_and_oversized_signatures_are_rejected():
    card = powered_card()
    body = collect_body(card, card.transceive_apdu(get_token_apdu()))
    signature = body[8:]
    assert token.verify_operator_auth(card.public_key(), CHALLENGE, OP_CMD, signature[:-1]) is False
    assert token.verify_operator_auth(card.public_key(), CHALLENGE, OP_CMD, signature + b"\x00") is False
    assert token.verify_hss_lms(card.public_key()[:-1], token.op_auth_message(CHALLENGE, OP_CMD), signature) is False


def test_get_token_rejects_wrong_data_length():
    card = powered_card()
    short = bytes([0x80, 0xC0, 0x00, 0x00, 0x04]) + OP_CMD + bytes([0x00])
    assert card.transceive_apdu(short) == b"\x67\x00"


def test_unknown_ins_and_cla_are_rejected():
    card = powered_card()
    assert card.transceive_apdu(bytes([0x80, 0x99, 0x00, 0x00, 0x00])) == b"\x6D\x00"
    assert card.transceive_apdu(bytes([0x40, 0xF2, 0x00, 0x00, 0x00])) == b"\x6E\x00"


def test_commands_require_selection_after_failed_select():
    card = powered_card()
    card.transceive_apdu(select_apdu(b"\xF0\x09\x09\x09"))
    assert card.transceive_apdu(status_apdu()) == b"\x69\x85"
    assert card.transceive_apdu(get_token_apdu()) == b"\x69\x85"


def test_card_pull_clears_session_state():
    card = powered_card()
    card.transceive_apdu(verify_apdu(token.TEST_PIN))
    assert card.verified is True
    card.pull()
    assert card.present == 0
    assert card.powered is False
    assert card.verified is False
    card.insert()
    assert card.power_on() == token.ATR
    assert card.verified is False


def test_omega_cleanliness_on_all_python_files():
    py_files = sorted(HERE.glob("*.py"))
    assert len(py_files) >= 3
    for path in py_files:
        hash_chars, comments, docs, dollars = omega_counts(path)
        assert hash_chars == 0, path.name
        assert comments == 0, path.name
        assert docs == 0, path.name
        assert dollars == 0, path.name
