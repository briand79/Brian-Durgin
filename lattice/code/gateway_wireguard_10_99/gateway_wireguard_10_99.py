import ipaddress
WG_SUBNET_RECORD = "10.99.0.0/16"
WG_HUB_IP = "10.99.0.1/16"
WG_PEER_IP_TEMPLATE = "10.99.1.{act}/32"
WG_ALLOWED_IPS = "10.99.0.0/16"
WG_LISTEN_PORT = 51820
WG_DEFAULT_SILENT = False
WG_RETIRED_CONFLICT = "10.255.0.0/16"
SOL_ANCHOR = 0
ZERO_LOOPBACK_ACT = 256
BANDS = [("command", 1, 15), ("monitoring", 16, 95), ("intervention", 96, 165), ("restoration", 166, 215), ("protection", 216, 245), ("science", 246, 255)]
BAND_SUBNETS = {"command": "192.168.8.0/24", "monitoring": "192.168.16.0/24", "intervention": "192.168.96.0/24", "restoration": "10.168.0.0/24", "protection": "10.216.0.0/24", "science": "10.246.0.0/24"}
AUDIT_RULINGS = {"date": "2026-12-19", "scope": "gateway_audit_excl_event_horizon", "authorship": "Brian Joseph Durgin", "keys_and_endpoints": "USER_SUPPLY", "wg_subnet": WG_SUBNET_RECORD, "ethernet_boundary": "OPTION_A_HOST_ONLY", "ml_dsa_87_fips": "FIPS 204", "adapter_rev2_routed": True, "mb1364_gate_required": True, "quorum": "7_of_11_nitrokey", "band_gateway_host": 254, "command_anchor": "192.168.8.1", "overlay_acts": (254, 255)}
def band_of(address):
    for name, lo, hi in BANDS:
        if lo <= address <= hi:
            return name
    raise ValueError("out of range: " + str(address))
def lattice_ip(address):
    if address == SOL_ANCHOR:
        return "0.0.0.0"
    if address == ZERO_LOOPBACK_ACT:
        return "127.0.0.1"
    network = ipaddress.ip_network(BAND_SUBNETS[band_of(address)])
    return str(network.network_address + address)
def lattice_route(address):
    ip = lattice_ip(address)
    if address in (254, 255):
        return ip + "/32"
    if address in (0, 256):
        return ip + "/32"
    return ip + "/24"
def lattice_gateway(address):
    network = ipaddress.ip_network(BAND_SUBNETS[band_of(address)])
    return str(network.network_address + 254)
def command_anchor():
    return "192.168.8.1"
def wg_config_for_peer(act, hub_pubkey, hub_endpoint, peer_pubkey, subnet=WG_SUBNET_RECORD, port=WG_LISTEN_PORT):
    if subnet != WG_SUBNET_RECORD:
        raise ValueError("subnet must match 10.99.0.0/16, 10.255 retired")
    net = ipaddress.IPv4Network(subnet, strict=True)
    if not 1 <= act <= 255:
        raise ValueError("act must be 1..255")
    if not hub_pubkey or not peer_pubkey or not hub_endpoint:
        raise ValueError("keys and endpoint USER_SUPPLY")
    base = str(net.network_address).rsplit(".", 2)[0]
    return {"interface": {"address": base + ".1." + str(act) + "/32", "listen_port": port}, "peer": {"public_key": peer_pubkey, "allowed_ips": base + ".0.0/16", "endpoint": hub_endpoint + ":" + str(port), "hub_public_key": hub_pubkey, "persistent_keepalive": 25}}
def wg_config_text(act, hub_pubkey, hub_endpoint, peer_pubkey, peer_private_key="USER_SUPPLY"):
    cfg = wg_config_for_peer(act, hub_pubkey, hub_endpoint, peer_pubkey)
    lines = ["[Interface]", "Address = " + cfg["interface"]["address"], "ListenPort = " + str(cfg["interface"]["listen_port"]), "PrivateKey = " + peer_private_key, "", "[Peer]", "PublicKey = " + hub_pubkey, "AllowedIPs = " + cfg["peer"]["allowed_ips"], "Endpoint = " + cfg["peer"]["endpoint"], "PersistentKeepalive = 25"]
    return "\n".join(lines) + "\n"
def wg_hub_peer_text(act, peer_pubkey):
    if not 1 <= act <= 255:
        raise ValueError("act must be 1..255")
    return "[Peer]\nPublicKey = " + peer_pubkey + "\nAllowedIPs = 10.99.1." + str(act) + "/32\n"
def _put_tlv_u32(out, tag, value):
    out.extend((tag, 4, (value >> 24) & 0xFF, (value >> 16) & 0xFF, (value >> 8) & 0xFF, value & 0xFF))
def _put_tlv(out, tag, value):
    if len(value) > 255:
        raise ValueError("tlv too long")
    out.extend((tag, len(value)))
    out.extend(value)
def se050_apdu_create_bin(obj_id, policy=b"", data=b"", persistent=True):
    body = bytearray()
    _put_tlv_u32(body, 0x41, obj_id)
    if policy:
        _put_tlv(body, 0x42, policy)
    if data:
        _put_tlv(body, 0x46, data)
    return bytes((0x80, 0x01, 0x01 if persistent else 0x00, 0x00, len(body))) + bytes(body)
def se050_apdu_set_policy(obj_id, policy):
    body = bytearray()
    _put_tlv_u32(body, 0x41, obj_id)
    _put_tlv(body, 0x42, policy)
    return bytes((0x80, 0x04, 0x04, 0x00, len(body))) + bytes(body)
def se050_apdu_delete_obj(obj_id):
    body = bytearray()
    _put_tlv_u32(body, 0x41, obj_id)
    return bytes((0x80, 0x04, 0x0A, 0x00, len(body))) + bytes(body)
def se050_apdu_read_bin(obj_id, offset=0, length=255):
    body = bytearray()
    _put_tlv_u32(body, 0x41, obj_id)
    _put_tlv(body, 0x44, offset.to_bytes(2, "big"))
    _put_tlv(body, 0x45, length.to_bytes(2, "big"))
    return bytes((0x80, 0x04, 0x02, 0x00, len(body))) + bytes(body)
def check_record():
    wg = ipaddress.ip_network(WG_SUBNET_RECORD)
    retired = ipaddress.ip_network(WG_RETIRED_CONFLICT)
    fails = []
    if wg.overlaps(retired):
        fails.append("retired_overlap")
    for subnet in BAND_SUBNETS.values():
        if wg.overlaps(ipaddress.ip_network(subnet)):
            fails.append("band_overlap_" + subnet)
    if lattice_gateway(1) != "192.168.8.254":
        fails.append("gateway_254")
    if command_anchor() != "192.168.8.1":
        fails.append("command_anchor")
    if lattice_route(255) != "10.246.0.255/32":
        fails.append("science_255_overlay")
    if lattice_route(254) != "10.246.0.254/32":
        fails.append("science_254_overlay")
    return fails
