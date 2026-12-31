"""Full published-vector sweep for the C1 ML-DSA-87 verify core.

Design by Brian Joseph Durgin. Code by Muse.

Runs every runnable test case from two published vector sets through the
UNMODIFIED C1 RTL (copied byte-for-byte into this package; see
SHA256SUMS.txt) via the C1 tb_verify bench:

  1. C2SP Wycheproof ML-DSA-87 verify set
     (vectors/mldsa_87_verify_test.json, 241 tests).
  2. NIST ACVP ML-DSA sigVer FIPS 204 vector set, ML-DSA-87 groups only
     (vectors/acvp_mldsa_sigver_prompt.json +
      vectors/acvp_mldsa_sigver_expectedResults.json, 60 tests).

A case is RUNNABLE through the unmodified bench/host interface only if
it can be presented exactly as published:

  - public key exactly 2592 bytes and signature exactly 4627 bytes
    (the bench loads fixed-length buffers; a wrong-length vector cannot
    be presented without altering it),
  - message at most 256 bytes and context at most 255 bytes
    (the core's documented host-buffer caps),
  - the case supplies a message and context (ACVP internal-interface
    groups supply a precomputed mu instead; the core has no mu input),
  - pure mode (ACVP preHash groups are out of scope for this pure-mode
    core).

Non-runnable cases are recorded with their reason and are NOT counted
as passes or failures of the RTL. No vector is altered, padded,
truncated, or regenerated.

Usage: python3 run_vectorsweep.py [--workers N]
Writes build/ products, vectorsweep_results_2026-12-31.log and
vectorsweep_summary.json in this folder.
"""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
VECTORS = HERE / "vectors"
PK_LEN = 2592
SIG_LEN = 4627
MSG_MAX = 256
CTX_MAX = 255
TIMEOUT_S = 300

SOURCES = [
    HERE / "poly_ram.v",
    HERE / "ntt_zeta_rom.v",
    HERE / "ntt_engine.v",
    HERE / "keccak_f1600.v",
    HERE / "shake_sponge.v",
    HERE / "mldsa87_verify_top.v",
    HERE / "tb_verify.v",
]


def write_bytes_memh(path, data):
    path.write_text("".join(format(b, "02x") + "\n" for b in data), encoding="utf-8")


def collect_cases():
    cases = []  # dicts: id, source, expect (1/0), flags, runnable, reason, pk, sig, msg, ctx
    wy = json.loads((VECTORS / "mldsa_87_verify_test.json").read_text(encoding="utf-8"))
    for group in wy["testGroups"]:
        gpk = group.get("publicKey")
        for t in group["tests"]:
            pk = bytes.fromhex(t.get("publicKey", gpk))
            sig = bytes.fromhex(t["sig"])
            msg = bytes.fromhex(t["msg"])
            ctx = bytes.fromhex(t.get("ctx", "") or "")
            expect = 1 if t["result"] == "valid" else 0
            reason = ""
            if len(pk) != PK_LEN:
                reason = "public key length %d != %d" % (len(pk), PK_LEN)
            elif len(sig) != SIG_LEN:
                reason = "signature length %d != %d" % (len(sig), SIG_LEN)
            elif len(msg) > MSG_MAX:
                reason = "message length %d > host cap %d" % (len(msg), MSG_MAX)
            elif len(ctx) > CTX_MAX:
                reason = "context length %d > host cap %d" % (len(ctx), CTX_MAX)
            cases.append({
                "id": "wycheproof_tc%d" % t["tcId"], "source": "wycheproof",
                "expect": expect, "flags": t.get("flags", []),
                "runnable": not reason, "reason": reason,
                "pk": pk, "sig": sig, "msg": msg, "ctx": ctx,
            })
    prompt = json.loads((VECTORS / "acvp_mldsa_sigver_prompt.json").read_text(encoding="utf-8"))
    expected = json.loads((VECTORS / "acvp_mldsa_sigver_expectedResults.json").read_text(encoding="utf-8"))
    emap = {}
    for g in expected["testGroups"]:
        for t in g["tests"]:
            emap[(g["tgId"], t["tcId"])] = bool(t["testPassed"])
    for group in prompt["testGroups"]:
        if group.get("parameterSet") != "ML-DSA-87":
            continue
        iface = group.get("signatureInterface")
        prehash = group.get("preHash")
        for t in group["tests"]:
            cid = "acvp_tg%d_tc%d" % (group["tgId"], t["tcId"])
            expect = 1 if emap[(group["tgId"], t["tcId"])] else 0
            flags = ["acvp:%s" % iface] + (["acvp:preHash"] if prehash == "preHash" else [])
            reason = ""
            pk = sig = msg = ctx = b""
            if iface == "internal":
                reason = "ACVP internal interface supplies precomputed mu; core has no mu input"
            elif prehash == "preHash":
                reason = "ACVP preHash mode; core is pure-mode only"
            else:
                pk = bytes.fromhex(t["pk"])
                sig = bytes.fromhex(t["signature"])
                msg = bytes.fromhex(t["message"])
                ctx = bytes.fromhex(t.get("context", "") or "")
                if len(pk) != PK_LEN:
                    reason = "public key length %d != %d" % (len(pk), PK_LEN)
                elif len(sig) != SIG_LEN:
                    reason = "signature length %d != %d" % (len(sig), SIG_LEN)
                elif len(msg) > MSG_MAX:
                    reason = "message length %d > host cap %d" % (len(msg), MSG_MAX)
                elif len(ctx) > CTX_MAX:
                    reason = "context length %d > host cap %d" % (len(ctx), CTX_MAX)
            cases.append({
                "id": cid, "source": "acvp", "expect": expect, "flags": flags,
                "runnable": not reason, "reason": reason,
                "pk": pk, "sig": sig, "msg": msg, "ctx": ctx,
            })
    return cases


