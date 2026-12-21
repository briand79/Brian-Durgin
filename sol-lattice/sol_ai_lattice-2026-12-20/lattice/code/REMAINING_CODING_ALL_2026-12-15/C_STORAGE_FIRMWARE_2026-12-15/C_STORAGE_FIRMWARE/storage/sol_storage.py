from __future__ import annotations
import hashlib, json, os, re, shutil
from dataclasses import dataclass, field, asdict
from pathlib import Path

MEDIA = ("nvme", "emmc")
KEY_SOURCE = "USER_SUPPLY"
_DEVICE_RE = re.compile(r"^/dev/(nvme\d|mmcblk\d|sd[a-z]|vd[a-z]|xvd[a-z])")

class RefusedError(RuntimeError): pass

def refuse_real_device(path: str) -> None:
    if _DEVICE_RE.match(str(path)) or str(path).startswith("/dev/"):
        raise RefusedError(f"refusing real device path: {path} (dry-run/local only)")

@dataclass(frozen=True)
class StorageConfig:
    medium: str = "nvme"
    device_label: str = "USER_SUPPLY"
    luks_cipher: str = "aes-xts-plain64"
    luks_key_bits: int = 512
    luks_pbkdf: str = "argon2id"
    hash_algo: str = "sha256"
    system_read_only: bool = True
    dm_verity: bool = True
    slots: tuple = ("A", "B")
    key_source: str = KEY_SOURCE
    def validate(self):
        if self.medium not in MEDIA:
            raise ValueError(f"medium must be one of {MEDIA}, got {self.medium!r} "
                             "(quantum hard drives are not adopted)")
        if self.key_source != KEY_SOURCE:
            raise RefusedError("keys must remain USER_SUPPLY in this package")
        if not self.system_read_only:
            raise ValueError("system partition must be read-only by design")
        if tuple(self.slots) != ("A", "B"):
            raise ValueError("A/B update slots required")
        return self

def partition_plan(cfg: StorageConfig) -> list[dict]:
    cfg.validate()
    dev = "<USER_SUPPLY_DEVICE>"
    p = (lambda n: f"{dev}p{n}") if cfg.medium == "nvme" else (lambda n: f"{dev}p{n}")
    return [
        {"name": "boot",    "part": p(1), "fs": "vfat",  "mount": "/boot",   "options": "ro,nosuid,nodev,noexec", "encrypted": False, "purpose": "verified-boot images + slot metadata"},
        {"name": "system_a","part": p(2), "fs": "ext4",  "mount": "/",       "options": "ro",  "encrypted": True,  "verity": cfg.dm_verity, "slot": "A"},
        {"name": "system_b","part": p(3), "fs": "ext4",  "mount": None,      "options": "ro",  "encrypted": True,  "verity": cfg.dm_verity, "slot": "B"},
        {"name": "ledger",  "part": p(4), "fs": "ext4",  "mount": "/var/lib/plane-omega/ledger", "options": "rw,nosuid,nodev,noexec,sync", "encrypted": True, "purpose": "hash-chained ledger + WAL journal"},
        {"name": "data",    "part": p(5), "fs": "ext4",  "mount": "/var/lib/plane-omega/data",   "options": "rw,nosuid,nodev,noexec", "encrypted": True},
    ]

def luks_plan(cfg: StorageConfig, execute: bool = False) -> list[list[str]]:
    cfg.validate()
    if execute:
        raise RefusedError("LUKS execution refused: dry-run only, real device work is Brian's on his hardware")
    cmds = []
    for part in partition_plan(cfg):
        if not part["encrypted"]:
            continue
        cmds.append(["cryptsetup", "luksFormat", "--type", "luks2",
                     "--cipher", cfg.luks_cipher, "--key-size", str(cfg.luks_key_bits),
                     "--hash", cfg.hash_algo, "--pbkdf", cfg.luks_pbkdf,
                     "--label", f"plane-omega-{part['name']}", part["part"]])
        cmds.append(["cryptsetup", "luksOpen", part["part"], f"plane-omega-{part['name']}"])
    return cmds

def secure_erase_plan(cfg: StorageConfig, target: str, execute: bool = False) -> dict:
    cfg.validate()
    refuse_real_device(target)
    if execute:
        raise RefusedError("secure erase execution refused: dry-run only")
    if cfg.medium == "nvme":
        steps = [["nvme", "format", "<USER_SUPPLY_DEVICE>", "--ses=2"],
                 ["cryptsetup", "luksErase", "<USER_SUPPLY_DEVICE>"]]
    else:
        steps = [["mmc", "secure-erase", "<USER_SUPPLY_DEVICE>"],
                 ["cryptsetup", "luksErase", "<USER_SUPPLY_DEVICE>"]]
    return {"dry_run": True, "executed": False, "medium": cfg.medium,
            "trigger": "all-stop", "steps": steps,
            "note": "Destroy LUKS keyslots first (crypto-erase), then media sanitize; "
                    "verify with a read-back sample on real hardware. Not run here."}

