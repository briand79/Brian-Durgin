import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FORBIDDEN = tuple(
    prefix for prefix in (
        "/" + "workspace/",
        "/" + "home/hatch/",
        "~/" + "workspace/",
    )
)


def find_bad_python_roots():
    bad = []
    for path in HERE.rglob("*.py"):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for marker in FORBIDDEN:
            if marker in text:
                bad.append((path.relative_to(HERE).as_posix(), marker))
    return bad


def main():
    bad = find_bad_python_roots()
    if bad:
        for path, marker in bad:
            print("BAD_ROOT", path, marker)
        sys.exit(1)
    print("BAD_ROOT_SCAN_PASS")


if __name__ == "__main__":
    main()
