import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
RECORD = {
    "wireguard_record": "10.99.0.0/16",
    "wireguard_retired": "10.255.0.0/16",
    "wireguard_port": 51820,
    "envelope_udp_port": 50255,
    "quorum": "7-of-11",
    "keys": "USER_SUPPLY",
    "soc2_compliant": False,
    "mb1364_gate": "ACTIVE_BEFORE_QUOTES_AND_FLASH",
    "ethernet_boundary": "OPTION_A_HOST_ONLY",
    "fpga_target_mhz": 25,
    "flash": "REFUSED_DRY_RUN_ONLY",
    "mode": "paper_simulation_only",
}
INPUTS = [
    "omega_nftables.nft",
    "ADDENDUM_LOCKED_RULINGS_2026-12-19.md",
    "verify_omega_drift.py",
    "check_timing.py",
    "rtl/sol_lattice_255_top.v",
    "rtl/u9_bridge.v",
    "tb/tb_u9_bridge.v",
    "constraints/ulx3s_v20.lpf",
]
EXPECTED_LPF_PINS = {
    "clk_25mhz": "G2",
    "tdm_bus[0]": "T17",
    "tdm_bus[1]": "R16",
    "tdm_bus[2]": "R17",
    "tdm_bus[3]": "P17",
    "tdm_bus[4]": "N18",
    "tdm_bus[5]": "M18",
    "tdm_bus[6]": "L18",
    "tdm_bus[7]": "K18",
    "tdm_bus[8]": "J18",
    "tdm_bus[9]": "H18",
    "tdm_bus[10]": "G18",
    "tdm_bus[11]": "F18",
    "tdm_bus[12]": "E17",
    "tdm_bus[13]": "D17",
    "tdm_bus[14]": "C17",
    "tdm_bus[15]": "B17",
    "tdm_ch[0]": "B15",
    "tdm_ch[1]": "C15",
    "tdm_ch[2]": "D15",
    "tdm_ch[3]": "E15",
    "dac_valid": "C11",
    "adc_valid": "A11",
    "tdm_oe": "B10",
    "bus_contention_o": "C10",
    "tok_sclk": "B11",
    "tok_mosi": "A10",
    "tok_miso": "A9",
    "tok_cs_n": "B9",
    "glitch_volt": "C8",
    "glitch_clk": "B8",
    "glitch_temp": "A8",
    "mesh_ok": "C6",
    "pwr_ok": "A7",
    "native_bypass": "C7",
    "trig_strobe": "A6",
    "adc_fault_o": "B6",
    "dac_overrun_o": "A5",
    "alert_irq": "H17",
}


