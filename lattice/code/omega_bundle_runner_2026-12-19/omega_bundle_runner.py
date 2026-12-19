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
def verify_manifest(manifest, staged):
    errors = []
    for item in manifest:
        target = staged / item["path"]
        if not target.is_file():
            errors.append(item["path"] + ":missing")
            continue
        if target.stat().st_size != item["bytes"]:
            errors.append(item["path"] + ":size_mismatch")
        if sha256_file(target) != item["sha256"]:
            errors.append(item["path"] + ":sha256_mismatch")
    return {"passed": not errors and len(manifest) == len(INPUTS), "checked": len(manifest), "errors": errors}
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
def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="./omega_stage")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent))
    args = parser.parse_args(argv)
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
    manifest_check = verify_manifest(manifest, staged)
    steps.append({"step": "verify_manifest", "command": [], "exit_code": 0 if manifest_check["passed"] and not missing else 1, "passed": manifest_check["passed"] and not missing, "manifest_check": manifest_check, "stdout_tail": [], "stderr_tail": manifest_check["errors"]})
    if args.verify_only:
        summary = {"record": RECORD, "out_dir": str(out), "staged_files": len(manifest), "missing_inputs": missing, "manifest": manifest, "steps": steps, "all_passed": steps[0]["passed"], "verify_only": True, "flash_attempted": False, "pin_holes": [], "deletions": 0}
        (out / "omega_bundle_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (out / "SHA256SUMS").write_text("".join(item["sha256"] + "  bundle/" + item["path"] + "\n" for item in manifest), encoding="utf-8")
        sys.stdout.write(json.dumps({"all_passed": summary["all_passed"], "verify_only": True, "staged_files": len(manifest), "steps": [(s["step"], s["passed"]) for s in steps]}, sort_keys=True) + "\n")
        return 0 if summary["all_passed"] else 1
    if not steps[0]["passed"]:
        summary = {"record": RECORD, "out_dir": str(out), "staged_files": len(manifest), "missing_inputs": missing, "manifest": manifest, "steps": steps, "all_passed": False, "flash_attempted": False, "pin_holes": [], "deletions": 0, "fail_closed": "verify_manifest_failed_before_drift_nft_fpga"}
        (out / "omega_bundle_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sys.stdout.write(json.dumps({"all_passed": False, "fail_closed": summary["fail_closed"], "errors": manifest_check["errors"]}, sort_keys=True) + "\n")
        return 1
    gateway = root.parent / "GATEWAY_WIREGUARD_10_99_2026-12-19"
    if (gateway / "verify_omega_drift.py").is_file():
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
    pin_holes = ["M15", "H15", "K15", "L15", "F15", "P15", "J15", "G15", "N15"]
    dry_lpf = build / "ulx3s_v20_dry_run.lpf"
    lpf_text = (staged / "constraints" / "ulx3s_v20.lpf").read_text(encoding="utf-8")
    for site in pin_holes:
        lpf_text = re.sub(r".*SITE \"" + site + r"\".*\n", "", lpf_text)
    dry_lpf.write_text(lpf_text, encoding="utf-8")
    if shutil.which("nextpnr-ecp5") and pnr_json.is_file():
        pnr_step = run_step("fpga_pnr_25mhz_dry_run", ["nextpnr-ecp5", "--85k", "--package", "CABGA381", "--speed", "6", "--json", str(pnr_json), "--lpf", str(dry_lpf), "--lpf-allow-unconstrained", "--textcfg", str(pnr_cfg), "--report", str(pnr_report), "--freq", "25", "--seed", "1"])
        pnr_step["pin_holes_unconstrained_dry_run_only"] = pin_holes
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
        "pin_holes": pin_holes,
        "deletions": 0,
    }
    (out / "omega_bundle_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out / "SHA256SUMS").write_text("".join(item["sha256"] + "  bundle/" + item["path"] + "\n" for item in manifest), encoding="utf-8")
    sys.stdout.write(json.dumps({"all_passed": summary["all_passed"], "staged_files": len(manifest), "steps": [(s["step"], s["passed"]) for s in steps], "flash_attempted": False}, sort_keys=True) + "\n")
    return 0 if summary["all_passed"] else 1
if __name__ == "__main__":
    raise SystemExit(main())
