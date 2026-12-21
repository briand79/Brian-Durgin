import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

BG = (0.04, 0.09, 0.18)
PANEL = (0.07, 0.14, 0.28)
FG = (0.92, 0.95, 1.0)
ACCENT = (0.45, 0.75, 1.0)
GOLD = (1.0, 0.8, 0.35)

LINES = [
    ("title", "EVENT HORIZON — KERR FOLLOW-UPS"),
    ("sub", "Overtone excitation  ·  Greybody  ·  Spheroidal eigenvalues"),
    ("head", "OVERTONE EXCITATION B_n,  n = 1, 2  (new)"),
    ("row", "EM l=m=1:  |B_2| 0.109 → 0.292 → 0.588 → 0.422  (a/M 0 → 0.6 → 0.9 → 0.99)"),
    ("row", "Grav l=m=2:  |B_2| 0.191 → 0.423 → 1.562 → 1.712  (a/M 0 → 0.6 → 0.9 → 0.99)"),
    ("row", "Grav |B_1| reaches 0.579 at a/M = 0.9;  EM |B_1| peaks 0.379 at a/M = 0.9"),
    ("row", "a = 0 checks vs Regge-Wheeler:  EM to 3.1e-7,  grav to 2.7e-5"),
    ("head", "KERR GREYBODY  Gamma(omega)  (re-verified)"),
    ("row", "Gamma < 0 exactly inside 0 < omega < m Omega_H;  Gamma > 0 outside;  zero at band edge"),
    ("row", "Gamma_min grav:  -0.000597 (0.6)   -0.064201 (0.9)   -0.547555 (0.99)"),
    ("row", "Gamma_min EM:  -0.001046 (0.6)   -0.014451 (0.9)   -0.040652 (0.99)"),
    ("row", "Strongest superradiance: grav a/M 0.99, 54.8 percent amplification"),
    ("head", "SPHEROIDAL EIGENVALUES  A_{s,l,m}(a omega_QNM)  (new)"),
    ("row", "s = 0, -1, -2;  l = m up to 4;  fundamentals;  spins 0 to 0.99;  55 rows"),
    ("row", "Basis 30 vs 40 vs 50:  max drift 1.1e-13;  Leaver residuals at most 9.6e-14"),
    ("row", "A(s=0, l=m=1, a/M 0.99) = 1.952287 + 0.007179i"),
    ("row", "A(s=-2, l=m=2, a/M 0.99) = 1.119645 + 0.117954i"),
    ("head", "TESTS"),
    ("row", "22/22 PASS  —  test_kerr_followups.py  (build-specific count)"),
    ("head", "STATUS"),
    ("row", "Paper / simulation only.  Negative-energy source OPEN — HOLD_SOURCE_OPEN."),
    ("row", "Superradiance is not a negative-energy source.  Fabrication next, not done."),
    ("foot", "Designs: Brian Durgin  ·  Code: Muse under his orders  ·  2026-12-19"),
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
    fig.savefig("CHEAT_SHEET_KERR_FOLLOWUPS_2026-12-19.png",
                facecolor=BG)


if __name__ == "__main__":
    main()