@dataclass
class SlotState:
    active: str = "A"; pending: str | None = None
    versions: dict = field(default_factory=lambda: {"A": 0, "B": 0})
    digests: dict = field(default_factory=lambda: {"A": "", "B": ""})
    boot_attempts: int = 0; max_attempts: int = 3
    anti_rollback_floor: int = 0; confirmed: bool = True

class SlotManager:
    def __init__(self, state_dir):
        refuse_real_device(str(state_dir))
        self.dir = Path(state_dir); self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / "slot_state.json"
        self.state = SlotState(**json.loads(self.path.read_text())) if self.path.exists() else SlotState()
        self._save()
    def _save(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self.state), indent=2, sort_keys=True))
        with open(tmp, "rb+") as f: os.fsync(f.fileno())
        os.replace(tmp, self.path); _fsync_dir(self.dir)
    @property
    def inactive(self): return "B" if self.state.active == "A" else "A"
    def stage_update(self, version: int, image: bytes) -> str:
        if not image: raise ValueError("empty image")
        if version < self.state.anti_rollback_floor:
            raise RefusedError(f"anti-rollback: version {version} below floor {self.state.anti_rollback_floor}")
        if version <= self.state.versions[self.state.active]:
            raise RefusedError("update version must exceed active version")
        slot = self.inactive
        (self.dir / f"system_{slot.lower()}.img").write_bytes(image)
        self.state.versions[slot] = version
        self.state.digests[slot] = hashlib.sha256(image).hexdigest()
        self.state.pending = slot; self.state.boot_attempts = 0; self.state.confirmed = False
        self._save(); return slot
    def verify_pending(self) -> bool:
        s = self.state.pending
        if not s: raise ValueError("no pending slot")
        data = (self.dir / f"system_{s.lower()}.img").read_bytes()
        return hashlib.sha256(data).hexdigest() == self.state.digests[s]
    def boot_pending(self) -> str:
        if not self.state.pending: return self.state.active
        if not self.verify_pending():
            self.state.pending = None; self._save()
            raise RefusedError("pending slot digest mismatch; staying on active slot")
        self.state.boot_attempts += 1
        if self.state.boot_attempts > self.state.max_attempts:
            self.state.pending = None; self.state.boot_attempts = 0; self._save()
            return self.state.active
        self._save(); return self.state.pending
    def confirm_good(self) -> str:
        if not self.state.pending: raise ValueError("nothing pending to confirm")
        self.state.active = self.state.pending; self.state.pending = None
        self.state.confirmed = True; self.state.boot_attempts = 0
        self.state.anti_rollback_floor = max(self.state.anti_rollback_floor,
                                             self.state.versions[self.state.active])
        self._save(); return self.state.active

def _fsync_dir(d: Path):
    if os.name == "nt":
        return
    fd = os.open(d, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)

GENESIS = "0" * 64
class LedgerJournal:
    def __init__(self, path):
        refuse_real_device(str(path))
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
        self.last_recovery = self.recover(); self.records = self.last_recovery["records"]
        self.head = self.records[-1]["digest"] if self.records else GENESIS
    def append(self, record: dict) -> dict:
        if not isinstance(record, dict): raise ValueError("record must be a mapping")
        if record.get("control") is True or record.get("scada") is True:
            raise RefusedError("control/SCADA payloads are refused (observation/records only)")
        body = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
        digest = hashlib.sha256(self.head.encode() + body).hexdigest()
        entry = {"index": len(self.records), "previous": self.head, "digest": digest, "record": record}
        line = json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n"
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(line); f.flush(); os.fsync(f.fileno())
        _fsync_dir(self.path.parent)
        self.records.append(entry); self.head = digest
        return entry
    def recover(self) -> dict:
        if not self.path.exists(): return {"records": [], "dropped_bytes": 0, "head": GENESIS}
        raw = self.path.read_bytes(); records, prev, good_end = [], GENESIS, 0
        for chunk in raw.splitlines(keepends=True):
            try:
                e = json.loads(chunk)
                body = json.dumps(e["record"], sort_keys=True, separators=(",", ":")).encode()
                assert e["previous"] == prev
                assert e["digest"] == hashlib.sha256(prev.encode() + body).hexdigest()
                assert e["index"] == len(records)
                if not chunk.endswith(b"\n"): raise ValueError("torn write: no newline")
            except Exception:
                break
            records.append(e); prev = e["digest"]; good_end += len(chunk)
        dropped = len(raw) - good_end
        if dropped:
            with open(self.path, "r+b") as f:
                f.truncate(good_end); f.flush(); os.fsync(f.fileno())
            _fsync_dir(self.path.parent)
        return {"records": records, "dropped_bytes": dropped, "head": prev}
    def verify(self) -> bool:
        r = self.recover(); return r["dropped_bytes"] == 0 and r["head"] == self.head