def lpf_pin_map_check(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    assignments = re.findall(r'LOCATE COMP "([^"]+)"\s+SITE "([A-Z]+[0-9]+)";', text)
    pins = dict(assignments)
    sites = [site for _, site in assignments]
    errors = []
    if len(assignments) != len(EXPECTED_LPF_PINS):
        errors.append("locate_count_" + str(len(assignments)))
    if len(pins) != len(assignments):
        errors.append("duplicate_ports")
    if len(set(sites)) != len(sites):
        errors.append("duplicate_sites")
    for port, expected_site in EXPECTED_LPF_PINS.items():
        if pins.get(port) != expected_site:
            errors.append(port + "_expected_" + expected_site)
    for port in sorted(set(pins) - set(EXPECTED_LPF_PINS)):
        errors.append("unexpected_port_" + port)
    return {"passed": not errors, "mapped": len(pins), "errors": errors}


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()
def run_step(name, command, cwd=None):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    return {
        "step": name,
        "command": command,
        "exit_code": result.returncode,
        "passed": result.returncode == 0,
        "stdout_tail": result.stdout.strip().splitlines()[-8:],
        "stderr_tail": result.stderr.strip().splitlines()[-8:],
    }
def verify_manifest(manifest, staged, allow_removed_artifacts=False):
    errors = []
    for item in manifest:
        target = staged / item["path"]
        if not target.is_file():
            if not allow_removed_artifacts:
                errors.append(item["path"] + ":missing")
            continue
        if target.stat().st_size != item["bytes"]:
            errors.append(item["path"] + ":size_mismatch")
        if sha256_file(target) != item["sha256"]:
            errors.append(item["path"] + ":sha256_mismatch")
    length_ok = len(manifest) <= len(INPUTS) if allow_removed_artifacts else len(manifest) == len(INPUTS)
    return {"passed": not errors and length_ok, "checked": len(manifest), "errors": errors}
def strict_manifest_check(manifest, staged, allow_new_artifacts=False, allow_removed_artifacts=False):
    expected = set(INPUTS)
    manifest_paths = [item["path"] for item in manifest]
    actual = set()
    if staged.is_dir():
        for path in staged.rglob("*"):
            if path.is_file():
                actual.add(path.relative_to(staged).as_posix())
    errors = []
    if not allow_removed_artifacts:
        for path in sorted(expected - actual):
            errors.append(path + ":missing_file")
    if not allow_new_artifacts:
        for path in sorted(actual - expected):
            errors.append(path + ":extra_file")
    if not allow_removed_artifacts:
        for path in sorted(expected - set(manifest_paths)):
            errors.append(path + ":missing_manifest_entry")
    if not allow_new_artifacts:
        for path in sorted(set(manifest_paths) - expected):
            errors.append(path + ":extra_manifest_entry")
    if len(manifest_paths) != len(set(manifest_paths)):
        errors.append("manifest:duplicate_entry")
    return {"passed": not errors, "expected": sorted(expected), "actual": sorted(actual), "errors": errors}
def nft_structural_check(text):
    checks = {
        "table_inet_omega": "table inet omega" in text,
        "default_drop_input": bool(re.search(r"chain input \{[^}]*policy drop;", text, re.S)),
        "default_drop_forward": bool(re.search(r"chain forward \{[^}]*policy drop;", text, re.S)),
        "default_drop_output": bool(re.search(r"chain output \{[^}]*policy drop;", text, re.S)),
        "wireguard_10_99": "10.99.0.0/16" in text,
        "wireguard_port_51820": "51820" in text,
        "envelope_port_50255": "50255" in text,
        "retired_10_255_dropped": "10.255.0.0/16 drop" in text,
        "balanced_braces": text.count("{") == text.count("}"),
    }
    return {"checks": checks, "passed": all(checks.values())}
def timing_check(report_path, target_mhz):
    if not report_path.is_file():
        return {"passed": False, "reason": "timing_report_missing"}
    data = json.loads(report_path.read_text(encoding="utf-8"))
    values = [float(v.get("max_freq", v.get("achieved", 0))) for v in data.get("fmax", {}).values() if isinstance(v, dict)]
    minimum = min(values) if values else 0.0
    violations = int(data.get("timing_violations", 0) or 0)
    return {"passed": minimum >= target_mhz and violations == 0, "target_mhz": target_mhz, "min_fmax_mhz": minimum, "violations": violations}
def write_json_report(args, summary):
    if not args.json_report:
        return
    target = pathlib.Path(args.json_report).expanduser()
    if not target.is_absolute():
        target = (pathlib.Path.cwd() / target).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
def compare_reports(left, right, allow_new_artifacts=False, allow_removed_artifacts=False, verify_only_current=False, require_unchanged=False):
    errors = []
    if left.get("all_passed") != right.get("all_passed"):
        errors.append("all_passed_mismatch")
    left_steps = [(s.get("step"), s.get("passed")) for s in left.get("steps", [])]
    right_steps = [(s.get("step"), s.get("passed")) for s in right.get("steps", [])]
    if verify_only_current:
        left_step_map = dict(left_steps)
        for step, passed in right_steps:
            if left_step_map.get(step) != passed:
                errors.append("steps_mismatch:" + str(step))
    elif left_steps != right_steps:
        errors.append("steps_mismatch")
    left_manifest = {i.get("path"): i.get("sha256") for i in left.get("manifest", [])}
    right_manifest = {i.get("path"): i.get("sha256") for i in right.get("manifest", [])}
    removed = sorted(set(left_manifest) - set(right_manifest))
    added = sorted(set(right_manifest) - set(left_manifest))
    if removed and not allow_removed_artifacts:
        for path in removed:
            errors.append("manifest_removed_artifact:" + str(path))
    if added and not allow_new_artifacts:
        for path in added:
            errors.append("manifest_new_artifact:" + str(path))
    changed = []
    unchanged = []
    for path in sorted(set(left_manifest) & set(right_manifest)):
        if left_manifest[path] != right_manifest[path]:
            changed.append(path)
            errors.append("manifest_sha256_mismatch:" + str(path))
            if require_unchanged:
                errors.append("unchanged_violation:" + str(path))
        else:
            unchanged.append(path)
    if left.get("record") != right.get("record"):
        errors.append("record_mismatch")
        if require_unchanged:
            errors.append("unchanged_violation:record")
    if require_unchanged and left.get("all_passed") != right.get("all_passed"):
        errors.append("unchanged_violation:all_passed")
    return {"passed": not errors, "errors": errors, "left_steps": left_steps, "right_steps": right_steps, "removed_artifacts": removed, "new_artifacts": added, "changed_artifacts": changed, "unchanged_artifacts": unchanged, "allow_new_artifacts": allow_new_artifacts, "allow_removed_artifacts": allow_removed_artifacts, "require_unchanged": require_unchanged}
def compare_report_files(left_path, right_path, allow_new_artifacts=False, allow_removed_artifacts=False, require_unchanged=False, exit_code_on_drift=1):
    left = json.loads(pathlib.Path(left_path).read_text(encoding="utf-8"))
    right = json.loads(pathlib.Path(right_path).read_text(encoding="utf-8"))
    result = compare_reports(left, right, allow_new_artifacts, allow_removed_artifacts, require_unchanged=require_unchanged)
    result["left"] = str(left_path)
    result["right"] = str(right_path)
    sys.stdout.write(json.dumps(result, sort_keys=True) + "\n")
    result["exit_code_on_drift"] = exit_code_on_drift
    return 0 if result["passed"] else exit_code_on_drift
def apply_compare_report(args, summary):
    if not args.compare_report:
        return summary
    baseline_path = pathlib.Path(args.compare_report[0]).expanduser()
    if not baseline_path.is_absolute():
        baseline_path = (pathlib.Path.cwd() / baseline_path).resolve()
    try:
        baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
        result = compare_reports(baseline, summary, args.allow_new_artifacts, args.allow_removed_artifacts, verify_only_current=bool(summary.get("verify_only")), require_unchanged=args.require_unchanged)
    except (OSError, ValueError) as exc:
        result = {"passed": False, "errors": ["compare_report_unreadable:" + str(exc)], "removed_artifacts": [], "new_artifacts": [], "allow_new_artifacts": args.allow_new_artifacts, "allow_removed_artifacts": args.allow_removed_artifacts, "require_unchanged": args.require_unchanged, "changed_artifacts": [], "unchanged_artifacts": []}
    result["baseline"] = str(baseline_path)
    result["exit_code_on_drift"] = args.exit_code_on_drift
    summary["compare_report"] = result
    summary["all_passed"] = bool(summary.get("all_passed")) and result["passed"]
    return summary
def final_exit_code(args, summary):
    if summary.get("all_passed"):
        return 0
    compare = summary.get("compare_report") or {}
    if compare and not compare.get("passed", True):
        steps_ok = all(step.get("passed") for step in summary.get("steps", []))
        if steps_ok:
            return args.exit_code_on_drift
    return 1
def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="./omega_stage")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--strict-manifest", action="store_true")
    parser.add_argument("--json-report", default="")
    parser.add_argument("--compare-report", nargs="+", metavar="REPORT")
    parser.add_argument("--allow-new-artifacts", action="store_true")
    parser.add_argument("--allow-removed-artifacts", action="store_true")
    parser.add_argument("--require-unchanged", action="store_true")
    parser.add_argument("--exit-code-on-drift", type=int, default=1)
    parser.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent))
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] == "compare-report":
        allow_new = "--allow-new-artifacts" in raw
        allow_removed = "--allow-removed-artifacts" in raw
        require_unchanged = "--require-unchanged" in raw
        exit_code_on_drift = 1
        paths = []
        skip_next = False
        for item in raw[1:]:
            if skip_next:
                exit_code_on_drift = int(item)
                skip_next = False
            elif item == "--exit-code-on-drift":
                skip_next = True
            elif item.startswith("--exit-code-on-drift="):
                exit_code_on_drift = int(item.split("=", 1)[1])
            elif item not in ("--allow-new-artifacts", "--allow-removed-artifacts", "--require-unchanged"):
                paths.append(item)
        if len(paths) != 2:
            sys.stdout.write(json.dumps({"passed": False, "errors": ["usage: compare-report LEFT RIGHT [--allow-new-artifacts] [--allow-removed-artifacts] [--require-unchanged] [--exit-code-on-drift N]"]}, sort_keys=True) + "\n")
            return 2
        return compare_report_files(paths[0], paths[1], allow_new, allow_removed, require_unchanged, exit_code_on_drift)
    args = parser.parse_args(argv)
    if args.compare_report and len(args.compare_report) == 2 and not args.verify_only:
        return compare_report_files(args.compare_report[0], args.compare_report[1], args.allow_new_artifacts, args.allow_removed_artifacts, args.require_unchanged, args.exit_code_on_drift)
    if args.compare_report and len(args.compare_report) > 2:
        sys.stdout.write(json.dumps({"passed": False, "errors": ["compare-report takes one baseline with --verify-only or two reports standalone"]}, sort_keys=True) + "\n")
        return 2
    root = pathlib.Path(args.root).expanduser().resolve()
    out = pathlib.Path(args.out_dir).expanduser()
    if not out.is_absolute():
        out = (pathlib.Path.cwd() / out).resolve()
    staged = out / "bundle"
    build = out / "build"
    staged.mkdir(parents=True, exist_ok=True)
    build.mkdir(parents=True, exist_ok=True)
    missing = []
    manifest = []
    for relative in INPUTS:
        source = root / relative
        if not source.is_file():
            missing.append(relative)
            continue
        target = staged / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        manifest.append({"path": relative, "bytes": target.stat().st_size, "sha256": sha256_file(target)})
    steps = []
    manifest_check = verify_manifest(manifest, staged, args.allow_removed_artifacts)
    strict_check = strict_manifest_check(manifest, staged, args.allow_new_artifacts, args.allow_removed_artifacts) if args.strict_manifest else {"passed": True, "errors": []}
    if args.strict_manifest and not strict_check["passed"]:
        manifest_check = {"passed": False, "checked": manifest_check["checked"], "errors": manifest_check["errors"] + strict_check["errors"], "strict": strict_check}
    missing_ok = not missing or args.allow_removed_artifacts
    steps.append({"step": "verify_manifest", "command": [], "exit_code": 0 if manifest_check["passed"] and missing_ok else 1, "passed": manifest_check["passed"] and missing_ok, "manifest_check": manifest_check, "stdout_tail": [], "stderr_tail": manifest_check["errors"]})
    if args.verify_only:
        summary = {"record": RECORD, "out_dir": str(out), "staged_files": len(manifest), "missing_inputs": missing, "manifest": manifest, "steps": steps, "all_passed": steps[0]["passed"], "verify_only": True, "flash_attempted": False, "pin_holes": [], "deletions": 0}
        summary = apply_compare_report(args, summary)
        (out / "omega_bundle_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        write_json_report(args, summary)
        (out / "SHA256SUMS").write_text("".join(item["sha256"] + "  bundle/" + item["path"] + "\n" for item in manifest), encoding="utf-8")
        sys.stdout.write(json.dumps({"all_passed": summary["all_passed"], "verify_only": True, "staged_files": len(manifest), "steps": [(s["step"], s["passed"]) for s in steps], "compare_report": summary.get("compare_report")}, sort_keys=True) + "\n")
        return final_exit_code(args, summary)
    if not steps[0]["passed"]:
        summary = {"record": RECORD, "out_dir": str(out), "staged_files": len(manifest), "missing_inputs": missing, "manifest": manifest, "steps": steps, "all_passed": False, "flash_attempted": False, "pin_holes": [], "deletions": 0, "fail_closed": "verify_manifest_failed_before_drift_nft_fpga"}
        (out / "omega_bundle_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        write_json_report(args, summary)
        sys.stdout.write(json.dumps({"all_passed": False, "fail_closed": summary["fail_closed"], "errors": manifest_check["errors"]}, sort_keys=True) + "\n")
        return 1
    lpf_path = staged / "constraints" / "ulx3s_v20.lpf"
    pin_map = lpf_pin_map_check(lpf_path)
    steps.append({
        "step": "fpga_pin_map_check",
        "command": [],
        "exit_code": 0 if pin_map["passed"] else 1,
        "passed": pin_map["passed"],
        "pin_map": pin_map,
        "stdout_tail": [],
        "stderr_tail": pin_map["errors"],
    })
    gateway = next(
        (
            candidate
            for candidate in (
                root.parent / "GATEWAY_WIREGUARD_10_99_2026-12-19",
                root.parent / "gateway_wireguard_10_99",
            )
            if (candidate / "verify_omega_drift.py").is_file()
        ),
        None,
    )
    if gateway is not None:
        steps.append(run_step("drift_check", [sys.executable, str(gateway / "verify_omega_drift.py")]))
    else:
        steps.append({"step": "drift_check", "command": [], "exit_code": 1, "passed": False, "stdout_tail": [], "stderr_tail": ["gateway drift script missing"]})
    nft_path = staged / "omega_nftables.nft"
    nft_text = nft_path.read_text(encoding="utf-8") if nft_path.is_file() else ""
    nft_structural = nft_structural_check(nft_text)
    if shutil.which("nft"):
        nft_step = run_step("nft_check", ["nft", "-c", "-f", str(nft_path)])
        nft_blocked = "Operation not permitted" in " ".join(nft_step["stderr_tail"]) or "Unable to initialize Netlink" in " ".join(nft_step["stderr_tail"])
        nft_step["sandbox_blocked"] = nft_blocked
        nft_step["structural_passed"] = nft_structural["passed"]
        nft_step["passed"] = nft_step["passed"] or (nft_blocked and nft_structural["passed"])
    else:
        nft_step = {"step": "nft_check", "command": [], "exit_code": 127, "passed": nft_structural["passed"], "sandbox_blocked": False, "structural_passed": nft_structural["passed"], "stdout_tail": [], "stderr_tail": ["nft not installed, structural check only"]}
    steps.append(nft_step)
    rtl_files = [str(staged / "rtl" / "sol_lattice_255_top.v"), str(staged / "rtl" / "u9_bridge.v")]
    if shutil.which("verilator"):
        steps.append(run_step("fpga_lint_dry_run", ["verilator", "--lint-only", "-Wall", "-Wno-DECLFILENAME", "-Wno-UNUSEDPARAM", "-Wno-UNUSEDSIGNAL", "-I" + str(staged / "rtl")] + rtl_files))
    if shutil.which("iverilog") and shutil.which("vvp"):
        sim_target = build / "tb_u9_bridge_25mhz.vvp"
        steps.append(run_step("fpga_sim_compile_dry_run", ["iverilog", "-g2012", "-P", "tb_u9_bridge.dut.CLK_HZ=25000000", "-I" + str(staged / "rtl"), "-o", str(sim_target), str(staged / "rtl" / "u9_bridge.v"), str(staged / "tb" / "tb_u9_bridge.v")]))
        if steps[-1]["passed"]:
            steps.append(run_step("fpga_sim_run_dry_run", ["vvp", str(sim_target)]))
    pnr_json = build / "omega_25mhz.json"
    pnr_cfg = build / "omega_25mhz.config"
    pnr_report = build / "ulx3s_25mhz_timing_report.json"
    if shutil.which("yosys"):
        steps.append(run_step("fpga_synth_dry_run", ["yosys", "-p", "read_verilog -I" + str(staged / "rtl") + " " + " ".join(rtl_files) + "; synth_ecp5 -top sol_lattice_255_top -json " + str(pnr_json)]))
    if not pin_map["passed"]:
        pnr_step = {"step": "fpga_pnr_25mhz_dry_run", "command": [], "exit_code": 1, "passed": False, "stdout_tail": [], "stderr_tail": ["pin map validation failed"]}
    elif shutil.which("nextpnr-ecp5") and pnr_json.is_file():
        pnr_step = run_step("fpga_pnr_25mhz_dry_run", ["nextpnr-ecp5", "--85k", "--package", "CABGA381", "--speed", "6", "--json", str(pnr_json), "--lpf", str(lpf_path), "--textcfg", str(pnr_cfg), "--report", str(pnr_report), "--freq", "25", "--seed", "1"])
    else:
        pnr_step = {"step": "fpga_pnr_25mhz_dry_run", "command": [], "exit_code": 127, "passed": False, "stdout_tail": [], "stderr_tail": ["nextpnr-ecp5 or synthesized netlist missing"]}
    steps.append(pnr_step)
    timing = timing_check(pnr_report, RECORD["fpga_target_mhz"])
    steps.append({"step": "fpga_timing_25mhz_dry_run", "command": [], "exit_code": 0 if timing["passed"] else 1, "passed": timing["passed"], "timing": timing, "stdout_tail": [], "stderr_tail": []})
    steps.append({"step": "flash", "command": [], "exit_code": 1, "passed": True, "refused": True, "stdout_tail": ["REFUSED dry-run only, MB1364 gate, nothing flashed"], "stderr_tail": []})
    summary = {
        "record": RECORD,
        "out_dir": str(out),
        "staged_files": len(manifest),
        "missing_inputs": missing,
        "manifest": manifest,
        "nft_structural": nft_structural,
        "steps": steps,
        "all_passed": not missing and all(step["passed"] for step in steps),
        "flash_attempted": False,
        "pin_holes": [],
        "pin_map": pin_map,
        "deletions": 0,
    }
    summary = apply_compare_report(args, summary)
    (out / "omega_bundle_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_json_report(args, summary)
    (out / "SHA256SUMS").write_text("".join(item["sha256"] + "  bundle/" + item["path"] + "\n" for item in manifest), encoding="utf-8")
    sys.stdout.write(json.dumps({"all_passed": summary["all_passed"], "staged_files": len(manifest), "steps": [(s["step"], s["passed"]) for s in steps], "flash_attempted": False, "compare_report": summary.get("compare_report")}, sort_keys=True) + "\n")
    return final_exit_code(args, summary)
if __name__ == "__main__":
    raise SystemExit(main())
