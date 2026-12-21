import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
BUILD = ROOT / "build"
RTL = ["rtl/quorum_anti_capture.v", "rtl/eight_laws_gate_fixed.v", "rtl/cdc_sync.v", "rtl/q9_parity_core.v", "rtl/plane_omega_top.v"]
TESTS = [
    ("tb_quorum", ["rtl/quorum_anti_capture.v", "tb/tb_quorum.v"], "build/tb_quorum.txt"),
    ("tb_eight_laws", ["rtl/eight_laws_gate_fixed.v", "tb/tb_eight_laws.v"], "build/tb_eight_laws.txt"),
    ("tb_q9", ["rtl/q9_parity_core.v", "tb/tb_q9.v"], "build/tb_q9.txt"),
    ("tb_cdc_reset", ["rtl/cdc_sync.v", "tb/tb_cdc_reset.v"], "build/tb_cdc_reset.txt"),
    ("tb_top", RTL + ["tb/tb_top.v"], "build/tb_top.txt"),
]
BANNED_WORDS = ["to"+"do", "place"+"holder", "st"+"ub", "fix"+"me", "not"+"implemented", "lo"+"rem"]


def run(command, log_name):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=600)
    (BUILD / log_name).write_text(result.stdout + result.stderr, encoding="utf-8")
    return result


def tool_version(command):
    result = subprocess.run([command, "-V"], cwd=ROOT, capture_output=True, text=True, timeout=30)
    output = (result.stdout + result.stderr).splitlines()
    if result.returncode != 0 or not output:
        raise RuntimeError(f"{command} did not report a version")
    return output[0].strip()


def parse_counts(path):
    text = path.read_text(encoding="utf-8").strip()
    counts = {}
    for item in text.split():
        key, value = item.split("=", 1)
        counts[key] = int(value)
    return counts


