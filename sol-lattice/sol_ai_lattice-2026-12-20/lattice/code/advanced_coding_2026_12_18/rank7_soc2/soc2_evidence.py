import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

H = chr(35)
ZERO_HASH = "0" * 64
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11

CRITERIA = [
    ("CC1.1", "Integrity and ethical values", "gap", "No signed code of conduct on file", "Signed conduct and ethics evidence"),
    ("CC1.2", "Board oversight", "gap", "No board or oversight body evidence", "Oversight minutes and independence records"),
    ("CC1.3", "Structure, authority and responsibility", "gap", "No organisation chart or authority matrix on file", "Approved structure and authority records"),
    ("CC1.4", "Competence and human resources", "gap", "Blank HR template only", "Hiring, training and competence records"),
    ("CC1.5", "Accountability for control duties", "gap", "No signed accountability assignments", "Signed role accountability records"),
    ("CC2.1", "Quality of control information", "paper-draft", "This evidence pack and hash-chained manifest", "Operating evidence over an audit period"),
    ("CC2.2", "Internal communication", "paper-draft", "Change log and attestation templates", "Records that communications occurred and were received"),
    ("CC2.3", "External communication", "gap", "No external communication records", "Customer and regulator communication records"),
    ("CC3.1", "Specified objectives", "paper-draft", "Criteria mapping states paper objectives", "Management-approved objectives"),
    ("CC3.2", "Risk identification and analysis", "gap", "No live risk register on file", "Maintained risk register with owners and dates"),
    ("CC3.3", "Fraud risk assessment", "gap", "No fraud risk assessment on file", "Documented fraud risk assessment"),
    ("CC3.4", "Assessing change in risk", "paper-draft", "Git change log mapped per commit", "Risk review records tied to each change"),
    ("CC4.1", "Monitoring activities", "paper-draft", "Test result summaries and manifest verification", "Ongoing monitoring over an audit period"),
    ("CC4.2", "Evaluating and communicating deficiencies", "gap", "No deficiency log or escalation records", "Deficiency evaluations and escalation records"),
    ("CC5.1", "Selecting control activities", "paper-draft", "Ruling recorded: quorum 7-of-11 plus passing tests", "Evidence the control operated for each change"),
    ("CC5.2", "Technology general controls", "paper-draft", "Hash chain and repository history controls described", "Live system configuration and operation evidence"),
    ("CC5.3", "Policies and procedures deployment", "gap", "Draft templates only, none approved or deployed", "Approved policies with deployment evidence"),
    ("CC6.1", "Logical access security", "gap", "Blank access review template only", "Live identity and access configuration evidence"),
    ("CC6.2", "User registration and authorisation", "gap", "No account provisioning records", "Provisioning approvals and account records"),
    ("CC6.3", "Access removal and modification", "gap", "No deprovisioning records", "Access change and removal records"),
    ("CC6.4", "Physical access restriction", "gap", "No facility access evidence", "Physical access logs and reviews"),
    ("CC6.5", "Protection on discontinuation", "gap", "No asset disposal or data destruction records", "Disposal and destruction certificates"),
    ("CC6.6", "Boundary protection", "gap", "No live network boundary evidence", "Firewall and boundary configuration evidence"),
    ("CC6.7", "Transmission and movement protection", "paper-draft", "Cryptographic design in repository code", "Live transmission configuration and key evidence"),
    ("CC6.8", "Malware prevention and detection", "gap", "No endpoint or malware tooling evidence", "Tooling configuration and alert records"),
    ("CC7.1", "Configuration and vulnerability management", "paper-draft", "Test result files summarised with hashes", "Vulnerability scans and remediation records"),
    ("CC7.2", "Anomaly detection and monitoring", "paper-draft", "Simulation test summaries only", "Live monitoring alerts and triage records"),
    ("CC7.3", "Incident evaluation", "gap", "Blank incident template only", "Evaluated incident records"),
    ("CC7.4", "Incident response", "gap", "Blank incident template only", "Response records with timelines"),
    ("CC7.5", "Incident recovery", "gap", "No recovery or restore test records", "Recovery plans and restore test evidence"),
    ("CC8.1", "Change management", "paper-draft", "Every commit mapped with a quorum and test attestation template", "Signed 7-of-11 quorum and linked passing tests per change"),
    ("CC9.1", "Vendor and business partner risk", "gap", "Blank vendor template only", "Vendor risk assessments"),
    ("CC9.2", "Vendor assessment and monitoring", "gap", "No vendor reviews on file", "Vendor monitoring records and reports"),
]

