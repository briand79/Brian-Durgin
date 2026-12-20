import math
hbar = 1.054571817e-34
c = 299792458.0
need = 1.73e40
rows = []
for d_nm in [1000, 500, 100, 50, 30, 10]:
    d = d_nm * 1e-9
    u = (math.pi ** 2) * hbar * c / (720.0 * d ** 4)
    rows.append((d_nm, u, math.log10(need / u)))
assert abs(rows[2][1] - 4.33375) < 0.001
assert abs(rows[4][1] - 535.031) < 0.01
assert abs(rows[2][2] - 39.6012) < 0.001
d = ((math.pi ** 2) * hbar * c / (720.0 * need)) ** 0.25
assert abs(d - 1.2581e-17) < 1e-20
print('ALL PASS vacuum Casimir gaps, orders short, d_need=1.26e-17 m')
