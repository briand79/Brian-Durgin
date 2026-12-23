"""Calculate and plot theoretical Alcubierre equatorial energy density."""

import argparse
import math
from pathlib import Path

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


def _density_at(r, radius_m, wall_scale_m, speed_fraction):
    a = (r + radius_m) / wall_scale_m
    b = abs(r - radius_m) / wall_scale_m
    x, y = math.exp(-2 * b), math.exp(-2 * a)
    # Stable difference of sech-squared terms, including near r = 0.
    difference = x * -math.expm1(-2 * (a - b)) * -math.expm1(-2 * (a + b))
    derivative = -2 * difference / (
        wall_scale_m * (1 + x) ** 2 * (1 + y) ** 2
        * math.tanh(radius_m / wall_scale_m)
    )
    return -study.K_ALC * speed_fraction ** 2 * derivative ** 2


def wall_profile(radius_m, wall_scale_m, speed_fraction):
    """Sample the equatorial radial line from the inner to the outer wall."""
    calculate(radius_m, wall_scale_m, speed_fraction)
    start = max(0.0, radius_m - 4.0 * wall_scale_m)
    end = radius_m + 4.0 * wall_scale_m
    radii = [start + (radius_m - start) * i / 200 for i in range(201)]
    radii.extend(radius_m + (end - radius_m) * i / 200 for i in range(1, 201))
    return [(r, _density_at(r, radius_m, wall_scale_m, speed_fraction)) for r in radii]