TEMPLATES = {
    "access_review": (
        "Access Review Template",
        ["Reviewer name", "Reviewer role", "Review date", "Period covered", "Systems in scope", "Reviewer signature", "Signature date"],
        ["Account", "Person", "Role", "Access level", "Last used", "Decision keep or remove", "Reviewer initials"],
    ),
    "vendor_review": (
        "Vendor Review Template",
        ["Vendor name", "Service provided", "Data shared", "Contract reference", "Reviewer name", "Review date", "Reviewer signature"],
        ["Check", "Evidence seen", "Result", "Gap", "Owner", "Due date"],
    ),
    "hr_record": (
        "Human Resources Record Template",
        ["Person name", "Role", "Start date", "Manager", "Background check reference", "Training completed", "Conduct acknowledgement signature"],
        ["Record", "Date", "Evidence reference", "Verified by", "Gap"],
    ),
    "incident_record": (
        "Incident Record Template",
        ["Incident identifier", "Detected at", "Detected by", "Severity", "Systems affected", "Incident lead", "Lead signature"],
        ["Time", "Action taken", "Taken by", "Evidence reference", "Result"],
    ),
    "retention_record": (
        "Retention and Disposal Record Template",
        ["Record set", "Owner", "Retention period", "Legal basis", "Storage location", "Disposal method", "Approver signature"],
        ["Item", "Created", "Retain until", "Disposed at", "Disposal evidence", "Verified by"],
    ),
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def heading(level, text):
    return H * level + " " + text


def cell(value):
    return str(value).replace("|", "/").replace("\n", " ").strip()


def md_table(headers, rows):
    lines = ["| " + " | ".join(cell(item) for item in headers) + " |"]
    lines.append("| " + " | ".join("---" for item in headers) + " |")
    for row in rows:
        lines.append("| " + " | ".join(cell(item) for item in row) + " |")
    return lines


def write_text(path, text):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text.rstrip() + "\n")
    return path


def run_git(repo, args):
    command = ["git", "-C", str(repo)] + list(args)
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise RuntimeError("git command failed: " + " ".join(command) + " :: " + completed.stderr.strip())
    return completed.stdout


def commit_files(repo, commit_hash):
    output = run_git(repo, ["diff-tree", "--root", "--no-commit-id", "--name-only", "-r", commit_hash])
    return sorted(line.strip() for line in output.splitlines() if line.strip())


def read_commits(repo):
    repo = pathlib.Path(repo)
    if not (repo / ".git").exists():
        raise RuntimeError("repository has no .git directory: " + str(repo))
    record_sep = chr(30)
    field_sep = chr(31)
    fmt = field_sep.join(["%H", "%ad", "%an", "%ae", "%s"]) + record_sep
    output = run_git(repo, ["log", "--reverse", "--date=iso-strict", "--pretty=format:" + fmt])
    commits = []
    for record in output.split(record_sep):
        record = record.strip("\n")
        if not record.strip():
            continue
        parts = record.split(field_sep)
        if len(parts) != 5:
            raise RuntimeError("unparsable git log record: " + record)
        commit_hash, date, author, email, subject = [part.strip() for part in parts]
        files = commit_files(repo, commit_hash)
        commit = {
            "hash": commit_hash,
            "short_hash": commit_hash[:12],
            "date": date,
            "author": author,
            "email": email,
            "subject": subject,
            "files_changed": files,
            "file_count": len(files),
        }
        commit["criteria"] = map_criteria(commit)
        commits.append(commit)
    return commits


def map_criteria(commit):
    criteria = ["CC8.1", "CC3.4"]
    subject = commit["subject"].lower()
    paths = " ".join(commit["files_changed"]).lower()
    if any(word in subject for word in ["fix", "audit", "negative", "test", "proof", "fuzz"]):
        criteria.extend(["CC7.1", "CC4.1"])
    if any(word in paths for word in ["test", "proof", "simulator", "results.json"]):
        criteria.extend(["CC7.1", "CC4.1"])
    if any(word in paths for word in ["crypto", "lattice", "q9", "code/"]):
        criteria.extend(["CC6.7", "CC5.2"])
    if any(word in paths for word in ["readme", "cheat-sheet", ".md"]):
        criteria.extend(["CC2.1", "CC2.2"])
    if any(word in subject for word in ["rename", "move", "layout", "folder"]):
        criteria.append("CC5.3")
    ordered = []
    for item in criteria:
        if item not in ordered:
            ordered.append(item)
    return ordered


