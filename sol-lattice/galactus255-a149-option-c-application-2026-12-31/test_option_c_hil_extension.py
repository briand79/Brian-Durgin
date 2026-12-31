import pytest

from core import Refused
from hil_rig import (
    ResetSync,
    StrobeCapture,
    ThreeFlopSynchronizer,
    cdc_regression,
    hil_report,
)


def test_baseline_66_checks_preserved():
    result = cdc_regression()
    assert result["baseline_checks"] == 66
    assert result["baseline_passed"]
    assert result["synchronizer_outputs"] == [0, 1, 1, 0, 0, 1]
    assert result["latency_bounds_ns"] == {"min_ns": 10, "max_ns": 20, "stages": 2}


def test_option_c_extension_totals():
    result = cdc_regression()
    assert result["option_c_checks"] == 17
    assert result["checks"] == 83
    assert result["option_c_passed"]
    assert result["passed"]


def test_three_flop_tier():
    result = cdc_regression()
    assert result["three_flop_outputs"] == [0, 0, 1, 1, 0, 0]
    assert result["three_flop_latency_bounds_ns"] == {"min_ns": 20, "max_ns": 30, "stages": 3}
    mesh = ThreeFlopSynchronizer(40, 10, initial=1)
    assert [mesh.step(value) for value in (1, 0, 0, 0)] == [1, 1, 1, 0]
    with pytest.raises(Refused):
        ThreeFlopSynchronizer(0, 10)


def test_strobe_capture_tiers():
    sol = StrobeCapture(9, 3)
    hits = [index for index in range(8) if sol.step(1, (1 << 8) | 0xA5)]
    assert hits == [3]
    assert sol.data == (1 << 8) | 0xA5
    adc = StrobeCapture(20, 2)
    hits = [index for index in range(6) if adc.step(1, (0x5 << 16) | 0xBEEF)]
    assert hits == [2]
    assert adc.data >> 16 == 0x5
    assert adc.data & 0xFFFF == 0xBEEF
    with pytest.raises(Refused):
        StrobeCapture(9, 4)


def test_reset_sync_model():
    reset = ResetSync()
    assert reset.asserted()
    assert [reset.step() for _ in range(4)] == [True, True, True, False]
    reset.step()
    reset.step()
    assert reset.release_inputs(False, True)
    assert reset.asserted()
    assert [reset.step() for _ in range(4)] == [True, True, True, False]


def test_regression_contract_kept():
    with pytest.raises(Refused):
        cdc_regression(depth=12)
    assert hil_report()["passed"]