def write_profile_svg(path, radius_m, wall_scale_m, speed_fraction, comparisons=()):
    scenarios = [(wall_scale_m, speed_fraction)] + list(comparisons)
    if len(scenarios) > 6:
        raise ValueError("at most five comparison scenarios are supported")
    if len(set(scenarios)) != len(scenarios):
        raise ValueError("comparison scenarios must be distinct from each other and the baseline")
    profiles = [wall_profile(radius_m, scale, speed) for scale, speed in scenarios]
    if comparisons:
        radii = sorted({r for points in profiles for r, _ in points})
        profiles = [
            [(r, _density_at(r, radius_m, scale, speed)) for r in radii]
            for scale, speed in scenarios
        ]
    left, top, width, height = 120, 110, 640, 320
    start, end = profiles[0][0][0], profiles[0][-1][0]
    magnitude = max(-density for points in profiles for _, density in points)
    colors = ("#1469aa", "#c23b22", "#27804a", "#8b4da4", "#a65a00", "#006e77")
    dashes = ("", "9 4", "3 3", "12 3 3 3", "2 4", "8 3 2 3")
    curves = []
    legend = []
    for index, ((scale, speed), points) in enumerate(zip(scenarios, profiles)):
        coords = " ".join(
            "{:.3f},{:.3f}".format(
                left + width * (r - start) / (end - start),
                top + height * (-density / magnitude if magnitude else 0),
            )
            for r, density in points
        )
        dash = ' stroke-dasharray="{}"'.format(dashes[index]) if dashes[index] else ""
        curves.append('<polyline points="{}" fill="none" stroke="{}" stroke-width="2"{}/>'.format(
            coords, colors[index], dash
        ))
        if comparisons:
            x, y = 110 + (index % 2) * 320, 520 + (index // 2) * 24
            legend.append(
                '<path d="M {x} {y} h 25" stroke="{color}" stroke-width="2"{dash}/>'
                '<text x="{label_x}" y="{label_y}">{kind}: scale {scale:.6g} m; '
                'speed {speed:.6g} c</text>'.format(
                    x=x, y=y, color=colors[index], dash=dash, label_x=x + 32,
                    label_y=y + 4, kind="Baseline" if index == 0 else "Case " + str(index),
                    scale=scale, speed=speed
                )
            )
    labels = []
    for i in range(5):
        x = left + width * i / 4
        r = start + (end - start) * i / 4
        labels.append(
            '<text x="{:.1f}" y="{}" text-anchor="middle">{:.4g}</text>'.format(
                x, top + height + 24, r
            )
        )
    for i in range(5 if magnitude else 1):
        y = top + height * i / 4
        labels.append(
            '<text x="{}" y="{:.1f}" text-anchor="end">{:.3e}</text>'.format(
                left - 10, y + 5, -magnitude * i / 4
            )
        )
    page_height = 620 if comparisons else 540
    subtitle = ("R = {:.6g} m; shared linear axes".format(radius_m) if comparisons else
                "R = {:.6g} m; wall scale 1/sigma = {:.6g} m; speed = {:.6g} c".format(
                    radius_m, wall_scale_m, speed_fraction))
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="0 0 800 {page_height}">
<rect width="800" height="{page_height}" fill="white"/>
<g fill="#172334" font-family="sans-serif" font-size="13">
<text x="400" y="28" text-anchor="middle" font-size="19">Theoretical equatorial wall profile</text>
<text x="400" y="52" text-anchor="middle">{subtitle}</text>
<text x="400" y="76" text-anchor="middle">Alcubierre reference model; not experimental evidence</text>
<path d="M {left} {top} V {bottom} H {right}" fill="none" stroke="#172334"/>
{curves}
{labels}
<text x="440" y="490" text-anchor="middle">Radial distance from bubble centre (m)</text>
<text x="20" y="270" text-anchor="middle" transform="rotate(-90 20 270)">Energy density (J/m^3)</text>
{legend}
<text x="400" y="{footer}" text-anchor="middle">Equatorial radial slice only; not total energy or a demonstrated source</text>
</g>
</svg>
""".format(
        page_height=page_height, subtitle=subtitle,
        left=left, top=top, bottom=top + height, right=left + width,
        curves="\n".join(curves), labels="\n".join(labels), legend="\n".join(legend),
        footer=600 if comparisons else 520,
    )
    Path(path).write_text(svg, encoding="utf-8")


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
    parser.add_argument("--plot", metavar="FILE.svg",
                        help="write a theoretical equatorial wall-profile SVG")
    parser.add_argument("--compare-speed", type=float, action="append", default=[],
                        metavar="FRACTION", help="add a speed scenario using the baseline wall scale")
    parser.add_argument("--compare-wall-scale", type=float, action="append", default=[],
                        metavar="METRES", help="add a wall-scale scenario using the baseline speed")
    args = parser.parse_args(argv)
    try:
        radius, scale, speed = args.radius_m, args.wall_scale_m, args.speed_fraction
        if args.interactive:
            radius = prompt_number("Bubble radius in metres", radius)
            scale = prompt_number("Wall scale 1/sigma in metres", scale)
            speed = prompt_number("Speed as a fraction of c", speed)
        density = calculate(radius, scale, speed)
        comparisons = ([(scale, value) for value in args.compare_speed]
                       + [(value, speed) for value in args.compare_wall_scale])
        if comparisons and not args.plot:
            raise ValueError("comparison options require --plot")
        if args.plot:
            if Path(args.plot).suffix.lower() != ".svg":
                raise ValueError("plot output must have an .svg extension")
            write_profile_svg(args.plot, radius, scale, speed, comparisons)
    except (ValueError, EOFError) as error:
        parser.error(str(error) or "input ended before all values were entered")
    except OSError as error:
        parser.exit(1, "error writing plot: {}\n".format(error))

    print("Alcubierre reference model (theoretical, not a physical source)")
    print("Radius: {:.8g} m; wall scale 1/sigma: {:.8g} m; speed: {:.8g} c".format(
        radius, scale, speed
    ))
    print("Equatorial density at r = radius: {:.6e} J/m^3".format(density))
    print("Wall scale is not a sharp boundary or a 10%-90% wall thickness.")
    print("This is not power, total energy, a stability result, or evidence of a working drive.")
    if args.plot:
        print("Equatorial wall-profile plot written to: {}".format(args.plot))


if __name__ == "__main__":
    main()
