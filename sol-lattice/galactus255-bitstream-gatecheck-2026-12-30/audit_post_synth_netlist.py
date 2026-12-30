import json
import sys
import hashlib
import collections

def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    return json.loads(raw), hashlib.sha256(raw).hexdigest(), len(raw)

def build(top):
    drv = {}
    loads = collections.defaultdict(list)
    for cname, cell in top["cells"].items():
        dirs = cell.get("port_directions", {})
        for port, bits in cell["connections"].items():
            for b in bits:
                if dirs.get(port) == "output":
                    drv.setdefault(b, []).append((cname, cell["type"], port))
                else:
                    loads[b].append((cname, cell["type"], port))
    return drv, loads

def driver_cell(top, drv, bit):
    ds = drv.get(bit, [])
    if len(ds) != 1:
        return None
    return top["cells"][ds[0][0]], ds[0][0]

def ff_info(top, drv, bit):
    got = driver_cell(top, drv, bit)
    if got is None:
        return None
    cell, cname = got
    if cell["type"] != "TRELLIS_FF":
        return None
    return {"cell": cname, "di": cell["connections"]["DI"][0], "clk": cell["connections"]["CLK"][0], "lsr": cell["connections"]["LSR"][0], "regset": cell["parameters"].get("REGSET", "RESET"), "srmode": cell["parameters"].get("SRMODE", "LSR_OVER_CE"), "q": cell["connections"]["Q"][0]}

def check_chain(top, drv, name, stages, din_bits, init, reset_bit, core_clk, results):
    nets = top["netnames"]
    entry = {"chain": name, "expected_stages": stages, "checks": []}
    ok = True
    if name not in nets:
        entry["checks"].append("FAIL netname missing")
        entry["pass"] = False
        results.append(entry)
        return False
    bits = nets[name]["bits"]
    attrs = nets[name].get("attributes", {})
    entry["bits"] = bits
    entry["async_reg"] = attrs.get("ASYNC_REG")
    entry["syn_keep"] = attrs.get("syn_keep")
    entry["src"] = attrs.get("src")
    if len(bits) != stages:
        ok = False
        entry["checks"].append("FAIL width %d" % len(bits))
    if attrs.get("ASYNC_REG") != "TRUE":
        ok = False
        entry["checks"].append("FAIL ASYNC_REG attribute missing")
    if attrs.get("syn_keep") in (None, "0", "00000000000000000000000000000000"):
        ok = False
        entry["checks"].append("FAIL syn_keep attribute missing")
    ffs = []
    for i, b in enumerate(bits):
        info = ff_info(top, drv, b)
        if info is None:
            ok = False
            entry["checks"].append("FAIL stage %d bit %s not driven by exactly one TRELLIS_FF" % (i, b))
            ffs.append(None)
        else:
            ffs.append(info)
    entry["flip_flops"] = ffs
    names = [f["cell"] for f in ffs if f is not None]
    if len(set(names)) != len(names):
        ok = False
        entry["checks"].append("FAIL stages share a flip-flop")
    for i, f in enumerate(ffs):
        if f is None:
            continue
        if f["clk"] != core_clk:
            ok = False
            entry["checks"].append("FAIL stage %d not clocked by core clock" % i)
        if f["regset"] != init:
            ok = False
            entry["checks"].append("FAIL stage %d REGSET %s expected %s" % (i, f["regset"], init))
        if reset_bit is None:
            if f["lsr"] != "0":
                ok = False
                entry["checks"].append("FAIL stage %d has a reset input though RTL reset is tied off" % i)
        else:
            if f["lsr"] != reset_bit:
                ok = False
                entry["checks"].append("FAIL stage %d reset is not the reset-synchronizer output" % i)
        expect = din_bits if i == 0 else bits[i - 1]
        if f["di"] != expect:
            ok = False
            entry["checks"].append("FAIL stage %d data input %s expected %s" % (i, f["di"], expect))
    if ok:
        entry["checks"].append("PASS %d distinct TRELLIS_FF stages in series, attributes kept" % stages)
    entry["pass"] = ok
    results.append(entry)
    return ok

