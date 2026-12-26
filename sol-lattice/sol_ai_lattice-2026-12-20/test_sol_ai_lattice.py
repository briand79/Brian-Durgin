import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from sol_ai_lattice import (
    OMEGA,
    PSI0,
    SECTORS,
    SolAILattice,
    encode_q9_full_lattice,
    encode_q9_lattice,
    full_report,
    is_q9_codeword,
    is_q9_full_codeword,
    lattice_vector,
    normalize_weights,
    q9_index,
    q9_full_syndrome,
    q9_syndrome,
    seal_record,
    validate_frame,
    validate_ratio,
    verify_record,
)

checks = 0


def check(condition, label):
    global checks
    checks += 1
    if not condition:
        raise AssertionError(label)


def expect_error(function, label):
    global checks
    checks += 1
    try:
        function()
    except ValueError:
        return
    raise AssertionError(label)


def main():
    check(len(SECTORS) == 15, "15 planetary sectors")
    check(abs(OMEGA - 4.0 * 3.141592653589793) < 1e-12, "Omega")
    check(PSI0 == 1000.0, "Psi0")

    clean = {name: 1.0 for name in SECTORS}
    effective, deltas, composite, peak, fault = lattice_vector(clean)
    check(abs(composite - 1.0) < 1e-12, "clean composite neutral")
    check(peak == 1.0, "clean peak neutral")
    check(not fault, "clean frame")

    stressed = dict(clean, electric=2.0)
    effective, deltas, composite, peak, fault = lattice_vector(stressed)
    check(effective["water"] > 1.0, "electric to water cascade")
    check(effective["hospitals"] > 1.0, "electric to hospitals cascade")
    check(composite > 1.0, "stress raises composite")
    check("electric_to_water" in deltas, "cascade delta recorded")

    for bad in (
        None,
        [],
        "bad",
        -1.0,
        100001.0,
        True,
        float("nan"),
        float("inf"),
        10**1000,
    ):
        values, fault = validate_frame({"electric": bad})
        check(values["electric"] == 1.0, "bad ratio neutralized")
        check(fault, "bad ratio flagged")
    values, fault = validate_frame(dict(clean, unknown=1.0))
    check(fault, "unknown sector flagged")

    grid = encode_q9_lattice(clean)
    check(len(grid) == 3 and all(len(row) == 4 for row in grid), "Q9 grid shape")
    check(is_q9_codeword(grid), "Q9 grid codeword")
    row_sums, column_sums = q9_syndrome(grid)
    check(all(value == 0 for value in row_sums), "zero row syndrome")
    check(all(value == 0 for value in column_sums), "zero column syndrome")

    full_grid = encode_q9_full_lattice(clean)
    check(len(full_grid) == 4 and all(len(row) == 4 for row in full_grid),
          "full Q9 grid shape")
    check(is_q9_full_codeword(full_grid), "full Q9 grid codeword")
    rows, columns = q9_full_syndrome(full_grid)
    check(all(value == 0 for value in rows + columns), "full Q9 zero syndromes")
    for index, name in enumerate(SECTORS[:9]):
        changed = dict(clean, **{name: 1.5})
        full_changed = encode_q9_full_lattice(changed)
        check(full_changed[index // 3][index % 3] == q9_index(1.5),
              "full Q9 preserves " + name)
        check(full_changed != full_grid and is_q9_full_codeword(full_changed),
              "full Q9 includes " + name)
    check(encode_q9_lattice(dict(clean, police=1.5)) == grid,
          "legacy grid compatibility")
    for row in range(4):
        for column in range(4):
            damaged = [list(values) for values in full_grid]
            damaged[row][column] = (damaged[row][column] + 1) % 9
            check(not is_q9_full_codeword(damaged), "full Q9 detects a changed cell")
    expect_error(lambda: q9_full_syndrome(grid), "full Q9 rejects legacy shape")
    expect_error(lambda: encode_q9_full_lattice({}), "full Q9 rejects incomplete lattice")

    timer = SolAILattice(required_calm_ticks=3)
    first = timer.tick(stressed)
    check(first["alert_latch"] == 1, "stress trips latch")
    check(first["spike"] == 1, "electric stress spike")
    check(first["all_stop_request"] == 0, "never all-stop")
    check(verify_record(first), "seal verifies")
    check(len(first["q9_grid"]) == 3 and len(first["q9_full_grid"]) == 4,
          "records retain legacy and full Q9 grids")
    check(first["q9_full_codeword"] == 1, "record full Q9 codeword")
    altered_full = copy.deepcopy(first)
    altered_full["q9_full_grid"] = damaged
    check(not verify_record(altered_full), "modified full Q9 grid invalidates record seal")

    altered = copy.deepcopy(first)
    altered["calm_ticks"] = 99
    check(not verify_record(altered), "altered record rejected")
    malformed = dict(first, invalid=object())
    check(not verify_record(malformed), "unserializable record rejected")
    check(
        not verify_record({"value": float("nan"), "seal": "0" * 64}),
        "non-finite record rejected",
    )
    expect_error(
        lambda: seal_record({"value": float("nan")}),
        "non-finite record cannot be sealed",
    )

    timer.reset()
    calm = timer.tick(clean)
    check(calm["alert_latch"] == 1, "reset cannot release active latch")
    check(calm["calm_ticks"] == 1, "reset restarts calm-tick count")
    for _ in range(2):
        calm = timer.tick(clean)
    check(calm["alert_latch"] == 0, "three calm ticks clear latch")
    check(calm["calm_ticks"] == 0, "clear resets calm count")

    status_lattice = SolAILattice()
    initial_status = status_lattice.status_report()
    check(initial_status["state"] == "IDLE", "initial status is idle")
    check(
        initial_status["release"]["last_frame_blockers"] is None,
        "initial status has no evaluated frame",
    )
    status_record = status_lattice.tick(stressed)
    held_status = status_lattice.status_report()
    check(held_status["state"] == "HOLD", "status reports hold")
    check(
        "Peak exceeded the trip limit." in held_status["last_hold_triggers"]
        and "A rapid increase was detected in electric." in held_status["last_hold_triggers"],
        "status explains peak and spike triggers",
    )
    check(held_status["release"]["remaining_calm_ticks"] == 3, "three calm ticks needed")
    held_status["last_hold_triggers"].clear()
    check(status_lattice.status_report()["last_hold_triggers"], "status is an independent snapshot")
    check(verify_record(status_record), "status reporting preserves the sealed record")
    status_lattice.tick(dict(clean, police=1.2))
    threshold_status = status_lattice.status_report()
    check(
        "Peak is above the reset limit." in threshold_status["release"]["last_frame_blockers"],
        "above-reset value blocks calm progress without a fresh trip",
    )
    check(threshold_status["release"]["calm_ticks"] == 0, "above-reset tick is not calm")
    status_lattice.tick(dict(clean, police=1.15))
    check(
        status_lattice.status_report()["release"]["calm_ticks"] == 1,
        "value at reset limit counts as calm",
    )
    status_lattice.tick(clean)
    progress = status_lattice.status_report()
    check(progress["release"]["calm_ticks"] == 2, "status reports calm progress")
    check(progress["release"]["remaining_calm_ticks"] == 1, "status reports remaining ticks")
    check(progress["release"]["last_frame_blockers"] == [], "calm frame has no blockers")
    status_lattice.tick({"electric": float("nan")})
    fault_status = status_lattice.status_report()
    check(fault_status["release"]["calm_ticks"] == 0, "data fault resets calm progress")
    check(fault_status["release"]["remaining_calm_ticks"] == 3, "data fault restarts countdown")
    check(
        "The frame has a data-quality fault." in fault_status["release"]["last_frame_blockers"],
        "data fault shown as release blocker",
    )
    check(fault_status["last_hold_triggers"], "hold reason survives a non-trip frame")
    status_lattice.reset()
    reset_status = status_lattice.status_report()
    check(reset_status["state"] == "HOLD", "reset preserves reported hold")
    check(reset_status["release"]["last_frame_blockers"] is None, "reset invalidates last frame")
    check(reset_status["last_hold_triggers"], "reset preserves last hold triggers")
    for _ in range(3):
        status_lattice.tick(clean)
    released_status = status_lattice.status_report()
    check(released_status["state"] == "IDLE", "status reports release")
    check(released_status["release"]["remaining_calm_ticks"] == 0, "no ticks required when idle")
    check(not released_status["last_hold_triggers"], "released hold triggers cleared")

    spike_only = SolAILattice(trip_limit=5, reset_limit=2.5, required_calm_ticks=5)
    spike_only.tick(stressed)
    spike_status = spike_only.status_report()
    check(
        spike_status["last_hold_triggers"] == ["A rapid increase was detected in electric."],
        "spike-only hold explained",
    )
    check(spike_status["release"]["remaining_calm_ticks"] == 5, "custom calm count shown")
    check(spike_status["release"]["reset_limit"] == 2.5, "custom reset limit shown")
    high_cascade = SolAILattice(trip_limit=1000000, reset_limit=1000000)
    high_cascade.tick({"electric": 1000, "water": 99999})
    check(high_cascade.previous["water"] > 100000, "cascade exceeds raw input limit")
    rising = high_cascade.tick({"electric": 999, "water": 100000})
    check(rising["spike"] == 1, "spike uses previous effective value above raw input limit")
    check(
        high_cascade.status_report()["last_hold_triggers"] ==
        ["A rapid increase was detected in water."],
        "high cascade spike identifies affected sector",
    )
    falling = high_cascade.tick({"electric": 998, "water": 99999})
    check(falling["spike"] == 0, "decreasing high cascade is not a spike")

    fault_baseline = SolAILattice()
    fault_baseline.tick({"electric": 0})
    for bad_frame in ({"electric": float("nan")}, {"unknown": 1}):
        faulty = fault_baseline.tick(bad_frame)
        check(faulty["data_quality_flag"] == 1, "invalid baseline frame remains flagged")
        check(fault_baseline.previous["electric"] == 0, "fault does not replace valid baseline")
    rebound = fault_baseline.tick({"electric": 1})
    check(rebound["spike"] == 1 and rebound["state"] == "HOLD",
          "rebound after faults compares to last valid frame")
    check("A rapid increase was detected in electric." in
          fault_baseline.status_report()["last_hold_triggers"],
          "rebound after faults identifies the sector")
    check(fault_baseline.tick({"electric": 1})["spike"] == 0,
          "valid rebound updates the baseline")

    steady_baseline = SolAILattice(trip_limit=5, reset_limit=2.5)
    steady_baseline.tick({"electric": 2})
    steady_baseline.tick({"electric": float("nan")})
    check(steady_baseline.tick({"electric": 2})["spike"] == 0,
          "fault placeholder does not create a false spike")
    fault_with_stress = SolAILattice()
    fault_with_stress.tick({"electric": 0})
    partial_stress = fault_with_stress.tick({"electric": float("nan"), "gas": 2})
    check(partial_stress["data_quality_flag"] == 1 and partial_stress["state"] == "HOLD",
          "valid stress in a faulty frame still triggers hold")
    check(fault_with_stress.previous["electric"] == 0 and
          fault_with_stress.previous["gas"] == 1,
          "faulty frame leaves the entire baseline unchanged")
    composite_lattice = SolAILattice()
    composite_lattice.tick({name: 2.0 for name in SECTORS})
    check(
        "Composite exceeded the trip limit." in composite_lattice.status_report()["last_hold_triggers"],
        "composite trigger explained",
    )
    idle_fault = SolAILattice()
    idle_fault.tick({"electric": float("nan")})
    check(
        idle_fault.status_report()["state"] == "IDLE"
        and "blocks proposals" in idle_fault.status_report()["summary"],
        "idle data-quality fault is not mislabeled as hold",
    )

    timer.reset()
    held = timer.tick(stressed)
    check(
        timer.proposal_gate(held, votes=7, operator_approved=True)
        == "HOLD_LATTICE_ALERT",
        "latched lattice alert blocks proposal",
    )
    timer.reset()
    for _ in range(3):
        ready = timer.tick(clean)
    check(
        timer.proposal_gate(
            ready, votes=7, operator_chip_present=True,
            operator_approved=True, signature_valid=True,
        ) == "OPERATOR_APPROVED_EXECUTION_PERMITTED",
        "operator approval",
    )
    check(
        timer.proposal_gate(ready, 7, operator_approved=True)
        == "HOLD_NO_OPERATOR_CHIP",
        "omitted operator presence fails closed",
    )
    check(
        timer.proposal_gate(
            ready, 7, operator_chip_present=True, operator_approved=True
        ) == "HOLD_UNSIGNED",
        "omitted signature validity fails closed",
    )
    check(timer.proposal_gate(ready, 6) == "HOLD_QUORUM", "quorum hold")
    check(
        timer.proposal_gate(ready, 7, operator_chip_present=False)
        == "HOLD_NO_OPERATOR_CHIP",
        "chip hold",
    )
    check(timer.proposal_gate(ready, 7, law0_harm=True) == "DENIED_LAW_0", "Law 0 denial")
    check(timer.proposal_gate(ready, 7, law1_harm=True) == "DENIED_LAW_1", "Law 1 denial")
    check(timer.proposal_gate(ready, 7, all_stop=True) == "DENIED_ALL_STOP", "all-stop denial")
    check(
        timer.proposal_gate(ready, 7, operator_chip_present=True,
                            signature_valid=True, replay=True) == "HOLD_REPLAY",
        "replay hold",
    )
    check(
        timer.proposal_gate(ready, 7, operator_chip_present=True,
                            signature_valid=True, expired=True) == "HOLD_EXPIRED",
        "expired hold",
    )
    check(
        timer.proposal_gate(ready, 7, operator_chip_present=True,
                            signature_valid=False) == "HOLD_UNSIGNED",
        "unsigned hold",
    )
    check(timer.proposal_gate(altered, 7) == "HOLD_TAMPER", "tamper hold")
    bad_quality_timer = SolAILattice()
    bad_quality = bad_quality_timer.tick({"electric": float("nan")})
    check(
        bad_quality_timer.proposal_gate(bad_quality, 7, operator_approved=True)
        == "HOLD_DATA_QUALITY",
        "bad input quality blocks proposal",
    )
    for flag in (
        "operator_chip_present",
        "operator_approved",
        "law0_harm",
        "law1_harm",
        "all_stop",
        "signature_valid",
        "replay",
        "expired",
    ):
        check(
            timer.proposal_gate(ready, 7, **{flag: "false"})
            == "HOLD_INVALID_GATE_INPUT",
            "non-boolean gate flag rejected: " + flag,
        )

    fresh_timer = SolAILattice()
    first_ready = fresh_timer.tick(clean)
    next_ready = fresh_timer.tick(clean)
    approval = {
        "operator_chip_present": True,
        "operator_approved": True,
        "signature_valid": True,
    }
    check(
        fresh_timer.proposal_gate(first_ready, 7, **approval) == "HOLD_STALE_RECORD",
        "identical earlier tick cannot authorize",
    )
    check(
        fresh_timer.proposal_gate(next_ready, 7, **approval)
        == "OPERATOR_APPROVED_EXECUTION_PERMITTED",
        "latest clean tick can authorize",
    )
    foreign_ready = SolAILattice().tick(clean)
    check(
        fresh_timer.proposal_gate(foreign_ready, 7, **approval) == "HOLD_STALE_RECORD",
        "record from another lattice cannot authorize",
    )
    fresh_timer.tick(stressed)
    check(
        fresh_timer.proposal_gate(next_ready, 7, **approval) == "HOLD_STALE_RECORD",
        "earlier clean tick cannot authorize after stress",
    )
    fresh_timer.reset()
    check(
        fresh_timer.proposal_gate(next_ready, 7, **approval) == "HOLD_STALE_RECORD",
        "reset invalidates the previous record",
    )

    bad_ratio, bad_flag = validate_ratio(False)
    check(bad_ratio == 1.0 and bad_flag, "boolean ratio invalid")
    check(normalize_weights((1,) * 15)[0] == 1.0 / 15.0, "weights normalize")
    expect_error(lambda: normalize_weights((1,) * 14), "short weights rejected")
    for bad_weight in (float("nan"), float("inf"), 10**1000):
        expect_error(
            lambda bad_weight=bad_weight: normalize_weights(
                (1,) * 14 + (bad_weight,)
            ),
            "non-finite weight rejected",
        )
    expect_error(lambda: SolAILattice(trip_limit=1.1, reset_limit=1.2), "bad hysteresis rejected")
    expect_error(lambda: SolAILattice(required_calm_ticks=1), "calm ticks rejected")
    expect_error(
        lambda: SolAILattice(required_calm_ticks=2.5),
        "fractional calm ticks rejected",
    )
    expect_error(lambda: SolAILattice(spike_ratio=1.0), "spike ratio rejected")
    for name in ("trip_limit", "reset_limit", "spike_step", "spike_ratio", "prior_threshold"):
        expect_error(
            lambda name=name: SolAILattice(**{name: float("nan")}),
            "non-finite " + name + " rejected",
        )
    check(q9_index(float("nan")) == 0, "Q9 index neutralizes NaN")
    check(q9_index(10**1000) == 0, "Q9 index neutralizes oversized integer")
    expect_error(lambda: encode_q9_lattice([]), "non-mapping lattice rejected")
    expect_error(lambda: encode_q9_lattice({}), "incomplete lattice rejected")

    report = full_report()
    check(report["sectors"] == 15, "full report sector count")
    check(report["q9_units"] == 81, "Q9 lattice units")
    check(report["all_stop_request"] == 0, "report never all-stop")
    check(report["operator_chip_required"], "operator chip required")
    check(verify_record(report["record"]), "report record sealed")
    check(report["status"]["state"] == report["record"]["state"], "report includes status")

    demo = pathlib.Path(__file__).with_name("sol_lattice_demo.py")
    output = subprocess.run(
        [sys.executable, str(demo)], check=True, capture_output=True, text=True
    ).stdout
    check("Tick 1 - simulated stress: HOLD" in output, "demo shows stress hold")
    check("A rapid increase was detected in electric." in output, "demo explains hold")
    check("Calm progress: 1/3; 2 more required." in output, "demo shows first calm tick")
    check("Calm progress: 2/3; 1 more required." in output, "demo shows second calm tick")
    check("Tick 4 - neutral input 3: IDLE" in output, "demo shows release to idle")
    check("IDLE does not mean operator approval" in output, "demo states approval limit")

    def interactive_demo(text):
        return subprocess.run(
            [sys.executable, str(demo), "--interactive"],
            input=text, capture_output=True, text=True,
        )

    custom = interactive_demo("gas\n2\n")
    check(custom.returncode == 0 and "gas = 2" in custom.stdout, "demo accepts selected sector")
    check("detected in gas." in custom.stdout, "demo reports selected sector spike")
    check("neutral input 3: IDLE" in custom.stdout, "custom scenario recovers")
    neutral_demo = interactive_demo("water\n1\n")
    check(neutral_demo.returncode == 0, "neutral scenario succeeds")
    check("simulated input: IDLE" in neutral_demo.stdout, "neutral scenario remains idle")
    check("HOLD cleared" not in neutral_demo.stdout, "idle scenario does not claim release")
    low = interactive_demo("electric\n0\n")
    check(low.returncode == 0, "low input scenario succeeds")
    check("neutral input 4: IDLE" in low.stdout, "neutral rebound spike gets full recovery")
    invalid_sector = interactive_demo("not_a_sector\n")
    check(invalid_sector.returncode != 0 and "unknown sector" in invalid_sector.stderr,
          "unknown sector rejected")
    invalid_value = interactive_demo("electric\nnan\n")
    check(invalid_value.returncode != 0 and "finite number" in invalid_value.stderr,
          "non-finite demo value rejected")
    missing_input = interactive_demo("")
    check(missing_input.returncode != 0 and "input ended" in missing_input.stderr,
          "incomplete interactive input rejected")

    with tempfile.TemporaryDirectory() as temp_dir:
        output_path = pathlib.Path(temp_dir) / "scenario.json"
        exported = subprocess.run(
            [sys.executable, str(demo), "--interactive", "--output", str(output_path)],
            input="electric\n0\n", capture_output=True, text=True,
        )
        check(exported.returncode == 0 and output_path.exists(), "demo saves requested report")
        report_data = json.loads(output_path.read_text(encoding="utf-8"))
        timeline = report_data["timeline"]
        check(report_data["simulation_only"], "export identifies simulated data")
        check(report_data["scenario"]["sector"] == "electric"
              and report_data["scenario"]["value"] == 0.0, "export records chosen input")
        check([entry["status"]["state"] for entry in timeline]
              == ["IDLE", "HOLD", "HOLD", "HOLD", "IDLE"], "export preserves rebound timeline")
        check(timeline[0]["input"]["electric"] == 0.0
              and timeline[1]["input"]["electric"] == 1.0, "export records actual frames")
        check(all(verify_record(entry["record"]) for entry in timeline),
              "export preserves complete simulation records")
        svg_path = pathlib.Path(temp_dir) / "timeline.svg"
        visual = subprocess.run(
            [sys.executable, str(demo), "--interactive", "--timeline-svg", str(svg_path)],
            input="electric\n0\n", capture_output=True, text=True,
        )
        check(visual.returncode == 0 and svg_path.exists(), "demo saves visual timeline")
        svg = ET.parse(svg_path).getroot()
        svg_text = " ".join(svg.itertext())
        check("Advisory only" in svg_text and "no hardware control" in svg_text,
              "visual timeline states simulation limits")
        for entry in timeline:
            tick = entry["record"]["tick_number"]
            card = svg.find(".//{{http://www.w3.org/2000/svg}}g[@id='tick-{}']".format(tick))
            check(card is not None, "visual timeline includes each tick")
            text = " ".join(card.itertext())
            check(entry["status"]["state"] in text, "visual timeline shows actual state")
            check(entry["simulated_proposal_gate"] in text,
                  "visual timeline shows simulated proposal gate")
            check(all("{}: {}".format(name, format(entry["input"][name], ".8g")) in text
                      for name in SECTORS), "visual timeline shows sector inputs")
        rebound = svg.find(".//{http://www.w3.org/2000/svg}g[@id='tick-2']")
        rebound_text = " ".join(rebound.itertext())
        check("Last HOLD triggers" in rebound_text and "Current release blockers" in rebound_text
              and "rapid increase was detected in electric" in rebound_text,
              "visual timeline shows rebound and current blocker")
        calm = svg.find(".//{http://www.w3.org/2000/svg}g[@id='tick-3']")
        check("Current release blockers: None." in " ".join(calm.itertext()),
              "visual timeline distinguishes remembered trigger from current blockers")
        svg_original = svg_path.read_bytes()
        refused_svg = subprocess.run(
            [sys.executable, str(demo), "--timeline-svg", str(svg_path)],
            capture_output=True, text=True,
        )
        check(refused_svg.returncode != 0 and "Could not save visual timeline" in refused_svg.stderr
              and svg_path.read_bytes() == svg_original, "visual timeline never overwrites")
        invalid_svg = subprocess.run(
            [sys.executable, str(demo), "--timeline-svg", str(pathlib.Path(temp_dir) / "bad.txt")],
            capture_output=True, text=True,
        )
        check(invalid_svg.returncode != 0 and ".svg extension" in invalid_svg.stderr,
              "visual timeline rejects non-SVG paths")
        neutral_svg = pathlib.Path(temp_dir) / "neutral.svg"
        neutral_visual = subprocess.run(
            [sys.executable, str(demo), "--interactive", "--timeline-svg", str(neutral_svg)],
            input="gas\n1\n", capture_output=True, text=True,
        )
        check(neutral_visual.returncode == 0, "neutral visual scenario succeeds")
        neutral_text = " ".join(ET.parse(neutral_svg).getroot().itertext())
        check("gas: 1" in neutral_text and "HOLD triggers" not in neutral_text,
              "neutral visual scenario does not invent HOLD")
        original = output_path.read_bytes()
        refused = subprocess.run(
            [sys.executable, str(demo), "--output", str(output_path)],
            capture_output=True, text=True,
        )
        check(refused.returncode != 0 and "Could not save" in refused.stderr,
              "export rejects an existing file")
        check(output_path.read_bytes() == original, "export never overwrites an existing file")
        missing_dir = subprocess.run(
            [sys.executable, str(demo), "--output",
             str(pathlib.Path(temp_dir) / "missing" / "report.json")],
            capture_output=True, text=True,
        )
        check(missing_dir.returncode != 0 and "Could not save" in missing_dir.stderr,
              "export reports unavailable destinations")

    sys.stdout.write("SOL_AI_LATTICE_PASS checks=" + str(checks) + "\n")


if __name__ == "__main__":
    main()
