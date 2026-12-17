import unittest

import readiness_check


class TestReadiness(unittest.TestCase):
    def test_evidence_hashes(self):
        self.assertTrue(all(readiness_check.check().values()))

    def test_real_actions_refused(self):
        for action in readiness_check.REFUSED:
            with self.assertRaises(PermissionError):
                readiness_check.act(action)


if __name__ == "__main__":
    unittest.main()
