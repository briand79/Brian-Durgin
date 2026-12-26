import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

BG = (0.04, 0.09, 0.18)
PANEL = (0.07, 0.14, 0.28)
FG = (0.92, 0.95, 1.0)
ACCENT = (0.45, 0.75, 1.0)
GOLD = (1.0, 0.8, 0.35)

LINES = [
    ("title", "EVENT HORIZON — EVENING FOLD-IN"),
    ("sub", "Master fold-in of the 2026-12-19 evening packages  ·  one block, before Chapter 2"),
    ("head", "FOLDED IN (was master-note only)"),
    ("row", "Kerr follow-ups: Kerr overtone excitation EM |B_2| peaks 0.588, grav 1.712 (a/M 0.99)"),
    ("row", "Spheroidal eigenvalue table: 55 rows, s = 0,-1,-2, max basis drift 1.1e-13"),
    ("row", "b2 correction closed: largest shift 0.11 percent, no sign changes, conclusions stand"),
    ("row", "Kerr Hawking EM/grav dominant mode: growth EM x83, grav x35,353 to a/M 0.99"),
    ("row", "QNM pseudospectrum: fundamentals stable (<1% at eps 0.01); overtones fragile"),
    ("row", "Fork tuning EM: 440 Hz selects 18.231 to 34.029 M_sun; forks sensors only"),
    ("row", "Kerr Hawking totals: at 0.99 scalar 1.8609e-4, EM 9.7192e-4, grav 1.6620e-2 /M^2"),
    ("row", "Superseded at a/M=0.99 — see CORRECTION_NOTE_2026-12-26: corrected totals scalar 2.24e-4, EM 1.07e-3, grav 1.78e-2 per 1/M²"),
    ("row", "Facet tolerance detail: corner gaps 14.92 / 5.79 / 1.49 mm; MC vs RSS within 2%"),
    ("head", "ALREADY IN THE MASTER (not duplicated)"),
    ("row", "WB-6 Kerr superradiance + Kerr tails (bus portion excluded — rulings block)"),
    ("row", "Facet + bus rulings block with facet headline results (sagitta, precision MC)"),
    ("row", "Five-layer fold-in incl. Kerr greybody EM/grav table (follow-ups re-verify it)"),
    ("row", "Q9 phase-fault correction excluded — not Event Horizon work"),
    ("head", "VERIFIED"),
    ("row", "Block present exactly once (line 715); WB-001 untouched (marker count 13 = 13)"),
    ("row", "New fingerprints once each: 1.8609e-4, 18.231; master 26,257 to 26,418 lines"),
    ("head", "STATUS"),
    ("row", "Paper / simulation only.  Negative-energy source OPEN — HOLD_SOURCE_OPEN."),
    ("row", "Superradiance and Hawking emission are not negative-energy sources."),
    ("foot", "Designs and rulings: Brian Durgin  ·  Code: Muse under his orders  ·  2026-12-19"),
]


def main():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=200)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1280)
    ax.set_ylim(0, 720)
    ax.axis("off")
    ax.add_patch(plt.Rectangle((24, 24), 1232, 672, facecolor=PANEL,
                               edgecolor=ACCENT, linewidth=2))
    y = 668
    for kind, text in LINES:
        if kind == "title":
            ax.text(640, y, text, ha="center", va="center", color=GOLD,
                    fontsize=25, fontweight="bold")
            y -= 34
        elif kind == "sub":
            ax.text(640, y, text, ha="center", va="center", color=ACCENT,
                    fontsize=13.5)
            y -= 40
        elif kind == "head":
            ax.text(56, y, text, ha="left", va="center", color=GOLD,
                    fontsize=15.5, fontweight="bold")
            y -= 27
        elif kind == "foot":
            ax.text(640, y, text, ha="center", va="center", color=ACCENT,
                    fontsize=11.5)
            y -= 24
        else:
            ax.text(72, y, text, ha="left", va="center", color=FG,
                    fontsize=12.8)
            y -= 25
    fig.savefig("CHEAT_SHEET_EVENING_FOLDIN_2026-12-19.png",
                facecolor=BG)


if __name__ == "__main__":
    main()
