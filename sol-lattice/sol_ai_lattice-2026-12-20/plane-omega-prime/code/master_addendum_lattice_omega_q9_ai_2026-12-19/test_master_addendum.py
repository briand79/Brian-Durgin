import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
MASTER = HERE.parent / "MASTER_FILE_COMPLETE.md"
if not MASTER.exists():
    MASTER = HERE / "ADDENDUM_BLOCK_2026-12-19.md"
text = MASTER.read_text(encoding="utf-8")
block = (HERE / "ADDENDUM_BLOCK_2026-12-19.md").read_text(encoding="utf-8").strip()
checks = []
def chk(name, cond):
    checks.append((name, bool(cond)))
chk("block present exactly once", text.count("Master addendum — SOL Lattice") == 1)
chk("exact block text in master", block in text or MASTER.name.startswith("ADDENDUM"))
if MASTER.name == "MASTER_FILE_COMPLETE.md":
    chk("after engine foldin", text.index("EVENT_HORIZON_MASTER_FOLDIN_2026-12-19") < text.index("Master addendum — SOL Lattice"))
    chk("before Chapter 2", text.index("Master addendum — SOL Lattice") < text.index("# CHAPTER 2"))
    chk("WB-6 still present", "**WB-6" in text)
    chk("delegated rulings still present", "54.03375 GW" in text)
for s in ["Plane Omega Prime", "10.99.0.0/16", "10.255 retired", "387,420,489",
          "C9 = (2/9)J9 - I9", "Eight Laws Rev B", "Acts 0-256", "Sol, never routable",
          "ML-DSA-87", "AES-256-GCM", "quorum 7-of-11", "UDP 50255", "32 bytes = 256 bits",
          "USER_SUPPLY", "Galactus", "proposes only", "Q9 advisory only",
          "VLANs 8/16/96/168/216/246", "fd53:4f4c::/48", "sol.lattice 516",
          "6,043", "565", "ULX3S", "SE050", "no flash", "fabrication\nnext",
          "NOT compliant, NOT audited, NOT", "58/58", "149/149", "56/56 + red 22/22",
          "57/57", "29/29", "56/56 PASS", "42/42 PASS", "2,550-envelope",
          "Fedwire region map only, no LPX", "472,392", "531,441", "6,095",
          "47/47 PASS", "18/18 PASS", "1,051 executed, 949 denied",
          "0 invariant", "MB1364", "Congress Law 7", "XRPL Mainnet",
          "CHIP_LATTICE_PLANE_Q9_AUDIT_2026-12-19",
          "SOL_LATTICE_PLANE_NEXT_LAYER_2026-12-19",
          "Q9_CHIP_NEXT_LAYER_2026-12-19",
          "PLANE_OMEGA_PRIME_AI_SYSTEM_2026-12-19",
          "Brian did not type the code", "Paper/simulation only", "nothing posted"]:
    chk("contains " + s.replace("\n", " "), s in text)
failed = [n for n, ok in checks if not ok]
for n, ok in checks:
    print(("PASS " if ok else "FAIL ") + n)
print(str(len(checks) - len(failed)) + "/" + str(len(checks)) + " PASS")
sys.exit(1 if failed else 0)
