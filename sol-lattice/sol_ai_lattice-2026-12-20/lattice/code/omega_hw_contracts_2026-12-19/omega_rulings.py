import ipaddress
WG_SUBNET_RECORD = "10.99.0.0/16"
WG_HUB_IP = "10.99.0.1/16"
WG_PEER_IP_TEMPLATE = "10.99.1.{act}/32"
WG_ALLOWED_IPS = "10.99.0.0/16"
WG_LISTEN_PORT = 51820
WG_RETIRED_CONFLICT = "10.255.0.0/16"
SOL_ANCHOR = 0
ZERO_LOOPBACK_ACT = 256
UDP_PORT_RECORD = 50255
QUORUM_REQUIRED = 7
QUORUM_TOTAL = 11
KEYS_AND_ENDPOINTS = "USER_SUPPLY"
MB1364_GATE_REQUIRED = True
ML_DSA_87_FIPS = "FIPS 204"
SOC2_COMPLIANT = False
REFUSED_ACTIONS = ("quote", "purchase", "order", "flash", "deploy", "post", "keygen", "scada")
BANDS = (("command", 1, 15), ("monitoring", 16, 95), ("intervention", 96, 165), ("restoration", 166, 215), ("protection", 216, 245), ("science", 246, 255))
BAND_SUBNETS = {"command": "192.168.8.0/24", "monitoring": "192.168.16.0/24", "intervention": "192.168.96.0/24", "restoration": "10.168.0.0/24", "protection": "10.216.0.0/24", "science": "10.246.0.0/24"}
def band_of(address):
    for name, lo, hi in BANDS:
        if lo <= address <= hi:
            return name
    raise ValueError(address)
def lattice_ip(address):
    if address == SOL_ANCHOR:
        return "0.0.0.0"
    if address == ZERO_LOOPBACK_ACT:
        return "127.0.0.1"
    net = ipaddress.IPv4Network(BAND_SUBNETS[band_of(address)])
    return str(net.network_address + address)
def lattice_gateway(address):
    net = ipaddress.IPv4Network(BAND_SUBNETS[band_of(address)])
    return str(net.network_address + 254)
def wg_peer_ip(act):
    if not 1 <= act <= 255:
        raise ValueError(act)
    return WG_PEER_IP_TEMPLATE.format(act=act)
def check_rulings():
    wg = ipaddress.IPv4Network(WG_SUBNET_RECORD)
    assert not wg.overlaps(ipaddress.IPv4Network(WG_RETIRED_CONFLICT))
    for subnet in BAND_SUBNETS.values():
        assert not wg.overlaps(ipaddress.IPv4Network(subnet))
    assert lattice_ip(1) == "192.168.8.1"
    assert lattice_ip(255) == "10.246.0.255"
    assert lattice_gateway(1) == "192.168.8.254"
    assert wg_peer_ip(255) == "10.99.1.255/32"
    assert QUORUM_REQUIRED == 7 and QUORUM_TOTAL == 11
    assert ML_DSA_87_FIPS == "FIPS 204"
    assert SOC2_COMPLIANT is False
    assert MB1364_GATE_REQUIRED is True
    return True
