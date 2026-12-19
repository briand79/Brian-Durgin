from dataclasses import dataclass, field
import hashlib
import json
import zlib

PARTITIONS = {
    "boot_a": 512,
    "boot_b": 512,
    "system_a": 8192,
    "system_b": 8192,
    "data": 32768,
    "ledger": 4096,
    "recovery": 2048,
}

def partition_plan(total_mb, medium):
    if medium not in ("nvme", "emmc"):
        return {"state": "held_storage_medium_not_standard", "partitions": {}}
    needed = sum(PARTITIONS.values())
    if total_mb < needed:
        return {"state": "held_too_small", "needed_mb": needed, "partitions": {}}
    plan = dict(PARTITIONS)
    plan["data"] += total_mb - needed
    return {"state": "ok", "medium": medium, "partitions": plan, "encryption_at_rest": "aes_256_gcm_key_user_supply"}

@dataclass
class Journal:
    entries: list = field(default_factory=list)
    def append(self, key, value):
        payload = json.dumps([key, value], separators=(",", ":")).encode()
        entry = {"seq": len(self.entries) + 1, "key": key, "value": value, "crc": zlib.crc32(payload)}
        self.entries.append(entry)
        return entry["seq"]
    def recover(self):
        state = {}
        good = 0
        for entry in self.entries:
            payload = json.dumps([entry["key"], entry["value"]], separators=(",", ":")).encode()
            if zlib.crc32(payload) != entry["crc"] or entry["seq"] != good + 1:
                break
            state[entry["key"]] = entry["value"]
            good += 1
        return {"state": state, "recovered": good, "discarded_tail": len(self.entries) - good}

@dataclass
class Store:
    quota_bytes: int
    objects: dict = field(default_factory=dict)
    wear_writes: int = 0
    quarantined: set = field(default_factory=set)
    def used(self):
        return sum(len(value) for value in self.objects.values())
    def put(self, name, data):
        if name in self.quarantined:
            return "held_quarantined"
        replaced = len(self.objects.get(name, b""))
        if self.used() - replaced + len(data) > self.quota_bytes:
            return "held_quota"
        self.objects[name] = bytes(data)
        self.wear_writes += 1
        return hashlib.sha256(data).hexdigest()
    def snapshot(self):
        return {name: hashlib.sha256(data).hexdigest() for name, data in sorted(self.objects.items())}
    def backup(self):
        return {"manifest": self.snapshot(), "objects": dict(self.objects)}
    def restore(self, backup):
        for name, data in backup["objects"].items():
            if hashlib.sha256(data).hexdigest() != backup["manifest"].get(name):
                return "held_backup_hash_mismatch_" + name
        if sum(len(data) for data in backup["objects"].values()) > self.quota_bytes:
            return "held_backup_over_quota"
        self.objects = dict(backup["objects"])
        return "restored"
    def scrub(self, expected):
        bad = []
        for name, digest in expected.items():
            if name not in self.objects or hashlib.sha256(self.objects[name]).hexdigest() != digest:
                bad.append(name)
                self.quarantined.add(name)
        return {"checked": len(expected), "bad": bad, "state": "ok" if not bad else "quarantined"}
    def smart_health(self, spare_percent, media_errors, temperature_c):
        if spare_percent < 10 or media_errors > 0 or temperature_c > 70:
            return "replace_soon"
        if spare_percent < 25 or temperature_c > 60:
            return "watch"
        return "healthy"
