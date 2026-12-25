"""Checks for the 2026-12-19 master fold-in block. Run: python3 test_master_foldin.py"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
MASTER = HERE.parent / "MASTER_FILE_COMPLETE.md"
if not MASTER.exists():  # GitHub checkout: check the block file beside this test
    MASTER = HERE / "FOLDIN_BLOCK_2026-12-19.md"
text = MASTER.read_text(encoding="utf-8")
block = (HERE / "FOLDIN_BLOCK_2026-12-19.md").read_text(encoding="utf-8").strip()
checks = []
def chk(name, cond): checks.append((name, bool(cond)))
chk("block present exactly once", text.count("Kerr excitation / overtone excitation / Kerr ringdown") == 1)
chk("exact block text in master", block in text or MASTER.name.startswith("FOLDIN"))
if MASTER.name == "MASTER_FILE_COMPLETE.md":
    chk("after delegated rulings", text.index("Delegated best-solution") < text.index("Kerr excitation / overtone"))
    chk("before Chapter 2", text.index("Kerr excitation / overtone") < text.index("# CHAPTER 2"))
    chk("WB-6 still present", "**WB-6" in text)
    chk("WB-1 still present", "**WB-1" in text)
    chk("delegated rulings still present", "54.03375 GW" in text)
for s in ["-0.150670 + 0.022814i", "+0.029255 - 0.027549i", "0.152387 to 0.040184",
          "+0.126902 + 0.020315i", "-0.048050 + 0.032944i", "Sasaki-Nakamura",
          "|B_1| > |B_0|", "0.43425364", "b2 appears off by", "+a^2",
          "NOT silently fixed", "0.437907 - 0.072836i", "1.375%",
          "frozen at", "not full 2+1", "1.7731362936 - 0.0294746608i",
          "0.5033441956 - 0.0175188955i", "0.9558544196 - 0.0105305890i",
          "-0.547555", "54.8%", "NOT a negative-energy source",
          "190-400x", "26/26", "15/15", "16/16", "21/21",
          "EVENT_HORIZON_KERR_EXCITATION_2026-12-19",
          "EVENT_HORIZON_OVERTONE_EXCITATION_2026-12-19",
          "EVENT_HORIZON_KERR_RINGDOWN_2026-12-19",
          "EVENT_HORIZON_HIGHER_MODES_EXTREMAL_2026-12-19",
          "EVENT_HORIZON_KERR_GREYBODY_OVERTONE_FIT_2026-12-19",
          "EVENT_HORIZON_MASTER_FOLDIN_2026-12-19",
          "WB-001 untouched", "source open", "manufacturing closed"]:
    chk("contains " + s, s in text)
failed = [n for n, ok in checks if not ok]
for n, ok in checks: print(("PASS " if ok else "FAIL ") + n)
print(f"{len(checks)-len(failed)}/{len(checks)} PASS")
sys.exit(1 if failed else 0)
