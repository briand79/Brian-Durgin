import base64
import io
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError

from bitcoin_core_rpc import (
    BitcoinCoreClient,
    BitcoinCoreError,
    BitcoinCoreNetworkError,
    BitcoinCoreRPCError,
)


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


class FakeBitcoinCore:
    def __init__(self, chain="signet"):
        self.chain = chain
        self.calls = []
        self.error = None

    def open(self, request, timeout):
        body = json.loads(request.data.decode("utf-8"))
        self.calls.append(
            {
                "body": body,
                "url": request.full_url,
                "authorization": request.get_header("Authorization"),
                "timeout": timeout,
            }
        )
        method = body["method"]
        if self.error is not None and method == self.error[0]:
            error = {"code": self.error[1], "message": self.error[2]}
            result = None
        else:
            error = None
            results = {
                "getblockchaininfo": {"chain": self.chain, "blocks": 100},
                "listwallets": ["SolTest"],
                "getnewaddress": "tb1qtestaddress",
                "getbalances": {"mine": {"trusted": 1.25, "untrusted_pending": 0.0}},
                "sendtoaddress": "a" * 64,
                "walletpassphrase": None,
                "walletlock": None,
            }
            if method in {"createwallet", "loadwallet"}:
                result = {"name": body["params"][0], "warning": ""}
            elif method == "validateaddress":
                result = {"isvalid": body["params"][0] != "invalid"}
            elif method == "gettransaction":
                result = {"txid": body["params"][0], "confirmations": 0}
            else:
                result = results.get(method)
        response_body = json.dumps(
            {"result": result, "error": error, "id": body["id"]}
        ).encode("utf-8")
        return FakeResponse(response_body)


class BitcoinCoreClientTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.cookie_path = Path(self.temp_dir.name) / ".cookie"
        self.cookie_path.write_text("__cookie__:local-test-secret", encoding="utf-8")
        self.core = FakeBitcoinCore()
        self.client = BitcoinCoreClient(
            self.cookie_path,
            opener=self.core.open,
        )

    def test_default_is_loopback_signet_and_uses_cookie_auth(self):
        info = self.client.get_blockchain_info()
        self.assertEqual(info["chain"], "signet")
        call = self.core.calls[0]
        self.assertEqual(call["url"], "http://127.0.0.1:38332")
        self.assertEqual(
            call["authorization"],
            "Basic " + base64.b64encode(b"__cookie__:local-test-secret").decode(),
        )

    def test_remote_or_non_http_rpc_urls_are_rejected(self):
        for url in (
            "https://127.0.0.1:38332/",
            "http://example.com:38332/",
            "http://user:pass@127.0.0.1:38332/",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                BitcoinCoreClient(self.cookie_path, rpc_url=url)

    def test_mainnet_node_is_refused_before_wallet_rpc(self):
        self.core.chain = "main"
        self.client.wallet_name = "SolTest"
        with self.assertRaises(BitcoinCoreNetworkError):
            self.client.get_new_address()
        self.assertEqual([call["body"]["method"] for call in self.core.calls],
                         ["getblockchaininfo"])

    def test_wallet_creation_and_address_generation_use_core_wallet(self):
        result = self.client.create_wallet("SolTest", "test-only passphrase")
        self.assertEqual(result["name"], "SolTest")
        create_call = self.core.calls[1]["body"]
        self.assertEqual(create_call["method"], "createwallet")
        self.assertEqual(create_call["params"][:4],
                         ["SolTest", False, False, "test-only passphrase"])
        self.assertTrue(create_call["params"][4])
        self.assertTrue(create_call["params"][5])

        address = self.client.get_new_address("faucet")
        self.assertEqual(address, "tb1qtestaddress")
        address_call = self.core.calls[-1]
        self.assertEqual(address_call["url"], "http://127.0.0.1:38332/wallet/SolTest")
        self.assertEqual(address_call["body"]["params"], ["faucet", "bech32"])

    def test_wallet_rpc_requires_create_or_load(self):
        with self.assertRaises(BitcoinCoreError):
            self.client.get_balances()
        self.assertEqual(self.core.calls, [])

    def test_balances_and_unlock_lock_calls(self):
        self.client.load_wallet("SolTest")
        balances = self.client.get_balances()
        self.assertEqual(balances["mine"]["trusted"], Decimal("1.25"))
        self.client.unlock_wallet("test-only passphrase", timeout_seconds=30)
        self.client.lock_wallet()
        wallet_methods = [
            call["body"]["method"]
            for call in self.core.calls
            if "/wallet/" in call["url"]
        ]
        self.assertEqual(wallet_methods, ["getbalances", "walletpassphrase", "walletlock"])

    def test_sending_requires_explicit_confirmation_and_satoshis(self):
        self.client.load_wallet("SolTest")
        before = len(self.core.calls)
        with self.assertRaises(ValueError):
            self.client.send_test_transaction("tb1qtestaddress", Decimal("0.1"))
        self.assertEqual(len(self.core.calls), before)

        txid = self.client.send_test_transaction(
            "tb1qtestaddress",
            Decimal("0.00000001"),
            confirm=True,
        )
        self.assertEqual(txid, "a" * 64)
        send_call = self.core.calls[-1]
        self.assertEqual(send_call["body"]["method"], "sendtoaddress")
        self.assertEqual(send_call["body"]["params"],
                         ["tb1qtestaddress", "0.00000001"])

    def test_send_refuses_invalid_addresses_and_amounts(self):
        self.client.load_wallet("SolTest")
        with self.assertRaises(ValueError):
            self.client.send_test_transaction("invalid", "0.1", confirm=True)
        for amount in (0, "-1", "0.000000001", "21000000.00000001", float("nan")):
            with self.subTest(amount=amount), self.assertRaises((TypeError, ValueError)):
                self.client.send_test_transaction(
                    "tb1qtestaddress",
                    amount,
                    confirm=True,
                )

    def test_transaction_lookup_validates_txid(self):
        self.client.load_wallet("SolTest")
        txid = "b" * 64
        self.assertEqual(self.client.get_transaction(txid)["txid"], txid)
        with self.assertRaises(ValueError):
            self.client.get_transaction("not-a-txid")

    def test_core_rpc_errors_are_not_silenced(self):
        self.core.error = ("getblockchaininfo", -28, "Loading block index")
        with self.assertRaises(BitcoinCoreRPCError) as error:
            self.client.get_blockchain_info()
        self.assertEqual(error.exception.code, -28)

    def test_rpc_errors_in_http_error_responses_are_preserved(self):
        def http_error_opener(request, timeout):
            body = json.loads(request.data.decode("utf-8"))
            response_body = json.dumps(
                {
                    "result": None,
                    "error": {"code": -28, "message": "Loading block index"},
                    "id": body["id"],
                }
            ).encode("utf-8")
            raise HTTPError(
                request.full_url,
                500,
                "Internal Server Error",
                {},
                io.BytesIO(response_body),
            )

        client = BitcoinCoreClient(self.cookie_path, opener=http_error_opener)
        with self.assertRaises(BitcoinCoreRPCError) as error:
            client.get_blockchain_info()
        self.assertEqual(error.exception.code, -28)

    def test_testnet_chain_can_be_selected_explicitly(self):
        self.core.chain = "test"
        client = BitcoinCoreClient(
            self.cookie_path,
            expected_chain="test",
            opener=self.core.open,
        )
        self.assertEqual(client.get_blockchain_info()["chain"], "test")
        self.assertEqual(client.rpc_url, "http://127.0.0.1:18332")

        self.core.chain = "testnet4"
        testnet4_client = BitcoinCoreClient(
            self.cookie_path,
            expected_chain="testnet4",
            opener=self.core.open,
        )
        self.assertEqual(testnet4_client.get_blockchain_info()["chain"], "testnet4")
        self.assertEqual(testnet4_client.rpc_url, "http://127.0.0.1:48332")


if __name__ == "__main__":
    unittest.main()
