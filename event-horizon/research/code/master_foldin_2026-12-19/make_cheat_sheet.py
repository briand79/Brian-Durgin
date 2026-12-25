import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BG=(0.043,0.063,0.125); PANEL=(0.071,0.102,0.200); EDGE=(0.353,0.420,0.604)
fig, axes = plt.subplots(2,2,figsize=(16,10)); fig.patch.set_facecolor(BG)
for ax in axes.flat:
    ax.set_facecolor(PANEL); ax.tick_params(colors="white")
    for s in ax.spines.values(): s.set_color(EDGE)
    ax.title.set_color("white"); ax.xaxis.label.set_color("white"); ax.yaxis.label.set_color("white")
    ax.grid(alpha=0.25)

# 1 Kerr excitation |B| vs spin
spins=[0,0.3,0.6,0.9,0.99]
scalar_B=[-0.150670+0.022814j,-0.151822-0.002976j,-0.138212-0.048256j,-0.036237-0.103802j,0.029255-0.027549j]
grav_B=[0.126902+0.020315j,0.105901+0.055368j,0.049685+0.096747j,-0.098707-0.021696j,-0.048050+0.032944j]
ax=axes[0,0]
ax.plot(spins,[abs(b) for b in scalar_B],"o-",color=(0.341,0.780,1.0),lw=2,label="scalar l=m=1 |B|")
ax.plot(spins,[abs(b) for b in grav_B],"s-",color=(1.0,0.824,0.341),lw=2,label="grav l=m=2 |B| (SN)")
ax.set_title("1. Kerr excitation B: |B| falls with spin (26/26)"); ax.set_xlabel("a/M"); ax.set_ylabel("|B|")
ax.legend(facecolor=PANEL,labelcolor="white")

# 2 overtone |B_n|
ax=axes[0,1]; n=[0,1,2]; w=0.25
for i,(lab,vals,c) in enumerate([("scalar l=1",[0.15238796,0.19103015,0.12822721],(0.341,0.78,1.0)),
                                  ("scalar l=2",[0.12010776,0.26664811,0.28974371],(0.498,1.0,0.659)),
                                  ("grav l=2",[0.12851816,0.22877832,0.19093806],(1.0,0.478,0.478))]):
    ax.bar([x+(i-1)*w for x in n],vals,width=w,color=c,label=lab)
ax.set_xticks(n); ax.set_title("2. Overtone excitation |B_n|: |B1|>|B0| all families (15/15)")
ax.set_xlabel("overtone n"); ax.set_ylabel("|B_n|"); ax.legend(facecolor=PANEL,labelcolor="white")

# 3 higher modes / near extremal Re vs -Im
ax=axes[1,0]
modes=[("scalar l=m=3 .99",1.3686344933,0.0302444534),("scalar l=m=4 .99",1.8110574209,0.0300345642),
       ("EM l=m=3 .99",1.3554898426,0.0298602615),("EM l=m=4 .99",1.8005860500,0.0298219906),
       ("grav l=m=3 .99",1.3230831156,0.0294026680),("grav l=m=4 .99",1.7731362936,0.0294746608),
       ("scalar l=m=1 .999",0.5033441956,0.0175188955),("grav l=m=2 .999",0.9558544196,0.0105305890)]
offsets=[(-70,8),(-70,8),(6,-14),(6,-14),(-64,-16),(-64,-16),(6,4),(6,4)]
for (lab,re,im),off in zip(modes,offsets):
    ax.plot(re,im,"o",ms=9); ax.annotate(lab,(re,im),color="white",fontsize=8,xytext=off,textcoords="offset points")
ax.set_title("4. Higher modes l=m=3,4 + near-extremal QNM omega M (21/21)")
ax.set_xlabel("Re omega M"); ax.set_ylabel("-Im omega M (damping)")

# 4 text panel: ringdown + greybody + flag
ax=axes[1,1]; ax.axis("off")
lines=["MASTER FOLD-IN 2026-12-19 — five packages, one block",
"after delegated rulings, before Chapter 2. WB-001 untouched.","",
"3. Kerr ringdown l=m=1 (16/16), A frozen at 2, NOT full 2+1:",
"   a/M=0.9 fit 0.437907-0.072836i vs WB-4 Leaver",
"   Re err <=0.17%, Im err <=1.375% (frozen-A model error).","",
"5. Kerr greybody + overtone fit (15/15):",
"   Gamma<0 exactly for omega < m Omega_H (superradiant).",
"   grav a/M=0.99 Gamma_min -0.547555 = 54.8% amplification,",
"   rotational energy, NOT a negative-energy source.",
"   Overtone fit RMS improves ~190-400x early (n=0+1+2+tail).","",
"FLAG: prior excitation/greybody Kerr basis b2 off by +a^2;",
"prior Kerr greybody a>0 may shift slightly. Recorded in",
"master, NOT silently fixed. a=0 values unaffected.","",
"Paper/simulation only. Source OPEN. Manufacturing CLOSED.",
"Forks sensors only. Nothing posted."]
ax.text(0.02,0.98,"\n".join(lines),va="top",ha="left",color="white",fontsize=11,family="monospace")
fig.suptitle("EVENT HORIZON — MASTER FOLD-IN CHEAT SHEET 2026-12-19",color="white",fontsize=17)
fig.tight_layout(rect=[0,0,1,0.96])
fig.savefig("CHEAT_SHEET_MASTER_FOLDIN_2026-12-19.png",dpi=110,facecolor=BG)
print("saved")
