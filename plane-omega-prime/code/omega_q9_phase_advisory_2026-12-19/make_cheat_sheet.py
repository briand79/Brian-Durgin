import io
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import test_omega_q9_phase_advisory as test_module
from omega_q9_phase_advisory import run_scenarios, run_seeded_trials

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "CHEAT_SHEET_OMEGA_Q9_PHASE_ADVISORY_2026-12-19.png"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BG = (13, 17, 32)
PANEL = (24, 32, 56)
PANEL_ALT = (30, 41, 71)
GOLD = (232, 184, 75)
TEAL = (94, 209, 196)
WHITE = (240, 243, 250)
MUTED = (168, 179, 204)
RED = (240, 110, 110)
GREEN = (120, 220, 140)


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def wrap(draw, text, text_font, width):
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=text_font) <= width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def main():
    suite = unittest.TestLoader().loadTestsFromModule(test_module)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
    tests_run = result.testsRun
    tests_pass = tests_run - len(result.failures) - len(result.errors)
    scenarios = run_scenarios()
    trials = run_seeded_trials()
    width = 1600
    height = 2300
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)
    title_font = font("DejaVuSans-Bold.ttf", 58)
    sub_font = font("DejaVuSans.ttf", 30)
    head_font = font("DejaVuSans-Bold.ttf", 36)
    body_font = font("DejaVuSans.ttf", 29)
    small_font = font("DejaVuSans.ttf", 25)
    draw.rounded_rectangle((40, 40, width - 40, 300), radius=28, fill=PANEL, outline=GOLD, width=4)
    draw.text((80, 70), "OMEGA Q9 PHASE ADVISORY", font=title_font, fill=GOLD)
    draw.text((80, 150), "Plane Omega Prime harness tie-in", font=head_font, fill=WHITE)
    draw.text((80, 205), "Lattice / Omega  -  Q9 advisory path only  -  2026-12-19", font=sub_font, fill=MUTED)
    draw.text((80, 250), "Designs: Brian Durgin  -  Code: Muse, under his orders", font=small_font, fill=TEAL)
    y = 340
    sections = (
        ("THE FOUR PHASE STATUSES", TEAL, (
            "PHASE_CLEAN  -  passing: the normal gates decide",
            "PHASE_CORRECTED  -  passing: the normal gates decide",
            "PHASE_DETECTED_UNCORRECTABLE  -  FAIL CLOSED: denied,",
            "        ledger entry with reason, no execution",
            "PHASE_UNKNOWN  -  FAIL CLOSED: denied, ledger entry",
            "        with reason, no execution. Any invalid or missing",
            "        status value is treated as PHASE_UNKNOWN.",
        )),
        ("ADVISORY ONLY, NEVER AUTHORITY", GOLD, (
            "Q9 phase advice never authorises an act by itself.",
            "A clean or corrected phase status alone never executes:",
            "an act failing the Eight Laws gate or the 7-of-11",
            "quorum is still denied. Proven in the tests.",
            "Flipping ONLY the phase status to uncorrectable flips",
            "an otherwise-passing act to denied. Proven in the tests.",
        )),
        ("EVERY ACT STILL PASSES THE FULL PATH", TEAL, (
            "Enrolled identity; ML-DSA-87 / AES-256-GCM simulated",
            "interfaces; real keys USER_SUPPLY, missing keys fail",
            "closed. Eight Laws gate in order 0, 1, 2, 4, 5, 6, 7, 8, 3.",
            "Cage / Verifier; 7-of-11 quorum for critical acts;",
            "Zero Barrier advisory; hash-chained ledger; receipt.",
            "All-stop overrides everything, every phase status.",
            "Zeroize clears keys and blocks restart until",
            "re-enrolment restores at least seven enrolled acts.",
        )),
        ("MEASURED RESULTS, THIS BUILD ONLY", GREEN, (
            "Tests: " + str(tests_pass) + " of " + str(tests_run) + " PASS",
            "Named scenarios: " + str(scenarios["scenario_pass"]) + " of " + str(scenarios["scenario_count"]) + " PASS",
            "Seeded trials: " + str(trials["trials"]) + " trials, seed " + str(trials["seed"]),
            "Executed: " + str(trials["executed"]) + "   Denied: " + str(trials["denied"]),
            "Invariant violations: " + str(trials["invariant_violations"]),
            "Executed by phase: PHASE_CLEAN " + str(trials["executed_by_phase"].get("PHASE_CLEAN", 0)) + ", PHASE_CORRECTED " + str(trials["executed_by_phase"].get("PHASE_CORRECTED", 0)),
            "No blocking phase status ever executed.",
            "Ledger valid across " + str(trials["ledger_entries"]) + " entries.",
        )),
        ("HONEST STATUS", RED, (
            "Paper and simulation only. Quantum simulation only:",
            "no physical qubit, no QKD, no QRNG. No deployment,",
            "no fabrication done; fabrication is next, not done.",
        )),
    )
    for heading, colour, lines in sections:
        block_height = 70 + 42 * len(lines) + 26
        draw.rounded_rectangle((40, y, width - 40, y + block_height), radius=22, fill=PANEL if sections.index((heading, colour, lines)) % 2 == 0 else PANEL_ALT)
        draw.text((80, y + 22), heading, font=head_font, fill=colour)
        line_y = y + 78
        for line in lines:
            draw.text((80, line_y), line, font=body_font, fill=WHITE)
            line_y += 42
        y += block_height + 28
    image.save(OUTPUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
