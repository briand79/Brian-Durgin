import statistics
import time

from sol_core import LatticeError

MAX_OFFSET_MS = 30000
MAX_DELAY_MS = 5000


class TimeSyncError(LatticeError):
    pass


def sample_offset_delay(t1, t2, t3, t4):
    for value in (t1, t2, t3, t4):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TimeSyncError("time sample values must be numbers")
    if t4 < t1 or t3 < t2:
        raise TimeSyncError("time sample ordering invalid")
    offset = ((t2 - t1) + (t3 - t4)) / 2.0
    delay = (t4 - t1) - (t3 - t2)
    if delay < 0:
        raise TimeSyncError("negative round trip delay")
    return offset, delay


class TimeSync:
    def __init__(self, max_offset_ms=MAX_OFFSET_MS, max_delay_ms=MAX_DELAY_MS):
        self.max_offset_ms = max_offset_ms
        self.max_delay_ms = max_delay_ms
        self.samples = []
        self._last_corrected = None

    def add_sample(self, t1, t2, t3, t4):
        offset, delay = sample_offset_delay(t1, t2, t3, t4)
        if delay > self.max_delay_ms:
            raise TimeSyncError("round trip delay too large for a trusted sample")
        self.samples.append((t4, offset, delay))
        self.samples = self.samples[-64:]
        return {"offset_ms": offset, "delay_ms": delay}

    def offset_ms(self):
        if not self.samples:
            return 0.0
        offsets = [sample[1] for sample in self.samples]
        return statistics.median(offsets)

    def skew_ppm(self):
        if len(self.samples) < 2:
            return 0.0
        first = self.samples[0]
        last = self.samples[-1]
        span = last[0] - first[0]
        if span <= 0:
            return 0.0
        return ((last[1] - first[1]) / span) * 1000000.0

    def check(self):
        if not self.samples:
            raise TimeSyncError("no time samples, clock is unverified")
        offset = self.offset_ms()
        if abs(offset) > self.max_offset_ms:
            raise TimeSyncError("clock offset exceeds allowed bound")
        return {"offset_ms": offset, "skew_ppm": self.skew_ppm(), "samples": len(self.samples), "synchronised": True}

    def corrected_now_ms(self, local_now_ms=None):
        local = int(time.time() * 1000) if local_now_ms is None else local_now_ms
        corrected = int(local + self.offset_ms())
        if self._last_corrected is not None and corrected < self._last_corrected:
            corrected = self._last_corrected
        self._last_corrected = corrected
        return corrected
