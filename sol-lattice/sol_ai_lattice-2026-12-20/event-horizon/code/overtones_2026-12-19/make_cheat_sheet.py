import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

fig, ax = plt.subplots(figsize=(13, 8))
fig.patch.set_facecolor("#0b1026")
ax.set_facecolor("#0b1026")
ax.axis("off")
ax.text(0.5, 0.96, "KERR QNM OVERTONES  n = 1, 2", ha="center",
        color="#ffd75e", fontsize=23, weight="bold")
ax.text(0.5, 0.915,
        "Brian Durgin  •  2026-12-19  •  Leaver fraction inverted at level n  •  paper / simulation",
        ha="center", color="white", fontsize=12)
lines = [
    "SCALAR s=0, l=m=1            omega M",
    "a/M     n=0                    n=1                    n=2",
    "0.00    0.292936 - 0.097660i   0.264449 - 0.306257i   0.229539 - 0.540133i",
    "0.30    0.320126 - 0.096691i   0.296213 - 0.300325i   0.264776 - 0.524194i",
    "0.60    0.360285 - 0.092242i   0.342597 - 0.282981i   0.316845 - 0.486711i",
    "0.90    0.437234 - 0.071848i   0.427007 - 0.214961i   0.411436 - 0.356969i",
    "0.99    0.493423 - 0.036712i   0.483664 - 0.098799i   0.476333 - 0.216699i",
    "",
    "GRAVITATIONAL s=-2, l=m=2    omega M",
    "a/M     n=0                    n=1                    n=2",
    "0.00    0.373672 - 0.088962i   0.346711 - 0.273915i   0.301053 - 0.478277i",
    "0.30    0.419527 - 0.087729i   0.398390 - 0.268049i   0.361927 - 0.461260i",
    "0.60    0.494045 - 0.083765i   0.479807 - 0.253847i   0.454179 - 0.430315i",
    "0.90    0.671614 - 0.064869i   0.667658 - 0.195252i   0.659827 - 0.327518i",
    "0.99    0.870893 - 0.029390i   0.870645 - 0.088175i   0.870168 - 0.146966i",
    "",
    "Higher overtone = lower pitch, far stronger damping.",
    "Spin raises pitch, lowers damping. Grav modes crowd to m*Omega_H at 0.99.",
    "Schwarzschild vs published < 2e-6. Tests 17/17 PASS.",
    "Moves no Event Horizon formula/design. Source open. Manufacturing closed.",
]
ax.text(0.04, 0.86, "\n".join(lines), ha="left", va="top", color="white",
        fontsize=13.5, family="monospace", linespacing=1.65)
plt.tight_layout()
out_dir = os.environ.get("OVERTONES_OUTPUT_DIR", os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out_dir, exist_ok=True)
plt.savefig(os.path.join(out_dir, "CHEAT_SHEET_OVERTONES_2026-12-19.png"),
            dpi=200, facecolor=fig.get_facecolor())
print("saved")