def walk_counts(node, counts):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "passed" and isinstance(value, bool):
                counts["passed_true" if value else "passed_false"] += 1
            elif key == "status" and isinstance(value, str):
                lowered = value.lower()
                if lowered == "pass":
                    counts["status_pass"] += 1
                elif lowered == "fail":
                    counts["status_fail"] += 1
            elif key == "failures" and isinstance(value, list):
                counts["failures_listed"] += len(value)
            walk_counts(value, counts)
    elif isinstance(node, list):
        for item in node:
            walk_counts(item, counts)


def summarise_test_file(path, root):
    path = pathlib.Path(path)
    root = pathlib.Path(root)
    try:
        relative = path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        relative = path.name
    counts = {
        "passed_true": 0,
        "passed_false": 0,
        "passed_total_fields": 0,
        "failed_total_fields": 0,
        "status_pass": 0,
        "status_fail": 0,
        "failures_listed": 0,
    }
    summary = {
        "path": relative,
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "parse_error": "",
        "top_status": "",
        "simulation_only": None,
    }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        summary["parse_error"] = str(error)
        summary.update(counts)
        return summary
    walk_counts(data, counts)
    summary.update(counts)
    if isinstance(data, dict):
        if isinstance(data.get("status"), str):
            summary["top_status"] = data["status"]
        if isinstance(data.get("simulation_only"), bool):
            summary["simulation_only"] = data["simulation_only"]
        totals = data.get("totals")
        if isinstance(totals, dict):
            summary["totals"] = {key: totals[key] for key in sorted(totals) if isinstance(totals[key], (int, float, str, bool))}
            if isinstance(totals.get("passed"), int):
                summary["passed_total_fields"] = totals["passed"]
            if isinstance(totals.get("failed"), int):
                summary["failed_total_fields"] = totals["failed"]
    return summary


def find_test_results(test_root, output):
    test_root = pathlib.Path(test_root)
    output = pathlib.Path(output).resolve()
    found = []
    if not test_root.exists():
        return found
    for path in sorted(test_root.rglob("results.json")):
        resolved = path.resolve()
        if output == resolved or output in resolved.parents:
            continue
        if "__pycache__" in path.parts:
            continue
        found.append(summarise_test_file(path, test_root))
    return found


def criteria_rows():
    return [[item[0], item[1], item[2], item[3], item[4]] for item in CRITERIA]


def render_criteria():
    lines = [heading(1, "SOC 2 Criteria Mapping"), ""]
    lines.append("Status meanings: paper-draft means a draft artifact exists in this pack and nothing more. Gap means no operating evidence exists. Neither status means compliant, audited, or certified.")
    lines.append("")
    lines.extend(md_table(["Criterion", "Name", "Status", "Basis in this pack", "Evidence still missing"], criteria_rows()))
    return "\n".join(lines)


def render_change_log(commits):
    lines = [heading(1, "Change Log Mapped To SOC 2 Criteria"), ""]
    lines.append("Source: git history of the Brian-Durgin repository, read only. Every change maps to CC8.1 change management. Extra criteria are mapped by the deterministic rules in soc2_evidence.py from subject and file paths.")
    lines.append("")
    rows = []
    for commit in commits:
        rows.append([
            commit["short_hash"],
            commit["date"],
            commit["author"],
            commit["subject"],
            commit["file_count"],
            ", ".join(commit["criteria"]),
        ])
    lines.extend(md_table(["Commit", "Date", "Author", "Subject", "Files changed", "Criteria"], rows))
    lines.append("")
    lines.append(heading(2, "Files changed per commit"))
    for commit in commits:
        lines.append("")
        lines.append(heading(3, commit["short_hash"] + " " + commit["subject"]))
        if commit["files_changed"]:
            for name in commit["files_changed"]:
                lines.append("- " + name)
        else:
            lines.append("- No files recorded by git diff-tree for this commit.")
    return "\n".join(lines)


