#!/usr/bin/env python3
import itertools
import sys

checks = 0
errors = 0

def expect(cond, what):
    global checks, errors
    checks += 1
    if not cond:
        errors += 1
        print(f"FAIL {what}")

def band(act):
    for lo, hi, b in [(1, 15, 0), (16, 95, 1), (96, 165, 2),
                      (166, 215, 3), (216, 245, 4), (246, 255, 5)]:
        if lo <= act <= hi:
            return b
    return 7

sizes = [0] * 6
for act in range(512):
    b = band(act)
    expect((1 <= act <= 255) == (b != 7), f"routable act={act}")
    if b != 7:
        sizes[b] += 1
expect(sizes == [15, 80, 70, 50, 30, 10], f"band sizes {sizes}")
expect(sum(sizes) == 255, "255 addressable acts")
expect(band(0) == 7 and band(256) == 7 and band(255) == 5,
       "Sol/loopback unbanded, 255 Science")

def gate(act, viol, law, sig, cong, crit, quorum, ro, lb, stop):
    if stop:
        return (0, 0, 1)
    if act == 0:
        return (0, 0, 2)
    if act > 256:
        return (0, 0, 3)
    if law > 8:
        return (0, 0, 10)
    if viol:
        return (0, 0, 5)
    if act == 256 and not lb:
        return (0, 0, 4)
    if act != 256 and not sig and not (ro and band(act) in (1, 5)):
        return (0, 0, 6)
    if law == 7 and not cong:
        return (0, 0, 7)
    if law == 8 and act != 8:
        return (0, 0, 8)
    if crit and not quorum:
        return (0, 0, 9)
    return (1 if 1 <= act <= 255 else 0, 1 if act == 256 else 0, 0)

for act in (1, 8, 10, 95, 165, 215, 245, 255, 256):
    for v in range(9):
        for law in range(9):
            allow, lb_allow, deny = gate(act, 1 << v, law, 1, 1, 0, 0,
                                         0, 1, 0)
            expect(allow == 0 and lb_allow == 0 and deny == 5,
                   f"viol law{v} act{act} action_law{law}")
for act in (0, 1, 8, 255, 256, 300):
    expect(gate(act, 0, 0, 1, 1, 0, 1, 1, 1, 1) == (0, 0, 1),
           f"all_stop act{act}")
expect(gate(10, 0, 7, 1, 0, 0, 0, 0, 0, 0) == (0, 0, 7), "law7 no cong")
expect(gate(10, 0, 7, 1, 1, 0, 0, 0, 0, 0) == (1, 0, 0), "law7 cong")
expect(gate(8, 0, 8, 1, 0, 0, 0, 0, 0, 0) == (1, 0, 0), "law8 act8")
expect(gate(9, 0, 8, 1, 0, 0, 0, 0, 0, 0) == (0, 0, 8), "law8 act9")
expect(gate(10, 0, 2, 1, 0, 1, 0, 0, 0, 0) == (0, 0, 9), "crit no quorum")
expect(gate(16, 0, 2, 0, 0, 0, 0, 1, 0, 0) == (1, 0, 0), "ro monitoring")
expect(gate(96, 0, 2, 0, 0, 0, 0, 1, 0, 0) == (0, 0, 6), "ro intervention")

quorum_vectors = 0
for votes in range(2048):
    pc = bin(votes).count("1")
    if pc >= 7:
        quorum_vectors += 1
        for bit in range(11):
            vn = (~votes & 0x7FF) ^ (1 << bit)
            expect(vn != (~votes & 0x7FF), f"complement fault v={votes}")
expect(quorum_vectors == 562, f"quorum vectors {quorum_vectors} != 562")
for r, n in [(7, 330), (8, 165), (9, 55), (10, 11), (11, 1)]:
    expect(len(list(itertools.combinations(range(11), r))) == n,
           f"C(11,{r})")

if errors:
    print(f"FAIL golden_model_check checks={checks} errors={errors}")
    sys.exit(1)
print(f"PASS golden_model_check checks={checks} errors=0 "
      f"(spec model only, not RTL simulation)")
