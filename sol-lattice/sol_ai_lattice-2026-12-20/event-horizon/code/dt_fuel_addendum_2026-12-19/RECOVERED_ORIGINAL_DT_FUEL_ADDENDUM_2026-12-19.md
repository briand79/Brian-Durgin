# EVENT HORIZON — Parametric D–T Fuel Burn & Neutron Wall-Loading Addendum

**Date:** 2026-12-19  
**Baseline:** Adopted 20-crystal / 40-bay paper fallback (`54.033 GW` record; `54.03375 GW` exact)  
**Status:** Paper/simulation addendum only. Manufacturing gate stays **CLOSED**. Negative-energy source remains **`HOLD_SOURCE_OPEN`**.

---

## 1. D–T Fuel Burn & Power Split

Scaling linearly from the pre-ruling 16-crystal audit baseline (`50.167 GW`: `7.70 kg/day` T, `5.14 kg/day` D, `40.19 GW` n, `9.98 GW` $\alpha$) up to the adopted `54.033 GW` record (**+7.71%** power increase).

For a D–T reaction ($\text{D} + \text{T} \rightarrow {^4\text{He}} + n + 17.6\text{ MeV}$):
* **Neutron share:** 80.1% ($14.1\text{ MeV}$)
* **Alpha share:** 19.9% ($3.5\text{ MeV}$)

| Parameter | 16-Crystal Baseline (`50.167 GW`) | 20-Crystal Record (`54.033 GW`, $\eta = 1.0$) | 20-Crystal Record (`108.066 GW` fusion, $\eta = 0.50$) |
| :--- | :---: | :---: | :---: |
| **Tritium (T) burn** | 7.70 kg/day | **8.29 kg/day** | **16.59 kg/day** |
| **Deuterium (D) burn** | 5.14 kg/day | **5.54 kg/day** | **11.07 kg/day** |
| **Total D–T fuel burn** | 12.84 kg/day | **13.83 kg/day** | **27.66 kg/day** |
| **Neutron power (80.1%)** | 40.19 GW | **43.28 GW** | **86.56 GW** |
| **Alpha power (19.9%)** | 9.98 GW | **10.75 GW** | **21.51 GW** |

*Note: Because the exact fusion-to-ledger conversion efficiency $\eta$ is still unruled, the $\eta = 0.50$ column shows the doubled fuel and neutron demand if half of fusion power reaches the ledger.*

---

## 2. Neutron Wall Loading (Spherical First Wall)

Using spherical surface area $A = 4\pi R^2$ at **43.28 GW** neutron power ($\eta = 1.0$) and **86.56 GW** ($\eta = 0.50$):

| Core Wall Radius ($R$) | Wall Surface Area ($4\pi R^2$) | 50.167 GW Loading | **54.033 GW Loading ($\eta = 1.0$)** | **54.033 GW Loading ($\eta = 0.50$)** |
| :--- | :---: | :---: | :---: | :---: |
| **2 m** | 50.27 m² | 800 MW/m² | **861 MW/m²** | **1,722 MW/m²** |
| **5 m** | 314.16 m² | 128 MW/m² | **138 MW/m²** | **276 MW/m²** |
| **10 m** | 1,256.64 m² | 32 MW/m² | **34.4 MW/m²** | **68.9 MW/m²** |
| **23 m** *(46 m bubble)* | 6,647.61 m² | — | **6.51 MW/m²** | **13.02 MW/m²** |

---

## 3. Exact Spherical Radius for 1.0 MW/m² Wall Loading

Solving for the spherical radius $R$ at target wall loading $q_n = 1.0\text{ MW/m}^2$:

$$A = 4\pi R^2 = \frac{P_n}{q_n} \implies R = \sqrt{\frac{P_n}{4\pi q_n}}$$

* **At $\eta = 1.0$ ($P_n = 43,280\text{ MW}$):**
  * Required area: $A = 43,280\text{ m}^2$
  * Required radius: $R = \sqrt{\frac{43,280}{4\pi}} \approx \mathbf{58.69\text{ m}}$ (**117.37 m** diameter)
* **At $\eta = 0.50$ ($P_n = 86,560\text{ MW}$):**
  * Required area: $A = 86,560\text{ m}^2$
  * Required radius: $R = 58.69 \times \sqrt{2} \approx \mathbf{83.00\text{ m}}$ (**165.99 m** diameter)

### Scale Comparison

| Configuration | Wall Radius ($R$) | Sphere Diameter ($2R$) | Wall Area ($4\pi R^2$) |
| :--- | :---: | :---: | :---: |
| **Ruled engine bubble** *(reference)* | 23.00 m | 46.00 m | 6,648 m² |
| **1.0 MW/m² wall ($\eta = 1.0$)** | **58.69 m** | **117.37 m** | **43,280 m²** |
| **1.0 MW/m² wall ($\eta = 0.50$)** | **83.00 m** | **165.99 m** | **86,560 m²** |
| **Ship Rev 1 diagonal** *(envelope)* | 171.55 m | 343.10 m | 369,820 m² |

Even at $\eta = 1.0$, a 1.0 MW/m² spherical first wall requires a **117.37 m diameter**—about **2.55×** wider than the ruled **46 m** engine-only bubble.

---

## 4. Still Open / Unruled

* Core radius and first-wall geometry ruling
* Fusion-to-ledger conversion efficiency ($\eta$)
* Tritium breeding blanket (Li blanket, ~1 T per reaction)
* Neutron shielding and crew dose calculations
* Proof of Lawson confinement parameter $\tau_E \ge 3.0\text{ s}$
* Negative-energy source (`HOLD_SOURCE_OPEN`) and manufacturing gate (**CLOSED**)