import base64
import json
import math
import re
import secrets
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import ProxyHandler, Request, build_opener

SATOSHIS_PER_BTC = Decimal(100000000)
MAX_BTC_AMOUNT = Decimal(21000000)
MAX_RPC_RESPONSE_BYTES = 4 * 1024 * 1024
ALLOWED_CHAINS = frozenset({"signet", "test", "testnet4"})
DEFAULT_RPC_PORTS = {"signet": 38332, "test": 18332, "testnet4": 48332}
WALLET_NAME_RE = re.compile(r"[A-Za-z0-9._-]{1,64}\Z")
MANIFEST_ID_RE = re.compile(r"[A-Za-z0-9._:-]{1,128}\Z")
TXID_RE = re.compile(r"[0-9a-fA-F]{64}\Z")


class BitcoinCoreError(RuntimeError):
    """Base error for local Bitcoin Core RPC failures."""


class BitcoinCoreRPCError(BitcoinCoreError):
    def __init__(self, code, message):
        self.code = code
        self.message = message
        super().__init__(f"Bitcoin Core RPC error {code}: {message}")


class BitcoinCoreNetworkError(BitcoinCoreError):
    """Raised when the connected node is not on the configured test chain."""


class BitcoinTransactionStateError(BitcoinCoreError):
    """Raised when a transaction manifest cannot safely advance or retry."""


class BitcoinTransactionManifestConflict(BitcoinCoreError):
    """Raised when a manifest ID is reused for different transaction details."""


@dataclass(frozen=True)
class TransactionManifestEntry:
    manifest_id: str
    chain: str
    wallet_name: str
    address: str
    amount_btc: str
    status: str
    txid: str | None
    confirmations: int
    last_error: str | None
    created_at: str
    updated_at: str


def _wallet_name(value):
    if not isinstance(value, str) or WALLET_NAME_RE.fullmatch(value) is None:
        raise ValueError("wallet name must use 1-64 letters, digits, dot, underscore, or hyphen")
    return value


def _amount_btc(value):
    if isinstance(value, bool) or isinstance(value, float):
        raise TypeError("amount must be a Decimal, string, or integer number of BTC")
    if isinstance(value, Decimal):
        amount = value
    elif isinstance(value, (str, int)):
        try:
            amount = Decimal(value)
        except InvalidOperation as exc:
            raise ValueError("amount is not a valid decimal number") from exc
    else:
        raise TypeError("amount must be a Decimal, string, or integer number of BTC")

    if not amount.is_finite() or amount <= 0 or amount > MAX_BTC_AMOUNT:
        raise ValueError("amount must be positive, finite, and no greater than 21 million BTC")
    satoshis = amount * SATOSHIS_PER_BTC
    if satoshis != satoshis.to_integral_value():
        raise ValueError("amount cannot have fractions smaller than one satoshi")
    return format(amount, "f")


def _json_dumps(value):
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("JSON numbers must be finite")
        return format(value, "f")
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return json.dumps(value, allow_nan=False, separators=(",", ":"))
    if isinstance(value, str):
        return json.dumps(value, separators=(",", ":"))
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_json_dumps(item) for item in value) + "]"
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise TypeError("JSON object keys must be strings")
        return "{" + ",".join(
            json.dumps(key) + ":" + _json_dumps(item)
            for key, item in value.items()
        ) + "}"
    raise TypeError("unsupported JSON value: " + type(value).__name__)