def backup_tree(src, dest) -> dict:
    refuse_real_device(str(src)); refuse_real_device(str(dest))
    src, dest = Path(src), Path(dest)
    if not src.is_dir(): raise ValueError(f"source not a directory: {src}")
    if dest.exists() and any(dest.iterdir()): raise RefusedError("backup dest not empty; refusing overwrite")
    dest.mkdir(parents=True, exist_ok=True); manifest = {}
    for p in sorted(src.rglob("*")):
        if p.is_file():
            rel = p.relative_to(src); out = dest / rel; out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, out)
            manifest[str(rel)] = hashlib.sha256(out.read_bytes()).hexdigest()
    (dest / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True))
    return {"files": len(manifest), "manifest": manifest}

def restore_tree(backup, dest) -> dict:
    refuse_real_device(str(backup)); refuse_real_device(str(dest))
    backup, dest = Path(backup), Path(dest)
    manifest = json.loads((backup / "MANIFEST.json").read_text())
    for rel, digest in manifest.items():
        if hashlib.sha256((backup / rel).read_bytes()).hexdigest() != digest:
            raise RefusedError(f"backup corrupt: {rel} digest mismatch; restore refused")
    if dest.exists() and any(dest.iterdir()): raise RefusedError("restore dest not empty; refusing overwrite")
    dest.mkdir(parents=True, exist_ok=True)
    for rel in manifest:
        out = dest / rel; out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(backup / rel, out)
    return {"restored": len(manifest)}

@dataclass
class HealthReport:
    medium: str; temperature_c: float | None; wear_percent_used: float | None
    spare_percent: float | None; media_errors: int; critical_warning: int
    power_on_hours: int | None; status: str; reasons: list

def _judge(medium, temp, wear, spare, errors, crit, hours) -> HealthReport:
    reasons, status = [], "ok"
    def bump(s, r):
        nonlocal status
        reasons.append(r)
        if s == "critical" or status != "critical": status = s
    if crit: bump("critical", f"critical_warning={crit}")
    if errors: bump("critical", f"media_errors={errors}")
    if temp is not None and temp >= 80: bump("critical", f"temperature {temp}C >= 80C")
    elif temp is not None and temp >= 70: bump("warn", f"temperature {temp}C >= 70C")
    if wear is not None and wear >= 95: bump("critical", f"wear {wear}% >= 95%")
    elif wear is not None and wear >= 80: bump("warn", f"wear {wear}% >= 80%")
    if spare is not None and spare <= 10: bump("critical", f"spare {spare}% <= 10%")
    elif spare is not None and spare <= 25: bump("warn", f"spare {spare}% <= 25%")
    return HealthReport(medium, temp, wear, spare, errors, crit, hours, status, reasons)

def parse_nvme_smart(obj: dict) -> HealthReport:
    temp_k = obj.get("temperature")
    temp_c = (temp_k - 273) if isinstance(temp_k, (int, float)) and temp_k > 200 else temp_k
    return _judge("nvme", temp_c, obj.get("percent_used"), obj.get("avail_spare"),
                  int(obj.get("media_errors", 0)), int(obj.get("critical_warning", 0)),
                  obj.get("power_on_hours"))

def parse_smartctl(obj: dict) -> HealthReport:
    nvme = obj.get("nvme_smart_health_information_log", {})
    if nvme: return parse_nvme_smart(nvme)
    temp = obj.get("temperature", {}).get("current")
    passed = obj.get("smart_status", {}).get("passed", True)
    r = _judge("emmc", temp, None, None, 0, 0 if passed else 1,
               obj.get("power_on_time", {}).get("hours"))
    if not passed: r.reasons.append("smart_status.passed=false")
    return r

def parse_smart_text(text: str) -> HealthReport:
    kv = {}
    for line in text.splitlines():
        m = re.match(r"\s*([^:]+?)\s*:\s*(.+?)\s*$", line)
        if m: kv[m.group(1).strip().lower()] = m.group(2).strip()
    def num(*keys):
        for k in keys:
            if k in kv:
                m = re.search(r"-?\d+(\.\d+)?", kv[k])
                if m: return float(m.group())
        return None
    temp = num("temperature")
    if temp is not None and temp > 200: temp -= 273
    return _judge("nvme", temp, num("percentage used", "percent_used"),
                  num("available spare", "avail_spare"),
                  int(num("media and data integrity errors", "media_errors") or 0),
                  int(num("critical warning", "critical_warning") or 0),
                  int(num("power on hours", "power_on_hours") or 0) or None)
