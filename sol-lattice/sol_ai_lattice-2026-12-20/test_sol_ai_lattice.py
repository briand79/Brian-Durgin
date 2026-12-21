import copy
import sys

from sol_ai_lattice import (
    OMEGA,
    PSI0,
    SECTORS,
    SolAILattice,
    encode_q9_lattice,
    full_report,
    is_q9_codeword,
    lattice_vector,
    normalize_weights,
    q9_index,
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

    timer = SolAILattice(required_calm_ticks=3)
    first = timer.tick(stressed)
    check(first["alert_latch"] == 1, "stress trips latch")
    check(first["spike"] == 1, "electric stress spike")
    check(first["all_stop_request"] == 0, "never all-stop")
    check(verify_record(first), "seal verifies")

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

    sys.stdout.write("SOL_AI_LATTICE_PASS checks=" + str(checks) + "\n")


if __name__ == "__main__":
    main()
