import unittest
import importlib
import os
import pathlib
import tempfile

import readiness_check


class TestReadiness(unittest.TestCase):
    def test_evidence_hashes(self):
        missing = [
            path for path in readiness_check.EXPECTED
            if not (readiness_check.ROOT / path).is_file()
        ]
        if missing:
            self.skipTest(
                "A151 evidence files are not staged: " + ", ".join(missing)
            )
        self.assertTrue(all(readiness_check.check().values()))

    def test_real_actions_refused(self):
        for action in readiness_check.REFUSED:
            with self.assertRaises(PermissionError):
                readiness_check.act(action)

    def test_evidence_root_override_is_supported(self):
        previous = os.environ.get("SOL_AI_A151_EVIDENCE_ROOT")
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["SOL_AI_A151_EVIDENCE_ROOT"] = tmp
            importlib.reload(readiness_check)
            self.assertEqual(readiness_check.ROOT, pathlib.Path(tmp))
            self.assertEqual(readiness_check.check(), {
                rel: False for rel, pair in readiness_check.EXPECTED.items()
            })
        if previous is None:
            os.environ.pop("SOL_AI_A151_EVIDENCE_ROOT", None)
        else:
            os.environ["SOL_AI_A151_EVIDENCE_ROOT"] = previous
        importlib.reload(readiness_check)


if __name__ == "__main__":
    unittest.main()
