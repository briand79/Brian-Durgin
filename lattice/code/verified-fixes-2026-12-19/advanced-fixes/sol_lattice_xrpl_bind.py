from __future__ import annotations
import hashlib
import json
import math
import os
import struct
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import SOL_LATTICE_MASTER as MASTER
import sol_lattice_lms as LMS
import sol_lattice_pqc as PQ
try:
    from xrpl.core import keypairs as _keypairs
    from xrpl.core.binarycodec import encode as _xrpl_encode
    from xrpl.core.binarycodec import encode_for_signing as _xrpl_encode_for_signing
    XRPL_PY = True
except ImportError:
    _keypairs = _xrpl_encode = _xrpl_encode_for_signing = None
    XRPL_PY = False
FORMAT = 'sol-lattice-xrpl-bind/v1'
OMEGA = 4 * math.pi
PSI0_HZ = 1000.0
GAMMA_SYNC = 0.05
TAU_SYNC_S = 20.0
LATTICE_UDP_PORT = 50255
NODE_255_BAND = 'science'
ALL_STOP_SIGNAL = 'ALL_STOP'
TESTNET_NETWORK_ID = 1
MAINNET_NETWORK_ID = 0
LMS_REQUIRED = False
MLDSA87_PRIMARY = True
DOM_ATTEST = b'SOL-LATTICE/XRPL-BIND/v1\x00'
DOM_COUNCIL = b'SOL-LATTICE/XRPL-BIND/COUNCIL/v1\x00'
DOM_OPERATOR = b'SOL-LATTICE/XRPL-BIND/OPERATOR/v1\x00'
DOM_DIGEST = b'SOL-LATTICE/XRPL-BIND/DIGEST/v1\x00'
DOM_FALLBACK = b'SOL-LATTICE/XRPL-BIND/FALLBACK-JSON/v1\x00'
MLDSA_CTX = b'SOL-LATTICE/XRPL-BIND/v1'
COUNCIL_SEATS = tuple(range(1, 12))
COUNCIL_THRESHOLD = 7
MEMO_TYPE = 'sol-lattice/pq-attest/v1'
MEMO_FORMAT = 'application/json'
MEMO_TYPE_HEX = MEMO_TYPE.encode().hex().upper()
MEMO_FORMAT_HEX = MEMO_FORMAT.encode().hex().upper()
MEMO_BYTES_MAX = 1024
DROPS_PER_XRP = 1000000
DEFAULT_HIGH_VALUE_DROPS = 100000 * DROPS_PER_XRP
DEFAULT_LMS_LEVELS = (('LMS_SHA256_M32_H5', 'LMOTS_SHA256_N32_W4'), ('LMS_SHA256_M32_H5', 'LMOTS_SHA256_N32_W4'))
HASH_MODE_BINARY = 'xrpl-binary-STX'
HASH_MODE_FALLBACK = 'fallback-json'
NON_SIGNING_FIELDS = ('TxnSignature', 'Signers', 'hash', 'date', 'inLedger', 'ledger_index', 'meta', 'metaData', 'validated')
CONTROL_TX_TYPES = frozenset({'SignerListSet', 'SetRegularKey', 'AccountDelete', 'DepositPreauth', 'Clawback'})
ASF_DISABLE_MASTER = 4
AMOUNT_FIELDS = ('Amount', 'DeliverMax', 'SendMax', 'TakerGets', 'TakerPays', 'Amount2', 'LimitAmount')
_B58 = 'rpshnaf39wBUDNEGHJKLM4PQRST7VWXYZ2bcdeCg65jkm8oFqi1tuvAxyz'

class BindError(Exception):
    pass

class ReplayError(BindError):
    pass

class CouncilRequired(BindError):
    pass

class HardwareRequired(BindError):
    pass

class LawsRefused(BindError):
    pass

def record_check() -> dict:
    checks = {
        'omega_4pi': OMEGA == 4 * math.pi,
        'psi0_1000hz': PSI0_HZ == 1000.0,
        'gamma_0_05': GAMMA_SYNC == 0.05,
        'tau_20s': TAU_SYNC_S == 20.0,
        'udp_50255': LATTICE_UDP_PORT == MASTER.LATTICE_UDP_PORT == 50255,
        'node_255_science': MASTER.band_of(255) == NODE_255_BAND,
        'all_stop_separate': MASTER.ALL_STOP_SIGNAL == ALL_STOP_SIGNAL and ALL_STOP_SIGNAL != '255',
        'quorum_7_of_11': (COUNCIL_THRESHOLD, len(COUNCIL_SEATS)) == (MASTER.QUORUM_THRESHOLD, MASTER.QUORUM_SIZE),
        'mldsa87_primary_lms_optional': MLDSA87_PRIMARY and not LMS_REQUIRED,
    }
    return checks

