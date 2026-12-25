import math
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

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

    def test_profile_matches_analytic_derivative_and_point(self):
        for radius, scale in ((0.01, 1.0), (1.0, 1.0), (23.0, 1 / 0.24),
                              (1000.0, 1.0)):
            with self.subTest(radius=radius, scale=scale):
                points = calculator.wall_profile(radius, scale, 0.1)
                self.assertEqual(len(points), 401)
                self.assertEqual(points[200][0], radius)
                self.assertTrue(math.isclose(
                    points[200][1], calculator.calculate(radius, scale, 0.1),
                    rel_tol=1e-12
                ))
                for r, density in points[::40]:
                    def sech_squared(value):
                        e = math.exp(-2 * abs(value))
                        return 4 * e / (1 + e) ** 2
                    derivative = (
                        sech_squared((r + radius) / scale)
                        - sech_squared((r - radius) / scale)
                    ) / (2 * scale * math.tanh(radius / scale))
                    expected = -calculator.study.K_ALC * 0.1 ** 2 * derivative ** 2
                    self.assertTrue(math.isclose(density, expected, rel_tol=1e-9,
                                                 abs_tol=1e-290))
                self.assertTrue(all(r >= 0 and math.isfinite(d) and d <= 0
                                    for r, d in points))

    def test_profile_svg_cli_and_zero_speed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "profile.svg")
            result = subprocess.run(
                [sys.executable, SCRIPT, "--radius-m", "2", "--wall-scale-m", "4",
                 "--speed-fraction", "0", "--plot", path],
                text=True, capture_output=True, check=True,
            )
            root = ET.parse(path).getroot()
            text = " ".join(root.itertext())
            self.assertIn("theoretical", text.lower())
            self.assertIn("Equatorial radial slice only", text)
            self.assertIn("Energy density (J/m^3)", text)
            self.assertIn("R = 2 m", text)
            self.assertIn("plot written", result.stdout)
            self.assertTrue(all(density == 0 for _, density in
                                calculator.wall_profile(2, 4, 0)))

            invalid = subprocess.run(
                [sys.executable, SCRIPT, "--plot", os.path.join(directory, "plot.png")],
                text=True, capture_output=True,
            )
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn(".svg extension", invalid.stderr)

    def test_comparison_plot_has_shared_axes_and_scaled_curves(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "comparison.svg")
            subprocess.run(
                [sys.executable, SCRIPT, "--plot", path, "--compare-speed", "0.2"],
                text=True, capture_output=True, check=True,
            )
            root = ET.parse(path).getroot()
            curves = root.findall(".//{http://www.w3.org/2000/svg}polyline")
            self.assertEqual(len(curves), 2)
            center = [tuple(map(float, c.attrib["points"].split()[200].split(",")))
                      for c in curves]
            self.assertEqual(center[0][0], center[1][0])
            self.assertAlmostEqual((center[1][1] - 110) / (center[0][1] - 110), 4)
            self.assertIn("stroke-dasharray", curves[1].attrib)
            text = " ".join(root.itertext())
            self.assertIn("shared linear axes", text)
            self.assertIn("Baseline: scale", text)
            self.assertIn("speed 0.2 c", text)

            subprocess.run(
                [sys.executable, SCRIPT, "--plot", path, "--compare-wall-scale", "8",
                 "--compare-speed", "0.5"],
                text=True, capture_output=True, check=True,
            )
            root = ET.parse(path).getroot()
            curves = root.findall(".//{http://www.w3.org/2000/svg}polyline")
            self.assertEqual(len(curves), 3)
            for curve in curves:
                coordinates = curve.attrib["points"].split()
                self.assertEqual(float(coordinates[0].split(",")[0]), 120)
                self.assertEqual(float(coordinates[-1].split(",")[0]), 760)
            self.assertIn("scale 8 m", " ".join(root.itertext()))

    def test_comparison_input_errors_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "comparison.svg")
            cases = (
                (["--compare-speed", "0.2"], "require --plot"),
                (["--plot", path, "--compare-speed", "nan"], "inputs must be finite"),
                (["--plot", path, "--compare-wall-scale", "0"], "between"),
                (["--plot", path, "--compare-speed", "0.1"], "must be distinct"),
                (["--plot", path] + ["--compare-speed", "0.2"] * 6, "at most five"),
            )
            for args, message in cases:
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, SCRIPT] + args,
                                            text=True, capture_output=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(message, result.stderr)
                    self.assertFalse(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
