BANDS = ((1, 15, "192.168.8"), (16, 95, "192.168.16"), (96, 165, "192.168.96"), (166, 215, "10.168.0"), (216, 245, "10.216.0"), (246, 255, "10.246.0"))

def _check(act):
    if not isinstance(act, int) or isinstance(act, bool) or not 0 <= act <= 256:
        raise ValueError("act outside 0..256")
    return act

def gateway_ip(act):
    _check(act)
    for lo, hi, prefix in BANDS:
        if lo <= act <= hi:
            return prefix + ".254"
    raise ValueError("no gateway for Sol or Zero")

def host_route(act):
    _check(act)
    if act == 0:
        return {"act": 0, "route": "none", "routable": False}
    if act == 256:
        return {"act": 256, "route": "127.0.0.1/32", "routable": False}
    for lo, hi, prefix in BANDS:
        if lo <= act <= hi:
            if act in (254, 255):
                return {"act": act, "route": prefix + "." + str(act) + "/32", "overlay": True, "routable": True, "reserved": "gateway" if act == 254 else "broadcast"}
            return {"act": act, "route": prefix + "." + str(act), "overlay": False, "routable": True}
    raise ValueError("act outside 0..256")

def reserved_ip(ip):
    return ip in ("10.246.0.254", "10.246.0.255")
