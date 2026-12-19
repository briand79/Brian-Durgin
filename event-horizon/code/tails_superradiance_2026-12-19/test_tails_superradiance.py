from tails_superradiance import amplification, horizon_omega, price_exponent, superradiant, tail_fit

def check(name, ok):
    print(name, "PASS" if ok else "FAIL")
    assert ok

check("price_l0", price_exponent(0) == -3)
check("price_l1", price_exponent(1) == -5)
check("price_l2", price_exponent(2) == -7)
check("price_null", price_exponent(2, "null_infinity") == -4)
slope, bt, by = tail_fit(0)
check("tail_numeric_l0", abs(slope + 3.0) < 0.15)
check("omega_h_099", abs(horizon_omega(0.99) - 0.433804) < 1e-6)
check("super_yes", superradiant(0.99, 0.3))
check("super_no_high", not superradiant(0.99, 0.45))
check("super_no_schwarzschild", not superradiant(0.0, 0.1))
check("z_positive", amplification(0.99, 0.3) > 0.002)
check("z_negative_above", amplification(0.99, 0.45) < 0.0)
check("z_negative_schwarzschild", amplification(0.0, 0.3) < 0.0)
print("12/12 PASS")
