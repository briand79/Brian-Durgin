Refused = ValueError


def gray_encode(value):
    return value ^ (value >> 1)


def gray_decode(value):
    result = 0
    while value:
        result ^= value
        value >>= 1
    return result


def hamming_distance(left, right):
    return bin(left ^ right).count("1")


class TwoFlopSynchronizer:
    def __init__(self, initial=0):
        self.chain = [initial, initial]

    def step(self, value):
        self.chain = [1 if value else 0] + self.chain[:-1]
        return self.chain[-1]

    @property
    def output(self):
        return self.chain[-1]

    def bounds(self, period_ns=10):
        return (period_ns, 2 * period_ns)


def cdc_regression(depth=16, source_period_ns=40, dest_period_ns=10):
    if depth < 2 or depth & (depth - 1):
        raise Refused("CDC FIFO depth must be a power of two")
    checks = []
    for value in range(depth * 2):
        encoded = gray_encode(value)
        checks.append(gray_decode(encoded) == value)
        if value:
            checks.append(hamming_distance(gray_encode(value - 1), encoded) == 1)
    sync = TwoFlopSynchronizer()
    outputs = [sync.step(value) for value in (1, 1, 0, 0, 1, 1)]
    checks.append(outputs == [0, 1, 1, 0, 0, 1])
    checks.append(sync.bounds(dest_period_ns)[1] == 2 * dest_period_ns)
    checks.append((gray_encode(depth) ^ gray_encode(0)) == gray_encode(depth))
    return {
        "checks": len(checks),
        "passed": all(checks),
        "synchronizer_outputs": outputs,
        "depth": depth,
        "source_period_ns": source_period_ns,
        "dest_period_ns": dest_period_ns,
    }
