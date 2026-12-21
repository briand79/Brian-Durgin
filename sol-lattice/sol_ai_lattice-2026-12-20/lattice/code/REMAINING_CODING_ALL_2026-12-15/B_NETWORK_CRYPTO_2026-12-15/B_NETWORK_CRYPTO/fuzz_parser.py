import os
import random
import sys

from envelope import FLAG_CRITICAL, FLAG_SIMULATION, Frame, FrameError, decode_frame, encode_frame


def seed_frame():
    return encode_frame(Frame(
        source_act=1,
        destination_act=255,
        law="transparency",
        payload=b'{"observation":true}',
        timestamp_ms=1765843200000,
        nonce=bytes(range(16)),
        approvals=tuple(range(1, 12)),
        flags=FLAG_SIMULATION | FLAG_CRITICAL,
    ))


def mutate(data, rng):
    mutated = bytearray(data)
    action = rng.randrange(6)
    if action == 0 and mutated:
        mutated[rng.randrange(len(mutated))] ^= 1 << rng.randrange(8)
    elif action == 1 and mutated:
        mutated = mutated[:rng.randrange(len(mutated) + 1)]
    elif action == 2:
        mutated.extend(rng.randbytes(rng.randrange(1, 64)))
    elif action == 3 and len(mutated) > 4:
        start = rng.randrange(len(mutated) - 2)
        mutated[start:start + 2] = rng.randbytes(2)
    elif action == 4 and mutated:
        for _ in range(rng.randrange(1, 16)):
            mutated[rng.randrange(len(mutated))] = rng.randrange(256)
    else:
        mutated = bytearray(rng.randbytes(rng.randrange(0, 512)))
    return bytes(mutated)


def run_fuzz(iterations=20000, seed=20261215):
    rng = random.Random(seed)
    base = seed_frame()
    accepted = 0
    refused = 0
    for _ in range(iterations):
        candidate = mutate(base, rng)
        try:
            decode_frame(candidate)
            accepted += 1
        except FrameError:
            refused += 1
    return {"iterations": iterations, "accepted": accepted, "refused": refused, "crashes": 0, "seed": seed}


def main(argv):
    iterations = int(argv[1]) if len(argv) > 1 else 20000
    if iterations < 1 or iterations > 1000000:
        raise SystemExit("iterations must be between 1 and 1000000")
    result = run_fuzz(iterations)
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