def eight_laws_gate(harms_earth_life=False, harms_human=False, harms_plant_life=False, all_stop=False) -> tuple:
    if all_stop:
        return (False, ALL_STOP_SIGNAL)
    fields = getattr(MASTER.DeclaredEffects, '__dataclass_fields__', {})
    if 'harms_plant_life' in fields:
        effects = MASTER.DeclaredEffects(harms_earth_life=bool(harms_earth_life), harms_human=bool(harms_human), harms_plant_life=bool(harms_plant_life))
        return MASTER.eight_laws_gate(effects)
    if harms_plant_life:
        return (False, 'DENY Law 1 (final): plant life')
    effects = MASTER.DeclaredEffects(harms_earth_life=bool(harms_earth_life), harms_human=bool(harms_human))
    return MASTER.eight_laws_gate(effects)

def require_network(network_id: int, allow_mainnet: bool=False) -> int:
    network_id = int(network_id)
    if network_id == MAINNET_NETWORK_ID and not allow_mainnet:
        raise BindError('Mainnet refused: Testnet only unless Brian rules otherwise with hardware-born keys')
    return network_id

def sha512half(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()[:32]

def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()

def _check_finite(obj) -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise BindError('non-finite float not allowed in transaction')
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _check_finite(k)
            _check_finite(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _check_finite(v)

def canonical(obj) -> bytes:
    _check_finite(obj)
    try:
        return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()
    except (ValueError, TypeError) as e:
        raise BindError('non-canonical object: ' + str(e)) from e

def account_id(address: str) -> bytes:
    if not isinstance(address, str) or not address.startswith('r'):
        raise BindError('not a classic XRPL address')
    n = 0
    for ch in address:
        i = _B58.find(ch)
        if i < 0:
            raise BindError('bad base58 character in address')
        n = n * 58 + i
    raw = n.to_bytes(25, 'big') if n < 1 << 200 else b''
    if len(raw) != 25 or raw[0] != 0 or sha256(sha256(raw[:21]))[:4] != raw[21:]:
        raise BindError('address checksum or length is wrong')
    return raw[1:21]

def _u32(x, name):
    if isinstance(x, bool) or not isinstance(x, int) or (not 0 <= x < 1 << 32):
        raise BindError(name + ' must be an unsigned 32-bit integer')
    return struct.pack('>I', x)

def strip_binding_memo(tx: dict) -> dict:
    out = {k: v for k, v in tx.items() if k not in NON_SIGNING_FIELDS}
    memos = out.get('Memos')
    if memos is not None:
        keep = [m for m in memos if str(m.get('Memo', {}).get('MemoType', '')).upper() != MEMO_TYPE_HEX]
        if keep:
            out['Memos'] = keep
        else:
            out.pop('Memos')
    return out

def hash_mode() -> str:
    return HASH_MODE_BINARY if XRPL_PY else HASH_MODE_FALLBACK

def tx_signing_hash(tx: dict, mode: str | None=None) -> str:
    if not isinstance(tx, dict) or not tx or not isinstance(tx.get('TransactionType'), str) or not tx.get('TransactionType') or not isinstance(tx.get('Account'), str) or not tx.get('Account'):
        raise BindError('tx must be a non-empty XRPL transaction dict with TransactionType and Account')
    mode = mode or hash_mode()
    core = strip_binding_memo(tx)
    _check_finite(core)
    if mode == HASH_MODE_BINARY:
        if not XRPL_PY:
            raise BindError('xrpl-py is not installed: cannot compute the XRPL binary signing hash')
        try:
            return sha512half(bytes.fromhex(_xrpl_encode_for_signing(core))).hex()
        except Exception as e:
            raise BindError('not a serialisable XRPL transaction: ' + type(e).__name__) from e
    if mode == HASH_MODE_FALLBACK:
        return sha512half(DOM_FALLBACK + canonical(core)).hex()
    raise BindError('unknown hash mode')

def tx_id(signed_tx: dict) -> str:
    if not XRPL_PY:
        raise BindError('xrpl-py is required for the transaction id')
    return sha512half(b'TXN\x00' + bytes.fromhex(_xrpl_encode(signed_tx))).hex()

def classical_signature_ok(tx: dict) -> tuple:
    if not XRPL_PY:
        return (False, 'xrpl-py not installed')
    sig, pub = (tx.get('TxnSignature'), tx.get('SigningPubKey'))
    if not sig or not pub:
        return (False, 'no single-signature present')
    try:
        msg = bytes.fromhex(_xrpl_encode_for_signing({k: v for k, v in tx.items() if k not in NON_SIGNING_FIELDS}))
        ok = _keypairs.is_valid_message(msg, bytes.fromhex(sig), pub)
        derived = _keypairs.derive_classic_address(pub)
    except Exception as e:
        return (False, 'classical signature unreadable: ' + type(e).__name__)
    if not ok:
        return (False, 'classical signature does not verify')
    return (True, 'classical signature valid' + (' (master key)' if derived == tx.get('Account') else ' (regular key or other key; account link not checkable offline)'))

def amounts(tx: dict) -> tuple:
    drops, non_xrp = (0, False)
    for f in AMOUNT_FIELDS:
        v = tx.get(f)
        if isinstance(v, str) and v.isdigit():
            drops = max(drops, int(v))
        elif isinstance(v, dict):
            non_xrp = True
    return (drops, non_xrp)

class HighValuePolicy:

    def __init__(self, threshold_drops: int=DEFAULT_HIGH_VALUE_DROPS, non_xrp_is_high: bool=True, control_types=CONTROL_TX_TYPES, require_operator: bool=True):
        self.threshold_drops = int(threshold_drops)
        self.non_xrp_is_high = bool(non_xrp_is_high)
        self.control_types = frozenset(control_types)
        self.require_operator = bool(require_operator)

    def requires_council(self, tx: dict) -> bool:
        t = tx.get('TransactionType')
        if t in self.control_types:
            return True
        if t == 'AccountSet' and tx.get('SetFlag') == ASF_DISABLE_MASTER:
            return True
        drops, non_xrp = amounts(tx)
        return drops >= self.threshold_drops or (non_xrp and self.non_xrp_is_high)

class PQSigner:

    def __init__(self, label: str, mldsa_pk: bytes, mldsa_sk: bytes, hss=None):
        self.label, self.mldsa_pk, self._mldsa_sk, self.hss = (label, bytes(mldsa_pk), bytes(mldsa_sk), hss)

    @classmethod
    def generate(cls, label: str='sol-lattice', levels=None, test_only: bool=False, with_lms: bool=False) -> 'PQSigner':
        if not test_only:
            raise HardwareRequired('real private keys must be born on Brian hardware')
        pk, sk = PQ.keygen()
        hss = LMS.HSSPrivateKey(levels or DEFAULT_LMS_LEVELS) if with_lms else None
        return cls(label, pk, sk, hss)

    @classmethod
    def from_files(cls, directory: str, name: str, hss_state_path: str=None, test_only: bool=False) -> 'PQSigner':
        if not test_only:
            raise HardwareRequired('real private keys must be born on Brian hardware, not loaded from files')
        pk, sk = PQ.load_keypair(directory, name)
        hss = LMS.HSSFileSigner(hss_state_path) if hss_state_path else None
        return cls(name, pk, sk, hss)

    @property
    def identity(self) -> dict:
        out = {'mldsa87_pk': self.mldsa_pk.hex()}
        if self.hss is not None:
            out['lms_pk'] = bytes(self.hss.public_key).hex()
        return out

    def sign(self, msg: bytes, ctx: bytes=MLDSA_CTX) -> dict:
        out = {'mldsa87': PQ.sign(self._mldsa_sk, msg, ctx).hex()}
        if self.hss is not None:
            out['lms'] = bytes(self.hss.sign(msg)).hex()
        return out

def identity_fingerprints(identity: dict) -> bytes:
    lms_pk = identity.get('lms_pk') or ''
    return sha256(bytes.fromhex(identity['mldsa87_pk'])) + sha256(bytes.fromhex(lms_pk) if lms_pk else b'')

def _verify_dual(identity: dict, msg: bytes, sig: dict, ctx: bytes=MLDSA_CTX) -> tuple:
    try:
        pk = bytes.fromhex(identity['mldsa87_pk'])
        s1 = bytes.fromhex(sig['mldsa87'])
        lpk = bytes.fromhex(identity['lms_pk']) if identity.get('lms_pk') else None
        s2 = bytes.fromhex(sig['lms']) if sig.get('lms') else None
    except (KeyError, TypeError, ValueError):
        return (False, 'malformed signature or identity')
    if not PQ.verify(pk, msg, s1, ctx):
        return (False, 'ML-DSA-87 signature invalid')
    if lpk is not None:
        if s2 is None:
            return (False, 'registered LMS identity present but LMS signature missing')
        ok, why = LMS.hss_verify(lpk, msg, s2)
        if not ok:
            return (False, 'LMS/HSS signature invalid: ' + why)
    elif s2 is not None:
        return (False, 'LMS signature present without registered LMS identity')
    return (True, 'ok')

def lms_leaf(hss_pub: bytes, sig: bytes) -> tuple:
    key = bytes(hss_pub[4:])
    nspk = struct.unpack('>I', sig[:4])[0]
    off = 4
    for _ in range(nspk):
        _, off = LMS._split_lms_sig(sig, off, key)
        nt = struct.unpack('>I', sig[off:off + 4])[0]
        n = LMS.lms_pub_len(nt)
        key, off = (bytes(sig[off:off + n]), off + n)
    s, _ = LMS._split_lms_sig(sig, off, key)
    return (key[8:24].hex(), struct.unpack('>I', s[:4])[0])

def core_message(net: int, acct: bytes, seq: int, ticket: int, lls: int, tx_hash: bytes, identity: dict, issued_at: int, council_required: bool) -> bytes:
    return DOM_ATTEST + _u32(net, 'network_id') + acct + _u32(seq, 'Sequence') + _u32(ticket, 'TicketSequence') + _u32(lls, 'LastLedgerSequence') + tx_hash + identity_fingerprints(identity) + struct.pack('>Q', issued_at) + (b'\x01' if council_required else b'\x00')

def council_message(seat: int, core: bytes) -> bytes:
    if seat not in COUNCIL_SEATS:
        raise BindError('council seat must be 1..11')
    return DOM_COUNCIL + bytes([seat]) + sha256(core)

def operator_message(core: bytes) -> bytes:
    return DOM_OPERATOR + sha256(core)

def cosign_council(signer: PQSigner, seat: int, core: bytes) -> dict:
    return dict(seat=seat, **signer.sign(council_message(seat, core)))

def cosign_operator(signer: PQSigner, core: bytes) -> dict:
    return signer.sign(operator_message(core))

def attestation_digest(att: dict) -> str:
    return sha256(DOM_DIGEST + canonical(att)).hex()

def memo_payload(att: dict, pointer: str='') -> dict:
    data = {'v': 1, 'd': attestation_digest(att), 'p': pointer}
    raw = canonical(data)
    memo = {'Memo': {'MemoType': MEMO_TYPE_HEX, 'MemoFormat': MEMO_FORMAT_HEX, 'MemoData': raw.hex().upper()}}
    size = len(MEMO_TYPE) + len(MEMO_FORMAT) + len(raw) + 12
    if size > MEMO_BYTES_MAX:
        raise BindError('memo pointer too long for the 1 KB Memos limit')
    return memo

def attach_memo(tx: dict, att: dict, pointer: str='') -> dict:
    out = json.loads(json.dumps(strip_binding_memo(tx)))
    for k in ('TxnSignature', 'Signers'):
        out.pop(k, None)
    memos = list(out.get('Memos', []))
    memos.append(memo_payload(att, pointer))
    out['Memos'] = memos
    return out

def read_memo(tx: dict):
    for m in tx.get('Memos', []):
        mm = m.get('Memo', {})
        if str(mm.get('MemoType', '')).upper() == MEMO_TYPE_HEX:
            try:
                return json.loads(bytes.fromhex(mm['MemoData']))
            except (ValueError, KeyError, TypeError):
                return {'_malformed': True}
    return None

def new_ledger(path: str | None=None):
    import sol_lattice_hardening as H
    return H.HardeningLedger(path)

def _tx_keys(tx: dict, network_id: int):
    if tx.get('TransactionType') is None or not isinstance(tx.get('Account'), str):
        raise BindError('transaction needs TransactionType and Account')
    if 'NetworkID' in tx and tx['NetworkID'] != network_id:
        raise BindError('transaction NetworkID does not match the binding network id')
    seq, ticket = (tx.get('Sequence'), tx.get('TicketSequence', 0))
    if seq is None:
        raise BindError('transaction needs Sequence (autofill first)')
    if 'SigningPubKey' not in tx or 'Fee' not in tx:
        raise BindError('transaction needs Fee and SigningPubKey (autofill first)')
    return (seq, ticket)

def _slot(network_id: int, account: str, seq: int, ticket: int) -> str:
    return '%d|%s|%s' % (network_id, account, 'T%d' % ticket if seq == 0 else 'S%d' % seq)

class BoundTransaction:

    def __init__(self, tx: dict, attestation: dict, memo: dict):
        self.tx, self.attestation, self.memo = (tx, attestation, memo)

    @property
    def digest(self) -> str:
        return attestation_digest(self.attestation)

class XRPLBinder:

    def __init__(self, signer: PQSigner, network_id: int=TESTNET_NETWORK_ID, allow_mainnet: bool=False, ledger=None, policy: HighValuePolicy | None=None, council_identities: dict | None=None, operator_identity: dict | None=None, threshold: int=COUNCIL_THRESHOLD, clock=time.time):
        self.signer, self.network_id = (signer, require_network(network_id, allow_mainnet))
        self.ledger = ledger if ledger is not None else new_ledger()
        self.policy = policy or HighValuePolicy()
        self.council_identities, self.operator_identity = (council_identities or {}, operator_identity)
        self.threshold, self._clock = (threshold, clock)
        self._issued = {}
        for r in self.ledger.records:
            if r['kind'] == 'XRPL_PQ_BIND_ISSUED' and r['data'].get('signer_fp') == self._signer_fp():
                self._issued[r['data']['slot']] = r['data']

    def _signer_fp(self) -> str:
        return identity_fingerprints(self.signer.identity).hex()

    def prepare(self, tx: dict, force_council: bool=False) -> dict:
        seq, ticket = _tx_keys(tx, self.network_id)
        lls = tx.get('LastLedgerSequence')
        if lls is None:
            raise BindError('LastLedgerSequence is required (it bounds replay)')
        need = force_council or self.policy.requires_council(tx)
        h = tx_signing_hash(tx)
        issued_at = int(self._clock())
        core = core_message(self.network_id, account_id(tx['Account']), seq, ticket, lls, bytes.fromhex(h), self.signer.identity, issued_at, need)
        return {'core': core, 'tx_hash': h, 'issued_at': issued_at, 'council_required': need, 'seq': seq, 'ticket': ticket, 'lls': lls}

    def finalize(self, tx: dict, prep: dict, council_sigs=None, operator_sig=None, pointer: str='') -> BoundTransaction:
        slot = _slot(self.network_id, tx['Account'], prep['seq'], prep['ticket'])
        council_sigs = list(council_sigs or [])
        if prep['council_required']:
            seats = {c['seat'] for c in council_sigs}
            if len(seats) < self.threshold or len(seats) != len(council_sigs):
                raise CouncilRequired('this transaction needs %d distinct council seats' % self.threshold)
            if self.policy.require_operator and (not operator_sig):
                raise CouncilRequired('this transaction needs the operator sign-off')
        att = {'format': FORMAT, 'hash_mode': hash_mode(), 'network_id': self.network_id, 'account': tx['Account'], 'sequence': prep['seq'], 'ticket_sequence': prep['ticket'], 'last_ledger_sequence': prep['lls'], 'tx_hash': prep['tx_hash'], 'tx_type': tx['TransactionType'], 'issued_at': prep['issued_at'], 'council_required': prep['council_required'], 'signer': self.signer.identity, 'sig': self.signer.sign(prep['core']), 'council': council_sigs, 'operator': operator_sig}
        prior = self._issued.get(slot)
        if prior is not None:
            raise ReplayError('slot already bound: %s' % slot)
        rec = self.ledger.append('XRPL_PQ_BIND_ISSUED', {'slot': slot, 'account': tx['Account'], 'network_id': self.network_id, 'tx_hash': att['tx_hash'], 'signer_fp': self._signer_fp(), 'attestation_digest': attestation_digest(att), 'attestation': att})
        self._issued[slot] = rec['data']
        memo = memo_payload(att, pointer)
        return BoundTransaction(attach_memo(tx, att, pointer), att, memo)

    def bind(self, tx: dict, council_signers: dict | None=None, operator_signer: PQSigner | None=None, pointer: str='', force_council: bool=False, harms_earth_life: bool=False, harms_human: bool=False, harms_plant_life: bool=False, all_stop: bool=False) -> BoundTransaction:
        ok, why = eight_laws_gate(harms_earth_life, harms_human, harms_plant_life, all_stop)
        if not ok:
            raise LawsRefused(why)
        slot = _slot(self.network_id, tx.get('Account', ''), tx.get('Sequence', 0), tx.get('TicketSequence', 0))
        if slot in self._issued:
            raise ReplayError('slot already bound: %s' % slot)
        prep = self.prepare(tx, force_council)
        council, op = ([], None)
        if prep['council_required']:
            signers = council_signers or {}
            if len(signers) < self.threshold:
                raise CouncilRequired('this transaction needs %d distinct council seats' % self.threshold)
            council = [cosign_council(s, seat, prep['core']) for seat, s in sorted(signers.items())]
            if self.policy.require_operator:
                if operator_signer is None:
                    raise CouncilRequired('this transaction needs the operator sign-off')
                op = cosign_operator(operator_signer, prep['core'])
        return self.finalize(tx, prep, council, op, pointer)

class XRPLVerifier:

    def __init__(self, network_id: int=TESTNET_NETWORK_ID, allow_mainnet: bool=False, ledger=None, policy: HighValuePolicy | None=None, council_identities: dict | None=None, operator_identity: dict | None=None, threshold: int=COUNCIL_THRESHOLD):
        self.network_id = require_network(network_id, allow_mainnet)
        self.ledger = ledger if ledger is not None else new_ledger()
        self.policy = policy or HighValuePolicy()
        self.council_identities, self.operator_identity = (council_identities or {}, operator_identity)
        self.threshold = threshold
        self.registry: dict = {}
        self.accepted: dict = {}
        self.leaves: dict = {}
        for r in self.ledger.records:
            d = r['data']
            if r['kind'] == 'XRPL_PQ_ACCOUNT_REGISTERED':
                self.registry.setdefault(d['account'], []).append(d['identity'])
            elif r['kind'] == 'XRPL_PQ_BIND_ACCEPTED':
                self.accepted[d['slot']] = d['tx_hash']
                for lf in d['leaves']:
                    self.leaves[tuple(lf[:2])] = lf[2]

    def register(self, account: str, identity: dict) -> dict:
        account_id(account)
        self.registry.setdefault(account, []).append(identity)
        return self.ledger.append('XRPL_PQ_ACCOUNT_REGISTERED', {'account': account, 'identity': identity, 'fp': identity_fingerprints(identity).hex()})

    def _leaf_check(self, identity: dict, sig_hex: str, msg: bytes):
        key = bytes.fromhex(identity['lms_pk'])
        I, q = lms_leaf(key, bytes.fromhex(sig_hex))
        return ((key.hex(), '%s:%d' % (I, q)), sha256(msg).hex())

    def verify(self, tx: dict, att: dict, current_ledger: int | None=None, now: float | None=None, max_age: float | None=None, record: bool=True, require_memo: bool=False, check_classical: bool=True) -> tuple:
        try:
            return self._verify(tx, att, current_ledger, now, max_age, record, require_memo, check_classical)
        except (BindError, KeyError, TypeError, ValueError, IndexError, struct.error) as e:
            return (False, 'rejected: ' + (str(e) or type(e).__name__))

    def _verify(self, tx, att, current_ledger, now, max_age, record, require_memo, check_classical):
        if not isinstance(att, dict) or att.get('format') != FORMAT:
            return (False, 'not a Sol Lattice XRPL attestation')
        mode = att.get('hash_mode')
        if mode not in (HASH_MODE_BINARY, HASH_MODE_FALLBACK) or (mode == HASH_MODE_BINARY and (not XRPL_PY)):
            return (False, 'attestation hash mode cannot be recomputed here')
        if att['network_id'] != self.network_id:
            return (False, 'wrong network id (cross-network replay)')
        if tx.get('Account') != att['account']:
            return (False, 'attestation account does not match the transaction')
        seq, ticket = _tx_keys(tx, self.network_id)
        lls = tx.get('LastLedgerSequence')
        if (seq, ticket, lls) != (att['sequence'], att['ticket_sequence'], att['last_ledger_sequence']) or lls is None:
            return (False, 'Sequence / TicketSequence / LastLedgerSequence do not match the attestation')
        if tx.get('TransactionType') != att['tx_type']:
            return (False, 'transaction type does not match the attestation')
        h = tx_signing_hash(tx, mode)
        if h != att['tx_hash']:
            return (False, 'transaction was changed after it was attested (hash mismatch)')
        ids = self.registry.get(att['account'], [])
        if att['signer'] not in ids:
            return (False, 'signer is not a registered Sol Lattice identity for this account')
        need = att['council_required'] or self.policy.requires_council(tx)
        if need and (not att['council_required']):
            return (False, 'transaction is high-value but the attestation was issued without the council flag')
        core = core_message(att['network_id'], account_id(att['account']), seq, ticket, lls, bytes.fromhex(h), att['signer'], att['issued_at'], att['council_required'])
        ok, why = _verify_dual(att['signer'], core, att['sig'])
        if not ok:
            return (False, why)
        if current_ledger is not None and current_ledger > lls:
            return (False, 'attestation expired: current ledger %d is past LastLedgerSequence %d' % (current_ledger, lls))
        if max_age is not None and (now if now is not None else time.time()) - att['issued_at'] > max_age:
            return (False, 'attestation older than the allowed age')
        leaf_items = [(att['signer'], att['sig'].get('lms'), core)] if att['signer'].get('lms_pk') else []
        if need:
            ok, why = self._check_council(att, core, leaf_items)
            if not ok:
                return (False, why)
        pending = {}
        for ident, lsig, m in leaf_items:
            k, mh = self._leaf_check(ident, lsig, m)
            if k in self.leaves and self.leaves[k] != mh or (k in pending and pending[k] != mh):
                return (False, 'LMS one-time leaf reused for a different message (state rollback or cloned key)')
            pending[k] = mh
        digest = attestation_digest(att)
        memo = read_memo(tx)
        if memo is not None and (memo.get('_malformed') or memo.get('d') != digest):
            return (False, 'memo digest does not match the attestation')
        if memo is None and require_memo:
            return (False, 'no Sol Lattice memo on the transaction')
        if check_classical and tx.get('TxnSignature'):
            ok, why = classical_signature_ok(tx)
            if not ok:
                return (False, why)
        slot = _slot(self.network_id, att['account'], seq, ticket)
        if slot in self.accepted:
            return (False, 'replay: this account/sequence was already accepted')
        if record:
            self.accepted[slot] = h
            self.leaves.update({k: v for k, v in pending.items()})
            self.ledger.append('XRPL_PQ_BIND_ACCEPTED', {'slot': slot, 'account': att['account'], 'network_id': self.network_id, 'tx_hash': h, 'attestation_digest': digest, 'council': sorted((c['seat'] for c in att['council'])), 'leaves': [[k[0], k[1], v] for k, v in pending.items()], 'attestation': att})
        return (True, 'bound: ML-DSA-87 valid (LMS optional)' + (' + council %d-of-11 + operator' % self.threshold if need else ''))

    def _check_council(self, att, core, leaf_items):
        seen = set()
        for c in att['council']:
            seat = c.get('seat')
            if seat in seen or seat not in self.council_identities:
                return (False, 'duplicate or unknown council seat')
            ok, why = _verify_dual(self.council_identities[seat], council_message(seat, core), c)
            if not ok:
                return (False, 'council seat %s: %s' % (seat, why))
            seen.add(seat)
            leaf_items.append((self.council_identities[seat], c['lms'], council_message(seat, core))) if self.council_identities[seat].get('lms_pk') else None
        if len(seen) < self.threshold:
            return (False, 'council threshold not met: %d of %d' % (len(seen), self.threshold))
        if self.policy.require_operator:
            op = att.get('operator')
            if not op or self.operator_identity is None:
                return (False, 'operator sign-off missing')
            ok, why = _verify_dual(self.operator_identity, operator_message(core), op)
            if not ok:
                return (False, 'operator sign-off: ' + why)
            leaf_items.append((self.operator_identity, op['lms'], operator_message(core))) if self.operator_identity.get('lms_pk') else None
        return (True, 'ok')
