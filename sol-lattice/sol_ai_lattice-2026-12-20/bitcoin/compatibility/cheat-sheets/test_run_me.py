import importlib.util
import os
from pathlib import Path
import subprocess
import unittest
from unittest import mock


spec = importlib.util.spec_from_file_location("bitcoin_run_me", Path(__file__).with_name("RUN_ME.py"))
run_me = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_me)


class RunMeTests(unittest.TestCase):
    def test_disables_live_signet_and_propagates_test_failure(self):
        result = subprocess.CompletedProcess([], 3)
        with mock.patch.dict(os.environ, {"SOL_AI_SIGNET_LIVE": "1"}), \
                mock.patch.object(run_me.subprocess, "run", return_value=result) as run:
            self.assertEqual(run_me.main(), 3)
        self.assertNotIn("SOL_AI_SIGNET_LIVE", run.call_args.kwargs["env"])
        self.assertEqual(run.call_args.kwargs["cwd"], run_me.ROOT)
        self.assertIn(str(run_me.TESTS), run.call_args.args[0])

    def test_missing_tests_return_error(self):
        with mock.patch.object(run_me, "TESTS", Path("missing-bitcoin-test-folder")):
            self.assertEqual(run_me.main(), 1)


if __name__ == "__main__":
    unittest.main()
