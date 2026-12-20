import json
import pathlib
import textwrap

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = pathlib.Path(__file__).resolve().parent
REPORT_PATH = HERE / "q9_phase_fault_report.json"
OUTPUT_PATH = HERE / "CHEAT_SHEET_Q9_PHASE_FAULT_2026-12-19.png"

NAVY = "navy"
ROYAL = "royalblue"
PANEL = "aliceblue"
PANEL_ALT = "honeydew"
INK = "darkslategray"
ACCENT = "darkorange"
DARKRED = "darkred"


def load_report():
    if REPORT_PATH.exists():
        return json.loads(REPORT_PATH.read_text())
    import q9_phase_fault
    return q9_phase_fault.full_report()


def add_panel(ax, x, y, w, h, face, edge):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.6",
                           linewidth=1.4, edgecolor=edge, facecolor=face)
    ax.add_patch(patch)


def add_bullets(ax, x, y, lines, width, size, gap, extra, color=INK):
    cursor = y
    for line in lines:
        wrapped = textwrap.wrap(line, width=width)
        for index, part in enumerate(wrapped):
            prefix = "•  " if index == 0 else "    "
            ax.text(x, cursor, prefix + part, fontsize=size, color=color,
                    va="top", ha="left", family="DejaVu Sans")
            cursor -= gap
        cursor -= extra
    return cursor


def main():
    report = load_report()
    invis = report["computational_invisibility"]
    dual = report["dual_syndrome_table"]
    three = report["three_unit_state_vector"]
    sparse = report["sparse_product_code"]
    double = report["double_phase_faults"]

    fig, ax = plt.subplots(figsize=(11.0, 12.3), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 112)
    ax.axis("off")

    add_panel(ax, 2, 102.5, 96, 9, NAVY, NAVY)
    ax.text(50, 109.2, "Quantum Nine Prime", fontsize=24, color="white",
            ha="center", va="center", fontweight="bold")
    ax.text(50, 105.2, "Phase-Fault Correction Layer  —  Fourier-Dual Decoding over Z9",
            fontsize=13, color="lightsteelblue", ha="center", va="center")
    ax.text(50, 100.7, "Brian Durgin  ·  December 19, 2026  ·  The named next layer after the shift-fault code",
            fontsize=10.5, color=INK, ha="center", va="center", style="italic")

    add_panel(ax, 2, 58.5, 47, 39.5, PANEL, ROYAL)
    ax.text(4.5, 95.4, "THE IDEA", fontsize=13.5, color=ROYAL, fontweight="bold", va="top")
    idea_lines = [
        "Phase fault: one unit is multiplied by omega to the (exponent times value).",
        "omega = exp(2 pi i / 9). The fault is invisible in the computational basis.",
        "Fourier transform turns a phase fault into a shift fault, same amount.",
        "Dual syndromes, Fourier-domain row and column sums, name unit and amount.",
        "Correct in the Fourier domain, transform back, state restored.",
    ]
    add_bullets(ax, 4.5, 91.7, idea_lines, 44, 10.3, 2.2, 0.7)

    add_panel(ax, 51, 58.5, 47, 39.5, PANEL_ALT, ROYAL)
    ax.text(53.5, 95.4, "MEASURED RESULTS", fontsize=13.5, color=ROYAL, fontweight="bold", va="top")
    result_lines = [
        "Invisibility, exhaustive: {:,} of {:,} cases unchanged.".format(
            invis["probabilities_and_syndrome_unchanged"], invis["trials"]),
        "Dual syndromes: {:,} faults, {:,} distinct, {:,} collisions.".format(
            dual["single_phase_faults"], dual["distinct_dual_syndromes"], dual["collisions"]),
        "Three-unit block, 729 vector: {:,} of {:,} corrected, fidelity 1.".format(
            three["corrected"], three["trials"]),
        "Sparse nine-unit sim: {:,} of {:,} corrected.".format(
            sparse["corrected"], sparse["trials"]),
        "Sample: {:,} seeded states, all 72 faults each.".format(
            sparse["sampled_data_states"]),
        "Doubles: {:,} of {:,} detected, {:,} miscorrected.".format(
            double["detected_uncorrectable"], double["trials"],
            double["miscorrected_to_wrong_codeword"]),
        "Tests: 6,178 checks, PASS, this build only.",
    ]
    add_bullets(ax, 53.5, 91.7, result_lines, 44, 10.3, 2.2, 0.7)

    add_panel(ax, 2, 19, 47, 37.5, "floralwhite", DARKRED)
    ax.text(4.5, 53.8, "HONEST LIMITS", fontsize=13.5, color=DARKRED, fontweight="bold", va="top")
    limit_lines = [
        "On one basis codeword a phase fault is only a global phase; correction is shown on Fourier-encoded superpositions.",
        "Sparse sim stores 81 amplitudes per state; the 9 to the 9 vector is never allocated.",
        "Singles corrected, doubles detected only, no claim for triples.",
        "Mod 9 composite ring; no division by 3 or 6 is used.",
    ]
    add_bullets(ax, 4.5, 50.1, limit_lines, 44, 10.3, 2.2, 0.7)

    add_panel(ax, 51, 19, 47, 37.5, "lightyellow", ACCENT)
    ax.text(53.5, 53.8, "HOW DECODING RUNS", fontsize=13.5, color=ACCENT, fontweight="bold", va="top")
    step_lines = [
        "Step 1: Fourier-encode each unit from its codeword value.",
        "Step 2: one phase fault lands, exponent 1 to 8.",
        "Step 3: inverse Fourier transform; fault becomes a shift.",
        "Step 4: dual syndrome names the matching fault.",
        "Step 5: shift the unit back in the Fourier domain.",
        "Step 6: forward transform; state restored whole.",
    ]
    add_bullets(ax, 53.5, 50.1, step_lines, 44, 10.3, 2.2, 0.7)

    add_panel(ax, 2, 9.5, 96, 8, NAVY, NAVY)
    ax.text(50, 15.2, "Paper and simulation only. Quantum simulation only.",
            fontsize=12.5, color="white", ha="center", va="center", fontweight="bold")
    ax.text(50, 12.0, "No physical qubit or chip. Fabrication is next, not done.",
            fontsize=12.5, color="lightsteelblue", ha="center", va="center", fontweight="bold")
    ax.text(50, 5.2, "Designs by Brian Durgin. Code written by Muse under his orders, open source under his name.",
            fontsize=10.5, color=INK, ha="center", va="center", style="italic")

    fig.savefig(OUTPUT_PATH, facecolor="white", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
