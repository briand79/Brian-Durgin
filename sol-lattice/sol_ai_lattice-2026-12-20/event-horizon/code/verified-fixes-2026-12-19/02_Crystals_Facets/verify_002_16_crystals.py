import math
from decimal import Decimal, getcontext
getcontext().prec = 30
per = Decimal('23.2') / Decimal(24)
assert abs(per - Decimal('0.967')) < Decimal('0.001')
assert abs(Decimal(16) * per - Decimal('15.467')) < Decimal('0.001')
assert abs(Decimal('34.7') + Decimal(16) * per - Decimal('50.167')) < Decimal('0.001')
assert abs(Decimal('57.9') - Decimal('50.167') - Decimal('7.733')) < Decimal('0.001')
cone = math.degrees(math.acos(1.0 - (4.0 * math.pi / 24.0) / (2.0 * math.pi)))
assert 2.0 * cone - 45.0 > 0.0
print('ALL PASS 16 crystals ruled: 8/ring, 50.167=34.7+15.467 GW, save 7.733')