def reg_bits(top, drv, name):
    nets = top["netnames"]
    if name not in nets:
        return None
    out = []
    for b in nets[name]["bits"]:
        if isinstance(b, str):
            out.append("const")
        elif ff_info(top, drv, b) is not None:
            out.append("ff")
        else:
            out.append("other")
    return out

def main():
    path = sys.argv[1]
    out_path = sys.argv[2]
    data, digest, size = load(path)
    top = data["modules"]["galactus255_board"]
    drv, loads = build(top)
    nets = top["netnames"]
    ports = top["ports"]
    core_clk = None
    pll = [c for c, v in top["cells"].items() if v["type"] == "EHXPLLL"]
    core_clk = top["cells"][pll[0]]["connections"]["CLKOP"][0]
    reset_out = 197
    report = {"netlist": path, "netlist_sha256": digest, "netlist_bytes": size, "creator": data.get("creator"), "top": "galactus255_board"}
    counts = collections.Counter(v["type"] for v in top["cells"].values())
    report["cell_counts"] = dict(sorted(counts.items()))
    chains = []
    specs = [
        ("u_uart.u_rx_sync.chain", 2, ports["uart_rx"]["bits"][0], "SET", None, "cdc_sync_2ff"),
        ("u_adc_capture.g_sync2.u_sync.chain", 2, ports["adc_strobe"]["bits"][0], "RESET", None, "cdc_sync_2ff"),
        ("u_gv.chain", 3, ports["glitch_volt"]["bits"][0], "RESET", reset_out, "cdc_sync_3ff"),
        ("u_gc.chain", 3, ports["glitch_clk"]["bits"][0], "RESET", reset_out, "cdc_sync_3ff"),
        ("u_gt.chain", 3, ports["glitch_temp"]["bits"][0], "RESET", reset_out, "cdc_sync_3ff"),
        ("u_mesh.chain", 3, ports["mesh_ok"]["bits"][0], "SET", reset_out, "cdc_sync_3ff"),
        ("u_miso.chain", 3, ports["tok_miso"]["bits"][0], "RESET", reset_out, "cdc_sync_3ff"),
        ("u_tp.chain", 3, ports["tok_present"]["bits"][0], "RESET", reset_out, "cdc_sync_3ff"),
        ("u_sol_capture.g_sync3.u_sync.chain", 3, ports["rx_valid"]["bits"][0], "RESET", None, "cdc_sync_3ff"),
    ]
    all_ok = True
    per_kind = collections.Counter()
    per_kind_ff = collections.Counter()
    for name, stages, din, init, rst, kind in specs:
        din_net = [n for n, v in nets.items() if v["bits"] == [din] and n in ports]
        ok = check_chain(top, drv, name, stages, din, init, rst, core_clk, chains)
        chains[-1]["kind"] = kind
        chains[-1]["expected_input_port"] = din_net[0] if din_net else None
        all_ok = all_ok and ok
        per_kind[kind] += 1 if ok else 0
        per_kind_ff[kind] += stages
    report["synchronizer_chains"] = chains
    rs = {"kind": "cdc_reset_sync", "expected_stages": 4, "checks": [], "flip_flops": []}
    rst_cells = []
    for cname, cell in top["cells"].items():
        s = cell.get("attributes", {}).get("src") or ""
        if cell["type"] == "TRELLIS_FF" and "rtl/cdc_sync.v:81.54-81.59" in s:
            rst_cells.append(cname)
    rs["cells_from_reset_sync_source"] = sorted(rst_cells)
    ok = len(rst_cells) == 4
    if not ok:
        rs["checks"].append("FAIL expected 4 reset-synchronizer flip-flops, found %d" % len(rst_cells))
    order = []
    start = [c for c in rst_cells if top["cells"][c]["connections"]["DI"][0] == "0"]
    if len(start) != 1:
        ok = False
        rs["checks"].append("FAIL expected exactly one stage fed by constant 0")
    else:
        cur = start[0]
        order.append(cur)
        while True:
            q = top["cells"][cur]["connections"]["Q"][0]
            nxt = [l for l in loads[q] if l[2] == "DI" and l[0] in rst_cells and l[0] not in order]
            if not nxt:
                break
            cur = nxt[0][0]
            order.append(cur)
        if len(order) != len(rst_cells):
            ok = False
            rs["checks"].append("FAIL reset chain is not a single series of %d stages" % len(rst_cells))
    lsr_bits = set()
    for c in rst_cells:
        cell = top["cells"][c]
        lsr_bits.add(cell["connections"]["LSR"][0])
        info = {"cell": c, "di": cell["connections"]["DI"][0], "q": cell["connections"]["Q"][0], "lsr": cell["connections"]["LSR"][0], "clk": cell["connections"]["CLK"][0], "regset": cell["parameters"].get("REGSET"), "srmode": cell["parameters"].get("SRMODE")}
        rs["flip_flops"].append(info)
        if cell["parameters"].get("SRMODE") != "ASYNC" or cell["parameters"].get("REGSET") != "SET" or cell["connections"]["CLK"][0] != core_clk:
            ok = False
            rs["checks"].append("FAIL %s is not an async-set flip-flop on the core clock" % c)
    if len(lsr_bits) == 1:
        lb = list(lsr_bits)[0]
        g = driver_cell(top, drv, lb)
        if g is None or g[0]["type"] != "LUT4":
            ok = False
            rs["checks"].append("FAIL async clear not driven by a LUT")
        else:
            lut = g[0]
            ins = {p: lut["connections"][p][0] for p in "ABCD"}
            init = lut["parameters"]["INIT"]
            table = {}
            for i in range(16):
                table[(i & 1, (i >> 1) & 1, (i >> 2) & 1, (i >> 3) & 1)] = init[15 - i]
            vals = {p: ("rst_n" if ins[p] == ports["rst_n"]["bits"][0] else ("pll_lock" if ins[p] == top["cells"][pll[0]]["connections"]["LOCK"][0] else ("const0" if ins[p] == "0" else "other"))) for p in "ABCD"}
            good = True
            for a in (0, 1):
                for b in (0, 1):
                    for c in (0, 1):
                        for dd in (0, 1):
                            env = {"A": a, "B": b, "C": c, "D": dd}
                            rn = [env[p] for p in "ABCD" if vals[p] == "rst_n"]
                            pl = [env[p] for p in "ABCD" if vals[p] == "pll_lock"]
                            if not rn or not pl:
                                good = False
                                continue
                            expect = "0" if (rn[0] == 1 and pl[0] == 1) else "1"
                            if table[(a, b, c, dd)] != expect:
                                good = False
            rs["async_clear_lut"] = {"cell": g[1], "init": init, "inputs": vals}
            if good:
                rs["checks"].append("PASS async clear asserted exactly when rst_n is low or PLL lock is low")
            else:
                ok = False
                rs["checks"].append("FAIL async clear LUT is not NOT(rst_n AND pll_lock)")
    else:
        ok = False
        rs["checks"].append("FAIL reset stages do not share one async clear")
    if order:
        final_q = top["cells"][order[-1]]["connections"]["Q"][0]
        rs["reset_output_bit"] = final_q
        rs["reset_output_loads"] = len(loads[final_q])
        if final_q != reset_out:
            ok = False
            rs["checks"].append("FAIL final stage output is not the reset net used by the synchronizers")
        else:
            rs["checks"].append("PASS final stage drives the core reset net feeding %d loads" % len(loads[final_q]))
    rs["series_order"] = order
    if ok:
        rs["checks"].append("PASS 4 async-set stages, constant 0 shifts in, released synchronously")
    rs["pass"] = ok
    all_ok = all_ok and ok
    report["reset_synchronizer"] = rs
    captures = []
    for cap, width, stages in (("u_adc_capture", 20, 2), ("u_sol_capture", 9, 3)):
        c = {"capture": cap, "width": width, "strobe_stages": stages, "checks": []}
        cok = True
        for reg, w in (("data_out", width), ("strobe_prev", 1), ("valid_out", 1)):
            nm = cap + "." + reg
            rb = reg_bits(top, drv, nm)
            c[reg] = rb
            if rb is None and reg == "data_out":
                c[reg] = "net renamed by synthesis, checked by source attribution below"
            elif rb is None or len(rb) != w or any(x != "ff" for x in rb):
                cok = False
                c["checks"].append("FAIL %s not %d flip-flops" % (nm, w))
        sp = nets[cap + ".strobe_prev"]["bits"][0]
        sync = nets[cap + ".strobe_sync"]["bits"][0]
        chain = nets[cap + (".g_sync2.u_sync.chain" if stages == 2 else ".g_sync3.u_sync.chain")]["bits"]
        if sync != chain[-1]:
            cok = False
            c["checks"].append("FAIL strobe_sync is not the last synchronizer stage")
        if ff_info(top, drv, sp)["di"] != sync:
            cok = False
            c["checks"].append("FAIL strobe_prev does not sample strobe_sync")
        dins = nets[cap + ".data_in"]["bits"]
        if cap + ".data_out" in nets:
            douts = nets[cap + ".data_out"]["bits"]
            c["data_out_net"] = cap + ".data_out"
        else:
            douts = []
            dnames = set()
            for cname, cell in top["cells"].items():
                src = cell.get("attributes", {}).get("src") or ""
                if cell["type"] == "TRELLIS_FF" and "rtl/cdc_sync.v:43.29-43.37" in src and cell["connections"]["DI"][0] in dins:
                    douts.append(cell["connections"]["Q"][0])
                    dnames.add(cname)
            c["data_out_net"] = "renamed by synthesis; recovered from flip-flops whose source is rtl/cdc_sync.v:43"
            c["data_out_cells"] = sorted(dnames)
            if len(dnames) != width:
                cok = False
                c["checks"].append("FAIL recovered %d capture data flip-flops, expected %d" % (len(dnames), width))
        matched = 0
        for b in douts:
            di = ff_info(top, drv, b)["di"]
            if di in dins:
                matched += 1
        c["data_out_bits_fed_directly_from_data_in"] = matched
        if matched != width:
            cok = False
            c["checks"].append("FAIL only %d of %d data_out bits load directly from data_in" % (matched, width))
        if cok:
            c["checks"].append("PASS %d data registers, strobe_prev and valid_out flip-flops present, edge detect fed by synchronizer" % width)
        c["pass"] = cok
        all_ok = all_ok and cok
        captures.append(c)
    report["strobe_captures"] = captures
    safety = []
    targets = [
        ("u_top.u_rt.frozen", 1), ("u_top.u_rt.all_stop", 1), ("u_top.u_rt.zeroize", 1), ("u_top.u_rt.zeroized", 1),
        ("u_top.u_rt.alert_valid", 1), ("u_top.u_rt.alert_status", 16), ("u_top.u_rt.alert_count", 32), ("u_top.u_rt.glitch_count", 4),
        ("u_top.u_rt.mesh_intact", 1), ("u_top.u_rt.pv", 1), ("u_top.u_rt.pc", 1), ("u_top.u_rt.pt", 1), ("u_top.u_rt.pm", 1), ("u_top.u_rt.pd", 1),
        ("u_top.u_rt.rate_tripped", 1), ("u_top.u_rt.coalesced", 16),
        ("u_top.u_gate.frozen", 1), ("u_top.u_gate.grant", 1), ("u_top.u_gate.final_denied", 256), ("u_top.u_gate.deny_count", 32),
        ("u_top.u_gate.final_count", 32), ("u_top.u_gate.pass_count", 32), ("u_top.u_gate.verdict_valid", 1), ("u_top.u_gate.verdict_pass", 1),
        ("u_top.u_gate.task_id", 8), ("u_top.u_gate.critical", 1),
        ("u_top.cfg_refused", 1), ("u_top.cfg_unlock", 1), ("u_top.appr_valid", 1), ("u_top.appr_task", 8), ("u_top.u_crypto.sealed", 1),
        ("u_top.u_env.my_addr", 8), ("frozen_o", 1), ("all_stop_o", 1), ("zeroize_o", 1),
    ]
    for nm, w in targets:
        rb = reg_bits(top, drv, nm)
        item = {"net": nm, "expected_width": w}
        if rb is None:
            item["pass"] = False
            item["detail"] = "netname missing"
        else:
            ff = rb.count("ff")
            const = rb.count("const")
            other = rb.count("other")
            item["width"] = len(rb)
            item["flip_flop_bits"] = ff
            item["constant_bits"] = const
            item["other_bits"] = other
            item["pass"] = len(rb) == w and other == 0 and ff >= 1
            item["detail"] = "%d flip-flop bits, %d constant bits, %d combinational bits" % (ff, const, other)
        all_ok = all_ok and item["pass"]
        safety.append(item)
    node_cells = []
    for cname, cell in top["cells"].items():
        s = cell.get("attributes", {}).get("src") or ""
        if cell["type"] == "TRELLIS_FF" and "rtl/galactus255_top.v:91.16-91.25" in s:
            node_cells.append((cname, cell["parameters"].get("REGSET", "RESET")))
    node_set = sum(1 for c in node_cells if c[1] == "SET")
    node_ok = len(node_cells) == 8 and node_set == 6
    safety.append({"net": "node_addr (declared rtl/galactus255_top.v:91.16-91.25, kept as u_top.u_env.my_addr)", "flip_flops": len(node_cells), "reset_set_bits": node_set, "expected": "8 flip-flops, 6 reset-to-1 (default 250 = 0b11111010)", "pass": node_ok})
    all_ok = all_ok and node_ok
    report["safety_interlocks"] = safety
    dup = [n for n in nets if "u_rt.g_sync" in n]
    report["redteam_internal_synchronizers"] = {"nets_found": dup, "note": "board instantiates galactus255_top with SENSORS_SYNCED=1, so redteam_monitor uses the board-level 3FF outputs and has no synchronizers of its own"}
    total_sync_ff = sum(per_kind_ff.values()) + 4
    report["summary"] = {
        "cdc_sync_2ff_instances_expected": 2,
        "cdc_sync_2ff_instances_pass": per_kind["cdc_sync_2ff"],
        "cdc_sync_3ff_instances_expected": 7,
        "cdc_sync_3ff_instances_pass": per_kind["cdc_sync_3ff"],
        "cdc_reset_sync_instances_expected": 1,
        "cdc_reset_sync_pass": rs["pass"],
        "cdc_strobe_capture_instances_expected": 2,
        "cdc_strobe_capture_pass": sum(1 for c in captures if c["pass"]),
        "synchronizer_flip_flops_expected": 4 + 21 + 4,
        "synchronizer_flip_flops_found": sum(len([f for f in c["flip_flops"] if f]) for c in chains) + len(rst_cells),
        "safety_checks": len(safety),
        "safety_checks_pass": sum(1 for s in safety if s["pass"]),
        "overall_pass": all_ok,
    }
    with open(out_path, "w") as f:
        json.dump(report, f, indent=2)
    lines = []
    lines.append("Post-synthesis netlist audit: " + path)
    lines.append("SHA-256 " + digest)
    for c in chains:
        lines.append("%s %s (%d stages): %s" % ("PASS" if c["pass"] else "FAIL", c["chain"], c["expected_stages"], "; ".join(c["checks"])))
    lines.append("%s cdc_reset_sync: %s" % ("PASS" if rs["pass"] else "FAIL", "; ".join(rs["checks"])))
    for c in captures:
        lines.append("%s %s: %s" % ("PASS" if c["pass"] else "FAIL", c["capture"], "; ".join(c["checks"])))
    for s in safety:
        lines.append("%s safety %s: %s" % ("PASS" if s["pass"] else "FAIL", s["net"], s.get("detail", "flip-flops %s, reset-set %s" % (s.get("flip_flops"), s.get("reset_set_bits")))))
    sm = report["summary"]
    lines.append("SUMMARY sync FF %d/%d, safety %d/%d, overall %s" % (sm["synchronizer_flip_flops_found"], sm["synchronizer_flip_flops_expected"], sm["safety_checks_pass"], sm["safety_checks"], "PASS" if all_ok else "FAIL"))
    print("\n".join(lines))
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
