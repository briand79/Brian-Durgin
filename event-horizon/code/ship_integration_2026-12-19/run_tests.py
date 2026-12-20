import test_integration_calc as t

names = [n for n in dir(t) if n.startswith("test_")]
passed = 0
for n in sorted(names):
    getattr(t, n)()
    passed += 1
    print("PASS", n)
print(str(passed) + "/" + str(len(names)) + " PASS")