def render_attestation(commit, test_results):
    lines = [heading(1, "Quorum And Test Attestation"), ""]
    lines.append("Paper template only. Blank signatures are a gap: this change has no signed quorum evidence and no test run linked to this exact commit in this pack.")
    lines.append("")
    rows = [
        ["Commit", commit["hash"]],
        ["Date", commit["date"]],
        ["Author", commit["author"] + " <" + commit["email"] + ">"],
        ["Subject", commit["subject"]],
        ["Files changed", commit["file_count"]],
        ["Criteria mapped", ", ".join(commit["criteria"])],
        ["Ruling", "No change without quorum 7-of-11 and passing tests"],
        ["Quorum required", str(QUORUM_REQUIRED) + " of " + str(QUORUM_TOTAL)],
        ["Signatures present", "0"],
        ["Status", "GAP unsigned"],
    ]
    lines.extend(md_table(["Field", "Value"], rows))
    lines.append("")
    lines.append(heading(2, "Quorum signers"))
    signer_rows = [[str(index), "", "", "", ""] for index in range(1, QUORUM_TOTAL + 1)]
    lines.extend(md_table(["Seat", "Signer name", "Decision approve or reject", "Signature", "Date"], signer_rows))
    lines.append("")
    lines.append(heading(2, "Passing test evidence for this exact commit"))
    lines.append("")
    lines.append("Link the test run for this exact commit here. Repository-wide test result files found by the automation are listed in the evidence pack, but they are not claimed as linked to this commit.")
    lines.append("")
    test_rows = [["Test command", ""], ["Test run date", ""], ["Commit tested", ""], ["Result pass or fail", ""], ["Evidence file and hash", ""], ["Tester signature", ""]]
    lines.extend(md_table(["Field", "Value"], test_rows))
    lines.append("")
    lines.append("Test result files known to the automation at generation time: " + str(len(test_results)) + ".")
    return "\n".join(lines)


def render_template(title, fields, columns):
    lines = [heading(1, title), ""]
    lines.append("Blank paper template only. A blank template is a gap, not evidence that the activity happened.")
    lines.append("")
    lines.extend(md_table(["Field", "Value"], [[field, ""] for field in fields]))
    lines.append("")
    lines.append(heading(2, "Entries"))
    lines.append("")
    lines.extend(md_table(columns, [["" for column in columns] for index in range(5)]))
    lines.append("")
    lines.append("Status: GAP blank, unsigned.")
    return "\n".join(lines)


def build_manifest(output, files):
    output = pathlib.Path(output)
    entries = []
    previous = ZERO_HASH
    for path in sorted(files, key=lambda item: pathlib.Path(item).resolve().relative_to(output.resolve()).as_posix()):
        relative = pathlib.Path(path).resolve().relative_to(output.resolve()).as_posix()
        file_hash = sha256_file(path)
        entry_hash = sha256_bytes((previous + "|" + relative + "|" + file_hash).encode("utf-8"))
        entries.append({
            "path": relative,
            "bytes": pathlib.Path(path).stat().st_size,
            "sha256": file_hash,
            "previous_hash": previous,
            "entry_hash": entry_hash,
        })
        previous = entry_hash
    return {
        "algorithm": "sha256 hash chain: entry_hash = sha256(previous_hash + path + file sha256)",
        "genesis_previous_hash": ZERO_HASH,
        "entry_count": len(entries),
        "chain_head": previous,
        "entries": entries,
    }


def verify_manifest(output, manifest):
    output = pathlib.Path(output)
    previous = ZERO_HASH
    entries = manifest.get("entries", [])
    for entry in entries:
        path = output / entry["path"]
        if not path.is_file():
            return False
        if entry.get("previous_hash") != previous:
            return False
        file_hash = sha256_file(path)
        if file_hash != entry.get("sha256"):
            return False
        expected = sha256_bytes((previous + "|" + entry["path"] + "|" + file_hash).encode("utf-8"))
        if expected != entry.get("entry_hash"):
            return False
        previous = expected
    return previous == manifest.get("chain_head") and len(entries) == manifest.get("entry_count")


