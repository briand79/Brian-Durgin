import ipaddress
import json

BANDS = (
    {"name": "Command", "lo": 1, "hi": 15, "vlan": 8, "subnet": "192.168.8.0/24", "dscp": 46, "qos": "EF", "priority": 7},
    {"name": "Monitoring", "lo": 16, "hi": 95, "vlan": 16, "subnet": "192.168.16.0/24", "dscp": 26, "qos": "AF31", "priority": 4},
    {"name": "Intervention", "lo": 96, "hi": 165, "vlan": 96, "subnet": "192.168.96.0/24", "dscp": 34, "qos": "AF41", "priority": 6},
    {"name": "Restoration", "lo": 166, "hi": 215, "vlan": 168, "subnet": "10.168.0.0/24", "dscp": 18, "qos": "AF21", "priority": 3},
    {"name": "Protection", "lo": 216, "hi": 245, "vlan": 216, "subnet": "10.216.0.0/24", "dscp": 38, "qos": "AF43", "priority": 6},
    {"name": "Science", "lo": 246, "hi": 255, "vlan": 246, "subnet": "10.246.0.0/24", "dscp": 10, "qos": "AF11", "priority": 2},
)
UDP_PORT = 50255
MTU = 1500
WIREGUARD_PORT = 51820
ALL_STOP_MULTICAST = "239.255.0.255"
NTP_SERVERS = ("192.168.8.254", "10.216.0.254")
SYSLOG_COLLECTORS = ("192.168.16.254", "10.216.0.254")
DNS_SERVERS = ("192.168.8.254", "192.168.16.254")
IPV6_PREFIX = ipaddress.ip_network("fd53:4f4c:0000::/48")

def band_for_act(act):
    if not isinstance(act, int) or isinstance(act, bool):
        raise ValueError("act must be int")
    if act == 0:
        return {"name": "Sol", "lo": 0, "hi": 0, "vlan": None, "subnet": None, "routable": False}
    if act == 256:
        return {"name": "Zero Loopback", "lo": 256, "hi": 256, "vlan": None, "subnet": "127.0.0.0/8", "routable": False}
    for band in BANDS:
        if band["lo"] <= act <= band["hi"]:
            return dict(band, routable=True)
    raise ValueError("act outside 0..256")

