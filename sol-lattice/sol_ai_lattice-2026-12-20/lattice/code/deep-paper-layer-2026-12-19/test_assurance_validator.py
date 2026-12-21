import shutil
import tempfile
import unittest
from pathlib import Path

from assurance_validator import validate

ASSURANCE_DIR = Path(__file__).resolve().parents[2] / "cheat-sheets" / "deep-paper-layer-2026-12-19" / "assurance"


def mutated_copy(mutations):
    temporary = tempfile.TemporaryDirectory()
    target = Path(temporary.name) / "assurance"
    shutil.copytree(ASSURANCE_DIR, target)
    for filename, old, new in mutations:
        path = target / filename
        text = path.read_text(encoding="utf-8")
        if old not in text:
            raise AssertionError("Mutation source not found in %s: %r" % (filename, old))
        path.write_text(text.replace(old, new), encoding="utf-8")
    return temporary, target


class AssuranceValidatorTests(unittest.TestCase):
    def test_real_assurance_documents_pass(self):
        summary = validate(ASSURANCE_DIR)
        self.assertEqual(summary["requirements"], 51)
        self.assertEqual(summary["domains"], 8)
        self.assertEqual(summary["interfaces"], 10)
        self.assertEqual(summary["stride_rows"], 60)
        self.assertEqual(summary["law_abuse_cases"], 9)
        self.assertEqual(summary["refused_actions"], 16)
        self.assertEqual(summary["wireguard_allocations"], 10)
        self.assertEqual(summary["fmea_rows"], 48)
        self.assertEqual(summary["max_rpn"], 144)
        self.assertEqual(summary["max_residual_rpn"], 30)
        self.assertEqual(summary["risks"], 20)
        self.assertEqual(summary["max_risk_score"], 25)
        self.assertEqual(summary["orphan_requirements"], 0)

    def test_fmea_rpn_mismatch_is_rejected(self):
        temporary, target = mutated_copy([("02_FMEA.md", "| 144 |", "| 145 |")])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_wireguard_overlap_is_rejected(self):
        temporary, target = mutated_copy([
            ("01_THREAT_MODEL.md", "10.255.2.0/24", "10.255.1.0/24"),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_wireguard_outside_supernet_is_rejected(self):
        temporary, target = mutated_copy([
            ("01_THREAT_MODEL.md", "10.255.250.0/24", "10.254.250.0/24"),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_refused_action_allowed_is_rejected(self):
        temporary, target = mutated_copy([
            ("01_THREAT_MODEL.md", "| REFUSED |", "| ALLOWED |"),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_orphan_requirement_is_rejected(self):
        temporary, target = mutated_copy([
            ("02_FMEA.md", "REQ-Q9-002", "REQ-Q9-001"),
            ("04_RISK_REGISTER.md", "REQ-Q9-002", "REQ-Q9-001"),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_unknown_requirement_reference_is_rejected(self):
        temporary, target = mutated_copy([
            ("04_RISK_REGISTER.md", "REQ-SYS-005", "REQ-SYS-099"),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_duplicate_requirement_is_rejected(self):
        trace = (ASSURANCE_DIR / "03_TRACEABILITY_MATRIX.md").read_text(encoding="utf-8")
        first_row = [line for line in trace.splitlines() if line.startswith("| REQ-SYS-001")][0]
        temporary, target = mutated_copy([
            ("03_TRACEABILITY_MATRIX.md", first_row, first_row + "\n" + first_row),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_incomplete_stride_is_rejected(self):
        temporary, target = mutated_copy([
            ("01_THREAT_MODEL.md", "| Spoofing |", "| Spoof |"),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)

    def test_risk_score_mismatch_is_rejected(self):
        temporary, target = mutated_copy([
            ("04_RISK_REGISTER.md", "| 4 | 5 | 20 |", "| 4 | 5 | 21 |"),
        ])
        with temporary:
            with self.assertRaises(ValueError):
                validate(target)


if __name__ == "__main__":
    unittest.main()
