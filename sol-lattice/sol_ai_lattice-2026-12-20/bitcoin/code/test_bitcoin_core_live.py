import os
import unittest

from bitcoin_core_rpc import BitcoinCoreClient


LIVE_SIGNET_ENABLED = os.environ.get("SOL_AI_SIGNET_LIVE") == "1"
COOKIE_FILE = os.environ.get("SOL_AI_SIGNET_COOKIE")
WALLET_NAME = os.environ.get("SOL_AI_SIGNET_WALLET")


@unittest.skipUnless(
    LIVE_SIGNET_ENABLED and COOKIE_FILE and WALLET_NAME,
    "set SOL_AI_SIGNET_LIVE=1, SOL_AI_SIGNET_COOKIE, and SOL_AI_SIGNET_WALLET "
    "to opt into the live Signet smoke test",
)
class BitcoinCoreLiveSignetTests(unittest.TestCase):
    def test_connected_wallet_is_signet_and_can_generate_receive_address(self):
        client = BitcoinCoreClient(
            COOKIE_FILE,
            wallet_name=WALLET_NAME,
            expected_chain="signet",
        )
        info = client.get_blockchain_info()
        self.assertEqual(info["chain"], "signet")
        if WALLET_NAME not in client.list_wallets():
            client.load_wallet(WALLET_NAME)
        address = client.get_new_address("sol-ai-live-smoke-test")
        self.assertTrue(address)


if __name__ == "__main__":
    unittest.main()
