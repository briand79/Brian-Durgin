import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import zipfile
RECORD = {
    "scope": "non_ship_non_event_horizon",
    "status": "paper_simulation_only",
    "wireguard_record": "10.99.0.0/16",
    "wireguard_retired": "10.255.0.0/16",
    "wireguard_port": 51820,
    "envelope_udp_port": 50255,
    "quorum": "7-of-11",
    "keys": "USER_SUPPLY",
    "soc2_compliant": False,
    "mb1364_gate": "ACTIVE_BEFORE_QUOTES_AND_FLASH",
    "ethernet_boundary": "OPTION_A_HOST_ONLY",
    "flash": "REFUSED_DRY_RUN_ONLY",
    "q9_units": 9,
    "q9_states_per_unit": 9,
    "q9_combinations": 9 ** 9,
}
SOURCE_DIRS = [
    "SOL_LATTICE_VLAN_MAPPING_2026-12-19",
    "SOL_LATTICE_NETWORKING_COMPLETE_2026-12-19",
    "SOL_LATTICE_CRYPTO_COMPLETE_2026-12-19",
    "Q9_NINE_UNITS_2026-12-19",
    "Q9_CHIP_COMPLETE_2026-12-19",
    "PLANE_BASE_OMEGA_OS_OPS_AUDIT_2026-12-19",
    "SOC2_SECURITY_OPS_INTEGRATION_2026-12-19",
    "GATEWAY_BOARD_AUDIT_2026-12-19",
    "GATEWAY_BOARD_FIXES_2026-12-19",
    "GATEWAY_WIREGUARD_10_99_2026-12-19",
    "DEEP_PAPER_LAYER_2026-12-19",
    "OMEGA_HW_CONTRACTS_2026-12-19",
    "OMEGA_FIX_STACK_2026-12-19",
    "OMEGA_NEXT_2026-12-19",
    "OMEGA_BUNDLE_RUNNER_2026-12-19",
]
EXCLUDED_TOKENS = ("event_horizon", "event-horizon", "eh_00", "002g", "002h", "ship", "carrier")
INCLUDE_SUFFIXES = {".py", ".md", ".json", ".nft", ".v", ".lpf", ".csv", ".txt", ".c", ".h", ".sh", ".png"}
SKIP_PARTS = {"__pycache__", "build", "omega_stage", "omega_next_out", "omega_next_out_macpath_test", "omega_reports"}
def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()
def is_excluded(relative):
    low = str(relative).lower()
    if any(part in SKIP_PARTS for part in relative.parts):
        return True
    return any(token in low for token in EXCLUDED_TOKENS)
def collect(root, staged):
    manifest = []
    missing = []
    excluded = []
    for name in SOURCE_DIRS:
        source_dir = root / name
        if not source_dir.is_dir():
            missing.append(name)
            continue
        for source in sorted(source_dir.rglob("*")):
            if not source.is_file() or source.suffix.lower() not in INCLUDE_SUFFIXES:
                continue
            relative = pathlib.Path(name) / source.relative_to(source_dir)
            if is_excluded(relative):
                excluded.append(str(relative))
                continue
            if source.stat().st_size > 2000000:
                excluded.append(str(relative) + ":oversize")
                continue
            target = staged / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            manifest.append({"path": relative.as_posix(), "bytes": target.stat().st_size, "sha256": sha256_file(target)})
    return manifest, missing, excluded
def verify_manifest(manifest, staged):
    errors = []
    for item in manifest:
        target = staged / item["path"]
        if not target.is_file():
            errors.append(item["path"] + ":missing")
        elif target.stat().st_size != item["bytes"] or sha256_file(target) != item["sha256"]:
            errors.append(item["path"] + ":mismatch")
    return {"passed": not errors and len(manifest) > 0, "checked": len(manifest), "errors": errors}
def write_archive(manifest, staged, archive_path):
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as bundle:
        for item in manifest:
            bundle.write(staged / item["path"], item["path"])
    return {"path": str(archive_path), "bytes": archive_path.stat().st_size, "sha256": sha256_file(archive_path), "entries": len(manifest)}
