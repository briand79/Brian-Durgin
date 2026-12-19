import argparse
import hashlib
import json
import pathlib
import re
import sys
WG_RECORD = "10.99.0.0/16"
WG_RETIRED = "10.255.0.0/16"
TEXT_SUFFIXES = {".py", ".c", ".h", ".v", ".md", ".txt", ".json", ".yaml", ".yml", ".lpf", ".sh", ".csv"}
EXCLUDED_TOKENS = ("event_horizon", "event-horizon", "eh_00", "omega_fix_stack", "omega_fix_dry", "omega_fix_applied", "omega_next")
RETIRED_CONTEXT = re.compile(r"retir|supersed|reject|forbid|conflict|never|not the record|old\b|assert.*==\s*0|raises|require_wireguard|re\.compile", re.I)
LIVE_CONTEXT = re.compile(r"record|candidate|hub|peer|allowed|subnet|wireguard|wg_|management", re.I)
DRIFT = (
    (re.compile(r"(ML-DSA-87(?:(?!FIPS[\s_-]*204|ML-KEM).){0,30})FIPS[\s_-]*203", re.I), r"\1FIPS 204", "ml_dsa_fips_204"),
    (re.compile(r"0\.127(\s*mm.{0,30}adapter)", re.I), r"0.09\1", "adapter_track_0_09"),
    (re.compile(r"50\s*MHz(.*timing.?(pass|verified))", re.I), r"25 MHz\1", "timing_25mhz_only"),
)
def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()
def iter_files(root):
    dated = [item for item in sorted(root.iterdir()) if item.is_dir() and item.name.endswith("2026-12-19")]
    starts = dated if dated else [root]
    for start in starts:
        yield from iter_start(root, start)
def iter_start(root, start):
    for path in sorted(start.rglob("*")):
        if not path.is_file():
            continue
        low = str(path).lower()
        if any(token in low for token in EXCLUDED_TOKENS):
            continue
        yield path
def fix_line(line, path_name=''):
    changes = []
    fixed = line
    if "10.255" in fixed and not path_name.startswith("test_") and LIVE_CONTEXT.search(fixed) and not RETIRED_CONTEXT.search(fixed):
        fixed = fixed.replace("10.255.0.0/16", WG_RECORD).replace("10.255.0.1", "10.99.0.1").replace("10.255.1.", "10.99.1.").replace("10.255.0.", "10.99.0.")
        if fixed != line:
            changes.append("wireguard_10_99_record")
    if "re.compile" in fixed or "FIPS 204" in fixed:
        return fixed, changes
    for pattern, replacement, name in DRIFT:
        newer = pattern.sub(replacement, fixed)
        if newer != fixed:
            changes.append(name)
            fixed = newer
    return fixed, changes
def scan(root, out_dir, apply):
    root = pathlib.Path(root).expanduser().resolve()
    out_dir = pathlib.Path(out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    fixes = []
    retired_mentions = 0
    by_hash = {}
    by_name = {}
    files_scanned = 0
    for path in iter_files(root):
        files_scanned += 1
        rel = str(path.relative_to(root))
        by_name.setdefault(path.name, []).append(rel)
        try:
            by_hash.setdefault(sha256_file(path), []).append(rel)
        except OSError:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError):
            continue
        new_lines = []
        file_changes = []
        for number, line in enumerate(text.splitlines(keepends=True), 1):
            if "10.255" in line and RETIRED_CONTEXT.search(line):
                retired_mentions += 1
            fixed, changes = fix_line(line, path.name)
            if changes:
                file_changes.append({"line": number, "changes": changes, "before": line.strip()[:200], "after": fixed.strip()[:200]})
            new_lines.append(fixed)
        if file_changes:
            fixes.append({"path": rel, "edits": file_changes})
            if apply:
                backup = out_dir / "backups" / rel
                backup.parent.mkdir(parents=True, exist_ok=True)
                backup.write_text(text, encoding="utf-8")
                path.write_text("".join(new_lines), encoding="utf-8")
    duplicate_content = {key: value for key, value in by_hash.items() if len(value) > 1}
    duplicate_names = {key: value for key, value in by_name.items() if len(value) > 1}
    report = {
        "root": str(root),
        "mode": "apply" if apply else "dry",
        "wireguard_record": WG_RECORD,
        "wireguard_retired": WG_RETIRED,
        "files_scanned": files_scanned,
        "files_to_fix": len(fixes),
        "edits": sum(len(item["edits"]) for item in fixes),
        "fixes": fixes,
        "retired_context_mentions_kept": retired_mentions,
        "duplicate_content_groups": len(duplicate_content),
        "duplicate_content_files": sum(len(value) for value in duplicate_content.values()),
        "duplicates": duplicate_content,
        "duplicate_name_groups": len(duplicate_names),
        "deletions": 0,
        "keys": "USER_SUPPLY",
        "soc2_compliant": False,
    }
    report_path = out_dir / "omega_fix_report.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary = {key: report[key] for key in ("mode", "wireguard_record", "files_scanned", "files_to_fix", "edits", "retired_context_mentions_kept", "duplicate_content_groups", "duplicate_content_files", "duplicate_name_groups", "deletions")}
    summary["report"] = str(report_path)
    return summary
def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    summary = scan(args.root, args.out_dir, args.apply)
    sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
