import unittest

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


if __name__ == "__main__":
    unittest.main()
