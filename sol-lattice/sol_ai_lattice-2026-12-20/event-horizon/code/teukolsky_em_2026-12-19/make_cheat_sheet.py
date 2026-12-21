import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
fig, ax = plt.subplots(figsize=(12, 7))
fig.patch.set_facecolor("#0b1026"); ax.set_facecolor("#0b1026"); ax.axis("off")
ax.text(0.5, 0.94, "TEUKOLSKY EM  s = ±1  KERR QNM", ha="center", color="#ffd75e", fontsize=22, weight="bold")
ax.text(0.5, 0.87, "Brian Durgin  •  2026-12-19  •  l = m = 1 fundamental  •  paper / simulation", ha="center", color="white", fontsize=12)
lines = [
 "Full angular basis (no parity cut) + Leaver continued fraction, depth 3000.",
 "",
 "a/M      ωM  (s = −1 and s = +1 identical)",
 "0.00     0.248263 − 0.092488i    = published Schwarzschild EM",
 "0.30     0.271885 − 0.090535i",
 "0.60     0.308545 − 0.085332i",
 "0.90     0.387581 − 0.065625i",
 "0.99     0.463399 − 0.031292i",
 "",
 "Isospectrality: |ω(+1) − ω(−1)| < 1e-9;  A(−1) − A(+1) = 2 exactly.",
 "Tests 8/8 PASS. Vacuum test-field Maxwell on Kerr, M = 1.",
 "Moves no Event Horizon formula/design. Source open. Manufacturing closed.",
]
ax.text(0.06, 0.78, "\n".join(lines), ha="left", va="top", color="white", fontsize=14, family="monospace", linespacing=1.7)
plt.tight_layout()
out_dir = os.environ.get("TEUKOLSKY_EM_OUTPUT_DIR", os.path.dirname(os.path.abspath(__file__)))
os.makedirs(out_dir, exist_ok=True)
plt.savefig(os.path.join(out_dir, "CHEAT_SHEET_TEUKOLSKY_EM_2026-12-19.png"), dpi=200, facecolor=fig.get_facecolor())
print("cheat sheet written")
