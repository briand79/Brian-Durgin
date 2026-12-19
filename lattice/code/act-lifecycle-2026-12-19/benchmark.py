import json
import time
from act_lifecycle import ZeroBarrier, build_full_lattice


def run_scale(count):
    start = time.perf_counter()
    lattice = build_full_lattice("benchmark-seed-2026-12-19")
    enrol_seconds = time.perf_counter() - start
    start = time.perf_counter()
    for index in range(count):
        source = index % 255 + 1
        destination = (index * 37) % 255 + 1
        envelope = lattice.make_envelope(source, destination, "REPORT", "benchmark payload", "bench-" + str(index), 0, 100000)
        lattice.submit(envelope, 1)
    submit_seconds = time.perf_counter() - start
    start = time.perf_counter()
    verified = lattice.verify_ledger()
    verify_seconds = time.perf_counter() - start
    return {"envelopes": count, "enrol_255_seconds": round(enrol_seconds, 4), "submit_seconds": round(submit_seconds, 4), "envelopes_per_second": round(count / submit_seconds, 1), "ledger_verify_seconds": round(verify_seconds, 4), "ledger_verified": verified, "accepted": lattice.accepted}


def main():
    results = [run_scale(count) for count in (255, 2550, 12750)]
    barrier = ZeroBarrier()
    start = time.perf_counter()
    for index in range(100000):
        barrier.tick(("markets", "banking") if index % 5 == 0 else ())
    barrier_seconds = time.perf_counter() - start
    output = {"simulation_only": True, "deterministic_seed": "benchmark-seed-2026-12-19", "scales": results, "zero_barrier_100000_ticks_seconds": round(barrier_seconds, 4)}
    print(json.dumps(output, indent=2))
    with open("benchmark_results.json", "w", encoding="utf-8") as handle:
        json.dump(output, handle, indent=2)


if __name__ == "__main__":
    main()
