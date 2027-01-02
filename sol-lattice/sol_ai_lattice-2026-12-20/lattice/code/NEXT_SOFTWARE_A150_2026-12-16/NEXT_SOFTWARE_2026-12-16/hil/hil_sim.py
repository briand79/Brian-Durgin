import hashlib
import json
from dataclasses import dataclass, field

USER_SUPPLY = "USER_SUPPLY"
BANDS = (
    (1, 15, "Command"), (16, 95, "Monitoring"),
    (96, 165, "Intervention"), (166, 215, "Restoration"),
    (216, 245, "Protection"), (246, 255, "Science"),
)


class HilRefused(Exception):
    pass


def band_for_act(act):
    if act == 0:
        raise HilRefused("Sol 0 is never routable")
    if act == 256:
        return "Loopback"
    for low, high, name in BANDS:
        if low <= act <= high:
            return name
    raise HilRefused("act out of range")


@dataclass
class SimulatedBoard:
    act: int = 1
    powered: bool = True
    all_stop: bool = False
    tampered: bool = False
    zeroized: bool = False
    ticks: int = 0
    committed: list = field(default_factory=list)
    volatile: list = field(default_factory=list)
    chain: str = "0" * 64
    simulation: bool = True
    device_source: str = USER_SUPPLY

    def __post_init__(self):
        if band_for_act(self.act) == "Loopback":
            raise HilRefused("Act 256 is loopback only, not a node")

    def _require_live(self):
        if not self.powered:
            raise HilRefused("no power")
        if self.zeroized:
            raise HilRefused("zeroized")
        if self.all_stop:
            raise HilRefused("all-stop latched")

    def tick(self, record=None):
        self._require_live()
        self.ticks += 1
        if record is not None:
            self.volatile.append(dict(record))
        return self.ticks

    def commit(self):
        self._require_live()
        for record in self.volatile:
            payload = json.dumps(record, sort_keys=True).encode()
            self.chain = hashlib.sha256(
                bytes.fromhex(self.chain) + payload).hexdigest()
            self.committed.append(record)
        moved = len(self.volatile)
        self.volatile = []
        return moved

    def route(self, act, aead_ok, sig_ok, votes):
        self._require_live()
        band = band_for_act(act)
        if band == "Loopback":
            return {"allow": False, "reason": "loopback only"}
        if not aead_ok:
            return {"allow": False, "reason": "AEAD required"}
        if not sig_ok:
            return {"allow": False, "reason": "signature required"}
        if votes < 7:
            return {"allow": False, "reason": "quorum 7-of-11 required"}
        return {"allow": True, "band": band}

    def inject_power_loss(self):
        lost = len(self.volatile)
        self.powered = False
        self.volatile = []
        return {"volatile_lost": lost,
                "committed_kept": len(self.committed)}

    def restore_power(self):
        self.powered = True
        if self.tampered:
            self.all_stop = True
        return self.state()

    def inject_tamper(self):
        self.tampered = True
        self.all_stop = True
        self.volatile = []
        return self.state()

    def clear_tamper(self, operator_permission=False):
        if not operator_permission:
            raise HilRefused("operator physical-chip permission required")
        self.tampered = False
        self.all_stop = False
        return self.state()

    def zeroize(self, operator_permission=False):
        if not operator_permission:
            raise HilRefused("operator physical-chip permission required")
        self.zeroized = True
        self.volatile = []
        self.committed = []
        self.chain = "0" * 64
        return self.state()

    def state(self):
        return {
            "act": self.act, "band": band_for_act(self.act),
            "powered": self.powered, "all_stop": self.all_stop,
            "tampered": self.tampered, "zeroized": self.zeroized,
            "ticks": self.ticks, "committed": len(self.committed),
            "simulation": True, "device_source": self.device_source,
        }


def run_soak(iterations=1000):
    board = SimulatedBoard(act=168)
    for index in range(iterations):
        board.tick({"seq": index, "act": 168})
        if index % 100 == 99:
            board.commit()
    board.commit()
    return {"iterations": iterations, "ticks": board.ticks,
            "committed": len(board.committed), "chain": board.chain}