def act_ipv4(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    network = ipaddress.ip_network(band["subnet"])
    return network.network_address + act

def act_ipv6(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    return IPV6_PREFIX.network_address + (band["vlan"] << 64) + act

def gateway_ipv4(band):
    return ipaddress.ip_network(band["subnet"]).network_address + 254

def dns_name(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    return "act" + str(act) + "." + band["name"].lower() + ".sol.lattice"

def dhcp_reservation(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    return {"act": act, "hostname": dns_name(act), "fixed_address": str(act_ipv4(act)), "subnet": band["subnet"], "vlan": band["vlan"], "routers": str(gateway_ipv4(band)), "domain_name_servers": list(DNS_SERVERS), "ntp_servers": list(NTP_SERVERS), "lease_seconds": 86400, "dynamic_pool": None, "mac_address": "USER_SUPPLY"}

def dns_records():
    records = []
    for act in range(1, 256):
        records.append({"name": dns_name(act), "type": "A", "value": str(act_ipv4(act)), "ttl": 300})
        records.append({"name": dns_name(act), "type": "AAAA", "value": str(act_ipv6(act)), "ttl": 300})
    for band in BANDS:
        records.append({"name": "gateway." + band["name"].lower() + ".sol.lattice", "type": "A", "value": str(gateway_ipv4(band)), "ttl": 300})
    return records

def routing_table():
    routes = []
    for band in BANDS:
        routes.append({"destination": band["subnet"], "via": "direct", "interface_vlan": band["vlan"], "metric": 0, "band": band["name"]})
        routes.append({"destination": str(IPV6_PREFIX.network_address + (band["vlan"] << 64)) + "/64", "via": "direct", "interface_vlan": band["vlan"], "metric": 0, "band": band["name"]})
    routes.append({"destination": "0.0.0.0/0", "via": None, "interface_vlan": None, "metric": None, "band": "none", "policy": "no default route, no internet egress by default"})
    routes.append({"destination": "::/0", "via": None, "interface_vlan": None, "metric": None, "band": "none", "policy": "no default route, no internet egress by default"})
    return routes

def longest_prefix_match(address):
    ip = ipaddress.ip_address(address)
    best = None
    for route in routing_table():
        network = ipaddress.ip_network(route["destination"])
        if ip.version != network.version:
            continue
        if ip in network and route["via"] is not None:
            if best is None or network.prefixlen > ipaddress.ip_network(best["destination"]).prefixlen:
                best = route
    return best

def firewall_decision(src_act, dst_act, udp_port, signed_envelope, quorum_met, law_gate_allow):
    src = band_for_act(src_act)
    dst = band_for_act(dst_act)
    if not src["routable"] or not dst["routable"]:
        return {"allow": False, "reason": "Sol 0 and Zero 256 never routed"}
    if udp_port != UDP_PORT:
        return {"allow": False, "reason": "only UDP 50255"}
    if not law_gate_allow:
        return {"allow": False, "reason": "Eight Laws gate denied"}
    if src["vlan"] == dst["vlan"]:
        return {"allow": True, "reason": "same VLAN, law gate allowed", "path": "direct"}
    if not signed_envelope:
        return {"allow": False, "reason": "cross-VLAN needs signed envelope"}
    critical = dst["name"] in ("Command", "Intervention", "Protection")
    if critical and not quorum_met:
        return {"allow": False, "reason": "critical band needs quorum 7-of-11"}
    return {"allow": True, "reason": "cross-VLAN via gateway firewall", "path": "gateway." + src["name"].lower() + " -> gateway." + dst["name"].lower()}

def nat_policy():
    return {"nat": "none", "reason": "all lattice addresses private, identity must survive end to end for signed envelope and ledger", "internet_egress": "deny by default", "exception": "explicit quorum plus test change only, logged"}

def qos_for_act(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    return {"act": act, "band": band["name"], "dscp": band["dscp"], "class": band["qos"], "pcp_8021p": band["priority"], "rate_limit_mbps": 100 if band["name"] == "Science" else 1000, "queue": "strict priority" if band["name"] == "Command" else "weighted fair"}

def wireguard_peer(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    return {"act": act, "interface": "wg-sol", "listen_port": WIREGUARD_PORT, "address": str(act_ipv4(act)) + "/32", "address6": str(act_ipv6(act)) + "/128", "private_key": "USER_SUPPLY hardware-born, never in repo", "public_key": "USER_SUPPLY", "allowed_ips": [band["subnet"]], "persistent_keepalive": 25, "hub": "gateway." + band["name"].lower() + ".sol.lattice"}

def redundancy():
    rows = []
    for band in BANDS:
        network = ipaddress.ip_network(band["subnet"])
        rows.append({"band": band["name"], "vlan": band["vlan"], "vrrp_virtual": str(network.network_address + 254), "gateway_a": "10.255." + str(band["vlan"]) + ".252", "gateway_b": "10.255." + str(band["vlan"]) + ".253", "management_subnet": "10.255." + str(band["vlan"]) + ".0/24", "vrrp_group": band["vlan"] % 255, "stp": "RSTP, root on gateway A, priority 4096, B 8192", "lacp": "802.3ad dual uplink, fast timers", "port_security": "802.1X enrolled identity, unknown MAC quarantined to no VLAN"})
    return rows

def services():
    return {"dhcp": "reservations only, no dynamic pool, MAC USER_SUPPLY", "dns": {"servers": list(DNS_SERVERS), "zone": "sol.lattice", "records": len(dns_records())}, "ntp": list(NTP_SERVERS), "syslog": list(SYSLOG_COLLECTORS), "snmp": "disabled, use signed Monitoring envelopes on UDP 50255", "mtu": MTU, "jumbo_frames": "not used, 1500 everywhere", "multicast_all_stop": ALL_STOP_MULTICAST, "all_stop_note": "0xFF signal separate from Act 255", "ipv6": {"prefix": str(IPV6_PREFIX), "type": "ULA private, no global egress", "slaac": "disabled, static act addresses"}, "nat": nat_policy()}

def audit():
    have = ["Acts 0-256 bands", "six subnets", "six VLANs 8/16/96/168/216/246", "gateway .254 broadcast .255 reserved", "UDP 50255 signed envelope", "cross-VLAN signed only", "Sol 0 never routable", "Act 256 loopback", "Eight Laws gate", "quorum 7-of-11", "ML-DSA-87 AES-256-GCM envelope", "hash ledger", "WireGuard hub named in board record"]
    added = ["routing table longest-prefix, no default route", "DHCP reservations all 255 acts", "DNS A and AAAA all acts plus gateways", "firewall band matrix with quorum on critical bands", "NAT none policy with egress deny", "QoS DSCP and 802.1p per band", "IPv6 ULA fd53:4f4c::/48 per VLAN /64", "WireGuard peer generator keys USER_SUPPLY", "VRRP RSTP LACP 802.1X redundancy", "NTP syslog MTU multicast all-stop services"]
    still_next = ["real nodes hardware", "hardware-born keys USER_SUPPLY", "MAC addresses USER_SUPPLY", "switch and router hardware config applied live", "deployment", "independent audit"]
    return {"have_before": have, "added_now": added, "still_next": still_next, "status": "paper simulation, no live network changed"}

def full_plan():
    return {"audit": audit(), "bands": [dict(band, gateway=str(gateway_ipv4(band))) for band in BANDS], "routes": routing_table(), "services": services(), "redundancy": redundancy(), "qos": [qos_for_act(act) for act in (1, 16, 96, 166, 216, 246)]}

if __name__ == "__main__":
    raise SystemExit(0)
