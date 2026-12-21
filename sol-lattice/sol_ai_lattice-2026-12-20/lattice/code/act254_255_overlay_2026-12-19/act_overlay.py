import ipaddress

BANDS = (
    {"name": "Command", "lo": 1, "hi": 15, "vlan": 8, "subnet": "192.168.8.0/24"},
    {"name": "Monitoring", "lo": 16, "hi": 95, "vlan": 16, "subnet": "192.168.16.0/24"},
    {"name": "Intervention", "lo": 96, "hi": 165, "vlan": 96, "subnet": "192.168.96.0/24"},
    {"name": "Restoration", "lo": 166, "hi": 215, "vlan": 168, "subnet": "10.168.0.0/24"},
    {"name": "Protection", "lo": 216, "hi": 245, "vlan": 216, "subnet": "10.216.0.0/24"},
    {"name": "Science", "lo": 246, "hi": 255, "vlan": 246, "subnet": "10.246.0.0/24"},
)
SCIENCE_GATEWAY = "10.246.0.1"
OVERLAY_ACTS = (254, 255)
LOOPBACK = "127.0.0.1"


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


def host_address(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    return str(ipaddress.ip_network(band["subnet"]).network_address + act)


def gateway_for_band(band_name):
    for band in BANDS:
        if band["name"] == band_name:
            if band_name == "Science":
                return SCIENCE_GATEWAY
            return str(ipaddress.ip_network(band["subnet"]).network_address + 254)
    raise ValueError("unknown band")


def gateway_for_act(act):
    band = band_for_act(act)
    if not band["routable"]:
        return None
    return gateway_for_band(band["name"])


def overlay_route(act):
    if act not in OVERLAY_ACTS:
        return None
    band = band_for_act(act)
    return {"act": act, "destination": host_address(act) + "/32", "prefixlen": 32, "band": band["name"], "vlan": band["vlan"], "via": "overlay", "gateway": gateway_for_band(band["name"])}


def overlay_table(enrolled_acts):
    table = []
    for act in OVERLAY_ACTS:
        if act in enrolled_acts:
            table.append(overlay_route(act))
    return table


def route_for_act(act, enrolled_acts):
    band = band_for_act(act)
    if act == 0:
        return {"allow": False, "routable": False, "reason": "Sol 0 is never routable"}
    if act == 256:
        return {"allow": False, "routable": False, "local_only": True, "address": LOOPBACK, "reason": "ZERO 256 is loopback only"}
    if act in OVERLAY_ACTS:
        if act not in enrolled_acts:
            return {"allow": False, "routable": False, "reason": "overlay act " + str(act) + " not enrolled, fail closed", "address": host_address(act)}
        route = overlay_route(act)
        return {"allow": True, "routable": True, "via": "overlay", "address": host_address(act), "destination": route["destination"], "prefixlen": 32, "gateway": route["gateway"], "band": band["name"]}
    return {"allow": True, "routable": True, "via": "subnet", "address": host_address(act), "destination": band["subnet"], "prefixlen": 24, "gateway": gateway_for_band(band["name"]), "band": band["name"]}


def resolve_address(address, enrolled_acts):
    ip = ipaddress.ip_address(address)
    if ip.version != 4:
        return {"allow": False, "reason": "overlay plan is IPv4"}
    for act in OVERLAY_ACTS:
        if str(ip) == host_address(act):
            return route_for_act(act, enrolled_acts)
    for band in BANDS:
        network = ipaddress.ip_network(band["subnet"])
        if ip in network:
            if str(ip) == gateway_for_band(band["name"]):
                return {"allow": True, "routable": True, "via": "gateway", "address": str(ip), "gateway": str(ip), "band": band["name"]}
            return {"allow": True, "routable": True, "via": "subnet", "address": str(ip), "destination": band["subnet"], "prefixlen": 24, "gateway": gateway_for_band(band["name"]), "band": band["name"]}
    return {"allow": False, "routable": False, "reason": "address outside lattice subnets, no default route, fail closed"}


def validate_overlay():
    science = ipaddress.ip_network("10.246.0.0/24")
    for act in OVERLAY_ACTS:
        route = overlay_route(act)
        network = ipaddress.ip_network(route["destination"])
        if network.prefixlen != 32:
            return False
        if network.network_address not in science:
            return False
        if route["gateway"] != SCIENCE_GATEWAY:
            return False
        if route["gateway"] == host_address(act):
            return False
    if host_address(254) == host_address(255):
        return False
    gateways = [gateway_for_band(band["name"]) for band in BANDS]
    if len(set(gateways)) != len(BANDS):
        return False
    return True