def run_case(case, vvp_path):
    cdir = BUILD / case["id"]
    cdir.mkdir(parents=True, exist_ok=True)
    write_bytes_memh(cdir / "pk.memh", case["pk"])
    write_bytes_memh(cdir / "sig.memh", case["sig"])
    write_bytes_memh(cdir / "msg.memh", case["msg"] if case["msg"] else b"\x00")
    write_bytes_memh(cdir / "ctx.memh", case["ctx"] if case["ctx"] else b"\x00")
    cmd = [
        "vvp", str(vvp_path),
        "+PK=pk.memh", "+SIG=sig.memh", "+MSG=msg.memh", "+CTX=ctx.memh",
        "+MLEN=" + str(len(case["msg"])),
        "+CLEN=" + str(len(case["ctx"])),
        "+EXPECT=" + str(case["expect"]),
        "+CASE=" + case["id"],
    ]
    try:
        proc = subprocess.run(cmd, cwd=str(cdir), capture_output=True, text=True, timeout=TIMEOUT_S)
        out = proc.stdout + proc.stderr
    except subprocess.TimeoutExpired:
        out = "TIMEOUT"
    got = None
    for line in out.splitlines():
        if "TB_VERIFY PASS" in line or "TB_VERIFY FAIL" in line:
            got = int(line.rsplit("got=", 1)[1].strip())
    case["got"] = got
    case["ok"] = (got == case["expect"])
    return case


def main():
    workers = 2
    if "--workers" in sys.argv:
        workers = int(sys.argv[sys.argv.index("--workers") + 1])
    BUILD.mkdir(exist_ok=True)
    vvp_path = BUILD / "tb_verify.vvp"
    cmd = ["iverilog", "-g2005", "-o", str(vvp_path)] + [str(s) for s in SOURCES]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert "error" not in (proc.stdout + proc.stderr).lower(), proc.stdout + proc.stderr

    cases = collect_cases()
    runnable = [c for c in cases if c["runnable"]]
    print("total cases: %d, runnable: %d, not runnable: %d" % (len(cases), len(runnable), len(cases) - len(runnable)), flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(lambda c: run_case(c, vvp_path), runnable))
    by_id = {c["id"]: c for c in results}

    lines = []
    summary = {"sources": {}, "findings": []}
    for src in ("wycheproof", "acvp"):
        sc = [c for c in cases if c["source"] == src]
        sr = [c for c in sc if c["runnable"]]
        valid = [c for c in sr if c["expect"] == 1]
        invalid = [c for c in sr if c["expect"] == 0]
        va = sum(1 for c in valid if by_id[c["id"]]["ok"])
        ir = sum(1 for c in invalid if by_id[c["id"]]["ok"])
        summary["sources"][src] = {
            "total": len(sc), "runnable": len(sr), "not_runnable": len(sc) - len(sr),
            "valid_run": len(valid), "valid_accepted": va, "valid_failed": len(valid) - va,
            "invalid_run": len(invalid), "invalid_rejected": ir,
            "invalid_wrongly_accepted": len(invalid) - ir,
        }
        lines.append("SOURCE %s: total=%d runnable=%d not_runnable=%d valid_run=%d valid_accepted=%d valid_failed=%d invalid_run=%d invalid_rejected=%d invalid_wrongly_accepted=%d" % (
            src, len(sc), len(sr), len(sc) - len(sr), len(valid), va, len(valid) - va,
            len(invalid), ir, len(invalid) - ir))
    # per-flag breakdown over runnable cases (a case counts under each flag it carries)
    flag_stats = {}
    for c in runnable:
        keys = c["flags"] if c["flags"] else ["(no flag)"]
        for k in keys:
            st = flag_stats.setdefault(k, {"run": 0, "ok": 0, "bad": 0})
            st["run"] += 1
            if by_id[c["id"]]["ok"]:
                st["ok"] += 1
            else:
                st["bad"] += 1
    summary["per_flag_runnable"] = flag_stats
    for k in sorted(flag_stats):
        lines.append("FLAG %s: run=%d correct=%d wrong=%d" % (k, flag_stats[k]["run"], flag_stats[k]["ok"], flag_stats[k]["bad"]))
    lines.append("")
    for c in cases:
        if not c["runnable"]:
            lines.append("CASE %s source=%s NOT_RUNNABLE reason=%s expect=%d flags=%s" % (
                c["id"], c["source"], c["reason"], c["expect"], ",".join(c["flags"])))
        else:
            r = by_id[c["id"]]
            verdict = "OK" if r["ok"] else "FINDING"
            lines.append("CASE %s source=%s expect=%d got=%s %s flags=%s" % (
                c["id"], c["source"], c["expect"], r["got"], verdict, ",".join(c["flags"])))
            if not r["ok"]:
                summary["findings"].append({"case": c["id"], "source": c["source"],
                                            "expect": c["expect"], "got": r["got"],
                                            "flags": c["flags"]})
    (HERE / "vectorsweep_results_2026-12-31.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HERE / "vectorsweep_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("\n".join(lines[: len(summary["sources"]) + len(flag_stats) + 1]))
    print("findings:", len(summary["findings"]))


if __name__ == "__main__":
    main()
