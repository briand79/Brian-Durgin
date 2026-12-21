import json
import pathlib
import subprocess
import tempfile
import unittest

import soc2_evidence


def git(repo, args):
    completed = subprocess.run(["git", "-C", str(repo)] + args, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise AssertionError(completed.stderr)
    return completed.stdout


class Soc2EvidenceTests(unittest.TestCase):
    def make_repo(self, root):
        repo = root / "repo"
        repo.mkdir()
        git(repo, ["init", "-q"])
        git(repo, ["config", "user.name", "Test Author"])
        git(repo, ["config", "user.email", "test@example.invalid"])
        (repo / "code").mkdir()
        (repo / "code" / "crypto.py").write_text("VALUE = 1\n", encoding="utf-8")
        (repo / "README.md").write_text("readme\n", encoding="utf-8")
        git(repo, ["add", "-A"])
        git(repo, ["commit", "-q", "-m", "Add crypto code and readme"])
        (repo / "code" / "test_crypto.py").write_text("VALUE = 2\n", encoding="utf-8")
        git(repo, ["add", "-A"])
        git(repo, ["commit", "-q", "-m", "Fix test coverage"])
        return repo

    def test_criteria_table_is_complete_and_honest(self):
        ids = [item[0] for item in soc2_evidence.CRITERIA]
        self.assertEqual(len(ids), 33)
        self.assertEqual(len(set(ids)), 33)
        self.assertEqual(set(item[2] for item in soc2_evidence.CRITERIA), {"paper-draft", "gap"})
        self.assertIn("CC8.1", ids)
        self.assertIn("CC6.1", ids)
        self.assertIn("CC9.2", ids)

    def test_mapping_always_includes_change_management(self):
        commit = {"subject": "Anything", "files_changed": ["notes.txt"]}
        mapped = soc2_evidence.map_criteria(commit)
        self.assertIn("CC8.1", mapped)
        commit = {"subject": "Fix bug", "files_changed": ["code/test_x.py", "README.md"]}
        mapped = soc2_evidence.map_criteria(commit)
        for expected in ["CC8.1", "CC7.1", "CC4.1", "CC6.7", "CC2.1"]:
            self.assertIn(expected, mapped)
        self.assertEqual(len(mapped), len(set(mapped)))

    def test_generate_pack_from_real_git_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            repo = self.make_repo(root)
            test_root = root / "advanced"
            (test_root / "simulator").mkdir(parents=True)
            payload = {"status": "pass", "simulation_only": True, "cases": [{"passed": True}, {"passed": True}, {"passed": False}], "failures": [], "totals": {"passed": 2, "failed": 1}}
            (test_root / "simulator" / "results.json").write_text(json.dumps(payload), encoding="utf-8")
            output = root / "out"
            results = soc2_evidence.generate(repo, test_root, output)
            self.assertEqual(results["commits_scanned"], 2)
            self.assertEqual(results["changes_mapped"], 2)
            self.assertEqual(results["distinct_authors"], 1)
            self.assertEqual(results["criteria_total"], 33)
            self.assertEqual(results["criteria_paper_draft"] + results["criteria_gap"], 33)
            self.assertEqual(results["blank_templates"], 5)
            self.assertEqual(results["attestation_templates"], 2)
            self.assertEqual(results["templates_total"], 7)
            self.assertEqual(results["signatures_present"], 0)
            self.assertFalse(results["soc2_compliant"])
            self.assertFalse(results["soc2_certified"])
            self.assertEqual(results["test_result_files"], 1)
            self.assertEqual(results["test_results"][0]["passed_true"], 2)
            self.assertEqual(results["test_results"][0]["passed_false"], 1)
            self.assertEqual(results["test_results"][0]["passed_total_fields"], 2)
            self.assertEqual(results["test_results"][0]["failed_total_fields"], 1)
            self.assertEqual(results["distinct_author_emails"], 1)
            self.assertEqual(results["manifest_entries"], 9)
            pack = (output / "EVIDENCE_PACK.md").read_text(encoding="utf-8")
            self.assertIn("not SOC 2 compliant", pack)
            self.assertIn("quorum 7-of-11", pack)
            self.assertIn(results["manifest_chain_head"], pack)
            saved = json.loads((output / "results.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["commits_scanned"], 2)
            manifest = json.loads((output / "evidence" / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(soc2_evidence.verify_manifest(output, manifest))
            for entry in manifest["entries"]:
                self.assertNotIn(b"\r\n", (output / entry["path"]).read_bytes())
            attestations = sorted((output / "evidence" / "attestations").glob("*.md"))
            self.assertEqual(len(attestations), 2)
            for path in attestations:
                text = path.read_text(encoding="utf-8")
                self.assertIn("GAP unsigned", text)
                self.assertIn("Signatures present", text)
            for name in ["access_review", "vendor_review", "hr_record", "incident_record", "retention_record"]:
                text = (output / "evidence" / "templates" / (name + ".md")).read_text(encoding="utf-8")
                self.assertIn("GAP blank, unsigned", text)

    def test_existing_evidence_matches_manifest(self):
        here = pathlib.Path(__file__).resolve().parent
        manifest = json.loads((here / "evidence" / "manifest.json").read_text(encoding="utf-8"))
        self.assertTrue(soc2_evidence.verify_manifest(here, manifest))

    def test_manifest_detects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            repo = self.make_repo(root)
            output = root / "out"
            soc2_evidence.generate(repo, root, output)
            manifest = json.loads((output / "evidence" / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(soc2_evidence.verify_manifest(output, manifest))
            target = output / manifest["entries"][0]["path"]
            target.write_text(target.read_text(encoding="utf-8") + "tampered\n", encoding="utf-8")
            self.assertFalse(soc2_evidence.verify_manifest(output, manifest))

    def test_rerun_is_deterministic_and_excludes_own_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            repo = self.make_repo(root)
            output = root / "advanced" / "rank7"
            output.mkdir(parents=True)
            first = soc2_evidence.generate(repo, root / "advanced", output)
            second = soc2_evidence.generate(repo, root / "advanced", output)
            self.assertEqual(first["manifest_chain_head"], second["manifest_chain_head"])
            self.assertEqual(second["test_result_files"], 0)
            self.assertEqual(first["commits"], second["commits"])

    def test_missing_repository_fails_loudly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            with self.assertRaises(RuntimeError):
                soc2_evidence.read_commits(root / "missing")

    def test_source_has_no_comments_or_prints_or_markers(self):
        here = pathlib.Path(__file__).resolve().parent
        forbidden = [chr(35), chr(36), "print" + "(", "TO" + "DO", "FIX" + "ME", "Not" + "Implemented", "pass" + "\n"]
        for name in ["soc2_evidence.py", "test_soc2_evidence.py"]:
            text = (here / name).read_text(encoding="utf-8")
            for marker in forbidden:
                self.assertNotIn(marker, text, name + " contains forbidden marker " + repr(marker))
            self.assertNotIn(chr(34) * 3, text)
            self.assertNotIn(chr(39) * 3, text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
