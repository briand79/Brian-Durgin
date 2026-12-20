import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(12, 8))
fig.patch.set_facecolor((0.043, 0.063, 0.149))
ax.set_facecolor((0.043, 0.063, 0.149))
ax.axis("off")
ax.text(0.5, 0.97, "HIGHER MODES l=m=3, 4  +  NEAR-EXTREMAL QNMs",
        ha="center", color=(1.0, 0.843, 0.369), fontsize=22, weight="bold")
ax.text(0.5, 0.935,
        "Brian Durgin  |  2026-12-19  |  Leaver continued fraction  |  "
        "paper / simulation only",
        ha="center", color="white", fontsize=12)
lines = [
    "FUNDAMENTALS n=0, omega M          l=m=3                  l=m=4",
    "SCALAR s=0",
    "a/M 0.00    0.675366 - 0.096500i    0.867416 - 0.096392i",
    "    0.30    0.755047 - 0.095594i    0.973539 - 0.095493i",
    "    0.60    0.876317 - 0.090957i    1.135945 - 0.090837i",
    "    0.90    1.130108 - 0.068627i    1.479981 - 0.068376i",
    "    0.99    1.368634 - 0.030244i    1.811057 - 0.030035i",
    "ELECTROMAGNETIC s=-1 (s=+1 identical)",
    "a/M 0.00    0.656899 - 0.095616i    0.853095 - 0.095860i",
    "    0.30    0.734562 - 0.094516i    0.957583 - 0.094839i",
    "    0.60    0.853508 - 0.089686i    1.118051 - 0.090059i",
    "    0.90    1.107115 - 0.067496i    1.461703 - 0.067679i",
    "    0.99    1.355490 - 0.029860i    1.800586 - 0.029822i",
    "GRAVITATIONAL s=-2",
    "a/M 0.00    0.599443 - 0.092703i    0.809178 - 0.094164i",
    "    0.30    0.672086 - 0.091267i    0.909242 - 0.092865i",
    "    0.60    0.786223 - 0.086385i    1.064981 - 0.087909i",
    "    0.90    1.044637 - 0.065463i    1.410416 - 0.066156i",
    "    0.99    1.323083 - 0.029403i    1.773136 - 0.029475i",
    "",
    "NEAR-EXTREMAL   scalar l=m=1             grav l=m=2",
    "a/M 0.990       0.493423 - 0.036712i     0.870893 - 0.029390i",
    "    0.995       0.499105 - 0.029271i     0.905664 - 0.021911i",
    "    0.999       0.503344 - 0.017519i     0.955854 - 0.010531i",
    "",
    "Higher l = higher pitch. Spin raises pitch, lowers damping.",
    "Grav a=0.999 sits 0.000392 below m x horizon omega (0.956246).",
    "Schwarzschild vs reference < 2e-9. Tests 21/21 PASS.",
    "Moves no Event Horizon formula/design. Source open. Manufacturing closed.",
]
ax.text(0.13, 0.905, "\n".join(lines), ha="left", va="top", color="white",
        fontsize=13, family="monospace", linespacing=1.55)
plt.tight_layout()
out = Path(__file__).resolve().parent / (
    "CHEAT_SHEET_HIGHER_MODES_EXTREMAL_2026-12-19.png")
plt.savefig(out, dpi=200, facecolor=fig.get_facecolor())
sys.stdout.write("saved " + str(out) + "\n")
