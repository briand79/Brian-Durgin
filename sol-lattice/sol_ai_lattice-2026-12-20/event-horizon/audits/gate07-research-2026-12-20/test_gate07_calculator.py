import math
import os
import subprocess
import sys
import unittest

import gate07_calculator as calculator


SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gate07_calculator.py")


class CalculatorTests(unittest.TestCase):
    def test_reference_density_and_speed_scaling(self):
        value = calculator.calculate(23.0, 1.0 / 0.24, 0.1)
        self.assertTrue(math.isclose(value, -1.7336746719e38, rel_tol=1e-8))
        self.assertAlmostEqual(calculator.calculate(23.0, 1.0 / 0.24, 0.2) / value, 4)
        self.assertEqual(calculator.calculate(23.0, 1.0 / 0.24, 0.0), 0.0)

    def test_invalid_inputs_are_rejected(self):
        for values in ((0, 1, 0.1), (23, 0, 0.1), (23, 1, -0.1),
                       (23, 1, 1.1), (float("nan"), 1, 0.1),
                       (1e9, 1e-6, 0.1)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                calculator.calculate(*values)

    def test_supported_ratio_boundaries_match_analytic_derivative(self):
        for radius in (0.01, 1000.0):
            with self.subTest(radius=radius):
                derivative = -math.tanh(2 * radius) ** 2 / (2 * math.tanh(radius))
                expected = -calculator.study.K_ALC * 0.1 ** 2 * derivative ** 2
                self.assertTrue(math.isclose(
                    calculator.calculate(radius, 1.0, 0.1), expected, rel_tol=1e-12
                ))

    def test_interactive_and_cli_errors(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--interactive"],
            input="23\n4.166666666666667\n0.1\n",
            text=True, capture_output=True, check=True,
        )
        self.assertIn("-1.733675e+38 J/m^3", result.stdout)
        self.assertIn("not a physical source", result.stdout)
        invalid = subprocess.run(
            [sys.executable, SCRIPT, "--speed-fraction", "nan"],
            text=True, capture_output=True,
        )
        self.assertNotEqual(invalid.returncode, 0)
        self.assertIn("inputs must be finite", invalid.stderr)


if __name__ == "__main__":
    unittest.main()
