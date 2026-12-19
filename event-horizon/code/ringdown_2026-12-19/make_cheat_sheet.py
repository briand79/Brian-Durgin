import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ringdown import LEAVER, WKB3, extract

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.patch.set_facecolor("#0b1020")
for ax in axes.flat:
    ax.set_facecolor("#121a33")
    ax.tick_params(colors="white")
    for s in ax.spines.values():
        s.set_color("#5a6b9a")
    ax.title.set_color("white"); ax.xaxis.label.set_color("white"); ax.yaxis.label.set_color("white")
    ax.grid(alpha=0.25)

results = {}
for ell, color in ((1, "#57c7ff"), (2, "#ffd257")):
    t, y, x, v, f = extract(ell)
    results[ell] = (t, y, x, v, f)
    ax = axes[0, 0]
    m = (t >= 20) & (t <= 120)
    ax.plot(t[m], y[m], color=color, lw=1.2, label=f"l={ell} waveform")
    fm = (t >= f["t0"]) & (t <= f["t1"])
    ax.plot(t[fm], f["model"](t[fm], *f["params"]), "--", color="white", lw=1.0)
    ax.set_title("Ringdown waveform at r*=25M (dashed = damped-sinusoid fit)")
    ax.set_xlabel("t / M"); ax.set_ylabel("Psi"); ax.legend(facecolor="#121a33", labelcolor="white")

t, y, x, v, f = results[2]
ax = axes[0, 1]
m = (t >= 35) & (t <= 120)
ax.semilogy(t[m], np.abs(y[m]) + 1e-12, color="#ffd257", lw=1.0, label="|Psi| l=2")
env = np.abs(f["amplitude"]) * np.exp(-abs(f["omega"].imag) * (t[m] - f["t0"]))
ax.semilogy(t[m], env, "--", color="white", lw=1.2,
            label=f"envelope exp(-t/tau), tau={f['tau']:.2f}M")
ax.set_title("Damping envelope (log scale)"); ax.set_xlabel("t / M"); ax.set_ylabel("|Psi|")
ax.legend(facecolor="#121a33", labelcolor="white")

ax = axes[1, 0]
for ell, color in ((1, "#57c7ff"), (2, "#ffd257")):
    _, _, xx, vv, _ = results[ell]
    m = (xx >= -15) & (xx <= 30)
    ax.plot(xx[m], vv[m], color=color, lw=1.6, label=f"V_l, l={ell}")
ax.set_title("Scalar potential V_l(r*) — peak near photon sphere r=3M")
ax.set_xlabel("r* / M"); ax.set_ylabel("V M^2"); ax.legend(facecolor="#121a33", labelcolor="white")

ax = axes[1, 1]; ax.axis("off")
lines = ["TIME-DOMAIN vs FREQUENCY-DOMAIN  (fundamental n=0, M=1)", ""]
for ell in (1, 2):
    f = results[ell][4]
    lines += [
        f"l={ell}  fit    wM = {f['omega'].real:.6f} {f['omega'].imag:+.6f}i",
        f"     Leaver wM = {LEAVER[ell].real:.6f} {LEAVER[ell].imag:+.6f}i",
        f"     err Re {f['err_re_pct']:.3f}%   err Im {f['err_im_pct']:.3f}%",
        f"     Q = {f['Q']:.3f}   tau = {f['tau']:.2f} M   resid {f['rel_residual']:.1e}",
        f"     Prony wM = {f['prony_omega'].real:.6f} {f['prony_omega'].imag:+.6f}i", ""]
lines += [f"WKB-3 (record) l=2: {WKB3[2].real:.5f} {WKB3[2].imag:+.5f}i",
          "Fit window t=50-100M, dx=0.05M, Courant 0.9, Mur boundaries.",
          "Tests 10/10 PASS. Paper/simulation only.",
          "Negative-energy source OPEN. Manufacturing CLOSED."]
ax.text(0.02, 0.98, "\n".join(lines), va="top", ha="left", color="white",
        fontsize=12.5, family="monospace")

fig.suptitle("EVENT HORIZON — SCALAR RINGDOWN / QNM EXTRACTION  •  Brian Durgin  •  2026-12-19",
             color="white", fontsize=17, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig("CHEAT_SHEET_RINGDOWN_2026-12-19.png", dpi=130, facecolor=fig.get_facecolor())
print("saved CHEAT_SHEET_RINGDOWN_2026-12-19.png")
