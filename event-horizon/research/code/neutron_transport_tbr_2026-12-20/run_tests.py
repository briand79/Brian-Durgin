import sys
import traceback

import test_neutron_transport as t


def main():
    names = sorted(n for n in dir(t) if n.startswith("test_"))
    passed = 0
    failed = 0
    for name in names:
        try:
            getattr(t, name)()
            passed += 1
            sys.stdout.write("PASS " + name + "\n")
        except Exception:
            failed += 1
            sys.stdout.write("FAIL " + name + "\n")
            sys.stdout.write(traceback.format_exc() + "\n")
    sys.stdout.write("TOTAL " + str(passed + failed) + " PASS " + str(passed) + " FAIL " + str(failed) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
