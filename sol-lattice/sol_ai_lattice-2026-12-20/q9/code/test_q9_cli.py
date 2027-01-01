import json
import subprocess
import sys
from pathlib import Path

import pytest

CLI = Path(__file__).with_name("q9_cli.py")


def run_cli(*args):
    return subprocess.run([sys.executable, str(CLI), *args], capture_output=True, text=True, timeout=30)


def test_prime_report_and_output_file(tmp_path):
    output = tmp_path / "report.json"
    result = run_cli("prime", "--amplitudes", "1,0,0,0,0,0,0,0,0", "--output", str(output))
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert json.loads(output.read_text(encoding="utf-8")) == report
    assert report["result"]["probabilities"] == [1.0] + [0.0] * 8
    assert report["simulation_only"] and not report["hardware_control"]


def test_nine_units_seed_reproduces_probabilities_and_samples():
    first = run_cli("nine-units", "--seed", "31")
    second = run_cli("nine-units", "--seed", "31")
    third = run_cli("nine-units", "--seed", "32")
    assert first.returncode == second.returncode == third.returncode == 0
    assert first.stdout == second.stdout
    assert first.stdout != third.stdout
    report = json.loads(first.stdout)
    assert len(report["result"]["probabilities"]) == 9
    assert all(abs(sum(values) - 1) < 1e-12 for values in report["result"]["probabilities"])
    assert len(report["result"]["sampled_symbols"]) == 9
    assert not report["result"]["comparison"]["hardware_advantage_demonstrated"]


@pytest.mark.parametrize("scale", ["-1", "1e308", "5e-324"])
def test_signed_and_extreme_prime_amplitudes(scale):
    result = run_cli("prime", "--amplitudes=" + ",".join([scale] * 9))
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert all(abs(value - 1 / 9) < 1e-12 for value in report["result"]["probabilities"])


@pytest.mark.parametrize("args", [
    ("prime", "--amplitudes", "0,0,0,0,0,0,0,0,0"),
    ("prime", "--amplitudes", "nan,1,1,1,1,1,1,1,1"),
    ("prime", "--amplitudes", "1,2"),
    ("prime", "--seed", "1"),
    ("nine-units", "--seed", "-1"),
    ("nine-units", "--seed", "1.5"),
    ("nine-units", "--seed", "4294967296"),
    ("nine-units", "--amplitudes", "1,1,1,1,1,1,1,1,1"),
])
def test_invalid_cli_inputs_return_error(args):
    result = run_cli(*args)
    assert result.returncode != 0
    assert "error:" in result.stderr
    assert result.stdout == ""


def test_output_failure_is_reported(tmp_path):
    result = run_cli("prime", "--output", str(tmp_path / "missing" / "report.json"))
    assert result.returncode != 0
    assert "error:" in result.stderr
    assert result.stdout == ""
