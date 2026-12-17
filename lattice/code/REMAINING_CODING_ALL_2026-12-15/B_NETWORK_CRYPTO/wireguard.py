import base64
import binascii
import re

from sol_core import USER_SUPPLY, LatticeError, band_for_act, require_addressable

ENDPOINT = re.compile(r"^[A-Za-z0-9.-]+:[0-9]{1,5}$")


class WireGuardError(LatticeError):
    pass


def validate_public_key(value):
    if value == USER_SUPPLY:
        return value
    if not isinstance(value, str):
        raise WireGuardError("WireGuard public key must be text or USER_SUPPLY")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise WireGuardError("WireGuard public key must be base64") from exc
    if len(decoded) != 32:
        raise WireGuardError("WireGuard public key must decode to 32 bytes")
    return value


def validate_endpoint(value):
    if value == USER_SUPPLY:
        return value
    if not isinstance(value, str) or ENDPOINT.fullmatch(value) is None:
        raise WireGuardError("endpoint must be host:port or USER_SUPPLY")
    port = int(value.rsplit(":", 1)[1])
    if port < 1 or port > 65535:
        raise WireGuardError("endpoint port out of range")
    return value


def tunnel_address(act):
    require_addressable(act)
    return "10.255.1." + str(act)


def hub_config(peers, listen_port=51820, hub_private_key=USER_SUPPLY):
    if hub_private_key != USER_SUPPLY:
        raise WireGuardError("hub private key must stay USER_SUPPLY, generated on Brian hardware")
    if isinstance(listen_port, bool) or not isinstance(listen_port, int) or not 1 <= listen_port <= 65535:
        raise WireGuardError("listen port out of range")
    lines = ["[Interface]", "Address = 10.255.0.1/16", "ListenPort = " + str(listen_port), "PrivateKey = " + USER_SUPPLY]
    seen = set()
    for peer in peers:
        act = require_addressable(peer.get("act"))
        if act in seen:
            raise WireGuardError("duplicate peer act")
        seen.add(act)
        public_key = validate_public_key(peer.get("public_key", USER_SUPPLY))
        band = band_for_act(act)[0]
        lines.extend([
            "",
            "[Peer]",
            "PublicKey = " + public_key,
            "AllowedIPs = " + tunnel_address(act) + "/32",
            "PersistentKeepalive = 25",
            "PresharedKey = " + USER_SUPPLY,
        ])
        if peer.get("band") is not None and peer.get("band") != band:
            raise WireGuardError("peer band does not match act band")
    return "\n".join(lines) + "\n"


def peer_config(act, hub_public_key=USER_SUPPLY, endpoint=USER_SUPPLY, listen_port=51820):
    require_addressable(act)
    public_key = validate_public_key(hub_public_key)
    checked_endpoint = validate_endpoint(endpoint)
    lines = [
        "[Interface]",
        "Address = " + tunnel_address(act) + "/32",
        "ListenPort = " + str(listen_port),
        "PrivateKey = " + USER_SUPPLY,
        "",
        "[Peer]",
        "PublicKey = " + public_key,
        "Endpoint = " + checked_endpoint,
        "AllowedIPs = 10.255.0.1/32",
        "PersistentKeepalive = 25",
        "PresharedKey = " + USER_SUPPLY,
    ]
    return "\n".join(lines) + "\n"


def apply_config(config_text):
    raise WireGuardError("applying WireGuard config is refused in this build, generation only, no network change")
