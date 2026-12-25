import math
fusion_gw = 34.7
crystal_gw = 19.33375
total_gw = fusion_gw + crystal_gw
neutron_gw = fusion_gw * 14.1 / 17.6
alpha_gw = fusion_gw * 3.5 / 17.6
waste_gw = 0.10 * total_gw
radiator_m2 = waste_gw * 1e9 / (0.90 * 5.670374419e-8 * 1200 ** 4)
per_crystal_gw = crystal_gw / 20
dead_redistributed_gw = crystal_gw / 19
def zero_barrier_trip(stresses):
    ordered = sorted(stresses, reverse=True)
    return ordered[0] > 1.35 and ordered[1] > 1.00
def zero_barrier_calm(stresses):
    return max(stresses) <= 1.15
