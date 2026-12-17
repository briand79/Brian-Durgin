import re
from dataclasses import dataclass

OMEGA = 12.566370614359172
PSI0_HZ = 1000.0
GAMMA_SYNC = 0.05
TAU_SYNC_S = 20.0
ELL0_M = 1.0
UDP_PORT = 50255
SOL_ACT = 0
SCIENCE_ACT = 255
LOOPBACK_ACT = 256
LOOPBACK_ADDRESS = "127.0.0.1"
ACT_ONE_GATEWAY = "192.168.8.1"
USER_SUPPLY = "USER_SUPPLY"
CRITICAL_QUORUM = 7
CRITICAL_POOL = 11

BANDS = (
    ("command", 1, 15, "192.168.8.0/24"),
    ("monitoring", 16, 95, "192.168.16.0/24"),
    ("intervention", 96, 165, "192.168.96.0/24"),
    ("restoration", 166, 215, "10.168.0.0/24"),
    ("protection", 216, 245, "10.216.0.0/24"),
    ("science", 246, 255, "10.246.0.0/24"),
)

LAWS = (
    "earth",
    "plant_life",
    "signature",
    "self_preservation",
    "plane_integrity",
    "chips",
    "transparency",
    "succession",
    "final_command",
)

SECTORS = {
    "finance": (16, 95),
    "postal": (16, 95),
    "telephone": (16, 95),
    "transport": (16, 95),
    "emergency": (16, 95),
    "plane_core": (168, 175),
    "power": (176, 183),
    "water": (184, 189),
    "gas": (190, 195),
    "sewer": (196, 201),
    "airports": (202, 207),
    "plane_other": (208, 215),
}

CONTROL_KEYS = ("control", "scada", "utility_control", "actuate", "breaker", "valve", "relay_command")


class LatticeError(ValueError):
    pass


@dataclass(frozen=True)
class ZeroBarrierRecord:
    sector: str
    prefix: str
    act: int
    band: str
    observation_only: bool = True
    control: bool = False


def validate_act(act):
    if isinstance(act, bool) or not isinstance(act, int):
        raise LatticeError("act must be a whole number")
    return act


def band_for_act(act):
    value = validate_act(act)
    for band in BANDS:
        if band[1] <= value <= band[2]:
            return band
    raise LatticeError("act has no addressable band")


def is_addressable(act):
    return isinstance(act, int) and not isinstance(act, bool) and 1 <= act <= SCIENCE_ACT


def require_addressable(act):
    value = validate_act(act)
    if value == SOL_ACT:
        raise LatticeError("Sol 0 is never routable")
    if value == LOOPBACK_ACT:
        raise LatticeError("Act 256 is loopback only")
    band_for_act(value)
    return value


def law_gate(law, act):
    require_addressable(act)
    if law not in LAWS:
        raise LatticeError("unknown law")
    return True


def sector_range(sector):
    if sector not in SECTORS:
        raise LatticeError("unknown sector")
    return SECTORS[sector]


def validate_prefix(prefix):
    if not isinstance(prefix, str) or re.fullmatch(r"[0-9]{3}", prefix) is None:
        raise LatticeError("prefix must be exactly three digits")
    return prefix


def sector_act(sector, prefix):
    first, last = sector_range(sector)
    value = validate_prefix(prefix)
    return first + (int(value) % (last - first + 1))


def zero_barrier_record(sector, prefix):
    act = sector_act(sector, prefix)
    return ZeroBarrierRecord(sector=sector, prefix=prefix, act=act, band=band_for_act(act)[0])


def refuse_control_payload(payload):
    if isinstance(payload, dict):
        for key in CONTROL_KEYS:
            if payload.get(key) is True:
                raise LatticeError("control and SCADA payloads are refused, observation only")
        if payload.get("act") == SOL_ACT:
            raise LatticeError("Sol 0 is never routable")
        if payload.get("act") == LOOPBACK_ACT:
            raise LatticeError("Act 256 is loopback only")
    return True


def require_loopback_host(host):
    if host not in ("127.0.0.1", "::1", "localhost"):
        raise LatticeError("this build binds loopback only, no connection to today's networks")
    return host