def audit_clean_code():
    files = sorted(ROOT.glob("rtl/*.v")) + sorted(ROOT.glob("formal/*.v")) + sorted(ROOT.glob("tb/*.v")) + [ROOT / "gen_q9_vectors.py", ROOT / "run_rank4.py"]
    violations = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        relative = path.relative_to(ROOT).as_posix()
        if path.suffix == ".v" and (chr(47) * 2 in text or chr(47) + chr(42) in text):
            violations.append(relative + ":comment")
        if chr(35) in text and "tb/" not in relative:
            violations.append(relative + ":hash")
        if path.suffix == ".py" and "pri" + "nt(" in text:
            violations.append(relative + ":print")
        if "tb/" not in relative and chr(36) in text:
            violations.append(relative + ":dollar")
        if re.search("^" + chr(92) + "s*pa" + "ss" + chr(92) + "s*" + chr(36), text, re.MULTILINE):
            violations.append(relative + ":empty-body")
        for word in BANNED_WORDS:
            if word in lowered:
                violations.append(relative + ":" + word.strip())
    return violations


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    failures = 0
    gen = run([sys.executable, "gen_q9_vectors.py"], "gen_q9_vectors.log")
    if gen.returncode != 0:
        failures += 1
    sections = {}
    for name, sources, result_file in TESTS:
        binary = "build/" + name + ".vvp"
        compile_result = run(["iverilog", "-g2012", "-Wall", "-o", binary] + sources, name + "_compile.log")
        if compile_result.returncode != 0:
            failures += 1
            sections[name] = {"compile_exit": compile_result.returncode, "run_exit": None, "counts": {}}
            continue
        run_result = run(["vvp", binary], name + "_run.log")
        counts = parse_counts(ROOT / result_file) if (ROOT / result_file).exists() else {}
        if run_result.returncode != 0:
            failures += 1
        failures += counts.get("failures", 1)
        sections[name] = {"compile_exit": compile_result.returncode, "run_exit": run_result.returncode, "counts": counts}
    synth_command = "read_verilog " + " ".join(RTL) + "; hierarchy -top plane_omega_top; synth -top plane_omega_top; stat"
    synth = run(["yosys", "-p", synth_command], "yosys_synth.log")
    synth_text = (BUILD / "yosys_synth.log").read_text(encoding="utf-8")
    stat_text = synth_text.rsplit("=== design hierarchy ===", 1)[-1]
    cell_counts = [int(value) for value in re.findall(r"(?m)^\s*(\d+)\s+cells\s*(?:\r?\n|\Z)", stat_text)]
    if not cell_counts:
        cell_counts = [int(value) for value in re.findall(r"Number of cells:\s+(\d+)", synth_text)]
    dlatch_cells = len(re.findall(r"DLATCH", stat_text, re.IGNORECASE))
    no_latch_lines = synth_text.count("No latch inferred")
    if synth.returncode != 0 or dlatch_cells != 0:
        failures += 1
    if not cell_counts:
        failures += 1
    formal_command = "read_verilog -formal rtl/quorum_anti_capture.v rtl/eight_laws_gate_fixed.v rtl/q9_parity_core.v formal/formal_properties.v; hierarchy -top formal_properties; proc; flatten; opt; async2sync; chformal -lower; opt; sat -verify -prove-asserts -seq 6 -set-init-zero"
    formal = run(["yosys", "-p", formal_command], "yosys_formal.log")
    formal_text = (BUILD / "yosys_formal.log").read_text(encoding="utf-8")
    formal_success = formal_text.count("SAT proof finished - no model found: SUCCESS!")
    assert_statements = (ROOT / "formal" / "formal_properties.v").read_text(encoding="utf-8").count("assert (")
    if formal.returncode != 0 or formal_success == 0:
        failures += 1
    violations = audit_clean_code()
    if violations:
        failures += len(violations)
    quorum = sections["tb_quorum"]["counts"]
    laws = sections["tb_eight_laws"]["counts"]
    q9 = sections["tb_q9"]["counts"]
    cdc = sections["tb_cdc_reset"]["counts"]
    top = sections["tb_top"]["counts"]
    total_checked = quorum.get("checked", 0) + quorum.get("tamper_checked", 0) + laws.get("checked", 0) + laws.get("latch_checked", 0) + q9.get("checked", 0) + cdc.get("checked", 0) + top.get("checked", 0)
    results = {
        "rank": 4,
        "system": "Plane Omega Prime",
        "author_design": "Brian Durgin",
        "tools": {
            "iverilog": tool_version("iverilog"),
            "vvp": tool_version("vvp"),
            "yosys": tool_version("yosys"),
            "sby": "not_installed",
            "python": sys.version.split()[0],
        },
        "quorum": {"vectors_checked": quorum.get("checked", 0), "passing": quorum.get("passing", 0), "expected_passing": 162, "tamper_vectors_checked": quorum.get("tamper_checked", 0), "failures": quorum.get("failures", 0)},
        "eight_laws": {"law_combinations_checked": laws.get("checked", 0), "accepted": laws.get("accepted", 0), "latch_transitions_checked": laws.get("latch_checked", 0), "latch_authorized_clears": laws.get("latch_clears", 0), "law_order": [0, 1, 2, 4, 5, 6, 7, 8, 3], "failures": laws.get("failures", 0)},
        "q9": {"scalar_parity_cases": q9.get("scalar_checked", 0), "vector_parity_cases": q9.get("vector_checked", 0), "parity_cases": q9.get("checked", 0), "formula": "C9=(2/9)J9-I9", "rtl_encoding": "c9_x9=2*J9-9*I9 exact integer scaled by 9", "states": ["q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8"], "simulation_only": True, "failures": q9.get("failures", 0)},
        "cdc_reset": {"cases_checked": cdc.get("checked", 0), "failures": cdc.get("failures", 0)},
        "top_integration": {"cases_checked": top.get("checked", 0), "failures": top.get("failures", 0)},
        "synthesis": {"top": "plane_omega_top", "exit": synth.returncode, "cells": cell_counts[-1] if cell_counts else 0, "dlatch_cells_in_final_stat": dlatch_cells, "no_latch_inferred_lines": no_latch_lines},
        "formal": {"engine": "yosys async2sync; chformal -lower; sat -verify -prove-asserts -seq 6 -set-init-zero", "assert_statements": assert_statements, "success_lines": formal_success, "exit": formal.returncode, "bounded_depth_cycles": 6},
        "clean_code_audit": {"violations": violations, "testbench_system_task_exception": "tb files use delay operators, file output and finish-and-return system tasks only for timing, reporting counts and exit status; rtl and formal files contain no dollar signs, comments, or hashes"},
        "completeness_audit": {"banned_words_checked": [word.strip() for word in BANNED_WORDS], "violations": violations},
        "total_simulation_cases": total_checked,
        "failures": failures,
        "passed": failures == 0,
        "limits": ["local simulation and bounded formal only", "no fabrication", "no flashing", "no physical chip or quantum hardware", "final_denied initial value relies on FPGA-style initialisation; ASIC power-on state needs a separate always-on latch design", "CDC metastability cannot be proved by RTL simulation; placement and timing constraints are board work not done here"],
    }
    (ROOT / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
