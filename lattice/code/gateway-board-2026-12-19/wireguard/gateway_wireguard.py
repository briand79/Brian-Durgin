import base64
import binascii
import ipaddress
import re

USER_SUPPLY = "USER_SUPPLY"
ENDPOINT = re.compile(r"^[A-Za-z0-9.-]+:[0-9]{1,5}$")
SUBNETS_OF_RECORD = ("10.99.0.0/16", "10.255.0.0/16")
LISTEN_PORT = 51820
LATTICE_UDP_PORT = 50255


class WireGuardError(ValueError):
    pass


def validate_public_key(value):
    if value == USER_SUPPLY:
        return value
    if not isinstance(value, str):
        raise WireGuardError("public key must be text or USER_SUPPLY")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise WireGuardError("public key must be base64") from exc
    if len(decoded) != 32:
        raise WireGuardError("public key must decode to 32 bytes")
    return value


def validate_endpoint(value):
    if value == USER_SUPPLY:
        return value
    if not isinstance(value, str) or ENDPOINT.fullmatch(value) is None:
        raise WireGuardError("endpoint must be host:port or USER_SUPPLY")
    port = int(value.rsplit(":", 1)[1])
    if not 1 <= port <= 65535:
        raise WireGuardError("endpoint port out of range")
    return value


def require_act(act):
    if isinstance(act, bool) or not isinstance(act, int) or not 1 <= act <= 255:
        raise WireGuardError("act must be 1..255, Sol 0 never routable, 256 loopback only")
    return act


def tunnel_address(subnet, act):
    require_act(act)
    network = ipaddress.ip_network(subnet)
    if network.prefixlen != 16:
        raise WireGuardError("gateway tunnel subnet must be a /16")
    return str(network.network_address + 256 + act)


def hub_address(subnet):
    network = ipaddress.ip_network(subnet)
    if network.prefixlen != 16:
        raise WireGuardError("gateway tunnel subnet must be a /16")
    return str(network.network_address + 1)


def hub_config(peers, subnet, listen_port=LISTEN_PORT, hub_private_key=USER_SUPPLY):
    if subnet not in SUBNETS_OF_RECORD:
        raise WireGuardError("subnet needs Brian ruling: 10.99.0.0/16 (A95) or 10.255.0.0/16 (2026-12-15 code)")
    if hub_private_key != USER_SUPPLY:
        raise WireGuardError("hub private key must stay USER_SUPPLY, generated on Brian hardware")
    if isinstance(listen_port, bool) or not isinstance(listen_port, int) or not 1 <= listen_port <= 65535:
        raise WireGuardError("listen port out of range")
    lines = ["[Interface]", "Address = " + hub_address(subnet) + "/16",
             "ListenPort = " + str(listen_port), "PrivateKey = " + USER_SUPPLY]
    seen = set()
    for peer in peers:
        act = require_act(peer.get("act"))
        if act in seen:
            raise WireGuardError("duplicate peer act")
        seen.add(act)
        public_key = validate_public_key(peer.get("public_key", USER_SUPPLY))
        endpoint = validate_endpoint(peer.get("endpoint", USER_SUPPLY))
        lines.extend(["", "[Peer]", "PublicKey = " + public_key,
                      "AllowedIPs = " + tunnel_address(subnet, act) + "/32"])
        if endpoint != USER_SUPPLY:
            lines.append("Endpoint = " + endpoint)
        lines.append("PersistentKeepalive = 25")
    return "\n".join(lines) + "\n"


def peer_config(act, subnet, hub_public_key=USER_SUPPLY, hub_endpoint=USER_SUPPLY, private_key=USER_SUPPLY):
    require_act(act)
    if subnet not in SUBNETS_OF_RECORD:
        raise WireGuardError("subnet needs Brian ruling: 10.99.0.0/16 (A95) or 10.255.0.0/16 (2026-12-15 code)")
    if private_key != USER_SUPPLY:
        raise WireGuardError("peer private key must stay USER_SUPPLY, generated on Brian hardware")
    validate_public_key(hub_public_key)
    validate_endpoint(hub_endpoint)
    lines = ["[Interface]", "Address = " + tunnel_address(subnet, act) + "/16",
             "PrivateKey = " + USER_SUPPLY, "", "[Peer]",
             "PublicKey = " + hub_public_key,
             "AllowedIPs = " + subnet,
             "Endpoint = " + hub_endpoint,
             "PersistentKeepalive = 25"]
    return "\n".join(lines) + "\n"
