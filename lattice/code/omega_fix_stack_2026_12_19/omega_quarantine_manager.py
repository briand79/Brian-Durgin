import argparse
import hashlib
import json
import pathlib
import shutil
import sys
import zipfile
def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()
def iter_root(root):
    for path in sorted(root.rglob("*")):
        if path.is_file() and "omega_quarantine" not in str(path).lower():
            yield path
def index_root(root, manifest_path):
    root = pathlib.Path(root).expanduser().resolve()
    entries = []
    by_hash = {}
    for path in iter_root(root):
        rel = str(path.relative_to(root))
        digest = sha256_file(path)
        entries.append({"path": rel, "bytes": path.stat().st_size, "sha256": digest})
        by_hash.setdefault(digest, []).append(rel)
    for entry in entries:
        entry["copies"] = len(by_hash[entry["sha256"]])
        entry["sole_master"] = entry["copies"] == 1
    manifest = {"root": str(root), "files": len(entries), "sole_masters": sum(1 for e in entries if e["sole_master"]), "duplicate_groups": sum(1 for v in by_hash.values() if len(v) > 1), "deletions": 0, "entries": entries}
    manifest_path = pathlib.Path(manifest_path).expanduser().resolve()
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest
def load_manifest(manifest_path):
    return json.loads(pathlib.Path(manifest_path).expanduser().resolve().read_text(encoding="utf-8"))
def verify_manifest(manifest_path, root=None):
    manifest = load_manifest(manifest_path)
    base = pathlib.Path(root).expanduser().resolve() if root else pathlib.Path(manifest["root"])
    ok = 0
    missing = []
    mismatch = []
    for entry in manifest["entries"]:
        path = base / entry["path"]
        if not path.is_file():
            missing.append(entry["path"])
        elif sha256_file(path) != entry["sha256"] or path.stat().st_size != entry["bytes"]:
            mismatch.append(entry["path"])
        else:
            ok += 1
    return {"ok": ok, "missing": missing, "mismatch": mismatch, "verified": not missing and not mismatch}
def quarantine(root, manifest_path, quarantine_dir, apply=False):
    manifest = load_manifest(manifest_path)
    base = pathlib.Path(root).expanduser().resolve()
    qdir = pathlib.Path(quarantine_dir).expanduser().resolve()
    moved = []
    refused_sole = []
    seen = set()
    for entry in manifest["entries"]:
        if entry["sole_master"]:
            refused_sole.append(entry["path"])
            continue
        if entry["sha256"] in seen:
            source = base / entry["path"]
            target = qdir / entry["path"]
            moved.append(entry["path"])
            if apply and source.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(source), str(target))
        else:
            seen.add(entry["sha256"])
    return {"mode": "apply" if apply else "dry", "quarantined": moved, "sole_masters_refused": len(refused_sole), "deletions": 0}
def restore(manifest_path, quarantine_dir, root, apply=False):
    manifest = load_manifest(manifest_path)
    qdir = pathlib.Path(quarantine_dir).expanduser().resolve()
    base = pathlib.Path(root).expanduser().resolve()
    restored = []
    for entry in manifest["entries"]:
        source = qdir / entry["path"]
        target = base / entry["path"]
        if source.is_file() and not target.exists():
            if sha256_file(source) != entry["sha256"]:
                continue
            restored.append(entry["path"])
            if apply:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(source), str(target))
    return {"mode": "apply" if apply else "dry", "restored": restored, "deletions": 0}
def archive(manifest_path, root, archive_path):
    manifest = load_manifest(manifest_path)
    base = pathlib.Path(root).expanduser().resolve()
    archive_path = pathlib.Path(archive_path).expanduser().resolve()
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    added = 0
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr("MANIFEST.json", json.dumps(manifest, indent=2, sort_keys=True))
        for entry in manifest["entries"]:
            path = base / entry["path"]
            if path.is_file() and sha256_file(path) == entry["sha256"]:
                bundle.write(path, entry["path"])
                added += 1
    return {"archive": str(archive_path), "files_archived": added, "archive_sha256": sha256_file(archive_path), "deletions": 0}
def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("index", "verify", "quarantine", "restore", "archive"):
        item = sub.add_parser(name)
        item.add_argument("--root", required=True)
        item.add_argument("--manifest", required=True)
        item.add_argument("--quarantine-dir", default="omega_quarantine")
        item.add_argument("--archive", default="omega_archive.zip")
        item.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "index":
        manifest = index_root(args.root, args.manifest)
        result = {key: manifest[key] for key in ("root", "files", "sole_masters", "duplicate_groups", "deletions")}
    elif args.command == "verify":
        result = verify_manifest(args.manifest, args.root)
    elif args.command == "quarantine":
        result = quarantine(args.root, args.manifest, args.quarantine_dir, args.apply)
    elif args.command == "restore":
        result = restore(args.manifest, args.quarantine_dir, args.root, args.apply)
    else:
        result = archive(args.manifest, args.root, args.archive)
    sys.stdout.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
