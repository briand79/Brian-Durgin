import hashlib
import json
import os


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest_of(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def atomic_write_json(path, value):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    temporary = path + ".tmp"
    backup = path + ".bak"
    record = {"value": value, "checksum": digest_of(value)}
    with open(temporary, "wb") as handle:
        handle.write(canonical(record))
        handle.flush()
        os.fsync(handle.fileno())
    if os.path.exists(path):
        os.replace(path, backup)
    os.replace(temporary, path)
    if os.name != "nt":
        descriptor = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


def read_json_with_recovery(path, default):
    for candidate in (path, path + ".bak"):
        if not os.path.exists(candidate):
            continue
        try:
            with open(candidate, "rb") as handle:
                record = json.loads(handle.read().decode("utf-8"))
            if record.get("checksum") != digest_of(record.get("value")):
                continue
            return record["value"], candidate != path
        except (ValueError, UnicodeDecodeError, AttributeError):
            continue
    return default, os.path.exists(path) or os.path.exists(path + ".bak")
