import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RTL = HERE.parent / "galactus255-selfcontained-ci-2026-12-30" / "rtl"
LOG_PATH = HERE / "wave_ram_init_results_2026-12-31.log"
SUMMARY_PATH = HERE / "wave_ram_init_summary_2026-12-31.json"
RTL_FILES = [
    "galactus255_board.v",
    "galactus255_top.v",
    "galactus_crypto.v",
    "chacha20_core.v",
    "poly1305_core.v",
    "sha256_core.v",
    "sha256_stream.v",
    "lms_verify.v",
    "aead_chacha20_poly1305.v",
    "sol_lattice_aead_rx.v",
    "sol_lattice_envelope.v",
    "eight_laws_gate.v",
    "qubit_pulse_sequencer.v",
    "redteam_monitor.v",
    "ledger_hash_chain.v",
    "sync_fifo.v",
    "uart_bus_bridge.v",
    "cdc_sync.v",
]


def run_variant(name, defines, workdir):
    out = Path(workdir) / ("tb_" + name + ".vvp")
    cmd = ["iverilog", "-g2012", "-I", str(RTL), "-o", str(out)]
    cmd.extend(defines)
    cmd.append(str(HERE / "tb_wave_ram_init.v"))
    cmd.extend(str(RTL / name) for name in RTL_FILES)
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    proc = subprocess.run(
        ["vvp", str(out)], capture_output=True, text=True, timeout=600
    )
    fields = {}
    for line in proc.stdout.splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and parts[0].startswith("WAVE"):
            fields[parts[0]] = parts[1]
        elif line.startswith("RESULT"):
            fields["RESULT"] = line.split(None, 1)[1]
    return fields


def main():
    with tempfile.TemporaryDirectory() as workdir:
        control = run_variant("control", [], workdir)
        fixed = run_variant("fixed", ["-DWAVE_INIT"], workdir)
    control_x = int(control.get("WAVE_X_CYCLES", "-1"))
    fixed_x = int(fixed.get("WAVE_X_CYCLES", "-1"))
    reproduced = control.get("RESULT") == "PASS" and control_x > 0
    fixed_ok = (
        fixed.get("RESULT") == "PASS"
        and fixed_x == 0
        and fixed.get("WAVE_READ_VALUE") == "00000000"
    )
    lines = [
        "Galactus-255 waveform RAM simulation init regression, 2026-12-31",
        "Control build (no init): read value "
        + str(control.get("WAVE_READ_VALUE"))
        + ", uart_tx X cycles "
        + str(control_x)
        + ", RESULT "
        + str(control.get("RESULT")),
        "Fixed build (testbench zero-init of all 16 banks): read value "
        + str(fixed.get("WAVE_READ_VALUE"))
        + ", uart_tx X cycles "
        + str(fixed_x)
        + ", RESULT "
        + str(fixed.get("RESULT")),
    ]
    LOG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    summary = {
        "finding": "galactus255-fuzz-fault-suite-2026-12-30 finding 3: WAVE_DATA read returns X in simulation",
        "date": "2026-12-31",
        "fix": "testbench-side zero initialization of all 16 waveform banks (256 x 16-bit each) in qubit_pulse_sequencer before the read; no RTL change",
        "control": {
            "wave_read_value": control.get("WAVE_READ_VALUE"),
            "uart_tx_x_cycles": control_x,
            "finding_reproduced": reproduced,
        },
        "fixed": {
            "wave_read_value": fixed.get("WAVE_READ_VALUE"),
            "uart_tx_x_cycles": fixed_x,
            "clean": fixed_ok,
        },
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("control reproduced:", reproduced)
    print("fixed clean:", fixed_ok)
    return 0 if (reproduced and fixed_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