def verify_archive(archive_path, manifest):
    errors = []
    with zipfile.ZipFile(archive_path) as bundle:
        names = bundle.namelist()
        if sorted(names) != sorted(item["path"] for item in manifest):
            errors.append("archive_entries_mismatch")
        bad = bundle.testzip()
        if bad:
            errors.append("archive_crc:" + bad)
    return {"passed": not errors, "errors": errors}
def run_step(name, command, cwd):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    return {"step": name, "command": command, "exit_code": result.returncode, "passed": result.returncode == 0, "stdout_tail": result.stdout.strip().splitlines()[-6:], "stderr_tail": result.stderr.strip().splitlines()[-6:]}
def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="./omega_stage")
    parser.add_argument("--archive-dir", default="./omega_reports")
    parser.add_argument("--run-tests", action="store_true")
    parser.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    args = parser.parse_args(argv)
    root = pathlib.Path(args.root).expanduser().resolve()
    out = pathlib.Path(args.out_dir).expanduser()
    if not out.is_absolute():
        out = (pathlib.Path.cwd() / out).resolve()
    archive_dir = pathlib.Path(args.archive_dir).expanduser()
    if not archive_dir.is_absolute():
        archive_dir = (pathlib.Path.cwd() / archive_dir).resolve()
    staged = out / "non_ship_bundle"
    staged.mkdir(parents=True, exist_ok=True)
    archive_dir.mkdir(parents=True, exist_ok=True)
    manifest, missing, excluded = collect(root, staged)
    manifest_check = verify_manifest(manifest, staged)
    archive = write_archive(manifest, staged, archive_dir / "omega_non_ship_bundle_2026-12-19.zip")
    archive_check = verify_archive(pathlib.Path(archive["path"]), manifest)
    steps = [
        {"step": "verify_manifest", "passed": manifest_check["passed"], "exit_code": 0 if manifest_check["passed"] else 1, "errors": manifest_check["errors"]},
        {"step": "verify_archive", "passed": archive_check["passed"], "exit_code": 0 if archive_check["passed"] else 1, "errors": archive_check["errors"]},
    ]
    if args.run_tests:
        here = pathlib.Path(__file__).resolve().parent
        steps.append(run_step("test_omega_non_ship_bundle", [sys.executable, str(here / "test_omega_non_ship_bundle.py")], str(here)))
        runner_tests = root / "OMEGA_BUNDLE_RUNNER_2026-12-19" / "test_omega_bundle_runner.py"
        if runner_tests.is_file():
            steps.append(run_step("test_omega_bundle_runner", [sys.executable, str(runner_tests)], str(runner_tests.parent)))
        drift = root / "GATEWAY_WIREGUARD_10_99_2026-12-19" / "verify_omega_drift.py"
        if drift.is_file():
            steps.append(run_step("drift_check", [sys.executable, str(drift)], str(drift.parent)))
    summary = {
        "record": RECORD,
        "out_dir": str(out),
        "archive_dir": str(archive_dir),
        "source_dirs": SOURCE_DIRS,
        "missing_source_dirs": missing,
        "excluded": excluded,
        "staged_files": len(manifest),
        "manifest": manifest,
        "archive": archive,
        "steps": steps,
        "all_passed": not missing and all(step["passed"] for step in steps),
        "flash_attempted": False,
        "deletions": 0,
    }
    (out / "SHA256SUMS").write_text("".join(item["sha256"] + "  non_ship_bundle/" + item["path"] + "\n" for item in manifest), encoding="utf-8")
    (archive_dir / "omega_non_ship_bundle_report.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "Omega Non-Ship Bundle 2026-12-19",
        "scope non_ship_non_event_horizon paper_simulation_only",
        "wireguard 10.99.0.0/16 record 10.255 retired quorum 7-of-11 keys USER_SUPPLY",
        "staged_files " + str(len(manifest)),
        "archive " + archive["path"],
        "archive_sha256 " + archive["sha256"],
        "all_passed " + str(summary["all_passed"]).lower(),
        "flash_attempted false deletions 0",
    ]
    (archive_dir / "omega_non_ship_bundle_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({"all_passed": summary["all_passed"], "staged_files": len(manifest), "archive": archive, "steps": [(step["step"], step["passed"]) for step in steps], "missing_source_dirs": missing}, sort_keys=True) + "\n")
    return 0 if summary["all_passed"] else 1
if __name__ == "__main__":
    raise SystemExit(main())
