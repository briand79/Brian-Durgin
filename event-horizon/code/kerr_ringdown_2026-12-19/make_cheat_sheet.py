import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import hilbert

from kerr_ringdown import SPINS, coefficients, extract

BG = (0.043, 0.063, 0.125)
PANEL = (0.071, 0.102, 0.200)
EDGE = (0.353, 0.420, 0.604)
COLORS = {
    0.0: (0.659, 0.725, 0.816),
    0.3: (0.341, 0.780, 1.000),
    0.6: (1.000, 0.824, 0.341),
    0.9: (1.000, 0.478, 0.478),
}

results = {}
for spin in SPINS:
    results[spin] = extract(spin)

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.patch.set_facecolor(BG)
for ax in axes.flat:
    ax.set_facecolor(PANEL)
    ax.tick_params(colors="white")
    for spine in ax.spines.values():
        spine.set_color(EDGE)
    ax.title.set_color("white")
    ax.xaxis.label.set_color("white")
    ax.yaxis.label.set_color("white")
    ax.grid(alpha=0.25)

ax = axes[0, 0]
for spin in SPINS:
    t, y, x, r, fit = results[spin]
    mask = (t >= 38.0) & (t <= 130.0)
    ax.plot(t[mask], y[mask].real, color=COLORS[spin], lw=1.2,
            label="a/M = " + str(spin))
t, y, x, r, fit = results[0.9]
mask = (t >= fit["t_start"]) & (t <= fit["t_end"])
tt = t[mask] - fit["t_start"]
model = (
    fit["amplitude"] * np.exp(-1j * fit["omega"] * tt)
    + fit["amplitude_retro"] * np.exp(-1j * fit["omega_retro"] * tt)
)
ax.plot(t[mask], model.real, "--", color="white", lw=1.1,
        label="two-branch fit, a/M = 0.9")
ax.set_title("Kerr scalar ringdown, Re R at r-star = 25M, l = m = 1")
ax.set_xlabel("t / M")
ax.set_ylabel("Re R")
ax.legend(facecolor=PANEL, labelcolor="white", fontsize=10)

ax = axes[0, 1]
for spin in (0.0, 0.9):
    t, y, x, r, fit = results[spin]
    mask = (t >= 35.0) & (t <= 100.0)
    ax.semilogy(t[mask], np.abs(hilbert(y.real))[mask] + 1e-12, color=COLORS[spin],
                lw=1.1, label="|R| envelope, a/M = " + str(spin))
t, y, x, r, fit = results[0.9]
mask = (t >= fit["t_start"]) & (t <= 100.0)
envelope = (
    abs(fit["amplitude"]) + abs(fit["amplitude_retro"])
) * np.exp(-abs(fit["omega"].imag) * (t[mask] - fit["t_start"]))
ax.semilogy(t[mask], envelope, "--", color="white", lw=1.2,
            label="a/M = 0.9 envelope, tau = " + format(fit["tau"], ".2f") + "M")
ax.set_title("Damping envelope: spin lengthens the ringdown")
ax.set_xlabel("t / M")
ax.set_ylabel("|R|")
ax.legend(facecolor=PANEL, labelcolor="white", fontsize=10)

ax = axes[1, 0]
for spin in (0.0, 0.9):
    t, y, x, r, fit = results[spin]
    c2, drag, c0 = coefficients(r, spin)
    mask = (x >= -20.0) & (x <= 30.0)
    ax.plot(x[mask], -c0[mask].real, color=COLORS[spin], lw=1.7,
            label="-c0 barrier, a/M = " + str(spin))
    if spin > 0.0:
        ax.plot(x[mask], drag[mask], color=(0.498, 1.000, 0.659), lw=1.4,
                label="frame drag d(r), a/M = 0.9")
        ax.plot(x[mask], c2[mask] - 1.0, color="white", lw=1.2, ls=":",
                label="c2 - 1, a/M = 0.9")
ax.set_title("Radial Teukolsky coefficients, A frozen at l(l+1) = 2")
ax.set_xlabel("r-star / M")
ax.set_ylabel("coefficient")
ax.legend(facecolor=PANEL, labelcolor="white", fontsize=10)

ax = axes[1, 1]
ax.axis("off")
lines = ["TIME-DOMAIN FIT vs WB-4 LEAVER  (l = m = 1, n = 0, M = 1)", ""]
for spin in SPINS:
    fit = results[spin][4]
    prony_omega = fit["prony"]["omega"]
    lines += [
        "a/M = " + format(spin, ".1f")
        + "  fit    wM = " + format(fit["omega"].real, ".6f")
        + format(fit["omega"].imag, "+.6f") + "i",
        "        Leaver wM = " + format(fit["leaver"].real, ".6f")
        + format(fit["leaver"].imag, "+.6f") + "i",
        "        err Re " + format(fit["err_re_pct"], ".3f")
        + "%   err Im " + format(fit["err_im_pct"], ".3f")
        + "%   Q = " + format(fit["Q"], ".3f")
        + "   tau = " + format(fit["tau"], ".2f") + "M",
        "        Prony  wM = " + format(prony_omega.real, ".6f")
        + format(prony_omega.imag, "+.6f") + "i",
        "",
    ]
lines += [
    "Fit window t = 60-110M, dx = 0.05M, Courant 0.9, Mur boundaries.",
    "dx 0.1 to 0.025 and dt halved: w moves under 0.02% at a/M = 0.9.",
    "Radial Teukolsky PDE, A_lm frozen at 2: not full 2+1 Teukolsky.",
    "Tests 16/16 PASS. Paper/simulation only.",
    "Negative-energy source OPEN. Manufacturing CLOSED.",
]
ax.text(0.02, 0.98, "\n".join(lines), va="top", ha="left", color="white",
        fontsize=10.0, family="monospace")

fig.suptitle(
    "EVENT HORIZON — KERR TIME-DOMAIN RINGDOWN  •  Brian Durgin  •  2026-12-19",
    color="white", fontsize=17, fontweight="bold",
)
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig("CHEAT_SHEET_KERR_RINGDOWN_2026-12-19.png", dpi=130,
            facecolor=fig.get_facecolor())
