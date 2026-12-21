import json
import pathlib
import subprocess
import sys
def run_step(name, command, cwd=None):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    return {"step": name, "command": command, "exit_code": result.returncode, "stdout_tail": result.stdout.strip().splitlines()[-5:], "stderr_tail": result.stderr.strip().splitlines()[-5:], "passed": result.returncode == 0}
def read_json(path):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
def main(argv):
    root = pathlib.Path(argv[1]).expanduser().resolve()
    out = pathlib.Path(argv[2]).expanduser().resolve()
    here = pathlib.Path(__file__).resolve().parent
    out.mkdir(parents=True, exist_ok=True)
    root_exists = root.is_dir()
    effective_root = root if root_exists else here.parent
    gateway = effective_root / "GATEWAY_WIREGUARD_10_99_2026-12-19"
    contracts = effective_root / "OMEGA_HW_CONTRACTS_2026-12-19"
    fix_stack = effective_root / "OMEGA_FIX_STACK_2026-12-19"
    steps = []
    steps.append(run_step("fix_dry", [sys.executable, str(here / "fix_omega_stack.py"), "--root", str(effective_root), "--out-dir", str(out / "fix_dry")]))
    if gateway.is_dir():
        steps.append(run_step("drift_check", [sys.executable, str(gateway / "verify_omega_drift.py"), str(gateway)]))
    if fix_stack.is_dir():
        steps.append(run_step("test_fix_stack", [sys.executable, "-m", "unittest", "discover", "-s", str(fix_stack), "-p", "test_*.py"]))
    if contracts.is_dir():
        steps.append(run_step("test_contracts_py", [sys.executable, "-m", "unittest", "discover", "-s", str(contracts), "-p", "test_omega_rulings.py"]))
        steps.append(run_step("test_contracts_c", ["sh", "-c", "cc -std=c99 -Wall -Wextra -Werror -O2 -I. -o /tmp/test_omega_contracts_next test_omega_contracts.c omega_hw_contracts.c && /tmp/test_omega_contracts_next && cc -std=c99 -Wall -Wextra -Werror -O2 -I. -o /tmp/test_sol_barrier_ledger_next test_sol_barrier_ledger.c sol_barrier_ledger.c && /tmp/test_sol_barrier_ledger_next"], cwd=str(contracts)))
        manifest = out / "omega_quarantine_manifest.json"
        steps.append(run_step("quarantine_index", [sys.executable, str(here / "omega_quarantine_manager.py"), "index", "--root", str(contracts), "--quarantine-dir", str(out / "_omega_quarantine"), "--manifest", str(manifest)]))
        steps.append(run_step("quarantine_verify", [sys.executable, str(here / "omega_quarantine_manager.py"), "verify", "--root", str(contracts), "--quarantine-dir", str(out / "_omega_quarantine"), "--manifest", str(manifest)]))
    fix_report = read_json(out / "fix_dry" / "omega_fix_report.json")
    manifest_data = read_json(out / "omega_quarantine_manifest.json")
    summary = {
        "requested_root": str(root),
        "requested_root_exists": root_exists,
        "effective_root": str(effective_root),
        "out_dir": str(out),
        "mode": "dry_only_no_apply_no_deletion_no_flash_no_post",
        "wireguard_record": "10.99.0.0/16",
        "wireguard_retired": "10.255.0.0/16",
        "keys": "USER_SUPPLY",
        "soc2_compliant": False,
        "fix_dry": {key: fix_report.get(key) for key in ("files_scanned", "files_to_fix", "edits", "retired_context_mentions_kept", "duplicate_content_groups", "duplicate_name_groups", "deletions")},
        "quarantine": {key: manifest_data.get(key) for key in ("files", "sole_masters", "duplicate_groups", "deletions")},
        "steps": steps,
        "all_passed": all(step["passed"] for step in steps) and len(steps) >= 5,
        "deletions": 0,
    }
    (out / "omega_next_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({key: summary[key] for key in ("all_passed", "fix_dry", "quarantine", "deletions")}, sort_keys=True) + "\n")
    return 0 if summary["all_passed"] else 1
if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