def render_pack(commits, test_results, manifest, results):
    lines = [heading(1, "Plane Omega Prime SOC 2 Evidence Pack"), ""]
    lines.append("PAPER ONLY. Plane Omega Prime is not SOC 2 compliant, has had no SOC 2 audit, and holds no SOC 2 certification. Nothing in this pack may be used to self-declare compliance. An independent CPA audit, live services, signed records, and operating evidence over an audit period are all still missing.")
    lines.append("")
    lines.append("Change control ruling recorded: no change without quorum 7-of-11 and passing tests. The attestation templates in this pack are unsigned, so that control has no signed operating evidence yet.")
    lines.append("")
    lines.append(heading(2, "Exact counts"))
    lines.append("")
    count_rows = [
        ["Commits scanned", results["commits_scanned"]],
        ["Changes mapped to criteria", results["changes_mapped"]],
        ["Distinct authors", results["distinct_authors"]],
        ["File changes across commits", results["file_changes_total"]],
        ["Distinct files changed", results["distinct_files_changed"]],
        ["Criteria total", results["criteria_total"]],
        ["Criteria paper-draft", results["criteria_paper_draft"]],
        ["Criteria gap", results["criteria_gap"]],
        ["Blank templates", results["blank_templates"]],
        ["Attestation templates, one per change", results["attestation_templates"]],
        ["Templates total", results["templates_total"]],
        ["Signatures present", results["signatures_present"]],
        ["Test result files found", results["test_result_files"]],
        ["Evidence files in hash-chained manifest", results["manifest_entries"]],
        ["Manifest chain head", results["manifest_chain_head"]],
        ["SOC 2 compliant", "false"],
        ["SOC 2 certified", "false"],
    ]
    lines.extend(md_table(["Measure", "Count or value"], count_rows))
    lines.append("")
    lines.append(heading(2, "Change log"))
    lines.append("")
    rows = [[c["short_hash"], c["date"], c["author"], c["subject"], c["file_count"], ", ".join(c["criteria"])] for c in commits]
    lines.extend(md_table(["Commit", "Date", "Author", "Subject", "Files", "Criteria"], rows))
    lines.append("")
    lines.append(heading(2, "Criteria mapping"))
    lines.append("")
    lines.extend(md_table(["Criterion", "Name", "Status", "Basis in this pack", "Evidence still missing"], criteria_rows()))
    lines.append("")
    lines.append(heading(2, "Test result files"))
    lines.append("")
    if test_results:
        test_rows = []
        for item in test_results:
            test_rows.append([
                item["path"],
                item["top_status"] or "not stated",
                item["passed_true"],
                item["passed_false"],
                item["passed_total_fields"],
                item["failed_total_fields"],
                item["failures_listed"],
                item["sha256"][:16],
            ])
        lines.extend(md_table(["File", "Top status", "Passed true", "Passed false", "Totals passed", "Totals failed", "Failures listed", "SHA256 start"], test_rows))
        lines.append("")
        lines.append("These are local simulation and proof result files. They are not linked to individual commits in this pack and they are not SOC 2 operating evidence.")
    else:
        lines.append("No test result JSON files were found under the scanned test root. That is a gap.")
    lines.append("")
    lines.append(heading(2, "Templates and gaps"))
    lines.append("")
    template_rows = [[entry["path"], "blank or unsigned, gap"] for entry in manifest["entries"] if "templates/" in entry["path"] or "attestations/" in entry["path"]]
    lines.extend(md_table(["Template file", "Status"], template_rows))
    lines.append("")
    lines.append(heading(2, "Gaps paper cannot close"))
    lines.append("")
    for gap in results["gaps"]:
        lines.append("- " + gap)
    lines.append("")
    lines.append(heading(2, "Hash-chained manifest"))
    lines.append("")
    lines.append("Manifest file: evidence/manifest.json. Entries: " + str(manifest["entry_count"]) + ". Chain head: " + manifest["chain_head"] + ". Recompute each file SHA256, then each entry hash from the previous hash, path, and file hash, to verify the chain. The manifest covers the evidence files listed in it; this pack and results.json carry the chain head and are not inside their own chain.")
    return "\n".join(lines)