class BitcoinTransactionManifest:
    """Durable local transaction intent and broadcast-outcome ledger."""

    def __init__(self, database_path):
        if not isinstance(database_path, (str, Path)):
            raise TypeError("database_path must be a string or pathlib.Path")
        self.database_path = str(database_path)
        self._lock = threading.RLock()
        self._db = sqlite3.connect(
            self.database_path,
            timeout=5,
            isolation_level=None,
            check_same_thread=False,
        )
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=FULL")
        self._db.execute(
            """
            CREATE TABLE IF NOT EXISTS bitcoin_transaction_manifest (
                manifest_id TEXT PRIMARY KEY,
                chain TEXT NOT NULL,
                wallet_name TEXT NOT NULL,
                address TEXT NOT NULL,
                amount_btc TEXT NOT NULL,
                status TEXT NOT NULL CHECK (
                    status IN (
                        'prepared',
                        'broadcast_unknown',
                        'broadcast',
                        'confirmed',
                        'rejected'
                    )
                ),
                txid TEXT,
                confirmations INTEGER NOT NULL DEFAULT 0 CHECK (confirmations >= 0),
                last_error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

    @staticmethod
    def _validate_id(manifest_id):
        if (
            not isinstance(manifest_id, str)
            or MANIFEST_ID_RE.fullmatch(manifest_id) is None
        ):
            raise ValueError(
                "manifest_id must be 1-128 letters, digits, dot, underscore, "
                "colon, or hyphen"
            )

    @staticmethod
    def _entry(row):
        if row is None:
            return None
        return TransactionManifestEntry(**dict(row))

    def _get_locked(self, manifest_id):
        row = self._db.execute(
            "SELECT * FROM bitcoin_transaction_manifest WHERE manifest_id = ?",
            (manifest_id,),
        ).fetchone()
        return self._entry(row)

    def get(self, manifest_id):
        self._validate_id(manifest_id)
        with self._lock:
            return self._get_locked(manifest_id)

    def prepare(self, manifest_id, chain, wallet_name, address, amount_btc):
        self._validate_id(manifest_id)
        if not isinstance(chain, str) or chain not in ALLOWED_CHAINS:
            raise ValueError("manifest chain must be Signet, Testnet3, or Testnet4")
        wallet_name = _wallet_name(wallet_name)
        if not isinstance(address, str) or not address:
            raise ValueError("manifest recipient address must be non-empty")
        amount_btc = _amount_btc(amount_btc)
        identity = (chain, wallet_name, address, amount_btc)
        now = datetime.now(timezone.utc).isoformat()

        with self._lock:
            self._db.execute("BEGIN IMMEDIATE")
            try:
                existing = self._get_locked(manifest_id)
                if existing is not None:
                    prior = (
                        existing.chain,
                        existing.wallet_name,
                        existing.address,
                        existing.amount_btc,
                    )
                    if prior != identity:
                        raise BitcoinTransactionManifestConflict(
                            "manifest ID already belongs to a different transaction"
                        )
                    self._db.execute("COMMIT")
                    return existing
                self._db.execute(
                    """
                    INSERT INTO bitcoin_transaction_manifest (
                        manifest_id, chain, wallet_name, address, amount_btc,
                        status, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, 'prepared', ?, ?)
                    """,
                    (manifest_id, *identity, now, now),
                )
                entry = self._get_locked(manifest_id)
                self._db.execute("COMMIT")
                return entry
            except Exception:
                self._db.execute("ROLLBACK")
                raise

    def begin_broadcast(self, manifest_id):
        self._validate_id(manifest_id)
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            cursor = self._db.execute(
                """
                UPDATE bitcoin_transaction_manifest
                SET status = 'broadcast_unknown', updated_at = ?, last_error = NULL
                WHERE manifest_id = ? AND status = 'prepared'
                """,
                (now, manifest_id),
            )
            return cursor.rowcount == 1

    def record_broadcast(self, manifest_id, txid):
        self._validate_id(manifest_id)
        if not isinstance(txid, str) or TXID_RE.fullmatch(txid) is None:
            raise ValueError("transaction ID must be 64 hexadecimal characters")
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            self._db.execute("BEGIN IMMEDIATE")
            try:
                entry = self._get_locked(manifest_id)
                if entry is None:
                    raise BitcoinTransactionStateError("unknown transaction manifest")
                if entry.status in {"broadcast", "confirmed"} and entry.txid == txid.lower():
                    self._db.execute("COMMIT")
                    return entry
                if entry.status != "broadcast_unknown":
                    raise BitcoinTransactionStateError(
                        f"cannot record a broadcast from state {entry.status!r}"
                    )
                self._db.execute(
                    """
                    UPDATE bitcoin_transaction_manifest
                    SET status = 'broadcast', txid = ?, confirmations = 0,
                        last_error = NULL, updated_at = ?
                    WHERE manifest_id = ?
                    """,
                    (txid.lower(), now, manifest_id),
                )
                entry = self._get_locked(manifest_id)
                self._db.execute("COMMIT")
                return entry
            except Exception:
                self._db.execute("ROLLBACK")
                raise

    def record_rejection(self, manifest_id, error):
        self._validate_id(manifest_id)
        if not isinstance(error, str) or not error:
            raise ValueError("rejection error must be a non-empty string")
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            cursor = self._db.execute(
                """
                UPDATE bitcoin_transaction_manifest
                SET status = 'rejected', last_error = ?, updated_at = ?
                WHERE manifest_id = ? AND status = 'broadcast_unknown'
                """,
                (error[:1000], now, manifest_id),
            )
            if cursor.rowcount != 1:
                raise BitcoinTransactionStateError(
                    "only an unresolved broadcast can be marked rejected"
                )
            return self._get_locked(manifest_id)

    def update_confirmations(self, manifest_id, txid, confirmations):
        self._validate_id(manifest_id)
        if not isinstance(txid, str) or TXID_RE.fullmatch(txid) is None:
            raise ValueError("transaction ID must be 64 hexadecimal characters")
        if (
            not isinstance(confirmations, int)
            or isinstance(confirmations, bool)
            or confirmations < 0
        ):
            raise ValueError("confirmations must be a non-negative integer")
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            self._db.execute("BEGIN IMMEDIATE")
            try:
                entry = self._get_locked(manifest_id)
                if entry is None or entry.txid != txid.lower():
                    raise BitcoinTransactionStateError(
                        "manifest does not contain the supplied transaction ID"
                    )
                if entry.status not in {"broadcast", "confirmed"}:
                    raise BitcoinTransactionStateError(
                        f"cannot update confirmations from state {entry.status!r}"
                    )
                status = "confirmed" if confirmations > 0 else "broadcast"
                self._db.execute(
                    """
                    UPDATE bitcoin_transaction_manifest
                    SET status = ?, confirmations = ?, updated_at = ?
                    WHERE manifest_id = ?
                    """,
                    (status, confirmations, now, manifest_id),
                )
                entry = self._get_locked(manifest_id)
                self._db.execute("COMMIT")
                return entry
            except Exception:
                self._db.execute("ROLLBACK")
                raise

    def unresolved(self):
        with self._lock:
            rows = self._db.execute(
                """
                SELECT * FROM bitcoin_transaction_manifest
                WHERE status IN ('prepared', 'broadcast_unknown')
                ORDER BY created_at, manifest_id
                """
            ).fetchall()
            return [self._entry(row) for row in rows]

    def close(self):
        with self._lock:
            self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


class BitcoinCoreClient:
    """Loopback-only RPC adapter for Bitcoin Core Signet or testnet wallets."""

    def __init__(
        self,
        cookie_file,
        wallet_name=None,
        rpc_url=None,
        expected_chain="signet",
        timeout=10,
        opener=None,
    ):
        if expected_chain not in ALLOWED_CHAINS:
            raise ValueError("expected_chain must be 'signet', 'test', or 'testnet4'")
        if not isinstance(timeout, (int, float)) or isinstance(timeout, bool):
            raise TypeError("timeout must be a finite number of seconds")
        if not math.isfinite(timeout) or timeout <= 0 or timeout > 60:
            raise ValueError("timeout must be greater than 0 and at most 60 seconds")

        default_port = DEFAULT_RPC_PORTS[expected_chain]
        if rpc_url is None:
            rpc_url = f"http://127.0.0.1:{default_port}/"
        self.rpc_url = self._validate_rpc_url(rpc_url, default_port)
        self.cookie_file = Path(cookie_file)
        self.expected_chain = expected_chain
        self.timeout = float(timeout)
        self.wallet_name = _wallet_name(wallet_name) if wallet_name else None
        self._opener = opener or build_opener(ProxyHandler({})).open

    @staticmethod
    def _validate_rpc_url(rpc_url, default_port):
        if not isinstance(rpc_url, str):
            raise TypeError("rpc_url must be a string")
        try:
            parsed = urlsplit(rpc_url)
            host = parsed.hostname
            port = parsed.port
        except ValueError as exc:
            raise ValueError("rpc_url must be a valid loopback HTTP URL") from exc
        if (
            parsed.scheme != "http"
            or host not in {"127.0.0.1", "localhost", "::1"}
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Bitcoin Core RPC must use plain HTTP on loopback only")
        if port is None:
            port = default_port
        if not 1 <= port <= 65535:
            raise ValueError("RPC port must be between 1 and 65535")
        host_display = f"[{host}]" if ":" in host else host
        return f"http://{host_display}:{port}"

    def _cookie_authorization(self):
        try:
            cookie = self.cookie_file.read_text(encoding="utf-8").strip()
        except OSError as exc:
            raise BitcoinCoreError("could not read the local Bitcoin Core RPC cookie") from exc
        if not cookie.startswith("__cookie__:") or not cookie.partition(":")[2]:
            raise BitcoinCoreError("Bitcoin Core RPC cookie has an invalid format")
        token = base64.b64encode(cookie.encode("utf-8")).decode("ascii")
        return f"Basic {token}"

    def _rpc(self, method, params=(), wallet=None):
        if not isinstance(method, str) or not method:
            raise ValueError("RPC method must be a non-empty string")
        url = self.rpc_url
        if wallet is not None:
            url += f"/wallet/{quote(_wallet_name(wallet), safe='')}"
        request_id = f"sol-ai-{secrets.token_hex(8)}"
        body = _json_dumps(
            {
                "jsonrpc": "1.0",
                "id": request_id,
                "method": method,
                "params": list(params),
            }
        ).encode("utf-8")
        request = Request(
            url,
            data=body,
            headers={
                "Authorization": self._cookie_authorization(),
                "Content-Type": "application/json",
            },
        )
        http_status = None
        try:
            with self._opener(request, timeout=self.timeout) as response:
                raw = response.read(MAX_RPC_RESPONSE_BYTES + 1)
        except HTTPError as exc:
            http_status = exc.code
            try:
                raw = exc.read(MAX_RPC_RESPONSE_BYTES + 1)
            except OSError as read_error:
                raise BitcoinCoreError(
                    f"Bitcoin Core RPC returned HTTP status {http_status}"
                ) from read_error
            finally:
                exc.close()
        except URLError as exc:
            raise BitcoinCoreError("could not connect to local Bitcoin Core RPC") from exc
        if len(raw) > MAX_RPC_RESPONSE_BYTES:
            raise BitcoinCoreError("Bitcoin Core RPC response exceeded the size limit")
        try:
            result = json.loads(raw.decode("utf-8"), parse_float=Decimal)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            if http_status is not None:
                raise BitcoinCoreError(
                    f"Bitcoin Core RPC returned HTTP status {http_status}"
                ) from exc
            raise BitcoinCoreError("Bitcoin Core returned invalid JSON") from exc
        if not isinstance(result, dict) or result.get("id") != request_id:
            raise BitcoinCoreError("Bitcoin Core returned an unexpected RPC response")
        error = result.get("error")
        if error is not None:
            if isinstance(error, dict):
                raise BitcoinCoreRPCError(error.get("code"), error.get("message", ""))
            raise BitcoinCoreError("Bitcoin Core returned a malformed RPC error")
        if "result" not in result:
            raise BitcoinCoreError("Bitcoin Core RPC response omitted its result")
        if http_status is not None:
            raise BitcoinCoreError(
                f"Bitcoin Core RPC returned HTTP status {http_status}"
            )
        return result["result"]

    def _require_test_chain(self):
        info = self._rpc("getblockchaininfo")
        if not isinstance(info, dict):
            raise BitcoinCoreError("getblockchaininfo returned an invalid result")
        chain = info.get("chain")
        if chain not in ALLOWED_CHAINS or chain != self.expected_chain:
            raise BitcoinCoreNetworkError(
                f"refusing wallet operation on chain {chain!r}; "
                f"expected {self.expected_chain!r}"
            )
        return info

    def get_blockchain_info(self):
        return self._require_test_chain()

    def list_wallets(self):
        self._require_test_chain()
        result = self._rpc("listwallets")
        if not isinstance(result, list) or any(not isinstance(name, str) for name in result):
            raise BitcoinCoreError("listwallets returned an invalid result")
        return result

    def create_wallet(self, name, passphrase):
        self._require_test_chain()
        name = _wallet_name(name)
        if not isinstance(passphrase, str) or not passphrase:
            raise ValueError("an encryption passphrase is required")
        result = self._rpc(
            "createwallet",
            [name, False, False, passphrase, True, True, False],
        )
        self.wallet_name = name
        return result

    def load_wallet(self, name):
        self._require_test_chain()
        name = _wallet_name(name)
        result = self._rpc("loadwallet", [name])
        self.wallet_name = name
        return result

    def _wallet_rpc(self, method, params=()):
        if self.wallet_name is None:
            raise BitcoinCoreError("create or load a wallet before calling wallet RPCs")
        self._require_test_chain()
        return self._rpc(method, params, wallet=self.wallet_name)

    def get_new_address(self, label=""):
        if not isinstance(label, str) or len(label) > 128:
            raise ValueError("label must be a string of at most 128 characters")
        result = self._wallet_rpc("getnewaddress", [label, "bech32"])
        if not isinstance(result, str) or not result:
            raise BitcoinCoreError("getnewaddress returned an invalid address")
        return result

    def get_balances(self):
        result = self._wallet_rpc("getbalances")
        if not isinstance(result, dict) or not isinstance(result.get("mine"), dict):
            raise BitcoinCoreError("getbalances returned an invalid result")
        return result

    def unlock_wallet(self, passphrase, timeout_seconds=30):
        if not isinstance(passphrase, str) or not passphrase:
            raise ValueError("wallet passphrase is required")
        if (
            not isinstance(timeout_seconds, int)
            or isinstance(timeout_seconds, bool)
            or not 1 <= timeout_seconds <= 60
        ):
            raise ValueError("wallet unlock timeout must be from 1 through 60 seconds")
        return self._wallet_rpc("walletpassphrase", [passphrase, timeout_seconds])

    def lock_wallet(self):
        return self._wallet_rpc("walletlock")

    def send_test_transaction(
        self,
        address,
        amount_btc,
        *,
        manifest,
        manifest_id,
        confirm=False,
    ):
        if confirm is not True:
            raise ValueError("pass confirm=True to broadcast a Signet/testnet transaction")
        if not isinstance(manifest, BitcoinTransactionManifest):
            raise TypeError("manifest must be a BitcoinTransactionManifest")
        BitcoinTransactionManifest._validate_id(manifest_id)
        if self.wallet_name is None:
            raise BitcoinCoreError("create or load a wallet before sending transactions")
        if not isinstance(address, str) or not address:
            raise ValueError("recipient address must be a non-empty string")
        amount = _amount_btc(amount_btc)
        chain_info = self._require_test_chain()
        validation = self._rpc("validateaddress", [address])
        if not isinstance(validation, dict) or validation.get("isvalid") is not True:
            raise ValueError("recipient address is not valid for the configured test network")
        entry = manifest.prepare(
            manifest_id,
            chain_info["chain"],
            self.wallet_name,
            address,
            amount,
        )
        if entry.status in {"broadcast", "confirmed"}:
            return entry.txid
        if entry.status == "broadcast_unknown":
            raise BitcoinTransactionStateError(
                "broadcast outcome is unknown; reconcile this manifest before retrying"
            )
        if entry.status == "rejected":
            raise BitcoinTransactionStateError(
                "this manifest was rejected by Bitcoin Core; create a new manifest "
                "after reviewing the recorded error"
            )
        if not manifest.begin_broadcast(manifest_id):
            entry = manifest.get(manifest_id)
            if entry.status in {"broadcast", "confirmed"}:
                return entry.txid
            raise BitcoinTransactionStateError(
                "another caller started this manifest; inspect its current state"
            )
        try:
            txid = self._wallet_rpc(
                "sendtoaddress",
                [address, Decimal(amount), f"sol-ai-manifest:{manifest_id}"],
            )
        except BitcoinCoreRPCError as exc:
            manifest.record_rejection(manifest_id, str(exc))
            raise
        if not isinstance(txid, str) or TXID_RE.fullmatch(txid) is None:
            raise BitcoinCoreError("sendtoaddress returned an invalid transaction ID")
        return manifest.record_broadcast(manifest_id, txid).txid

    def get_transaction(self, txid):
        if not isinstance(txid, str) or TXID_RE.fullmatch(txid) is None:
            raise ValueError("transaction ID must be 64 hexadecimal characters")
        result = self._wallet_rpc("gettransaction", [txid])
        if not isinstance(result, dict):
            raise BitcoinCoreError("gettransaction returned an invalid result")
        return result

    def reconcile_test_transaction(self, manifest, manifest_id, txid):
        if not isinstance(manifest, BitcoinTransactionManifest):
            raise TypeError("manifest must be a BitcoinTransactionManifest")
        entry = manifest.get(manifest_id)
        if entry is None:
            raise BitcoinTransactionStateError("unknown transaction manifest")
        if entry.status not in {"broadcast_unknown", "broadcast", "confirmed"}:
            raise BitcoinTransactionStateError(
                f"cannot reconcile a manifest in state {entry.status!r}"
            )
        if not isinstance(txid, str) or TXID_RE.fullmatch(txid) is None:
            raise ValueError("transaction ID must be 64 hexadecimal characters")
        if entry.txid is not None and entry.txid != txid.lower():
            raise BitcoinTransactionStateError(
                "supplied transaction ID does not match the manifest"
            )
        transaction = self.get_transaction(txid)
        returned_txid = transaction.get("txid")
        if not isinstance(returned_txid, str) or returned_txid.lower() != txid.lower():
            raise BitcoinCoreError("wallet returned a mismatched transaction ID")
        if transaction.get("comment") != f"sol-ai-manifest:{manifest_id}":
            raise BitcoinCoreError(
                "wallet transaction does not carry this manifest's comment"
            )
        details = transaction.get("details")
        if not isinstance(details, list):
            raise BitcoinCoreError("wallet transaction omitted its output details")
        matching_amount = Decimal(0)
        for detail in details:
            if (
                not isinstance(detail, dict)
                or detail.get("category") != "send"
                or detail.get("address") != entry.address
            ):
                continue
            raw_amount = detail.get("amount")
            if isinstance(raw_amount, bool):
                raise BitcoinCoreError("wallet transaction returned an invalid amount")
            try:
                amount = Decimal(str(raw_amount))
            except InvalidOperation as exc:
                raise BitcoinCoreError(
                    "wallet transaction returned an invalid amount"
                ) from exc
            if not amount.is_finite():
                raise BitcoinCoreError("wallet transaction returned an invalid amount")
            matching_amount += amount
        if matching_amount != -Decimal(entry.amount_btc):
            raise BitcoinCoreError(
                "wallet transaction does not match the manifest recipient and amount"
            )
        confirmations = transaction.get("confirmations")
        if (
            not isinstance(confirmations, int)
            or isinstance(confirmations, bool)
            or confirmations < 0
        ):
            raise BitcoinCoreError("wallet returned an invalid confirmation count")
        if entry.status == "broadcast_unknown":
            entry = manifest.record_broadcast(manifest_id, txid)
        return manifest.update_confirmations(
            manifest_id,
            entry.txid,
            confirmations,
        )
