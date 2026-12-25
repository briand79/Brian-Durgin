import math
for S, exp in [(10, 10.0), (15, 31.6228), (20, 100.0)]:
    assert abs(10.0 ** (S / 10.0) - exp) < 0.001
assert abs(math.log10(14.0) - 1.1461) < 0.001
for frac, exp in [(0.1, 1.5242), (0.3, 4.1649), (0.5, 16.0)]:
    assert abs(1.0 / ((1.0 - frac) ** 4) - exp) < 0.001
a = 7.5657e-16
assert abs(a * (300.0 ** 4) - 6.128e-6) < 1e-9
assert a * (4.0 ** 4) < 1e-12
comb = (10.0 ** (15.0 / 10.0)) * 14.0 * 16.0
assert abs(math.log10(comb) - 3.8502) < 0.001
assert abs(39.6012 - math.log10(comb) - 35.751) < 0.001
assert abs(math.log10(60.0) - 1.7782) < 0.001
print('ALL PASS room layers: squeeze/meta/dynamic/cryo/Q, optimistic 3.85 orders, 35.8 short')
