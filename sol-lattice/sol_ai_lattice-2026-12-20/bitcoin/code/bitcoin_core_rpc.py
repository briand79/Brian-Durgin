import base64
import json
import math
import re
import secrets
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
        body = json.dumps(
            {
                "jsonrpc": "1.0",
                "id": request_id,
                "method": method,
                "params": list(params),
            },
            separators=(",", ":"),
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

    def send_test_transaction(self, address, amount_btc, *, confirm=False):
        if confirm is not True:
            raise ValueError("pass confirm=True to broadcast a Signet/testnet transaction")
        if not isinstance(address, str) or not address:
            raise ValueError("recipient address must be a non-empty string")
        amount = _amount_btc(amount_btc)
        self._require_test_chain()
        validation = self._rpc("validateaddress", [address])
        if not isinstance(validation, dict) or validation.get("isvalid") is not True:
            raise ValueError("recipient address is not valid for the configured test network")
        txid = self._wallet_rpc("sendtoaddress", [address, amount])
        if not isinstance(txid, str) or TXID_RE.fullmatch(txid) is None:
            raise BitcoinCoreError("sendtoaddress returned an invalid transaction ID")
        return txid

    def get_transaction(self, txid):
        if not isinstance(txid, str) or TXID_RE.fullmatch(txid) is None:
            raise ValueError("transaction ID must be 64 hexadecimal characters")
        result = self._wallet_rpc("gettransaction", [txid])
        if not isinstance(result, dict):
            raise BitcoinCoreError("gettransaction returned an invalid result")
        return result
