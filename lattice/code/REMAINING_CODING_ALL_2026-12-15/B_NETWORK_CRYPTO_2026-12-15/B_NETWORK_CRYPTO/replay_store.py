import time

from persist import atomic_write_json, read_json_with_recovery
from sol_core import LatticeError, require_addressable

DEFAULT_FRESHNESS_MS = 120000
DEFAULT_RETENTION_MS = 86400000
MAX_ENTRIES = 100000


class ReplayError(LatticeError):
    pass


def check_freshness(timestamp_ms, now_ms, window_ms=DEFAULT_FRESHNESS_MS):
    if isinstance(timestamp_ms, bool) or not isinstance(timestamp_ms, int):
        raise ReplayError("timestamp must be whole milliseconds")
    if window_ms <= 0:
        raise ReplayError("freshness window must be positive")
    if abs(now_ms - timestamp_ms) > window_ms:
        raise ReplayError("timestamp outside freshness window")
    return True


class ReplayStore:
    def __init__(self, path, freshness_ms=DEFAULT_FRESHNESS_MS, retention_ms=DEFAULT_RETENTION_MS):
        self.path = path
        self.freshness_ms = freshness_ms
        self.retention_ms = retention_ms
        value, recovered = read_json_with_recovery(path, {"entries": {}})
        entries = value.get("entries", {}) if isinstance(value, dict) else {}
        self.entries = dict(entries) if isinstance(entries, dict) else {}
        self.recovered_from_backup = recovered

    def _key(self, source_act, nonce):
        require_addressable(source_act)
        if not isinstance(nonce, (bytes, bytearray)) or len(nonce) != 16:
            raise ReplayError("nonce must be 16 bytes")
        return str(source_act) + ":" + bytes(nonce).hex()

    def _persist(self):
        atomic_write_json(self.path, {"entries": self.entries})

    def prune(self, now_ms):
        cutoff = now_ms - self.retention_ms
        kept = {key: stamp for key, stamp in self.entries.items() if isinstance(stamp, int) and stamp >= cutoff}
        removed = len(self.entries) - len(kept)
        self.entries = kept
        return removed

    def check_and_record(self, source_act, nonce, timestamp_ms, now_ms=None):
        now = int(time.time() * 1000) if now_ms is None else now_ms
        check_freshness(timestamp_ms, now, self.freshness_ms)
        key = self._key(source_act, nonce)
        if key in self.entries:
            raise ReplayError("replayed nonce refused")
        if len(self.entries) >= MAX_ENTRIES:
            self.prune(now)
        if len(self.entries) >= MAX_ENTRIES:
            raise ReplayError("replay store full")
        self.entries[key] = timestamp_ms
        try:
            self._persist()
        except OSError:
            del self.entries[key]
            raise
        return True

    def seen(self, source_act, nonce):
        return self._key(source_act, nonce) in self.entries

    def __len__(self):
        return len(self.entries)
