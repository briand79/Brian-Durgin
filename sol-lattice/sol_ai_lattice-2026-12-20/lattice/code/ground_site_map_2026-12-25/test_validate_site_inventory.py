import copy
import json
import unittest
from contextlib import redirect_stdout
from io import StringIO

from validate_site_inventory import DOMAIN_NAMES, TEMPLATE, audit_inventory, main


class GroundSiteInventoryTests(unittest.TestCase):
    def setUp(self):
        self.template = json.loads(TEMPLATE.read_text(encoding="utf-8"))

    def test_blank_template_is_valid_but_incomplete(self):
        report = audit_inventory(self.template)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["mapping_status"], "incomplete")
        self.assertFalse(report["complete_for_review"])
        self.assertFalse(report["deployment_ready"])
        self.assertEqual(report["domain_counts"], {
            "unknown": len(DOMAIN_NAMES),
            "planned": 0,
            "observed": 0,
        })

    def test_complete_evidence_is_only_complete_for_review(self):
        data = copy.deepcopy(self.template)
        data["site_alias"] = "authorized-lab"
        data["authorization"] = {
            "confirmed": True,
            "evidence_ref": "approval-record-1",
        }
        for domain in DOMAIN_NAMES:
            data["domains"][domain] = {
                "status": "observed",
                "evidence_refs": ["evidence-" + domain],
            }
        report = audit_inventory(data)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["mapping_status"], "complete_for_review")
        self.assertTrue(report["complete_for_review"])
        self.assertFalse(report["deployment_ready"])
        self.assertFalse(report["live_configuration_applied"])

    def test_observed_domain_requires_evidence(self):
        data = copy.deepcopy(self.template)
        data["domains"]["wifi"]["status"] = "observed"
        report = audit_inventory(data)
        self.assertIn(
            "domains.wifi needs evidence_refs when status is not unknown",
            report["errors"],
        )
        self.assertEqual(report["mapping_status"], "invalid")

    def test_unknown_fields_are_rejected(self):
        data = copy.deepcopy(self.template)
        data["credentials"] = "must not be included"
        report = audit_inventory(data)
        self.assertIn(
            "inventory contains unsupported field credentials", report["errors"]
        )

    def test_malformed_status_type_is_reported(self):
        data = copy.deepcopy(self.template)
        data["domains"]["wifi"]["status"] = []
        report = audit_inventory(data)
        self.assertIn(
            "domains.wifi.status must be unknown, planned, or observed",
            report["errors"],
        )

    def test_live_configuration_cannot_be_marked_applied(self):
        data = copy.deepcopy(self.template)
        data["live_configuration_applied"] = True
        report = audit_inventory(data)
        self.assertIn(
            "this offline inventory validator cannot record or approve live changes",
            report["errors"],
        )

    def test_confirmed_approval_requires_evidence_reference(self):
        data = copy.deepcopy(self.template)
        data["authorization"]["confirmed"] = True
        report = audit_inventory(data)
        self.assertIn(
            "confirmed authorization requires an evidence_ref", report["errors"]
        )

    def test_cli_reports_blank_template_without_network_actions(self):
        captured = StringIO()
        with redirect_stdout(captured):
            result = main(["--input", str(TEMPLATE)])
        self.assertEqual(result, 0)
        report = json.loads(captured.getvalue())
        self.assertEqual(report["mapping_status"], "incomplete")
        self.assertFalse(report["deployment_ready"])
        self.assertFalse(report["live_configuration_applied"])


if __name__ == "__main__":
    unittest.main()
