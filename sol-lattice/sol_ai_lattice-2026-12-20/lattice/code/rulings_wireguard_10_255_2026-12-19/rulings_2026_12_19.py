import ipaddress

RULINGS = {
    "adc_range_volts": 10,
    "adc_lk3_pos": "A",
    "adc_lk3_volts": 3.3,
    "dac_coding": "2SCOMP",
    "storage_primary": "NVMe",
    "storage_fallback": "eMMC",
    "quorum_required": 7,
    "quorum_total": 11,
    "quorum_full_seats": 11,
    "quorum_bench_hsm2": 2,
    "quorum_bench_nk3": 3,
    "wireguard_subnet": "10.255.0.1/16",
    "wireguard_network": "10.255.0.0/16",
    "wireguard_hub": "10.255.0.1",
    "wireguard_peer_prefix": "10.255.1.",
    "wireguard_superseded": "10.99.0.0/16",
    "wireguard_port": 51820,
    "management_prefix": "10.254.",
    "soc2_rto_core_hours": 4,
    "soc2_rto_node_hours": 24,
    "soc2_rpo_critical_orders": 0,
    "soc2_rpo_telemetry_min": 15,
    "soc2_compliant": False,
    "pcb_dims_mm": (150.1, 112.1),
    "pcb_layers": 4,
    "pcb_in2_plane": "+3V3",
    "pcb_min_track_mm": 0.09,
    "pcb_finish": "ENIG",
    "pcb_finish_fallback": "HASL",
    "pcb_qty_bare": 5,
    "pcb_qty_assembled": 2,
    "u9_mpn": "LCMXO2-4000HC-4TG144C",
    "u9_logic_elements": 4320,
    "u9_io_pins": 114,
    "u9_vcc_min": 2.375,
    "u9_vcc_max": 3.465,
    "u9_forbid_prefixes": ("LCMXO2-4000HE", "LCMXO2-4000ZE"),
    "ulx3s_bitstream_sha256": "40dccdad0af3d16610ceb01fa9046125a209955da059a69839e9d79d9e1dcfa7",
    "fips_ml_dsa_87": "FIPS 204",
    "fips_ml_kem": "FIPS 203",
    "fips_aes_gcm": "FIPS 197 + SP 800-38D",
    "vlans": {
        "Command": "192.168.8.0/24",
        "Monitoring": "192.168.16.0/24",
        "Intervention": "192.168.96.0/24",
        "Restoration": "10.168.0.0/24",
        "Protection": "10.216.0.0/24",
        "Science": "10.246.0.0/24",
    },
    "refused_actions": ("quote", "purchase", "order", "flash", "deploy", "post", "keygen", "scada"),
}


def wireguard_peer_address(act):
    if isinstance(act, bool) or not isinstance(act, int) or not 1 <= act <= 255:
        raise ValueError("act must be 1..255, Sol 0 never routable, 256 loopback only")
    return RULINGS["wireguard_peer_prefix"] + str(act)


def require_wireguard_network(value):
    network = ipaddress.ip_network(value, strict=False)
    if str(network) == RULINGS["wireguard_superseded"]:
        raise ValueError("10.99.0.0/16 superseded by Brian ruling 2026-12-19, use 10.255.0.0/16")
    if str(network) != RULINGS["wireguard_network"]:
        raise ValueError("WireGuard network of record is 10.255.0.0/16")
    return network


def check_all(r):
    fails = []

    def req(name, cond):
        if not cond:
            fails.append(name)

    req("adc_range_10v", r["adc_range_volts"] == 10)
    req("adc_lk3_3v3", r["adc_lk3_pos"] == "A" and r["adc_lk3_volts"] == 3.3)
    req("dac_2scomp", r["dac_coding"] == "2SCOMP")
    req("storage_nvme_primary", r["storage_primary"] == "NVMe" and r["storage_fallback"] == "eMMC")
    req("quorum_7of11", r["quorum_required"] == 7 and r["quorum_total"] == 11 and r["quorum_full_seats"] == 11)
    req("quorum_bench_count", r["quorum_bench_hsm2"] >= 2 and r["quorum_bench_nk3"] >= 3)
    wg_net = ipaddress.ip_interface(r["wireguard_subnet"]).network
    sup_net = ipaddress.ip_network(r["wireguard_superseded"])
    req("wg_network_10_255", str(wg_net) == r["wireguard_network"])
    req("wg_no_vlan_overlap", all(not wg_net.overlaps(ipaddress.ip_network(s)) for s in r["vlans"].values()))
    req("wg_distinct_from_superseded", not wg_net.overlaps(sup_net))
    req("wg_port_51820", r["wireguard_port"] == 51820)
    req("management_outside_wg", not wg_net.overlaps(ipaddress.ip_network(r["management_prefix"] + "0.0/16")))
    req("soc2_honest_not_compliant", r["soc2_compliant"] is False)
    req("soc2_rto_rpo", r["soc2_rto_core_hours"] == 4 and r["soc2_rto_node_hours"] == 24 and r["soc2_rpo_critical_orders"] == 0)
    req("pcb_stack_finish", r["pcb_in2_plane"] == "+3V3" and r["pcb_min_track_mm"] == 0.09 and r["pcb_finish"] == "ENIG")
    req("pcb_qty", r["pcb_qty_bare"] == 5 and r["pcb_qty_assembled"] == 2)
    req("u9_hc_voltage_band", r["u9_vcc_min"] <= 3.3 <= r["u9_vcc_max"])
    req("u9_not_he_or_ze", not r["u9_mpn"].startswith(r["u9_forbid_prefixes"]))
    req("u9_datasheet_le_io", r["u9_logic_elements"] == 4320 and r["u9_io_pins"] == 114)
    req("fips_corrected", r["fips_ml_dsa_87"] == "FIPS 204" and r["fips_ml_kem"] == "FIPS 203")
    req("ulx3s_sha256_len", len(r["ulx3s_bitstream_sha256"]) == 64)
    req("refused_gates_present", len(r["refused_actions"]) == 8)
    return fails


def assert_all(r=None):
    failures = check_all(RULINGS if r is None else r)
    if failures:
        raise AssertionError(failures)
    return 21
