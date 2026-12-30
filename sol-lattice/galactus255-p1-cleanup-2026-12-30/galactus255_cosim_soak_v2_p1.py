import ast
import hashlib
import json
import random
import re
import subprocess
import sys
import time
import tokenize
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent
CREDIT = "Design by Brian Joseph Durgin. Code by Muse, built with help from @grok."
SEED = 20261230
PACKETS = {
    "accepted": (57, "47323535010100000000002d00000000000000000000000114d428d9975fddfbe34d4e0589cf706fb7d3c76c63e49d19db2c0ad39b622efcdc"),
    "sol0_source": (57, "47323535010100000000002d000000000000000000000002b0174f08626358aa4bb8976269e971eb8863fd4c0f36b45abdb73f4b4ec29d0191"),
    "sol0_destination": (57, "47323535010100000000002d000000000000000000000003857f56fa753b7b575fcb55f108ca87c79dc5e3d3301c0e4e8d43d2427b2d52d13d"),
    "law0": (57, "47323535010100000000002d000000000000000000000004609d58579ac27ab9e34471a61f64f617908b80856d007f9004b84607fe2c9d1999"),
    "law1": (57, "47323535010100000000002d0000000000000000000000055eee5425303bb905223d7998868029fea1266084f9a9cb4300a500b59fac677d3c"),
    "undeclared": (57, "47323535010100000000002d00000000000000000000000606e32fbf58cb98695d47d0133ca9673fee72d4e6e7de0dcdca43ab435ac0ece45c"),
    "plaintext": (29, "47323535010000000000001114fa000000070000006a001e000186a080"),
    "other_node": (57, "47323535010100000000002d0000000000000000000000088d0543dc36504e03737c8f6da9fab8dda1d619761340899152c795efe41662ef91"),
    "node255_science_src": (57, "47323535010100000000002d0000000000000000000002bc190ac5d5b512214eca6cea96610f2dc3729b4a71bfc231e15dce73e7580cee5a6e"),
    "all_stop_flag_bit2": (57, "47323535010500000000002d0000000000000000000003e83329837d1c2b7a3a2a4ee5255e7db63fa2051b1ef1bb21d9a19907b0588fe4146a"),
    "plant_life_law1": (57, "47323535010100000000002d00000000000000000000038458b985276843c5b1e97364a15f0ee4fcb1d81341cebe0dbf8e0a64877907a5c656"),
}
RW_REGS = {0x08: 0xFF, 0x09: 0xFF, 0x0A: 0xFFFF, 0x0B: 0xFFFF, 0x0D: 0x1, 0x18: 0xFF, 0x2B: 0xFFFF, 0x32: 0x1FF}


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_kv(line):
    out = {"tag": line.split()[1]}
    for key, value in re.findall(r"(\w+)=(\S+)", line):
        out[key] = value
    return out


def as_int(value):
    if re.fullmatch(r"[01xz]+", value) and not value.isdigit():
        return value
    return int(value)


