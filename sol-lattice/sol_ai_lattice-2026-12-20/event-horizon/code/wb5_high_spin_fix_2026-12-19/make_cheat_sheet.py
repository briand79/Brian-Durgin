import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
fig, ax = plt.subplots(figsize=(12, 7))
fig.patch.set_facecolor("#0b1026")
ax.set_facecolor("#0b1026")
ax.axis("off")
ax.text(0.5, 0.94, "WB-5  HIGH-SPIN FIX  s = ±2", ha="center", color="#ffd75e", fontsize=22, weight="bold")
ax.text(0.5, 0.87, "Brian Durgin  •  2026-12-19  •  l = m = 2 fundamental  •  paper / simulation", ha="center", color="white", fontsize=12)
lines = [
    "Bug: cos²θ built after same-parity cut — l±1 couplings dropped.",
    "Fix: full angular basis + Leaver continued fraction, depth 3000.",
    "",
    "a/M      ωM  (s = −2, s = +2 same)        published",
    "0.00     0.373672 − 0.088962i            exact",
    "0.30     0.419527 − 0.087729i            match",
    "0.60     0.494045 − 0.083765i            match",
    "0.90     0.671614 − 0.064869i            match  (was 0.675231)",
    "0.99     0.870893 − 0.029390i            match  (was unverified)",
    "",
    "Diff vs published table < 6e-7 = table rounding. Tests 7/7 PASS.",
    "Moves no Event Horizon formula/design. Source open. Manufacturing closed.",
]
ax.text(0.06, 0.78, "\n".join(lines), ha="left", va="top", color="white", fontsize=14, family="monospace", linespacing=1.7)
plt.tight_layout()
out_dir = os.environ.get("WB5_CHEAT_SHEET_OUTPUT_DIR", os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out_dir, exist_ok=True)
plt.savefig(os.path.join(out_dir, "CHEAT_SHEET_WB5_HIGH_SPIN_FIX_2026-12-19.png"), dpi=200, facecolor=fig.get_facecolor())
