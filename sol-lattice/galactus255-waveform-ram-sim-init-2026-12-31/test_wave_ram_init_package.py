import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY = HERE / "wave_ram_init_summary_2026-12-31.json"
TB = HERE / "tb_wave_ram_init.v"


def load_summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def test_control_reproduces_the_finding():
    summary = load_summary()
    assert summary["control"]["finding_reproduced"] is True
    assert summary["control"]["uart_tx_x_cycles"] > 0
    assert "xxxx" in summary["control"]["wave_read_value"]


def test_fixed_build_reads_clean_zero():
    summary = load_summary()
    assert summary["fixed"]["clean"] is True
    assert summary["fixed"]["wave_read_value"] == "00000000"
    assert summary["fixed"]["uart_tx_x_cycles"] == 0


def test_bench_carries_the_init():
    text = TB.read_text(encoding="utf-8")
    assert "WAVE_INIT" in text
    assert "g_ch[ginit].bank[wi]" in text
    assert "8'h1B" in text
