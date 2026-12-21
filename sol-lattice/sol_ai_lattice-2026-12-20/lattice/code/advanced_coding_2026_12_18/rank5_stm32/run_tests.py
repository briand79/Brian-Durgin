import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
BINARY = ROOT / "build" / "test_rank5"
TEST_SOURCE = ROOT / "tests" / "test_main.c"
RESULTS = ROOT / "results.json"


def test_names():
    source = TEST_SOURCE.read_text(encoding="utf-8")
    match = re.search(r"static const test_fn_t tests\[\] = \{(.*?)\};", source, re.DOTALL)
    if match is None:
        raise SystemExit(2)
    return re.findall(r"\b(test_[a-z0-9_]+)\b", match.group(1))


def run_one(index):
    completed = subprocess.run(
        [str(BINARY), str(index)],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    return completed


def main():
    names = test_names()
    sanitizers = (
        [name.strip() for name in sys.argv[1].split(",") if name.strip()]
        if len(sys.argv) > 1
        else []
    )
    count_run = subprocess.run(
        [str(BINARY), "count"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if count_run.returncode != len(names):
        results = {
            "suite": "rank5_stm32",
            "host_simulated": True,
            "sanitizers": sanitizers,
            "total": len(names),
            "passed": 0,
            "failed": len(names),
            "error": "test count mismatch between binary and test source",
            "tests": [],
        }
        RESULTS.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        return 1
    entries = []
    failures = 0
    for index, name in enumerate(names):
        completed = run_one(index)
        passed = completed.returncode == 0
        if not passed:
            failures += 1
        entries.append(
            {
                "index": index,
                "name": name,
                "passed": passed,
                "exit_code": completed.returncode,
                "stderr": completed.stderr.strip(),
            }
        )
    results = {
        "suite": "rank5_stm32",
        "host_simulated": True,
        "sanitizers": sanitizers,
        "total": len(names),
        "passed": len(names) - failures,
        "failed": failures,
        "tests": entries,
    }
    RESULTS.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return failures


if __name__ == "__main__":
    sys.exit(main())
