import traceback

import test_breeding_blanket as t

names = [n for n in dir(t) if n.startswith("test_")]
passed = 0
failed = []
for n in sorted(names):
    try:
        getattr(t, n)()
        passed += 1
        print("PASS", n)
    except Exception:
        failed.append(n)
        print("FAIL", n)
        traceback.print_exc()
print(f"{passed}/{len(names)} PASS")
if failed:
    raise SystemExit(1)