def generate(repo, test_root, output):
    repo = pathlib.Path(repo)
    test_root = pathlib.Path(test_root)
    output = pathlib.Path(output)
    output.mkdir(parents=True, exist_ok=True)
    evidence = output / "evidence"
    if evidence.exists():
        if evidence.name != "evidence" or evidence.parent.resolve() != output.resolve():
            raise RuntimeError("refusing to clear unexpected evidence path: " + str(evidence))
        shutil.rmtree(evidence)
    commits = read_commits(repo)
    test_results = find_test_results(test_root, output)
    written = []
    written.append(write_text(evidence / "change_log.md", render_change_log(commits)))
    written.append(write_text(evidence / "criteria_mapping.md", render_criteria()))
    for commit in commits:
        written.append(write_text(evidence / "attestations" / (commit["short_hash"] + ".md"), render_attestation(commit, test_results)))
    for name in sorted(TEMPLATES):
        title, fields, columns = TEMPLATES[name]
        written.append(write_text(evidence / "templates" / (name + ".md"), render_template(title, fields, columns)))
    manifest = build_manifest(output, written)
    if not verify_manifest(output, manifest):
        raise RuntimeError("manifest verification failed immediately after generation")
    write_text(evidence / "manifest.json", json.dumps(manifest, indent=2, sort_keys=True))
    paper_draft = sum(1 for item in CRITERIA if item[2] == "paper-draft")
    gap = sum(1 for item in CRITERIA if item[2] == "gap")
    results = {
        "system": "Plane Omega Prime",
        "paper_only": True,
        "soc2_compliant": False,
        "soc2_certified": False,
        "independent_cpa_audit": False,
        "change_control_ruling": "No change without quorum 7-of-11 and passing tests",
        "quorum_required": QUORUM_REQUIRED,
        "quorum_total": QUORUM_TOTAL,
        "signatures_present": 0,
        "repository": str(repo),
        "commits_scanned": len(commits),
        "changes_mapped": sum(1 for commit in commits if commit["criteria"]),
        "distinct_authors": len(set(commit["author"] + " <" + commit["email"] + ">" for commit in commits)),
        "distinct_author_emails": len(set(commit["email"] for commit in commits)),
        "authors": sorted(set(commit["author"] + " <" + commit["email"] + ">" for commit in commits)),
        "first_commit_date": commits[0]["date"] if commits else "",
        "last_commit_date": commits[-1]["date"] if commits else "",
        "file_changes_total": sum(commit["file_count"] for commit in commits),
        "distinct_files_changed": len(set(name for commit in commits for name in commit["files_changed"])),
        "criteria_total": len(CRITERIA),
        "criteria_paper_draft": paper_draft,
        "criteria_covered_paper_draft": paper_draft,
        "criteria_gap": gap,
        "blank_templates": len(TEMPLATES),
        "attestation_templates": len(commits),
        "templates_total": len(TEMPLATES) + len(commits),
        "test_result_files": len(test_results),
        "test_results": test_results,
        "manifest_entries": manifest["entry_count"],
        "manifest_chain_head": manifest["chain_head"],
        "manifest_verified": True,
        "commits": commits,
        "criteria": [
            {"id": item[0], "name": item[1], "status": item[2], "basis": item[3], "missing": item[4]}
            for item in CRITERIA
        ],
        "gaps": [
            "No live services running under observation for an audit period",
            "No signed quorum 7-of-11 attestations for any change",
            "No passing test run linked to each exact commit",
            "No access review, provisioning, or deprovisioning evidence",
            "No HR, training, or conduct acknowledgement records",
            "No vendor risk assessments or vendor monitoring records",
            "No incident, recovery, or restore test records",
            "No approved and deployed policies",
            "No independent CPA audit and no certification",
        ],
    }
    write_text(output / "EVIDENCE_PACK.md", render_pack(commits, test_results, manifest, results))
    write_text(output / "results.json", json.dumps(results, indent=2, sort_keys=True))
    return results


def main(argv=None):
    here = pathlib.Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Generate a paper-only SOC 2 evidence pack from git history and test result files.")
    parser.add_argument("--repo", default=str(pathlib.Path(__file__).resolve().parents[6]))
    parser.add_argument("--test-root", default=str(here.parent))
    parser.add_argument("--output", default=str(here))
    args = parser.parse_args(argv)
    results = generate(args.repo, args.test_root, args.output)
    summary = {
        "commits_scanned": results["commits_scanned"],
        "changes_mapped": results["changes_mapped"],
        "criteria_paper_draft": results["criteria_paper_draft"],
        "criteria_gap": results["criteria_gap"],
        "templates_total": results["templates_total"],
        "test_result_files": results["test_result_files"],
        "manifest_entries": results["manifest_entries"],
        "manifest_chain_head": results["manifest_chain_head"],
        "soc2_compliant": results["soc2_compliant"],
    }
    sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
