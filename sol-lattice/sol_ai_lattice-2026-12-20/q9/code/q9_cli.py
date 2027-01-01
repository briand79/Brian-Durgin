import argparse
import json
from pathlib import Path

import numpy as np

import quantum_nine_nine_units as units
import quantum_nine_prime as prime


def _amplitudes(value):
    try:
        amplitudes = [float(item) for item in value.split(",")]
        prime.advisory(amplitudes)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("provide nine finite, nonzero real amplitudes: " + str(exc)) from exc
    return amplitudes


def _seed(value):
    try:
        seed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("seed must be an integer") from exc
    if not 0 <= seed <= 2**32 - 1:
        raise argparse.ArgumentTypeError("seed must be between 0 and 4294967295")
    return seed


def build_report(model, amplitudes, seed):
    report = {
        "schema_version": 1,
        "model": model,
        "simulation_only": True,
        "physical_chip": False,
        "hardware_control": False,
    }
    if model == "prime":
        report["inputs"] = {"amplitudes": amplitudes}
        report["result"] = prime.advisory(amplitudes)
    else:
        rng = np.random.Generator(np.random.PCG64(seed))
        states = [units.random_unit_state(rng) for _ in range(units.UNITS)]
        evolved = units.apply_coin_all_units(states)
        report["inputs"] = {
            "seed": seed,
            "generator": "numpy PCG64",
            "numpy_version": np.__version__,
            "unit_amplitudes": [
                [[float(value.real), float(value.imag)] for value in state] for state in states
            ],
        }
        report["result"] = {
            "representation": "factorized product states, not a general entangled state",
            "probabilities": [units.measurement_probabilities(state).tolist() for state in evolved],
            "sampled_symbols": list(units.sample_all_units(evolved, rng)),
            "comparison": units.comparison(),
        }
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Q9 advisory models; no hardware control.")
    parser.add_argument("model", choices=["prime", "nine-units"])
    parser.add_argument("--amplitudes", type=_amplitudes, help="Prime only: nine comma-separated real values")
    parser.add_argument("--seed", type=_seed, help="Nine-units only: reproducible seed (default 19)")
    parser.add_argument("--output", type=Path, help="Optionally save the JSON report")
    args = parser.parse_args(argv)
    if args.model == "prime" and args.seed is not None:
        parser.error("--seed is only available for nine-units")
    if args.model == "nine-units" and args.amplitudes is not None:
        parser.error("--amplitudes is only available for prime")
    amplitudes = args.amplitudes if args.amplitudes is not None else [1.0] * prime.STATES
    seed = args.seed if args.seed is not None else 19
    try:
        content = json.dumps(build_report(args.model, amplitudes, seed), indent=2, allow_nan=False) + "\n"
        if args.output is not None:
            args.output.write_text(content, encoding="utf-8")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(content, end="")


if __name__ == "__main__":
    main()
