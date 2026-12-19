import ipaddress
import json

BANDS = (
    {"name": "Command", "lo": 1, "hi": 15, "vlan": 8, "subnet": "192.168.8.0/24"},
    {"name": "Monitoring", "lo": 16, "hi": 95, "vlan": 16, "subnet": "192.168.16.0/24"},
    {"name": "Intervention", "lo": 96, "hi": 165, "vlan": 96, "subnet": "192.168.96.0/24"},
    {"name": "Restoration", "lo": 166, "hi": 215, "vlan": 168, "subnet": "10.168.0.0/24"},
    {"name": "Protection", "lo": 216, "hi": 245, "vlan": 216, "subnet": "10.216.0.0/24"},
    {"name": "Science", "lo": 246, "hi": 255, "vlan": 246, "subnet": "10.246.0.0/24"},
)
UDP_PORT = 50255

def band_for_act(act):
    if not isinstance(act, int) or isinstance(act, bool):
        raise ValueError("act must be int")
    if act == 0:
        return {"name": "Sol", "act": 0, "vlan": None, "subnet": None, "routable": False}
    if act == 256:
        return {"name": "Zero Loopback", "act": 256, "vlan": None, "subnet": "127.0.0.0/8", "routable": False}
    for band in BANDS:
        if band["lo"] <= act <= band["hi"]:
            return dict(band)
    raise ValueError("act outside 0..256")

def act_address(act):
    band = band_for_act(act)
    if band["vlan"] is None:
        return {"act": act, "band": band["name"], "vlan": None, "ip": None, "routable": False}
    network = ipaddress.ip_network(band["subnet"])
    host = act
    if band["name"] == "Science" and act in (254, 255):
        return {"act": act, "band": band["name"], "vlan": band["vlan"], "ip": str(network.network_address + act) + "/32", "overlay": True, "routable": True, "gateway": str(network.network_address + 254), "broadcast_reserved": str(network.broadcast_address)}
    ip = network.network_address + host
    if ip == network.network_address + 254 or ip == network.broadcast_address:
        raise ValueError("reserved host")
    return {"act": act, "band": band["name"], "vlan": band["vlan"], "ip": str(ip) + "/24", "overlay": False, "routable": True, "gateway": str(network.network_address + 254), "broadcast_reserved": str(network.broadcast_address)}

def validate_frame(src_act, dst_act, vlan_tag, signed_envelope, udp_port):
    src = band_for_act(src_act)
    dst = band_for_act(dst_act)
    if src["vlan"] is None or dst["vlan"] is None:
        return {"allow": False, "reason": "Sol and Zero are never on a VLAN"}
    if vlan_tag != src["vlan"]:
        return {"allow": False, "reason": "VLAN tag does not match source band"}
    if udp_port != UDP_PORT:
        return {"allow": False, "reason": "port is not 50255"}
    if src["vlan"] == dst["vlan"]:
        return {"allow": True, "reason": "same VLAN"}
    if not signed_envelope:
        return {"allow": False, "reason": "cross-VLAN needs signed envelope via gateway"}
    return {"allow": True, "reason": "cross-VLAN via gateway, signed envelope"}

def linux_config(parent):
    lines = []
    for band in BANDS:
        iface = parent + "." + str(band["vlan"])
        network = ipaddress.ip_network(band["subnet"])
        gateway = str(network.network_address + 254)
        lines.append("ip link add link " + parent + " name " + iface + " type vlan id " + str(band["vlan"]))
        lines.append("ip addr add " + gateway + "/24 dev " + iface)
        lines.append("ip link set " + iface + " up")
    lines.append("iptables -P FORWARD DROP")
    for band in BANDS:
        iface = parent + "." + str(band["vlan"])
        lines.append("iptables -A FORWARD -i " + iface + " -o " + iface + " -p udp --dport 50255 -j ACCEPT")
    lines.append("iptables -A FORWARD -p udp --dport 50255 -j ACCEPT")
    return lines

def switch_config():
    lines = []
    for band in BANDS:
        lines.append("vlan " + str(band["vlan"]))
        lines.append(" name SOL_" + band["name"].upper())
        lines.append(" exit")
    return lines

def mapping_table():
    rows = []
    for band in BANDS:
        network = ipaddress.ip_network(band["subnet"])
        rows.append({"band": band["name"], "acts": str(band["lo"]) + "-" + str(band["hi"]), "vlan": band["vlan"], "subnet": band["subnet"], "gateway": str(network.network_address + 254), "broadcast_reserved": str(network.broadcast_address), "udp": UDP_PORT})
    return rows

if __name__ == "__main__":
    raise SystemExit(json.dumps(mapping_table(), indent=2))
