import hashlib
import json
import os
import time

from persist import canonical, digest_of
from sol_core import LatticeError, require_addressable

GENESIS = "0" * 64


class LedgerError(LatticeError):
    pass


def entry_hash(entry):
    body = {key: entry[key] for key in entry if key not in ("hash", "checksum")}
    return hashlib.sha256(canonical(body)).hexdigest()


class Ledger:
    def __init__(self, path):
        self.path = path
        self.entries = []
        self.recovered_torn_tail = False
        self._load()

    def _load(self):
        if not os.path.exists(self.path):
            return
        with open(self.path, "rb") as handle:
            raw = handle.read()
        if not raw:
            return
        lines = raw.split(b"\n")
        offset = 0
        good_end = 0
        for position, line in enumerate(lines):
            line_end = offset + len(line) + 1
            if line == b"" and position == len(lines) - 1:
                break
            try:
                entry = json.loads(line.decode("utf-8"))
                if entry.get("checksum") != digest_of({k: v for k, v in entry.items() if k != "checksum"}):
                    raise LedgerError("checksum mismatch")
                if entry.get("hash") != entry_hash(entry):
                    raise LedgerError("hash mismatch")
                expected_prev = self.entries[-1]["hash"] if self.entries else GENESIS
                if entry.get("index") != len(self.entries) or entry.get("prev_hash") != expected_prev:
                    raise LedgerError("chain break")
            except (ValueError, UnicodeDecodeError, AttributeError, LedgerError) as exc:
                remaining = b"\n".join(lines[position + 1:]).strip()
                if remaining:
                    raise LedgerError("ledger corruption before end of file") from exc
                self.recovered_torn_tail = True
                with open(self.path, "r+b") as handle:
                    handle.truncate(good_end)
                    handle.flush()
                    os.fsync(handle.fileno())
                break
            self.entries.append(entry)
            good_end = line_end
            offset = line_end

    @property
    def head(self):
        return self.entries[-1]["hash"] if self.entries else GENESIS

    def __len__(self):
        return len(self.entries)

    def append(self, source_act, destination_act, law, nonce_hex, payload_digest, timestamp_ms=None, kind="envelope"):
        require_addressable(source_act)
        require_addressable(destination_act)
        entry = {
            "index": len(self.entries),
            "prev_hash": self.head,
            "kind": kind,
            "source_act": source_act,
            "destination_act": destination_act,
            "law": law,
            "nonce": nonce_hex,
            "payload_digest": payload_digest,
            "timestamp_ms": int(time.time() * 1000) if timestamp_ms is None else timestamp_ms,
        }
        entry["hash"] = entry_hash(entry)
        entry["checksum"] = digest_of(entry)
        directory = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(directory, exist_ok=True)
        with open(self.path, "ab") as handle:
            handle.write(canonical(entry) + b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        self.entries.append(entry)
        return dict(entry)

    def verify(self):
        previous = GENESIS
        for position, entry in enumerate(self.entries):
            if entry["index"] != position or entry["prev_hash"] != previous:
                return False
            if entry["hash"] != entry_hash(entry):
                return False
            previous = entry["hash"]
        return True

    def export_since(self, index):
        if isinstance(index, bool) or not isinstance(index, int) or index < 0:
            raise LedgerError("replication index must be a non-negative whole number")
        return [dict(entry) for entry in self.entries[index:]]

    def apply_replica(self, incoming):
        applied = 0
        skipped = 0
        for entry in incoming:
            if not isinstance(entry, dict):
                raise LedgerError("replica entry must be a record")
            if entry.get("hash") != entry_hash(entry):
                raise LedgerError("replica entry hash mismatch")
            index = entry.get("index")
            if isinstance(index, bool) or not isinstance(index, int) or index < 0:
                raise LedgerError("replica index invalid")
            if index < len(self.entries):
                if self.entries[index]["hash"] != entry["hash"]:
                    raise LedgerError("replica fork detected, refusing divergent entry")
                skipped += 1
                continue
            if index != len(self.entries):
                raise LedgerError("replica gap, request missing entries first")
            if entry.get("prev_hash") != self.head:
                raise LedgerError("replica fork detected, previous hash mismatch")
            stored = {key: entry[key] for key in entry if key != "checksum"}
            stored["checksum"] = digest_of(stored)
            directory = os.path.dirname(os.path.abspath(self.path))
            os.makedirs(directory, exist_ok=True)
            with open(self.path, "ab") as handle:
                handle.write(canonical(stored) + b"\n")
                handle.flush()
                os.fsync(handle.fileno())
            self.entries.append(stored)
            applied += 1
        return {"applied": applied, "skipped": skipped, "head": self.head, "length": len(self.entries)}