class Bridge:
    def __init__(self, workdir):
        self.workdir = Path(workdir)
        self.log = []
        self.proc = subprocess.Popen(["vvp", "-n", str(self.workdir / "cosim.vvp")], cwd=str(self.workdir), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        self.responses = 0
        ready = self.read_until("READY")
        self.ready = ready

    def read_until(self, tag):
        lines = []
        while True:
            line = self.proc.stdout.readline()
            if line == "":
                raise RuntimeError("vvp closed: " + " | ".join(lines[-5:]))
            line = line.rstrip("\n")
            self.log.append("< " + line)
            if line.startswith("R "):
                self.responses += 1
                lines.append(line)
                if line.split()[1] == tag:
                    return lines

    def cmd(self, text, tag):
        self.log.append("> " + text)
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()
        return self.read_until(tag)

    def status(self, command="STATUS"):
        return parse_kv(self.cmd(command, command.split()[0])[-1])

    def read(self, addr):
        line = self.cmd("RD %02x" % addr, "RD")[-1]
        parts = line.split()
        return {"addr": int(parts[2], 16), "data": int(parts[3], 16), "latency": int(parts[4]), "cycle": int(parts[5])}

    def write(self, addr, data):
        line = self.cmd("WR %02x %08x" % (addr, data), "WR")[-1]
        parts = line.split()
        return {"addr": int(parts[2], 16), "data": int(parts[3], 16), "ack": int(parts[4], 16), "latency": int(parts[5]), "cycle": int(parts[6])}

    def sol(self, hexdata):
        lines = self.cmd("SOL " + hexdata, "SOLST")
        head = lines[0].split()
        info = {p.split("=")[0]: int(p.split("=")[1]) for p in head[2:]}
        info["status"] = parse_kv(lines[-1])
        return info

    def edges(self, n):
        self.log.append("> STEP %d" % n)
        self.proc.stdin.write("STEP %d\n" % n)
        self.proc.stdin.flush()
        out = []
        while len(out) < n:
            line = self.proc.stdout.readline().rstrip("\n")
            self.log.append("< " + line)
            if line.startswith("R EDGE"):
                out.append(parse_kv(line))
        return out

    def close(self):
        try:
            self.cmd("QUIT", "QUIT")
        finally:
            self.proc.stdin.close()
            self.proc.wait(timeout=60)


def load_hex(path):
    return [int(x, 16) for x in Path(path).read_text().split()]


def cram_load(bridge, data, base):
    bridge.write(0x62, base)
    acks = 0
    for byte in data:
        r = bridge.write(0x63, byte)
        acks += 1 if r["ack"] == 0x4B else 0
    return acks


class Soak:
    def __init__(self, workdir):
        self.workdir = Path(workdir)
        self.bridge = Bridge(workdir)
        self.checks = []
        self.phases = {}
        self.latencies = []

    def check(self, phase, name, ok, observed):
        self.checks.append({"phase": phase, "name": name, "pass": bool(ok), "observed": observed})
        return bool(ok)

    def phase_a(self):
        b = self.bridge
        cold = b.status("COLD")
        self.check("a", "cold boot holds reset with rst_n low and PLL unlocked", cold["rst_n"] == "0" and cold["pll_lock"] == "0" and cold["chain"] == "1111" and cold["rst"] == "1", cold)
        held = b.status("RSTN 1")
        self.check("a", "reset stays asserted while PLL is unlocked", held["rst_n"] == "1" and held["chain"] == "1111" and held["rst"] == "1", held)
        unlocked = b.edges(2)
        self.check("a", "no release edge propagates before PLL lock", all(e["chain"] == "1111" and e["rst"] == "1" for e in unlocked), unlocked)
        locked = b.status("PLL 1")
        self.check("a", "PLL lock verified", locked["pll_lock"] == "1" and locked["rst"] == "1", locked)
        edges = b.edges(4)
        chains = [e["chain"] for e in edges]
        rsts = [e["rst"] for e in edges]
        self.check("a", "four-cycle reset release 1110 1100 1000 0000", chains == ["1110", "1100", "1000", "0000"] and rsts == ["1", "1", "1", "0"], {"chains": chains, "rst": rsts})
        ident = b.read(0x00)
        version = b.read(0x01)
        self.latencies += [ident["latency"], version["latency"]]
        self.check("a", "UART read ID = G255 after boot", ident["data"] == 0x47323535, ident)
        self.check("a", "UART read VERSION = 2.0", version["data"] == 0x00020000, version)
        self.phases["a"] = {"cold": cold, "held": held, "locked": locked, "release_edges": edges}

    def phase_b(self, count=160):
        b = self.bridge
        rng = random.Random(SEED)
        shadow = {}
        ok_writes = 0
        ok_reads = 0
        mismatches = []
        acks = 0
        for i in range(count):
            addr = rng.choice(sorted(RW_REGS))
            value = rng.getrandbits(32) & RW_REGS[addr]
            w = b.write(addr, value)
            self.latencies.append(w["latency"])
            if w["ack"] == 0x4B:
                acks += 1
            shadow[addr] = value & (0xFF if addr == 0x0A else 0xFFFFFFFF)
            raddr = rng.choice(sorted(shadow))
            r = b.read(raddr)
            self.latencies.append(r["latency"])
            if r["data"] == shadow[raddr]:
                ok_reads += 1
            else:
                mismatches.append({"i": i, "addr": raddr, "expected": shadow[raddr], "got": r["data"]})
            ok_writes += 1
        st = b.status()
        self.check("b", "%d randomized UART writes acknowledged with K" % count, acks == count, {"acks": acks, "writes": ok_writes})
        self.check("b", "%d randomized UART read-backs match written values" % count, ok_reads == count, {"matched": ok_reads, "mismatches": mismatches[:5]})
        self.check("b", "register soak leaves board unfrozen with no tamper alerts", st["frozen"] == "0" and st["rt_status"] == "00000000", {"frozen": st["frozen"], "rt_status": st["rt_status"]})
        self.phases["b"] = {"writes": count, "reads": count, "acks": acks, "readback_matches": ok_reads, "seed": SEED, "registers": ["0x%02X" % a for a in sorted(RW_REGS)]}

    def phase_c(self):
        b = self.bridge
        vec = self.workdir / "vectors" / "op"
        b.cmd("ENTROPY 0123456789abcdef0011223344556677", "ENTROPY")
        keys = load_hex(vec / "keystore.hex")
        sig = load_hex(vec / "prov_sig.hex")
        a1 = cram_load(b, keys, 0x000)
        a2 = cram_load(b, sig, 0x800)
        b.write(0x65, len(sig))
        b.write(0x60, 1)
        sealed = b.status("WAITCRYPTO")
        self.check("c", "signed provisioning over UART seals the key store", sealed["sealed"] == "1" and sealed["cr_result"] == "0", {"sealed": sealed["sealed"], "cr_result": sealed["cr_result"], "keystore_acks": a1, "sig_acks": a2})
        self.check("c", "boot nonce latched from the test entropy fixture", sealed["boot_nonce"] == "0123456789abcdef0011223344556677", sealed["boot_nonce"])
        b.write(0x64, 5)
        b.write(0x65, 2512)
        b.write(0x60, 2)
        notoken = b.status("WAITCRYPTO")
        oper0 = b.read(0x05)
        self.check("c", "operator session refused while no token is inserted", notoken["cr_result"] == "2" and notoken["tok_sessions"] == "0", {"cr_result": notoken["cr_result"], "sessions": notoken["tok_sessions"]})
        inserted = b.status("PIN token 1")
        b.status("RUN 6")
        oper1 = b.read(0x05)
        self.check("c", "token insertion reported by OPER register", (oper0["data"] & 1) == 0 and (oper1["data"] & 1) == 1 and (oper1["data"] & 2) == 2, {"before": oper0["data"], "after": oper1["data"]})
        ctr = int(b.status()["auth_ctr"])
        sigfile = vec / ("op_c%d_m00000005.hex" % (ctr + 1))
        loaded = b.cmd("TOKLOAD %s 2512" % sigfile, "TOKLOAD")[-1]
        b.write(0x64, 5)
        b.write(0x65, 2512)
        b.write(0x60, 2)
        auth = b.status("WAITCRYPTO")
        oper2 = b.read(0x05)
        authcnt = b.read(0x6B)
        self.check("c", "operator token authentication succeeds (PIN + HSS/LMS signature)", auth["cr_result"] == "0" and auth["cfg_unlock"] == "1", {"cr_result": auth["cr_result"], "cfg_unlock": auth["cfg_unlock"], "signature": sigfile.name, "loaded": loaded})
        self.check("c", "one SPI session of 48 bytes completed", auth["tok_sessions"] == "1", {"sessions": auth["tok_sessions"], "spi_bits_last_session": auth["spi_bits"]})
        self.check("c", "SPI clock is 4 MHz (250 ns period, zero deviations)", auth["spi_period_errors"] == "0" and abs(int(auth["spi_min_ps"]) - 250000) <= 50 and abs(int(auth["spi_max_ps"]) - 250000) <= 50, {"errors": auth["spi_period_errors"], "min_ps": auth["spi_min_ps"], "max_ps": auth["spi_max_ps"]})
        self.check("c", "AUTH_CNT records one successful operator authentication", (authcnt["data"] >> 16) == 1 and (authcnt["data"] & 0xFFFF) == 0, authcnt)
        self.phases["c"] = {"sealed": sealed["sealed"], "auth_result": auth["cr_result"], "cfg_unlock": auth["cfg_unlock"], "oper_before": oper0["data"], "oper_inserted": oper1["data"], "oper_after_auth": oper2["data"], "auth_cnt": authcnt["data"], "spi_min_ps": auth["spi_min_ps"], "spi_max_ps": auth["spi_max_ps"], "signature_file": sigfile.name}

    def submit_task(self, tid, eff):
        b = self.bridge
        b.write(0x08, tid)
        b.write(0x09, eff)
        b.write(0x0E, 1)
        b.status("RUN 20")
        return b.read(0x0F)["data"]

    def phase_d(self):
        b = self.bridge
        b.write(0x55, 100000)
        now = b.read(0x55)["data"]
        results = {"now_s": now}
        expect = [("accepted", 0x00), ("sol0_source", 0x15), ("sol0_destination", 0x16), ("law0", 0x1D), ("law1", 0x1D), ("undeclared", 0x20), ("plaintext", 0x14), ("other_node", 0x02)]
        for name, code in expect:
            length, hexdata = PACKETS[name]
            info = b.sol(hexdata)
            last = b.read(0x50)["data"]
            results[name] = {"len": info["len"], "expected_len": length, "env_delta": info["env_delta"], "aead_delta": info["aead_delta"], "latency": info["latency"], "env_last": last, "code": last & 0xFF, "src": (last >> 8) & 0xFF, "dst": (last >> 16) & 0xFF}
            self.check("d", "datagram %s verdict 0x%02X" % (name, code), info["len"] == length and (last & 0xFF) == code and (info["env_delta"] + info["aead_delta"]) >= 1, results[name])
        self.check("d", "Sol 0 source and Sol 0 destination datagrams rejected", results["sol0_source"]["code"] == 0x15 and results["sol0_destination"]["code"] == 0x16, {"src": results["sol0_source"], "dst": results["sol0_destination"]})
        b.write(0x02, 0)
        n0 = b.read(0x02)["data"]
        b.write(0x02, 256)
        n256 = b.read(0x02)["data"]
        st = b.status()
        self.check("d", "NODE write of Sol 0 refused, node stays 250", n0 == 250, n0)
        self.check("d", "NODE write of Act 256 refused, node stays 250, CFG_REFUSED set", n256 == 250 and st["cfg_refused"] == "1", {"node": n256, "cfg_refused": st["cfg_refused"]})
        tasks = {}
        for label, tid, eff, code in [("declared task without operator approval", 1, 0x80, 0x09), ("Law 0 task", 3, 0x81, 0x01), ("Law 0 task id stays final-denied", 3, 0x80, 0x03), ("Law 1 task", 4, 0x82, 0x02), ("undeclared task", 5, 0x00, 0x07)]:
            v = self.submit_task(tid, eff)
            tasks[label] = v
            self.check("d", "Eight Laws gate: %s -> 0x%02X" % (label, code), (v & 0xFF) == code and (v >> 31) == 0, {"verdict": v})
        acc = b.read(0x51)["data"]
        ref = b.read(0x52)["data"]
        self.check("d", "exactly one authenticated datagram accepted; ENV_REFUSED counts six refusals (not-for-this-node verdict 0x02 is not counted)", acc == 1 and ref == 6 and results["other_node"]["code"] == 0x02, {"accepted": acc, "refused": ref, "other_node_code": results["other_node"]["code"]})
        self.phases["d"] = {"datagrams": results, "node_after_sol0": n0, "node_after_act256": n256, "tasks": tasks, "env_accepted": acc, "env_refused": ref}

    def phase_e(self):
        b = self.bridge
        b.status("PIN gv 1")
        b.status("RUN 8")
        g = b.status()
        b.status("PIN gv 0")
        b.status("RUN 6")
        g2 = b.status()
        self.check("e", "voltage glitch freezes board and lights LED 3", g["frozen"] == "1" and g["led_n"][4] == "0", {"frozen": g["frozen"], "led_n": g["led_n"]})
        self.check("e", "freeze stays latched after glitch clears", g2["frozen"] == "1", g2["frozen"])
        b.write(0x04, 2)
        g3 = b.status("RUN 3")
        self.check("e", "host CTRL write cannot clear latched freeze", g3["frozen"] == "1", g3["frozen"])
        v = self.submit_task(8, 0x80)
        self.check("e", "frozen Eight Laws gate refuses task with 0x0B", (v & 0xFF) == 0x0B, v)
        b.status("PIN gc 1")
        b.status("RUN 9")
        b.status("PIN gc 0")
        b.status("RUN 5")
        b.status("PIN gt 1")
        b.status("RUN 9")
        b.status("PIN gt 0")
        gt = b.status("RUN 5")
        self.check("e", "clock and temperature glitches recorded", (int(gt["rt_status"], 16) & 0x0E) == 0x0E and gt["rt_glitch"] == "3", {"rt_status": gt["rt_status"], "rt_glitch": gt["rt_glitch"]})
        b.status("PIN mesh 0")
        m = b.status("RUN 10")
        b.status("PIN mesh 1")
        m2 = b.status("WAITCRYPTO")
        self.check("e", "mesh break triggers freeze, all-stop and zeroize", m["frozen"] == "1" and m["all_stop"] == "1" and int(m["zero_pulses"]) >= 1, {"frozen": m["frozen"], "all_stop": m["all_stop"], "zero_pulses": m["zero_pulses"]})
        self.check("e", "all-stop and zeroize indication latched after mesh restored", m2["all_stop"] == "1" and m2["frozen"] == "1" and m2["sealed"] == "0", {"all_stop": m2["all_stop"], "sealed": m2["sealed"], "led_n": m2["led_n"]})
        rt = b.read(0x28)["data"]
        self.check("e", "RT_STATUS holds voltage, clock, temperature and mesh alerts", rt == 0x1E, rt)
        blocked = self.submit_task(9, 0x80)
        self.check("e", "task submission blocked while tamper is latched", (blocked & 0xFF) in (0x0B, 0x0D) and (blocked >> 31) == 0, blocked)
        length, hexdata = PACKETS["accepted"]
        d = b.sol(hexdata)
        last = b.read(0x50)["data"]
        self.check("e", "datagram after tamper not accepted", (last & 0xFF) != 0x00 or d["env_delta"] == 0, {"env_last": last, "env_delta": d["env_delta"], "aead_delta": d["aead_delta"]})
        b.status("RSTN 0")
        b.status("RUN 4")
        b.status("RSTN 1")
        edges = b.edges(4)
        rec = b.status("RUN 4")
        node = b.read(0x02)
        ident = b.read(0x00)
        self.check("e", "full reset recovery releases reset in four cycles", [e["chain"] for e in edges] == ["1110", "1100", "1000", "0000"], [e["chain"] for e in edges])
        self.check("e", "reset recovery clears freeze, all-stop and tamper alerts", rec["frozen"] == "0" and rec["all_stop"] == "0" and rec["rt_status"] == "00000000", {"frozen": rec["frozen"], "all_stop": rec["all_stop"], "rt_status": rec["rt_status"]})
        self.check("e", "UART register access works again after recovery", ident["data"] == 0x47323535 and node["data"] == 250, {"id": ident["data"], "node": node["data"]})
        v2 = self.submit_task(1, 0x80)
        self.check("e", "Eight Laws gate evaluates tasks again after recovery (0x09, not frozen)", (v2 & 0xFF) == 0x09, v2)
        self.phases["e"] = {"glitch": {"frozen": g["frozen"], "led_n": g["led_n"]}, "rt_status_mesh": rt, "blocked_task_verdict": blocked, "post_tamper_datagram": last, "recovery": rec, "post_recovery_task_verdict": v2}


    def phase_f(self):
        b = self.bridge
        vec = self.workdir / "vectors" / "op"
        b.cmd("UARTTRUNC", "UARTTRUNC")
        line = [l for l in b.log if l.startswith("< R UARTTRUNC parser_state")][-1]
        state = int(line.split("=")[1])
        ident = b.read(0x00)
        b.write(0x55, 100000)
        now = b.read(0x55)
        self.check("f", "UART timeout recovery: truncated read frame dropped, parser idle", state == 0, {"parser_state": state})
        self.check("f", "UART timeout recovery: ID read and NOW_S write/read succeed without reset", ident["data"] == 0x47323535 and now["data"] == 100000, {"id": ident["data"], "now_s": now["data"]})
        b.write(0x02, 250)
        pre = b.status()
        self.check("f", "earlier one-shot cfg_unlock consumed before the hot-pull trial", pre["cfg_unlock"] == "0", {"cfg_unlock": pre["cfg_unlock"]})
        ctr = int(b.status()["auth_ctr"])
        sigfile = vec / ("op_c%d_m00000005.hex" % (ctr + 1))
        b.cmd("TOKLOAD %s 2512" % sigfile, "TOKLOAD")
        b.write(0x64, 5)
        b.write(0x65, 2512)
        b.cmd("PULLAT 150", "PULLAT")
        b.write(0x60, 2)
        b.status("WAITCRYPTO")
        cr = b.read(0x61)["data"]
        pulled = b.cmd("PULLDONE", "PULLDONE")[-1]
        st = b.status()
        self.check("f", "result 6: mid-SPI operator-token hot-pull aborts OP_AUTH", "PULLDONE 1" in pulled and (cr & 1) == 0 and ((cr >> 4) & 0xF) == 6, {"cr_status": cr, "pull": pulled})
        self.check("f", "result 6 hot-pull grants no cfg_unlock", st["cfg_unlock"] == "0", {"cfg_unlock": st["cfg_unlock"]})
        b.status("PIN token 1")
        b.status("RUN 6")
        ctr = int(b.status()["auth_ctr"])
        sigfile = vec / ("op_c%d_m00000005.hex" % (ctr + 1))
        b.cmd("TOKLOAD %s 2512" % sigfile, "TOKLOAD")
        b.write(0x64, 5)
        b.write(0x65, 2512)
        b.write(0x60, 2)
        auth = b.status("WAITCRYPTO")
        self.check("f", "fresh signed operator session succeeds after token reinsertion", auth["cr_result"] == "0" and auth["cfg_unlock"] == "1", {"cr_result": auth["cr_result"], "cfg_unlock": auth["cfg_unlock"], "signature": sigfile.name})
        out = {}
        for name, code in [("node255_science_src", 0x00), ("plant_life_law1", 0x1D), ("all_stop_flag_bit2", 0x01)]:
            if name == "all_stop_flag_bit2":
                v = self.submit_task(40, 0xC0)
                v2 = self.submit_task(40, 0x80)
                self.check("f", "Law 1 plant-life task (E_PLANT_LIFE bit 6) denied final 0x02", (v & 0xFF) == 0x02 and (v >> 31) == 0, {"verdict": v})
                self.check("f", "Law 1 plant-life denial stays latched on clean retry 0x03", (v2 & 0xFF) == 0x03, {"verdict": v2})
            length, hexdata = PACKETS[name]
            info = b.sol(hexdata)
            last = b.read(0x50)["data"]
            st = b.status()
            out[name] = {"env_last": last, "code": last & 0xFF, "src": (last >> 8) & 0xFF, "all_stop": st["all_stop"]}
            self.check("f", "datagram %s verdict 0x%02X" % (name, code), (last & 0xFF) == code and (info["env_delta"] + info["aead_delta"]) >= 1, out[name])
        self.check("f", "Node 255 Science source accepted as a normal node", out["node255_science_src"]["src"] == 255 and out["node255_science_src"]["code"] == 0, out["node255_science_src"])
        self.check("f", "flag-bit-2 All-Stop datagram asserts all_stop", out["all_stop_flag_bit2"]["all_stop"] == "1", out["all_stop_flag_bit2"])
        b.status("RSTN 0")
        b.status("RUN 4")
        b.status("RSTN 1")
        b.edges(6)
        st = b.status()
        self.check("f", "reset clears flag-bit-2 All-Stop", st["all_stop"] == "0" and st["sealed"] == "0", {"all_stop": st["all_stop"], "sealed": st["sealed"]})
        b.cmd("ENTROPY 0123456789abcdef0011223344556677", "ENTROPY")
        keys = load_hex(vec / "keystore.hex")
        sig = load_hex(vec / "prov_sig.hex")
        cram_load(b, keys, 0x000)
        cram_load(b, sig, 0x800)
        b.write(0x65, len(sig))
        b.write(0x60, 1)
        sealed = b.status("WAITCRYPTO")
        self.check("f", "reprovisioning after P1 phase seals the key store again", sealed["sealed"] == "1", {"sealed": sealed["sealed"]})
        b.status("PIN token 1")
        b.status("RUN 6")
        self.phases["f"] = {"datagrams": out, "hot_pull_cr_status": cr}

    def run(self):
        start = time.time()
        self.phase_a()
        self.phase_b()
        self.phase_c()
        self.phase_d()
        self.phase_f()
        self.phase_e()
        final = self.bridge.status()
        self.bridge.close()
        passed = sum(1 for c in self.checks if c["pass"])
        failed = len(self.checks) - passed
        lat = sorted(self.latencies)
        return {
            "credit": CREDIT,
            "date": "2026-12-30",
            "tool": "Icarus Verilog vvp co-simulation over stdin/stdout lockstep pipes",
            "checks_total": len(self.checks),
            "checks_passed": passed,
            "checks_failed": failed,
            "rtl_core_cycles": int(final["cycle"]),
            "uart_transactions": int(final["uart_txn"]),
            "uart_rx_bytes_to_board": int(final["uart_rx_bytes"]),
            "uart_tx_bytes_from_board": int(final["uart_tx_bytes"]),
            "sol_datagram_bytes_captured": int(final["sol_bytes"]),
            "bridge_responses": self.bridge.responses,
            "uart_latency_cycles": {"samples": len(lat), "min": lat[0], "median": lat[len(lat) // 2], "max": lat[-1]},
            "wall_seconds": round(time.time() - start, 3),
            "phases": self.phases,
            "checks": self.checks,
            "final_status": final,
        }


def omega_report(paths):
    report = {}
    for path in paths:
        src = Path(path).read_text(encoding="utf-8")
        tree = ast.parse(src)
        docs = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if ast.get_docstring(node, clean=False) is not None:
                    docs += 1
        comments = sum(1 for tok in tokenize.generate_tokens(io.StringIO(src).readline) if tok.type == tokenize.COMMENT)
        report[Path(path).name] = {"hash_chars": src.count(chr(35)), "comment_tokens": comments, "docstrings": docs, "dollar_chars": src.count(chr(36))}
    return report


def main():
    workdir = HERE
    subprocess.run(["iverilog", "-g2005", "-I", "rtl_src", "-o", "cosim.vvp", "tb_galactus255_cosim_bridge.v"] + sorted(str(p.relative_to(workdir)) for p in (workdir / "rtl_src").glob("*.v")), cwd=str(workdir), check=True)
    soak = Soak(workdir)
    results = soak.run()
    results["omega"] = omega_report([workdir / "galactus255_cosim_soak.py", workdir / "test_galactus255_cosim_soak.py"])
    (workdir / "cosim_soak_v2_p1_results_2026-12-30.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = ["Galactus-255 Python-to-RTL co-simulation soak, 2026-12-30", CREDIT, ""]
    for c in results["checks"]:
        lines.append("%s [%s] %s" % ("PASS" if c["pass"] else "FAIL", c["phase"], c["name"]))
    lines.append("")
    lines.append("RESULT checks=%d pass=%d fail=%d rtl_cycles=%d uart_transactions=%d" % (results["checks_total"], results["checks_passed"], results["checks_failed"], results["rtl_core_cycles"], results["uart_transactions"]))
    lines.append("")
    lines.append("Bridge transcript:")
    lines += soak.bridge.log
    (workdir / "cosim_soak_v2_p1_log_2026-12-30.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[-3] if len(lines) > 3 else "")
    print(lines[[i for i, l in enumerate(lines) if l.startswith("RESULT")][0]])
    return 0 if results["checks_failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
