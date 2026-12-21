import pathlib
import re
import sys
FORBIDDEN = (
    (re.compile(r"10\.255\.0\.(?!0/16)"), "live retired subnet"),
    (re.compile(r"ML-DSA-87.{0,40}FIPS[\s_-]*203", re.I), "ML-DSA-87 wrong FIPS"),
    (re.compile(r"50\s*MHz.*timing.?pass", re.I), "unverified timing claim"),
    (re.compile(r"0\.127\s*mm.*adapter", re.I), "stale adapter rule"),
)
def main():
    base = pathlib.Path(__file__).resolve().parent
    hits = []
    for p in sorted(base.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".py", ".c", ".h", ".md", ".txt"}:
            continue
        if p.name == "verify_omega_drift.py":
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        for i, line in enumerate(text.splitlines(), 1):
            if "RETIRED" in line or "retired" in line:
                continue
            for pat, reason in FORBIDDEN:
                if pat.search(line):
                    hits.append(str(p.name) + ":" + str(i) + ": " + reason)
    if hits:
        sys.stderr.write("\n".join(hits) + "\n")
        return 1
    return 0
if __name__ == "__main__":
    sys.exit(main())
