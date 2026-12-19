LOADS = (
    ("ULX3S fully loaded", 5.0, 0.5),
    ("NUCLEO-H753ZI allowance", 5.0, 0.5),
    ("SE050 worst case", 3.3, 0.019),
    ("Nitrokey allowance", 5.0, 0.1),
    ("Adapter Rev2 estimate", 5.0, 0.2),
)
CABINET_LOGIC_W = 2.3502
CABINET_TOTAL_W = 8.8302
CABINET_FAN_W = 12.4302
MCU_TJ_C = 88.3
MCU_TJ_LIMIT_C = 125.0


def load_power_w():
    return {name: volts * amps for name, volts, amps in LOADS}


def total_power_w():
    return sum(load_power_w().values())


def enclosure_rise_k(power_w, area_m2=0.20, h_w_m2k=5.5):
    if power_w < 0 or area_m2 <= 0 or h_w_m2k <= 0:
        raise ValueError("power, area and h must be positive")
    return power_w / (h_w_m2k * area_m2)


def supply_headroom(supply_w=20.0):
    if supply_w <= 0:
        raise ValueError("supply must be positive")
    return supply_w / total_power_w()


def report():
    lines = []
    for name, watts in load_power_w().items():
        lines.append(name + " " + format(watts, ".3f") + " W")
    lines.append("TOTAL " + format(total_power_w(), ".3f") + " W")
    lines.append("RISE_K " + format(enclosure_rise_k(total_power_w()), ".2f"))
    lines.append("HEADROOM_X " + format(supply_headroom(), ".2f"))
    lines.append("CABINET_W " + format(CABINET_TOTAL_W, ".4f"))
    lines.append("CABINET_FAN_W " + format(CABINET_FAN_W, ".4f"))
    lines.append("MCU_TJ_MARGIN_C " + format(MCU_TJ_LIMIT_C - MCU_TJ_C, ".1f"))
    return "\n".join(lines)


import sys


if __name__ == "__main__":
    sys.stdout.write(report() + "\n")
