"""Calculate a theoretical Alcubierre wall-point energy density."""

import argparse
import math

import eh_gate07_study as study


DEFAULT_RADIUS_M = 23.0
DEFAULT_WALL_SCALE_M = 1.0 / 0.24
DEFAULT_SPEED = 0.1


def calculate(radius_m, wall_scale_m, speed_fraction):
    values = (radius_m, wall_scale_m, speed_fraction)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("all inputs must be finite")
    if not 1e-6 <= radius_m <= 1e9 or not 1e-6 <= wall_scale_m <= 1e9:
        raise ValueError("radius and wall scale must each be between 1e-6 and 1e9 metres")
    if not 0.01 <= radius_m / wall_scale_m <= 1000:
        raise ValueError("radius / wall scale must be between 0.01 and 1000")
    if not 0.0 <= speed_fraction <= 1.0:
        raise ValueError("speed must be between 0 and 1 times the speed of light")

    sigma = 1.0 / wall_scale_m
    # This equivalent form avoids subtracting nearly equal profile values.
    t = math.tanh(radius_m / wall_scale_m)
    derivative = -2.0 * sigma * t / (1.0 + t * t) ** 2
    return -study.K_ALC * speed_fraction ** 2 * derivative ** 2


def prompt_number(label, default):
    text = input("{} [{}]: ".format(label, format(default, ".12g"))).strip()
    return float(text) if text else default


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Theoretical Alcubierre energy density at an equatorial wall point."
    )
    parser.add_argument("--radius-m", type=float, default=DEFAULT_RADIUS_M,
                        help="bubble radius in metres (default: 23)")
    parser.add_argument("--wall-scale-m", type=float, default=DEFAULT_WALL_SCALE_M,
                        help="wall scale 1/sigma in metres (default: 4.1667)")
    parser.add_argument("--speed-fraction", type=float, default=DEFAULT_SPEED,
                        help="speed as a fraction of c, from 0 to 1 (default: 0.1)")
    parser.add_argument("--interactive", action="store_true",
                        help="prompt for inputs; press Enter to accept each default")
    args = parser.parse_args(argv)
    try:
        radius, scale, speed = args.radius_m, args.wall_scale_m, args.speed_fraction
        if args.interactive:
            radius = prompt_number("Bubble radius in metres", radius)
            scale = prompt_number("Wall scale 1/sigma in metres", scale)
            speed = prompt_number("Speed as a fraction of c", speed)
        density = calculate(radius, scale, speed)
    except (ValueError, EOFError) as error:
        parser.error(str(error) or "input ended before all values were entered")

    print("Alcubierre reference model (theoretical, not a physical source)")
    print("Radius: {:.8g} m; wall scale 1/sigma: {:.8g} m; speed: {:.8g} c".format(
        radius, scale, speed
    ))
    print("Equatorial density at r = radius: {:.6e} J/m^3".format(density))
    print("Wall scale is not a sharp boundary or a 10%-90% wall thickness.")
    print("This is not power, total energy, a stability result, or evidence of a working drive.")


if __name__ == "__main__":
    main()
