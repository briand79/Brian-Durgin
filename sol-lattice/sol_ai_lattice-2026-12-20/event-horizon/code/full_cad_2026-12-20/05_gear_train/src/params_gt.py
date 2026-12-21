# Gear train 3000:1 - parameters. Record: total 3000:1, output 0.50 RPM,
# final stage 30:1 (existing pinion package). Defaults flagged (DEFAULT).
import math
RHO = {"steel": 7850.0, "cast_iron": 7200.0, "rubber": 1200.0}
INPUT_RPM = 1500.0            # derived: 0.50 RPM x 3000 (record ratio/speed)
OUTPUT_RPM = 0.50             # of record
# stage: (name, pinion teeth, wheel teeth, module, face, pinion bore, wheel bore)
STAGES = [
    ("A", 20, 100, 10.0, 50.0, 80.0, 120.0),    # 5:1  (DEFAULT module/faces/bores)
    ("B", 20, 100, 10.0, 60.0, 120.0, 200.0),   # 5:1
    ("C", 25, 100, 10.0, 70.0, 200.0, 300.0),   # 4:1
]
FINAL = [  # of record, from EVENT_HORIZON_CAD_SOLIDS_2026-12-20/src/params.py
    ("X", 51.02, 28, 840, 400.0, 300.0),
    ("Y", 50.85, 24, 720, 400.0, 300.0),
    ("BRASS", 49.85, 20, 600, 400.0, 240.0),
]
KEYWAY = {80.0: (22.0, 9.0), 120.0: (32.0, 11.0), 200.0: (50.0, 19.0),
          240.0: (56.0, 15.0), 300.0: (70.0, 18.0)}  # (width, hub depth t2) DEFAULT, DIN 6885 style
SHAFT_DIA = [80.0, 120.0, 200.0, 300.0]  # shaft 0..3 main diameters (DEFAULT, shaft3 matches final bore 300)
# shaft XY positions (mm): centre distances A=600, B=600, C=625 exactly = pitch radii sums
SHAFT_XY = [(0.0, 0.0), (600.0, 0.0), (600.0, 600.0), (-25.0, 600.0)]
# axial stations (z start, mm): A gears, B gears, C gears on respective shafts
STATION_Z = {"A": 0.0, "B": 120.0, "C": 250.0}
FINAL_Z = {"X": 420.0, "Y": 860.0, "BRASS": 1300.0}  # final pinions stacked on shaft 3 outboard of case
BEARING = {  # shaft dia -> (OD, width, n balls) DEFAULT bearing sizes
    80.0: (140.0, 33.0, 9), 120.0: (215.0, 40.0, 10),
    200.0: (340.0, 55.0, 12), 300.0: (480.0, 70.0, 14),
}
