import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
LEGACY_CAD = HERE / "event-horizon" / "code" / "full_cad_2026-12-20"
FORBIDDEN = tuple(
    prefix for prefix in (
        "/" + "workspace/",
        "/" + "home/hatch/",
        "~/" + "workspace/",
    )
)
FORBIDDEN_PRIORS = (
    "prior_src",
    "prior_parts",
    "prior_renders",
    "prior package",
)
CHEAT_SHEET_NAMES = (
    "make_cheat_sheet.py",
    "cheat_sheet.py",
)


def find_bad_python_roots():
    bad = []
    for path in HERE.rglob("*.py"):
        if path == pathlib.Path(__file__).resolve() or LEGACY_CAD in path.parents:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for marker in FORBIDDEN:
            if marker in text:
                bad.append((path.relative_to(HERE).as_posix(), marker))
        for marker in FORBIDDEN_PRIORS:
            if marker in text.lower():
                bad.append((path.relative_to(HERE).as_posix(), marker))
    return bad


def main():
    bad = find_bad_python_roots()
    cheat_scripts = [
        path for path in HERE.rglob("*.py")
        if any(name in path.name for name in CHEAT_SHEET_NAMES)
        and path != pathlib.Path(__file__).resolve()
    ]
    if not cheat_scripts:
        print("CHEAT_SHEET_SCAN_PASS scripts=0")
        sys.exit(1)
    if bad:
        for path, marker in bad:
            print("BAD_ROOT", path, marker)
        sys.exit(1)
    print(
        "BAD_ROOT_SCAN_PASS legacy_cad_excluded=true cheat_sheet_scripts="
        + str(len(cheat_scripts))
    )


if __name__ == "__main__":
    main()
