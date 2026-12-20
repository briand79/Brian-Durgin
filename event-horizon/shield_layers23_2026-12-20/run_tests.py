import sys
import traceback

import test_shield_layers as t


def main():
    names = sorted(n for n in dir(t) if n.startswith("test_"))
    passed = 0
    failed = 0
    lines = []
    for n in names:
        try:
            getattr(t, n)()
            passed += 1
            lines.append("PASS " + n)
        except Exception:
            failed += 1
            lines.append("FAIL " + n)
            lines.append(traceback.format_exc())
    lines.append("TOTAL " + str(passed + failed) + " PASS " + str(passed) + " FAIL " + str(failed))
    sys.stdout.write("\n".join(lines) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
