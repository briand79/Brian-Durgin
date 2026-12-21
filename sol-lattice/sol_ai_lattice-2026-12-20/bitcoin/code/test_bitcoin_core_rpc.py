import base64
import io
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from urllib.error import HTTPError, URLError

from bitcoin_core_rpc import (
    BitcoinCoreClient,
    BitcoinCoreError,
    BitcoinCoreNetworkError,
    BitcoinCoreRPCError,
    BitcoinTransactionManifest,
    BitcoinTransactionManifestConflict,
    BitcoinTransactionStateError,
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
        self.failure_method = None
        self.confirmations = 0
        self.last_send = None

    def open(self, request, timeout):
        body = json.loads(request.data.decode("utf-8"), parse_float=Decimal)
        self.calls.append(
            {
                "body": body,
                "raw_body": request.data,
                "url": request.full_url,
                "authorization": request.get_header("Authorization"),
                "timeout": timeout,
            }
        )
        method = body["method"]
        if method == "sendtoaddress":
            self.last_send = body["params"]
        if method == self.failure_method:
            raise URLError("simulated lost response")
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
                result = {
                    "txid": body["params"][0],
                    "confirmations": self.confirmations,
                    "comment": self.last_send[2] if self.last_send else "",
                    "details": [
                        {
                            "category": "send",
                            "address": self.last_send[0],
                            "amount": -float(self.last_send[1]),
                        }
                    ]
                    if self.last_send
                    else [],
                }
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
        self.manifest_path = Path(self.temp_dir.name) / "transactions.sqlite"
        self.manifest = BitcoinTransactionManifest(self.manifest_path)
        self.addCleanup(self.manifest.close)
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
            self.client.send_test_transaction(
                "tb1qtestaddress",
                Decimal("0.1"),
                manifest=self.manifest,
                manifest_id="unconfirmed",
            )
        self.assertEqual(len(self.core.calls), before)

        txid = self.client.send_test_transaction(
            "tb1qtestaddress",
            Decimal("0.00000001"),
            manifest=self.manifest,
            manifest_id="test-send-1",
            confirm=True,
        )
        self.assertEqual(txid, "a" * 64)
        send_call = self.core.calls[-1]
        self.assertEqual(send_call["body"]["method"], "sendtoaddress")
        self.assertEqual(
            send_call["body"]["params"],
            [
                "tb1qtestaddress",
                Decimal("0.00000001"),
                "sol-ai-manifest:test-send-1",
            ],
        )
        self.assertIn(
            b'"params":["tb1qtestaddress",0.00000001,"sol-ai-manifest:test-send-1"]',
            send_call["raw_body"],
        )
        entry = self.manifest.get("test-send-1")
        self.assertEqual(entry.status, "broadcast")
        self.assertEqual(entry.txid, txid)

        calls_before_duplicate = len(
            [call for call in self.core.calls if call["body"]["method"] == "sendtoaddress"]
        )
        self.assertEqual(
            self.client.send_test_transaction(
                "tb1qtestaddress",
                Decimal("0.00000001"),
                manifest=self.manifest,
                manifest_id="test-send-1",
                confirm=True,
            ),
            txid,
        )
        self.assertEqual(
            len([call for call in self.core.calls if call["body"]["method"] == "sendtoaddress"]),
            calls_before_duplicate,
        )

    def test_send_refuses_invalid_addresses_and_amounts(self):
        self.client.load_wallet("SolTest")
        with self.assertRaises(ValueError):
            self.client.send_test_transaction(
                "invalid",
                "0.1",
                manifest=self.manifest,
                manifest_id="invalid-address",
                confirm=True,
            )
        for index, amount in enumerate(
            (0, "-1", "0.000000001", "21000000.00000001", float("nan"))
        ):
            with self.subTest(amount=amount), self.assertRaises((TypeError, ValueError)):
                self.client.send_test_transaction(
                    "tb1qtestaddress",
                    amount,
                    manifest=self.manifest,
                    manifest_id=f"invalid-amount-{index}",
                    confirm=True,
                )

    def test_unknown_broadcast_is_persisted_and_never_automatically_retried(self):
        self.client.load_wallet("SolTest")
        self.core.failure_method = "sendtoaddress"
        with self.assertRaises(BitcoinCoreError):
            self.client.send_test_transaction(
                "tb1qtestaddress",
                "0.1",
                manifest=self.manifest,
                manifest_id="uncertain-send",
                confirm=True,
            )
        entry = self.manifest.get("uncertain-send")
        self.assertEqual(entry.status, "broadcast_unknown")

        self.core.last_send[1] = "0.2"
        with self.assertRaises(BitcoinCoreError):
            self.client.reconcile_test_transaction(
                self.manifest,
                "uncertain-send",
                "a" * 64,
            )
        self.assertEqual(self.manifest.get("uncertain-send").status, "broadcast_unknown")

        self.core.last_send[1] = "0.1"
        send_count = len(
            [call for call in self.core.calls if call["body"]["method"] == "sendtoaddress"]
        )
        self.core.failure_method = None
        with self.assertRaises(BitcoinTransactionStateError):
            self.client.send_test_transaction(
                "tb1qtestaddress",
                "0.1",
                manifest=self.manifest,
                manifest_id="uncertain-send",
                confirm=True,
            )
        self.assertEqual(
            len([call for call in self.core.calls if call["body"]["method"] == "sendtoaddress"]),
            send_count,
        )

        reconciled = self.client.reconcile_test_transaction(
            self.manifest,
            "uncertain-send",
            "a" * 64,
        )
        self.assertEqual(reconciled.status, "broadcast")
        self.assertEqual(reconciled.txid, "a" * 64)

    def test_core_rpc_rejection_is_persisted_and_not_retried(self):
        self.client.load_wallet("SolTest")
        self.core.error = ("sendtoaddress", -6, "Insufficient funds")
        with self.assertRaises(BitcoinCoreRPCError):
            self.client.send_test_transaction(
                "tb1qtestaddress",
                "0.1",
                manifest=self.manifest,
                manifest_id="rejected-send",
                confirm=True,
            )
        entry = self.manifest.get("rejected-send")
        self.assertEqual(entry.status, "rejected")
        self.assertIn("Insufficient funds", entry.last_error)

        self.core.error = None
        with self.assertRaises(BitcoinTransactionStateError):
            self.client.send_test_transaction(
                "tb1qtestaddress",
                "0.1",
                manifest=self.manifest,
                manifest_id="rejected-send",
                confirm=True,
            )

    def test_transaction_lookup_validates_txid(self):
        self.client.load_wallet("SolTest")
        txid = "b" * 64
        self.assertEqual(self.client.get_transaction(txid)["txid"], txid)
        with self.assertRaises(ValueError):
            self.client.get_transaction("not-a-txid")

    def test_manifest_is_persistent_and_rejects_reused_ids_with_changed_details(self):
        entry = self.manifest.prepare(
            "persistent-manifest",
            "signet",
            "SolTest",
            "tb1qtestaddress",
            Decimal("0.00001000"),
        )
        self.assertEqual(entry.status, "prepared")
        self.manifest.close()

        reopened = BitcoinTransactionManifest(self.manifest_path)
        self.addCleanup(reopened.close)
        persisted = reopened.get("persistent-manifest")
        self.assertEqual(persisted, entry)
        with self.assertRaises(BitcoinTransactionManifestConflict):
            reopened.prepare(
                "persistent-manifest",
                "signet",
                "SolTest",
                "tb1qotheraddress",
                Decimal("0.00001000"),
            )

    def test_manifest_confirmation_state_can_follow_a_reorg(self):
        self.manifest.prepare(
            "confirmation-manifest",
            "signet",
            "SolTest",
            "tb1qtestaddress",
            Decimal("0.00001000"),
        )
        self.assertTrue(self.manifest.begin_broadcast("confirmation-manifest"))
        self.manifest.record_broadcast("confirmation-manifest", "c" * 64)
        confirmed = self.manifest.update_confirmations(
            "confirmation-manifest",
            "c" * 64,
            1,
        )
        self.assertEqual(confirmed.status, "confirmed")
        reorged = self.manifest.update_confirmations(
            "confirmation-manifest",
            "c" * 64,
            0,
        )
        self.assertEqual(reorged.status, "broadcast")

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
