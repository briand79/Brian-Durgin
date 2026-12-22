import math
from decimal import Decimal, getcontext
getcontext().prec = 30
cone = math.degrees(math.acos(1.0 - (4.0 * math.pi / 24.0) / (2.0 * math.pi)))
assert abs(cone - 23.556) < 0.01
assert math.ceil(360.0 / (2.0 * cone)) == 8
for total, per_ring, spacing, total_gw in [
    (24, 12, 30, '57.900'), (20, 10, 36, '54.033'),
    (16, 8, 45, '50.167'), (12, 6, 60, '46.300'), (8, 4, 90, '42.433')]:
    assert total == 2 * per_ring and 360 // per_ring == spacing
    cryst = Decimal(total) * Decimal('23.2') / Decimal(24)
    assert abs(Decimal('34.7') + cryst - Decimal(total_gw)) < Decimal('0.001')
assert 2.0 * cone - 45.0 > 0.0 and 2.0 * cone - 60.0 < 0.0
assert abs((Decimal('57.9') - Decimal('50.167')) - Decimal('7.733')) < Decimal('0.001')
print('ALL PASS min crystals: 16 total (8/ring) contiguous, 50.167 GW, save 7.733 GW')
