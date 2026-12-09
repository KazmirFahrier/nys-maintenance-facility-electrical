"""Design model and calculations for the State Vehicle Maintenance Facility
electrical rehabilitation (self-directed portfolio project, fictional building).

Single source of truth: building geometry, devices, circuits, and every
calculation (NEC 2023 Art. 220 loads, conductor and breaker sizing, voltage
drop, equipment grounding conductors, point-to-point fault current, lumen
method and lighting power).  The drawing generator and the report generator
both read from here, so the sheets and the report cannot disagree.

Units: feet for geometry, VA / A / V for electrical.
"""
from dataclasses import dataclass, field
from math import sqrt, ceil

SQ3 = sqrt(3)
V_LL, V_LN = 208.0, 120.0

# --------------------------------------------------------------------------
# Code tables (NFPA 70-2023 unless noted)
# --------------------------------------------------------------------------
SIZES = ["14", "12", "10", "8", "6", "4", "3", "2", "1", "1/0", "2/0", "3/0", "4/0",
         "250", "300", "350", "400", "500", "600"]
# Table 310.16, copper, 75 C column
AMP75 = dict(zip(SIZES, [20, 25, 35, 50, 65, 85, 100, 115, 130, 150, 175, 200, 230,
                         255, 285, 310, 335, 380, 420]))
# 240.4(D) small-conductor OCPD limits
SMALL_OCPD = {"14": 15, "12": 20, "10": 30}
# Chapter 9 Table 8, circular mils
CMIL = dict(zip(SIZES, [4110, 6530, 10380, 16510, 26240, 41740, 52620, 66360, 83690,
                        105600, 133100, 167800, 211600, 250000, 300000, 350000, 400000,
                        500000, 600000]))
# Chapter 9 Table 9, copper, ohm per 1000 ft: AC resistance and reactance (steel raceway)
R_AC = dict(zip(SIZES, [3.1, 2.0, 1.2, 0.78, 0.49, 0.31, 0.25, 0.20, 0.16, 0.12, 0.10, 0.079,
                        0.063, 0.054, 0.045, 0.039, 0.035, 0.029, 0.025]))
X_STEEL = dict(zip(SIZES, [0.073, 0.068, 0.063, 0.065, 0.064, 0.060, 0.059, 0.057, 0.057,
                           0.055, 0.054, 0.052, 0.051, 0.052, 0.051, 0.050, 0.049, 0.048, 0.048]))
# Chapter 9 Table 5, THHN/THWN-2 approximate area, in^2
AREA_THHN = dict(zip(SIZES, [0.0097, 0.0133, 0.0211, 0.0366, 0.0507, 0.0824, 0.0973, 0.1158,
                             0.1562, 0.1855, 0.2223, 0.2679, 0.3237, 0.3970, 0.4608, 0.5242,
                             0.5863, 0.7073, 0.8676]))
# Chapter 9 Table 4, 40 % fill areas (in^2)
EMT40 = [("3/4", 0.213), ("1", 0.346), ("1-1/4", 0.598), ("1-1/2", 0.814), ("2", 1.342),
         ("2-1/2", 2.343), ("3", 3.538)]
PVC40 = [("3/4", 0.203), ("1", 0.333), ("1-1/4", 0.581), ("1-1/2", 0.794), ("2", 1.316),
         ("2-1/2", 1.878), ("3", 2.907)]
# Table 250.122, copper EGC by OCPD rating
EGC_TABLE = [(15, "14"), (20, "12"), (60, "10"), (100, "8"), (200, "6"), (300, "4"),
             (400, "3"), (500, "2"), (600, "1")]
# 240.6(A) standard ratings
STD_OCPD = [15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 125, 150, 175, 200,
            225, 250, 300, 350, 400]
# Table 430.250, 208 V three-phase full-load current; Table 430.248 115 V single-phase
FLA_208_3PH = {0.75: 3.5, 1: 4.6, 3: 10.6, 10: 30.8}
FLA_115_1PH = {1 / 6: 4.4}
# Bussmann point-to-point "C" values, copper, three single conductors, 600 V
# (Eaton/Bussmann "Electrical Plan Review", Table 2)
C_STEEL = {"14": 389, "12": 617, "10": 981, "8": 1557, "6": 2425, "4": 3806, "3": 4774,
           "2": 5907, "1": 7293, "1/0": 8925, "2/0": 10755, "3/0": 12844, "4/0": 15082,
           "250": 16483, "300": 18177, "350": 19704, "400": 20566, "500": 22185}
C_NONMAG = {"14": 389, "12": 617, "10": 982, "8": 1559, "6": 2430, "4": 3826, "3": 4811,
            "2": 6044, "1": 7493, "1/0": 9317, "2/0": 11424, "3/0": 13923, "4/0": 16673,
            "250": 18594, "300": 20868, "350": 22737, "400": 24297, "500": 26706}
# Table 220.12 general lighting unit load, VA/ft2 (automotive facility)
UNIT_LOAD_AUTOMOTIVE = 1.5

# 2025 ECCCNYS space-by-space lighting power allowances, W/ft2.  Values are the
# IECC Table C405.3.2(2) space types as published in a state adoption of the same
# model table; confirm against the adopted 2025 ECCCNYS text (see audit log).
LPA = {"Vehicular maintenance": 0.60, "Corridor": 0.41, "Electrical/mechanical": 0.43,
       "Locker room": 0.52, "Lounge/breakroom": 0.59, "Office, enclosed > 250 ft2": 0.66}


def next_size(sz):
    return SIZES[SIZES.index(sz) + 1]


def std_ocpd_at_least(a):
    return next(r for r in STD_OCPD if r >= a - 1e-9)


def wire_for_ampacity(a, minimum="12"):
    for s in SIZES[SIZES.index(minimum):]:
        if AMP75[s] >= a - 1e-9:
            return s
    raise ValueError(a)


def egc_for(ocpd):
    return next(s for r, s in EGC_TABLE if ocpd <= r)


def egc_increased(base_egc, base_phase, new_phase):
    """250.122(B): increase EGC in proportion to the phase-conductor cmil increase."""
    if new_phase == base_phase:
        return base_egc, None
    need = CMIL[base_egc] * CMIL[new_phase] / CMIL[base_phase]
    s = next(s for s in SIZES if CMIL[s] >= need - 1)
    # never larger than the phase conductor
    if SIZES.index(s) > SIZES.index(new_phase):
        s = new_phase
    return s, need


def conduit_for(n_by_size, table=EMT40):
    area = sum(AREA_THHN[s] * n for s, n in n_by_size.items())
    for name, a in table:
        if a >= area:
            return name, area
    raise ValueError(area)


# --------------------------------------------------------------------------
# Building geometry (feet; origin at the south-west corner of the building)
# --------------------------------------------------------------------------
BLDG = (0, 0, 160, 60)
GARAGE = (0, 0, 120, 60)
WING = (120, 0, 160, 60)
GARAGE_HT, WING_HT = 20.0, 9.0

ROOMS = [  # number, name, x0, y0, x1, y1, ceiling ft, LPA space type, target fc
    ("100", "REPAIR GARAGE (4 BAYS)", 0, 0, 120, 60, 20.0, "Vehicular maintenance", 50),
    ("101", "CORRIDOR", 120, 26, 160, 32, 9.0, "Corridor", 10),
    ("102", "ELECTRICAL", 120, 46, 132, 60, 9.0, "Electrical/mechanical", 30),
    ("103", "MECHANICAL", 120, 32, 132, 46, 9.0, "Electrical/mechanical", 20),
    ("104", "MEN'S LOCKER / TOILET", 132, 32, 146, 60, 9.0, "Locker room", 15),
    ("105", "WOMEN'S LOCKER / TOILET", 146, 32, 160, 60, 9.0, "Locker room", 15),
    ("106", "CREW ROOM", 120, 0, 140, 26, 9.0, "Lounge/breakroom", 30),
    ("107", "SUPERVISOR", 140, 13, 160, 26, 9.0, "Office, enclosed > 250 ft2", 30),
    ("108", "RECORDS / OFFICE", 140, 0, 160, 13, 9.0, "Office, enclosed > 250 ft2", 30),
]
assert abs(sum((r[4] - r[2]) * (r[5] - r[3]) for r in ROOMS) - 9600) < 1e-6

# overhead doors (14 ft wide) on the south wall of the garage, one per bay
OH_DOORS = [(8, 22), (38, 52), (68, 82), (98, 112)]
# man doors: (x, y, width, wall orientation 'v' or 'h', swing side sign)
DOORS = [
    (0, 50, 3, "v", 1, "GARAGE EXIT"),
    (120, 27.5, 3, "v", 1, "GARAGE TO CORRIDOR"),
    (160, 27.5, 3, "v", -1, "MAIN ENTRY"),
    (120, 47.5, 3, "v", -1, "ELECTRICAL"),
    (123, 32, 3, "h", -1, "MECHANICAL"),
    (136, 32, 3, "h", 1, "MEN"),
    (150, 32, 3, "h", 1, "WOMEN"),
    (128, 26, 3, "h", -1, "CREW"),
    (148, 26, 3, "h", -1, "SUPERVISOR"),
    (150, 13, 3, "h", -1, "RECORDS"),
]
WINDOWS = [(124, 0, 8), (132, 0, 6), (144, 0, 10), (149, 26 - 13, 0)]  # x, y, length on south wall

# electrical room equipment (plan footprints, ft)
MSB_XY = (121.0, 58.3, 124.5, 60.0)
EVP_XY = (125.5, 59.3, 127.5, 60.0)
LP1_XY = (131.3, 55.0, 132.0, 57.0)
PP1_XY = (131.3, 50.5, 132.0, 52.5)
PANEL_POS = {"MSB": (122.75, 58.5), "EVP-1": (126.5, 59.5), "LP-1": (131.5, 56), "PP-1": (131.5, 51.5)}

# utility transformer and service lateral
XFMR = (122, 70, 129, 77)
SERVICE_LEN = 40.0          # ft, transformer secondary to MSB, two sets in PVC
GEN_FUTURE = (104, 70, 116, 76)

# EV charger pedestals (south-east fleet lot); EV-5/6 are the add alternate
EV_POS = {"EV-1": (135, -40), "EV-2": (144, -40), "EV-3": (153, -40), "EV-4": (162, -40),
          "EV-5": (171, -40), "EV-6": (180, -40)}
EV_ROUTE_NOTE = ("EVP-1 up 10 ft, ceiling run south 58 ft to crew room wall, down 12 ft, "
                 "underground 41 ft south to the curb, east along the curb, up 4 ft, 4 ft in pedestal")


def ev_route_len(name):
    x, _ = EV_POS[name]
    return 10 + 58 + 12 + 41 + (x - 126) + 4 + 4


# --------------------------------------------------------------------------
# Luminaires
# --------------------------------------------------------------------------
@dataclass
class Fixture:
    tag: str
    desc: str
    lumens: int
    watts: float
    mount: str
    volts: str = "120-277"
    em_lumens: int = 0


FIXTURES = {
    "A": Fixture("A", "LED high-bay, wide distribution, 4000 K, 0-10 V dimming, integral occupancy and daylight sensor, IP65",
                 24000, 160, "Pendant 18 ft AFF"),
    "AE": Fixture("AE", "Type A with integral 90-min emergency LED driver (unswitched leg, 700.12(I)(2))",
                  24000, 160, "Pendant 18 ft AFF", em_lumens=2500),
    "B": Fixture("B", "LED 2x4 recessed troffer, 4000 K, 0-10 V dimming", 5000, 38, "Recessed, lay-in ceiling"),
    "C": Fixture("C", "LED 4 ft enclosed and gasketed strip, 4000 K", 4400, 32, "Surface, 8 ft 6 in AFF"),
    "D": Fixture("D", "LED 2x2 recessed flat panel, 3500 K, 0-10 V dimming", 3200, 26, "Recessed, lay-in ceiling"),
    "X": Fixture("X", "LED exit sign, red letters, 90-min battery, universal mount", 0, 3, "Above door, 7 ft 6 in AFF"),
    "EM": Fixture("EM", "LED emergency unit, twin heads, 90-min battery, self-test", 0, 4, "Wall, 7 ft 6 in AFF",
                  em_lumens=600),
}

# coefficient of utilisation vs room cavity ratio (typical catalogue values,
# 80/50/20 reflectances; assumed for this exercise, check with the photometric file)
CU_TABLE = {
    "A": [(0, 0.99), (1, 0.93), (2, 0.86), (3, 0.80), (4, 0.74), (5, 0.69), (6, 0.64)],
    "B": [(0, 0.99), (1, 0.91), (2, 0.83), (3, 0.76), (4, 0.70), (5, 0.64), (6, 0.59), (7, 0.54)],
    "C": [(0, 0.95), (1, 0.85), (2, 0.76), (3, 0.69), (4, 0.62), (5, 0.56), (6, 0.51), (7, 0.47)],
    "D": [(0, 0.99), (1, 0.91), (2, 0.83), (3, 0.76), (4, 0.70), (5, 0.64), (6, 0.59), (7, 0.54)],
}
LLF = 0.85   # LLD 0.90 x LDD 0.95, rounded
WORKPLANE = 2.5


def cu(tag, rcr):
    t = CU_TABLE["A" if tag == "AE" else tag]
    for (r0, c0), (r1, c1) in zip(t, t[1:]):
        if r0 <= rcr <= r1:
            return c0 + (c1 - c0) * (rcr - r0) / (r1 - r0)
    return t[-1][1]


def grid(x0, y0, x1, y1, nx, ny):
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    return [(x0 + dx * (i + 0.5), y0 + dy * (j + 0.5)) for j in range(ny) for i in range(nx)]


# luminaire placements: (tag, x, y, room, circuit, zone)
LUMS = []
_garage_em = {(22.5, 30), (52.5, 30), (82.5, 30), (112.5, 30), (7.5, 50), (112.5, 50)}
for b in range(4):
    for i in (2 * b, 2 * b + 1):
        for y in (10, 30, 50):
            x = 7.5 + 15 * i
            tag = "AE" if (x, y) in _garage_em else "A"
            zone = f"G{b + 1}" + ("-DL" if y == 10 else "")
            LUMS.append((tag, x, y, "100", f"LP-1/{2 * b + 1}", zone))
for (x, y) in grid(120, 0, 140, 26, 2, 3):
    LUMS.append(("B", x, y, "106", "LP-1/9", "Z6-DL" if y < 9 else "Z6"))
for (x, y) in grid(140, 13, 160, 26, 3, 1):
    LUMS.append(("B", x, y, "107", "LP-1/9", "Z7"))
for (x, y) in grid(140, 0, 160, 13, 3, 1):
    LUMS.append(("B", x, y, "108", "LP-1/9", "Z8"))
for (x, y) in grid(120, 26, 160, 32, 3, 1):
    LUMS.append(("D", x, y, "101", "LP-1/11", "Z1"))
for (x, y) in grid(132, 32, 146, 60, 2, 2):
    LUMS.append(("D", x, y, "104", "LP-1/11", "Z4"))
for (x, y) in grid(146, 32, 160, 60, 2, 2):
    LUMS.append(("D", x, y, "105", "LP-1/11", "Z5"))
for (x, y) in [(124, 49.5), (124, 53), (124, 56.5)]:
    LUMS.append(("C", x, y, "102", "LP-1/11", "SW"))
for (x, y) in [(124, 36.5), (124, 41.5)]:
    LUMS.append(("C", x, y, "103", "LP-1/11", "SW"))
# exit signs and emergency units (unswitched, on the area lighting circuit)
EXITS = [(0.8, 51.5, "LP-1/1"), (119.2, 29.0, "LP-1/7"), (159.2, 29.0, "LP-1/11")]
EMUS = [(140, 31.5, "LP-1/11"), (120.6, 13, "LP-1/9"), (139, 45, "LP-1/11"), (153, 45, "LP-1/11"),
        (131.4, 58.5, "LP-1/11"), (131.4, 44, "LP-1/11")]
for x, y, c in EXITS:
    LUMS.append(("X", x, y, "", c, "UNSW"))
for x, y, c in EMUS:
    LUMS.append(("EM", x, y, "", c, "UNSW"))

# lighting control devices: (tag, x, y, zone, note)
CONTROLS = [
    ("OS", 15, 40, "G1", "High-bay occupancy sensor, bay 1"),
    ("OS", 45, 40, "G2", "High-bay occupancy sensor, bay 2"),
    ("OS", 75, 40, "G3", "High-bay occupancy sensor, bay 3"),
    ("OS", 105, 40, "G4", "High-bay occupancy sensor, bay 4"),
    ("DS", 60, 4, "G1-G4 DL", "Daylight sensor for the south row (glazed overhead doors)"),
    ("LV", 2.0, 47.5, "G1-G4", "Low-voltage switch station, garage exit"),
    ("LV", 118.0, 24.5, "G1-G4", "Low-voltage switch station, corridor door"),
    ("OS", 130, 13, "Z6", "Ceiling occupancy sensor, crew room"),
    ("DS", 130, 3, "Z6-DL", "Daylight sensor, crew room sidelit zone"),
    ("VS", 141, 24, "Z7", "Wall vacancy sensor (manual on), supervisor"),
    ("VS", 141, 2, "Z8", "Wall vacancy sensor (manual on), records"),
    ("OS", 133.3, 29, "Z1", "Ceiling occupancy sensor, corridor"),
    ("OS", 135.5, 46, "Z4", "Ceiling occupancy sensor, men's"),
    ("OS", 149.5, 46, "Z5", "Ceiling occupancy sensor, women's"),
    ("S", 121.5, 47, "SW", "Toggle switch, electrical room (C405.2.1 exception, safety)"),
    ("S", 124.5, 33, "SW", "Toggle switch, mechanical room"),
]
LCP = ("LCP-1", 128.5, 47.0)   # lighting control panel / time switch in the electrical room


def lighting_calcs():
    """Lumen method per room and space-by-space lighting power."""
    out = []
    tot_w = tot_lpa = 0.0
    for num, name, x0, y0, x1, y1, ceil_h, space, target in ROOMS:
        L, W = x1 - x0, y1 - y0
        area = L * W
        hrc = (18.0 if num == "100" else ceil_h) - WORKPLANE
        rcr = 5 * hrc * (L + W) / area
        fx = [l for l in LUMS if l[3] == num]
        watts = sum(FIXTURES[l[0]].watts for l in fx)
        # exit signs / emergency units inside the room outline count toward its power
        for l in LUMS:
            if l[3] == "" and x0 <= l[1] <= x1 and y0 <= l[2] <= y1:
                watts += FIXTURES[l[0]].watts
        lm = sum(FIXTURES[l[0]].lumens * cu(l[0], rcr) for l in fx)
        fc = lm * LLF / area
        em_lm = sum(FIXTURES[l[0]].em_lumens * cu(l[0], rcr) for l in fx)
        lpa = LPA[space] * area
        tot_w += watts
        tot_lpa += lpa
        tags = {}
        for l in fx:
            tags[l[0]] = tags.get(l[0], 0) + 1
        out.append(dict(num=num, name=name, area=area, rcr=rcr, fixtures=tags, fc=fc,
                        target=target, watts=watts, lpd=watts / area, space=space,
                        lpa_wsf=LPA[space], lpa=lpa, em_fc=em_lm / area))
    return out, tot_w, tot_lpa


# --------------------------------------------------------------------------
# Receptacles and equipment
# --------------------------------------------------------------------------
# (tag, x, y, circuit, kind) ; kind: DUP (duplex), GFI, WP (weatherproof GFCI), CR (cord reel),
# DED (dedicated, nameplate load), 650 (NEMA 6-50R welding)
RECEPTACLES = []
for x in (15, 37, 52):
    RECEPTACLES.append(("GFI", x, 59.5, "PP-1/14", "Garage north wall"))
for y in (20, 35):
    RECEPTACLES.append(("GFI", 0.5, y, "PP-1/14", "Garage west wall"))
for x in (67, 82, 97):
    RECEPTACLES.append(("GFI", x, 59.5, "PP-1/16", "Garage north wall"))
RECEPTACLES.append(("GFI", 119.5, 38, "PP-1/16", "Garage east wall"))
for x in (30, 60, 90):
    RECEPTACLES.append(("GFI", x, 0.5, "PP-1/18", "Garage south piers"))
for y in (10, 20):
    RECEPTACLES.append(("GFI", 119.5, y, "PP-1/18", "Garage east wall"))
RECEPTACLES += [("CR", 15, 22, "PP-1/20", "Cord reel bay 1"), ("CR", 45, 22, "PP-1/20", "Cord reel bay 2"),
                ("CR", 75, 22, "PP-1/22", "Cord reel bay 3"), ("CR", 105, 22, "PP-1/22", "Cord reel bay 4")]
RECEPTACLES += [("DUP", 120.5, 6, "LP-1/2", "Crew"), ("DUP", 120.5, 18, "LP-1/2", "Crew"),
                ("DUP", 126, 0.5, "LP-1/2", "Crew"), ("DUP", 134, 0.5, "LP-1/2", "Crew"),
                ("DUP", 139.5, 6, "LP-1/2", "Crew"), ("DUP", 139.5, 18, "LP-1/2", "Crew"),
                ("GFI", 131, 25.5, "LP-1/4", "Crew counter"), ("GFI", 135, 25.5, "LP-1/4", "Crew counter"),
                ("DED", 137.5, 25.5, "LP-1/6", "Microwave"), ("DED", 139.5, 23, "LP-1/8", "Refrigerator"),
                ("DUP", 140.5, 19, "LP-1/10", "Supervisor"), ("DUP", 150, 13.5, "LP-1/10", "Supervisor"),
                ("DUP", 159.5, 16, "LP-1/10", "Supervisor"), ("DUP", 159.5, 23, "LP-1/10", "Supervisor"),
                ("DUP", 140.5, 6, "LP-1/12", "Records"), ("DUP", 146, 0.5, "LP-1/12", "Records"),
                ("DUP", 154, 0.5, "LP-1/12", "Records"), ("DUP", 159.5, 8, "LP-1/12", "Records"),
                ("DED", 156, 12.5, "LP-1/14", "Copier"),
                ("DUP", 135, 26.5, "LP-1/13", "Corridor"), ("DUP", 152, 31.5, "LP-1/13", "Corridor"),
                ("GFI", 133, 40, "LP-1/13", "Men's"), ("GFI", 145.5, 52, "LP-1/13", "Men's"),
                ("GFI", 147, 40, "LP-1/15", "Women's"), ("GFI", 159.5, 52, "LP-1/15", "Women's"),
                ("DUP", 131.5, 47.5, "LP-1/15", "Electrical"), ("DUP", 131.5, 40, "LP-1/15", "Mechanical"),
                ("WP", 160.5, 25, "LP-1/17", "Exterior at main entry"),
                ("WP", 143, 41, "LP-1/17", "Roof, within 25 ft of RTU-1 (210.63)"),
                ("DED", 129.5, 59.5, "LP-1/16", "IT rack (existing, reconnect)"),
                ("650", 110, 59.5, "PP-1/7", "Welding receptacle WR-1, NEMA 6-50R, 48 in AFF")]

DEDICATED_VA = {"Microwave": 1500, "Refrigerator": 800, "Copier": 1500, "IT rack (existing, reconnect)": 500}


@dataclass
class Equip:
    tag: str
    desc: str
    x: float
    y: float
    hp: float = 0
    phase: int = 3
    volts: float = 208
    fla: float = 0          # running current used for the load calc
    mca: float = 0
    mocp: float = 0
    kw: float = 0
    kind: str = "M"         # M motor, HVAC, WH heater, WELD, EV, MISC
    disconnect: str = ""
    panel: str = ""
    continuous: bool = False


EQUIP = [
    Equip("L-1", "Vehicle lift, bay 1, 3 hp", 9, 30, hp=3, fla=FLA_208_3PH[3], disconnect="30 A 3P NF, on post above 18 in"),
    Equip("L-2", "Vehicle lift, bay 2, 3 hp", 39, 30, hp=3, fla=FLA_208_3PH[3], disconnect="30 A 3P NF, on post above 18 in"),
    Equip("AC-1", "Air compressor, 10 hp, tank-mounted", 4, 55, hp=10, fla=FLA_208_3PH[10], disconnect="60 A 3P NF, 60 in AFF"),
    Equip("EF-1", "Garage exhaust fan, 1 hp", 40, 59.6, hp=1, fla=FLA_208_3PH[1], disconnect="30 A 3P NF at fan"),
    Equip("EF-2", "Garage exhaust fan, 1 hp", 80, 59.6, hp=1, fla=FLA_208_3PH[1], disconnect="30 A 3P NF at fan"),
] + [
    Equip(f"OHD-{i + 1}", f"Overhead door operator, bay {i + 1}, 3/4 hp", (a + b) / 2, 3, hp=0.75,
          fla=FLA_208_3PH[0.75], disconnect="30 A 3P NF at operator")
    for i, (a, b) in enumerate(OH_DOORS)
] + [
    Equip(f"UH-{i + 1}", "Gas unit heater, 120 V blower 1/6 hp", x, y, hp=1 / 6, phase=1, volts=120,
          fla=FLA_115_1PH[1 / 6], disconnect="Toggle motor switch at heater")
    for i, (x, y) in enumerate([(15, 48), (45, 48), (75, 48), (105, 48), (30, 12), (90, 12)])
] + [
    Equip("RTU-1", "Rooftop unit, gas heat / DX cooling", 140, 45, phase=3, mca=38, mocp=50, kind="HVAC",
          disconnect="60 A 3P NF, NEMA 3R, at unit (440.14)"),
    Equip("EWH-1", "Electric water heater, 4.5 kW", 122.5, 35, phase=1, kw=4.5, kind="WH", continuous=True,
          disconnect="30 A 2P NF at heater"),
    Equip("WR-1", "Welding receptacle, 50 A, NEMA 6-50R (welder: I1 50 A, 20 % duty)", 110, 59.5, phase=1,
          kind="WELD", disconnect="Breaker, lockable"),
] + [
    Equip(n, "Level 2 EV charger on pedestal, 32 A", x, y, phase=1, kind="EV", continuous=True,
          disconnect="Breaker, lockable (625.43)")
    for n, (x, y) in EV_POS.items() if n not in ("EV-5", "EV-6")
]
EQUIP_ALT = [Equip(n, "Level 2 EV charger on pedestal, 32 A (ADD ALTERNATE 1)", x, y, phase=1, kind="EV",
                   continuous=True, disconnect="Breaker, lockable (625.43)")
             for n, (x, y) in EV_POS.items() if n in ("EV-5", "EV-6")]
EQ = {e.tag: e for e in EQUIP + EQUIP_ALT}

EV_AMPS = 32.0
EV_NAMEPLATE_VA = EV_AMPS * V_LL          # 6,656 VA
EV_CALC_VA = max(7200.0, EV_NAMEPLATE_VA)  # 220.57
WELD_I1, WELD_MULT = 50.0, 0.45            # Table 630.11(A), 20 % duty, non-motor-generator


def equip_va(e):
    if e.kind == "M":
        return e.fla * (SQ3 * V_LL if e.phase == 3 else e.volts)
    if e.kind == "HVAC":
        return e.mca * SQ3 * V_LL
    if e.kind == "WH":
        return e.kw * 1000
    if e.kind == "WELD":
        return WELD_I1 * WELD_MULT * V_LL
    if e.kind == "EV":
        return EV_CALC_VA
    return 0.0


# --------------------------------------------------------------------------
# Circuits and panels
# --------------------------------------------------------------------------
@dataclass
class Circuit:
    panel: str
    num: int
    poles: int
    desc: str
    va: float                 # calculated load (VA)
    kind: str                 # LTG, REC, DED, M, HVAC, WH, WELD, EV, MISC, SPARE, SPACE
    ocpd: int = 20
    wire: str = "12"
    egc: str = "12"
    length: float = 0.0       # one-way length, ft
    vd_pct: float = 0.0
    base_wire: str = ""
    note: str = ""
    loads: list = field(default_factory=list)
    gfci: bool = False
    continuous: bool = False
    amps: float = 0.0
    conduit: str = ""

    @property
    def phases(self):
        return phase_letters(self.num, self.poles)

    @property
    def label(self):
        """Circuit designation shown on the drawings: panel-circuit, or the switchboard for MSB branches."""
        return self.panel if self.panel == "MSB" else f"{self.panel}-{self.num}"


def phase_of(n):
    return "ABC"[((n + 1) // 2 - 1) % 3]


def phase_letters(n, poles):
    return [phase_of(n + 2 * k) for k in range(poles)]


def dist(p, q, vertical=20.0):
    return abs(p[0] - q[0]) + abs(p[1] - q[1]) + vertical


PANELS = {
    "LP-1": dict(desc="Lighting and office power", bus=225, spaces=42, loc="102 ELECTRICAL", mount="Surface"),
    "PP-1": dict(desc="Garage power", bus=225, spaces=42, loc="102 ELECTRICAL", mount="Surface"),
    "EVP-1": dict(desc="Fleet EV charging", bus=225, spaces=24, loc="102 ELECTRICAL", mount="Surface"),
}


def build_circuits():
    C = []
    lums_by_ckt = {}
    for l in LUMS:
        lums_by_ckt.setdefault(l[4], []).append(l)
    rec_by_ckt = {}
    for r in RECEPTACLES:
        rec_by_ckt.setdefault(r[3], []).append(r)

    def far(points, panel):
        return max(dist(PANEL_POS[panel], (p[1], p[2])) for p in points)

    # ---- LP-1 lighting ----
    names = {1: "Lighting, garage bay 1 + exit", 3: "Lighting, garage bay 2", 5: "Lighting, garage bay 3",
             7: "Lighting, garage bay 4 + exit", 9: "Lighting, crew, supervisor, records",
             11: "Lighting, corridor, toilets, elec, mech, exits, EM"}
    for n, d in names.items():
        ls = lums_by_ckt[f"LP-1/{n}"]
        va = sum(FIXTURES[l[0]].watts for l in ls)
        C.append(Circuit("LP-1", n, 1, d, va, "LTG", 20, "12", "12", far(ls, "LP-1"), continuous=True,
                         loads=ls))
    # ---- LP-1 receptacles ----
    rec_desc = {2: "Receptacles, crew room", 4: "Receptacles, crew counter (GFCI)", 6: "Microwave, crew room",
                8: "Refrigerator, crew room", 10: "Receptacles, supervisor (incl. workstation)",
                12: "Receptacles, records (incl. workstations)", 13: "Receptacles, corridor, men's (GFCI)",
                14: "Copier, records", 15: "Receptacles, women's (GFCI), elec, mech",
                16: "IT rack (existing, reconnect)", 17: "Receptacles, exterior and roof (GFCI, WP)"}
    for n, d in rec_desc.items():
        rs = rec_by_ckt[f"LP-1/{n}"]
        va = sum(DEDICATED_VA.get(r[4], 180) if r[0] == "DED" else 180 for r in rs)
        kind = "DED" if all(r[0] == "DED" for r in rs) else "REC"
        gf = any(r[0] in ("GFI", "WP") for r in rs) or n in (4, 6, 8)   # 210.8(B) break room
        C.append(Circuit("LP-1", n, 1, d, va, kind, 20, "12", "12", far(rs, "LP-1"), gfci=gf,
                         continuous=(n == 16), loads=rs))
    C.append(Circuit("LP-1", 18, 1, "Lighting control panel LCP-1", 100, "MISC", 20, "12", "12", 8, continuous=True))
    C.append(Circuit("LP-1", 19, 1, "Fire alarm control panel (existing, reconnect; red, lockable 760.41)", 300,
                     "MISC", 20, "12", "12", 25, continuous=True))
    C.append(Circuit("LP-1", 20, 1, "Exterior wall packs (existing to remain, reconnect)", 600, "LTG", 20, "12",
                     "12", 120, continuous=True))
    e = EQ["EWH-1"]
    C.append(Circuit("LP-1", 22, 2, "EWH-1 water heater 4.5 kW (422.13, 125 %)", equip_va(e), "WH",
                     std_ocpd_at_least(1.25 * e.kw * 1000 / V_LL), "10", "10",
                     dist(PANEL_POS["LP-1"], (e.x, e.y)), continuous=True, loads=[e]))
    # ---- PP-1 ----
    def motor_ckt(panel, n, tag, ocpd):
        e = EQ[tag]
        w = wire_for_ampacity(1.25 * e.fla)       # 430.22
        return Circuit(panel, n, 3, f"{tag} {e.desc}", equip_va(e), "M", ocpd, w, egc_for(ocpd),
                       dist(PANEL_POS[panel], (e.x, e.y)), loads=[e],
                       note=motor_ocpd_basis(e, ocpd))
    C.append(motor_ckt("PP-1", 1, "AC-1", 60))
    C.append(motor_ckt("PP-1", 2, "L-1", 20))
    C.append(motor_ckt("PP-1", 8, "L-2", 20))
    e = EQ["WR-1"]
    C.append(Circuit("PP-1", 7, 2, "WR-1 welding receptacle NEMA 6-50R (GFCI per 210.8(B))", equip_va(e), "WELD",
                     50, "6", egc_for(50), dist(PANEL_POS["PP-1"], (e.x, e.y)), gfci=True, loads=[e],
                     note="630.11(A): I1 50 A x 0.45 = 22.5 A; conductors sized to the 50 A receptacle"))
    C.append(motor_ckt("PP-1", 13, "EF-1", 15))
    C.append(motor_ckt("PP-1", 19, "EF-2", 15))
    C.append(motor_ckt("PP-1", 25, "OHD-1", 15))
    C.append(motor_ckt("PP-1", 31, "OHD-2", 15))
    C.append(motor_ckt("PP-1", 26, "OHD-3", 15))
    C.append(motor_ckt("PP-1", 32, "OHD-4", 15))
    for n, d in {14: "Receptacles, garage north and west (GFCI)", 16: "Receptacles, garage north and east (GFCI)",
                 18: "Receptacles, garage south and east (GFCI)", 20: "Cord reels, bays 1-2 (GFCI)",
                 22: "Cord reels, bays 3-4 (GFCI)"}.items():
        rs = rec_by_ckt[f"PP-1/{n}"]
        C.append(Circuit("PP-1", n, 1, d, 180 * len(rs), "REC", 20, "12", "12", far(rs, "PP-1"), gfci=True,
                         loads=rs))
    for n, tags in {24: ("UH-1", "UH-2"), 37: ("UH-3", "UH-4"), 38: ("UH-5", "UH-6")}.items():
        es = [EQ[t] for t in tags]
        C.append(Circuit("PP-1", n, 1, f"Unit heater blowers {tags[0]}, {tags[1]}", sum(equip_va(e) for e in es),
                         "M", 20, "12", "12", max(dist(PANEL_POS["PP-1"], (e.x, e.y)) for e in es), loads=es,
                         note="430.53(A): two 1/6 hp blowers, 4.4 A each (T430.248), on a 120 V circuit at 20 A"))
    # ---- MSB: RTU-1 on its own switchboard breaker (spec starting layout) ----
    e = EQ["RTU-1"]
    C.append(Circuit("MSB", 0, 3, "RTU-1 rooftop unit (MCA 38 A, MOCP 50 A)", equip_va(e), "HVAC", int(e.mocp),
                     wire_for_ampacity(e.mca), egc_for(int(e.mocp)), dist(PANEL_POS["MSB"], (e.x, e.y), 25), loads=[e],
                     note="440.33 MCA, 440.22 MOCP; disconnect within sight of the unit (440.14)"))
    # ---- EVP-1 ----
    for i, name in enumerate(["EV-1", "EV-2", "EV-3", "EV-4", "EV-5", "EV-6"]):
        e = EQ[name]
        alt = name in ("EV-5", "EV-6")
        ocpd = std_ocpd_at_least(1.25 * EV_AMPS)     # 625.42
        C.append(Circuit("EVP-1", 1 + 2 * i if i < 3 else 2 + 2 * (i - 3), 2,
                         f"{name} Level 2 EV charger, 32 A" + (" (ADD ALT 1)" if alt else ""),
                         EV_CALC_VA, "EV", ocpd, wire_for_ampacity(ocpd), egc_for(ocpd), ev_route_len(name),
                         continuous=True, loads=[e], note="220.57: max(7,200 VA, 6,656 VA nameplate)"))
    return C


def fix_numbering(C):
    """EVP-1: use positions 1,3,5 (left) then 2,4,6 (right) as 2-pole slots: 1-3? Keep 2-pole slots
    non-overlapping: left column 1/3, 5/7, 9/11; right column 2/4, 6/8, 10/12."""
    ev = [c for c in C if c.panel == "EVP-1"]
    slots = [1, 5, 9, 2, 6, 10]
    for c, s in zip(ev, slots):
        c.num = s
    return C


def motor_ocpd_basis(e, ocpd):
    """Code basis for a motor branch-circuit breaker: 430.52 (250 % of FLA for an inverse-time breaker),
    or 430.53(A) for motors of 1 hp or less with FLA of 6 A or less on a 15 A circuit (20 A at 120 V)."""
    pct = ocpd / e.fla * 100
    if pct <= 250:
        return f"FLA {e.fla} A; {ocpd} A breaker = {pct:.0f} % of FLA, within 250 % (430.52(C)(1))"
    small = e.hp <= 1 and e.fla <= 6 and ocpd <= (20 if e.volts == 120 else 15)
    assert small, f"{e.tag}: breaker {ocpd} A is {pct:.0f} % of FLA and 430.53(A) does not apply"
    return (f"FLA {e.fla} A; motor of 1 hp or less with FLA of 6 A or less on a {ocpd} A circuit "
            f"(430.53(A)); overload protection per 430.32")


def size_branch(c, limit=3.0):
    """Ampacity, then voltage drop <= limit %, then 250.122(B) EGC increase."""
    if c.kind in ("SPARE", "SPACE"):
        return c
    single = c.poles in (1, 2)
    v = V_LN if c.poles == 1 else V_LL
    if c.poles == 3:
        amps = c.va / (SQ3 * V_LL)
    else:
        amps = c.va / v
    if c.kind == "EV":
        amps = EV_AMPS
    if c.kind == "HVAC":
        amps = c.loads[0].mca / 1.25 if c.loads else amps
    if c.kind == "M" and c.poles == 3:
        amps = c.loads[0].fla
    c.amps = amps
    c.base_wire = c.wire
    pf = 1.0 if c.kind in ("LTG", "EV", "WH", "REC", "DED", "MISC") else 0.85
    sinv = sqrt(1 - pf * pf)
    k = 2.0 if single else SQ3

    def vd(w):
        z = R_AC[w] * pf + X_STEEL[w] * sinv
        return k * amps * c.length * z / 1000 / v * 100
    w = c.wire
    while vd(w) > limit:
        w = next_size(w)
    c.wire = w
    c.vd_pct = vd(w)
    egc0 = c.egc
    c.egc, _ = egc_increased(egc0, c.base_wire, w)
    # design standard: #12 minimum for phase conductors, so the EGC is never smaller than #12 either
    # (a #14 EGC beside #12 phase conductors would invite the 250.122(B) question)
    if SIZES.index(c.egc) < SIZES.index("12"):
        c.egc = "12"
    ncc = c.poles + (1 if c.poles == 1 else 0)
    c.conduit, _ = conduit_for({c.wire: ncc, c.egc: 1})
    return c


# --------------------------------------------------------------------------
# Panel loads and feeders
# --------------------------------------------------------------------------
CONT_KINDS = {"LTG", "WH", "EV"}


def panel_summary(C, panel, include_alt=True):
    cs = [c for c in C if c.panel == panel and (include_alt or "ADD ALT" not in c.desc)]
    ph = {"A": 0.0, "B": 0.0, "C": 0.0}
    for c in cs:
        for p in c.phases:
            ph[p] += c.va / c.poles
    conn = sum(c.va for c in cs)
    cont = sum(c.va for c in cs if c.continuous or c.kind in CONT_KINDS)
    rec = sum(c.va for c in cs if c.kind == "REC")
    motors = [c for c in cs if c.kind == "M"]
    largest = max([max(equip_va(e) for e in c.loads) for c in motors], default=0.0)
    noncont = conn - cont - rec
    demand = 1.25 * cont + rec + noncont + 0.25 * largest
    return dict(circuits=cs, phase_va=ph, connected=conn, continuous=cont, receptacles=rec,
                largest_motor=largest, demand=demand, amps=demand / (SQ3 * V_LL),
                max_phase_amps=max(ph.values()) / V_LN)


def size_feeder(demand_amps, length, n_sets=1, limit=2.0, va=None, min_ocpd=None):
    ocpd = std_ocpd_at_least(max(demand_amps, min_ocpd or 0))
    w = wire_for_ampacity(ocpd / n_sets, minimum="8")
    base = w
    pf, sinv = 0.85, sqrt(1 - 0.85 ** 2)

    def vd(s):
        return SQ3 * demand_amps * length * (R_AC[s] * pf + X_STEEL[s] * sinv) / n_sets / 1000 / V_LL * 100
    while vd(w) > limit:
        w = next_size(w)
    egc0 = egc_for(ocpd)
    egc, _ = egc_increased(egc0, base, w)
    cond, _ = conduit_for({w: 4, egc: 1})
    return dict(ocpd=ocpd, wire=w, base=base, egc=egc, vd=vd(w), length=length, conduit=cond,
                ampacity=AMP75[w] * n_sets)


FEEDER_LEN = {"LP-1": 15.0, "PP-1": 15.0, "EVP-1": 12.0}


# --------------------------------------------------------------------------
# Service load (NEC 220, standard method) and 220.87 cross-check
# --------------------------------------------------------------------------
PEAK_KW_12MO = 62.0
PF_ASSUMED = 0.90


def service_calc(C, include_alt=False):
    """Returns the line items of the service load calculation."""
    items = []
    lt_actual = sum(FIXTURES[l[0]].watts for l in LUMS)
    lt_table = UNIT_LOAD_AUTOMOTIVE * 9600
    lt = max(lt_actual, lt_table)
    items.append(("General lighting, T220.12 automotive facility 1.5 VA/ft2 x 9,600 ft2 "
                   f"(connected LED {lt_actual:,.0f} W is lower), continuous x 1.25", lt, 1.25 * lt))
    ext = [c for c in C if c.desc.startswith("Exterior wall packs")][0].va
    items.append(("Exterior wall packs (existing), continuous x 1.25", ext, 1.25 * ext))
    nrec = sum(1 for r in RECEPTACLES if r[0] in ("DUP", "GFI", "WP", "CR"))
    rec = 180 * nrec
    rec_d = min(rec, 10000) + 0.5 * max(0, rec - 10000)
    items.append((f"Receptacles, {nrec} x 180 VA (220.14(I)), 220.44 first 10 kVA at 100 %", rec, rec_d))
    ded = sum(DEDICATED_VA.values())
    items.append(("Dedicated outlets (microwave, refrigerator, copier, IT rack) at nameplate", ded,
                  ded + 0.25 * DEDICATED_VA["IT rack (existing, reconnect)"]))
    misc = 100 + 300
    items.append(("LCP-1 and FACP (continuous x 1.25)", misc, 1.25 * misc))
    mot = [e for e in EQUIP if e.kind == "M"]
    mva = sum(equip_va(e) for e in mot)
    big = max(equip_va(e) for e in mot)
    items.append(("Motors: 2 lifts, compressor, 2 exhaust fans, 4 door operators, 6 heater blowers "
                  "(T430.250 / T430.248)", mva, mva))
    items.append(("25 % of the largest motor, AC-1 10 hp (430.24)", 0.0, 0.25 * big))
    e = EQ["RTU-1"]
    items.append(("RTU-1 at MCA x 208 V x 1.732 (conservative)", equip_va(e), equip_va(e)))
    e = EQ["EWH-1"]
    items.append(("EWH-1 water heater 4.5 kW, continuous x 1.25 (422.13)", equip_va(e), 1.25 * equip_va(e)))
    e = EQ["WR-1"]
    items.append(("Welder on WR-1: 50 A x 0.45 (T630.11(A), 20 % duty) x 208 V", equip_va(e), equip_va(e)))
    nev = 6 if include_alt else 4
    items.append((f"EV chargers, {nev} x 7,200 VA (220.57), continuous x 1.25 (625.42)", nev * EV_CALC_VA,
                  1.25 * nev * EV_CALC_VA))
    tot = sum(i[2] for i in items)
    return items, tot, tot / (SQ3 * V_LL)


def existing_check(include_alt=False):
    kva = PEAK_KW_12MO / PF_ASSUMED
    base = 1.25 * kva
    nev = 6 if include_alt else 4
    new = 1.25 * nev * EV_CALC_VA / 1000
    tot = base + new
    return dict(peak_kw=PEAK_KW_12MO, pf=PF_ASSUMED, kva=kva, base=base, new=new, total=tot,
                amps=tot * 1000 / (SQ3 * V_LL))


SERVICE = dict(rating=400, sets=2, wire="3/0", conduit="2-1/2 in. PVC Sch 80", neutral="3/0",
               gec="2", mbj="2", gec_rod="6", gec_ufer="4")


# --------------------------------------------------------------------------
# Fault current, point-to-point (Bussmann)
# --------------------------------------------------------------------------
XFMR_KVA, XFMR_Z = 225.0, 2.5


def fault_study(feeders):
    fla = XFMR_KVA * 1000 / (SQ3 * V_LL)
    i_x = fla * 100 / (XFMR_Z * 0.9)              # worst case, Z x 0.9 (UL 1561 tolerance)
    mot_fla = sum(e.fla for e in EQUIP if e.kind == "M" and e.phase == 3) + EQ["RTU-1"].mca / 1.25
    i_m = 4 * mot_fla
    pts = [dict(point="Transformer secondary", L=0, wire="", n=0, C=0, f=0, M=1, isc=i_x, total=i_x + i_m)]
    f = SQ3 * SERVICE_LEN * i_x / (C_NONMAG[SERVICE["wire"]] * SERVICE["sets"] * V_LL)
    m = 1 / (1 + f)
    i_msb = i_x * m
    pts.append(dict(point="MSB", L=SERVICE_LEN, wire=f"2 x {SERVICE['wire']} Cu, PVC", n=2,
                    C=C_NONMAG[SERVICE["wire"]], f=f, M=m, isc=i_msb, total=i_msb + i_m))
    for p in ("LP-1", "PP-1", "EVP-1"):
        fd = feeders[p]
        f = SQ3 * fd["length"] * i_msb / (C_STEEL[fd["wire"]] * 1 * V_LL)
        m = 1 / (1 + f)
        pts.append(dict(point=p, L=fd["length"], wire=f"{fd['wire']} Cu, EMT", n=1, C=C_STEEL[fd["wire"]],
                        f=f, M=m, isc=i_msb * m, total=i_msb * m + i_m))
    return dict(xfmr_fla=fla, i_xfmr=i_x, motor_fla=mot_fla, i_motor=i_m, points=pts)


RATINGS = {"MSB": 42000, "LP-1": 22000, "PP-1": 22000, "EVP-1": 22000}


# --------------------------------------------------------------------------
# Existing conditions (for ED-101 and the energy memo)
# --------------------------------------------------------------------------
EXISTING_LIGHTS = [  # tag, description, input watts, count, area
    ("E1", "400 W metal-halide high-bay (458 W input with ballast)", 458, 21, "100"),
    ("E2", "2x4 3-lamp T8 troffer, 32 W lamps", 86, 14, "106-108"),
    ("E3", "2x2 2-lamp T8 U-tube troffer", 60, 11, "101,104,105"),
    ("E4", "4 ft 2-lamp T8 strip", 59, 5, "102,103"),
    ("E5", "Exit sign, compact fluorescent", 10, 3, ""),
]
EXISTING_LIGHT_POS = {
    "E1": [(10 + 16.7 * i, y) for i in range(7) for y in (12, 30, 48)],
    "E2": [(125, 5), (135, 5), (125, 13), (135, 13), (125, 21), (135, 21), (143, 16.5), (157, 16.5),
           (143, 22.5), (157, 22.5), (145, 3.5), (155, 3.5), (145, 8), (155, 8)],
    "E3": [(125, 29), (140, 29), (155, 29), (136, 40), (142, 40), (136, 55.5), (142, 55.5), (150, 40),
           (156, 40), (150, 55.5), (156, 55.5)],
    "E4": [(124, 50), (124, 55.5), (125, 38), (125, 42.5), (130, 43)],
    "E5": [(0.8, 51.5), (119.2, 29.0), (159.2, 29.0)],
}
HOURS = {"garage": 3120, "office": 2600}           # 12 h x 260 d ; 10 h x 260 d (assumed)
CONTROL_FACTOR = {"garage": 0.70, "office": 0.80}  # occupancy + daylight savings (assumed)
RATE_KWH = 0.16                                    # $/kWh, assumed NYS commercial blended
RATE_KW_MONTH = 12.0                               # $/kW-month demand (assumed)


def energy_memo(lighting_cost):
    """Existing versus new lighting: connected kW, annual kWh and simple payback.
    Exit signs and emergency units burn 8,760 h; other luminaires follow the area hours,
    and new luminaires are reduced by the control factor (occupancy and daylight)."""
    ex_x = sum(w * n for t, _, w, n, a in EXISTING_LIGHTS if t == "E5") / 1000
    ex_g = sum(w * n for t, _, w, n, a in EXISTING_LIGHTS if a == "100") / 1000
    ex_o = sum(w * n for t, _, w, n, a in EXISTING_LIGHTS if a not in ("100", "")) / 1000
    new_g = sum(FIXTURES[l[0]].watts for l in LUMS if l[3] == "100") / 1000
    new_o = sum(FIXTURES[l[0]].watts for l in LUMS if l[3] not in ("100", "")) / 1000
    new_x = sum(FIXTURES[l[0]].watts for l in LUMS if l[3] == "") / 1000
    h24 = 8760
    kwh_ex = ex_g * HOURS["garage"] + ex_o * HOURS["office"] + ex_x * h24
    kwh_new = (new_g * HOURS["garage"] * CONTROL_FACTOR["garage"]
               + new_o * HOURS["office"] * CONTROL_FACTOR["office"] + new_x * h24)
    kw_ex, kw_new = ex_g + ex_o + ex_x, new_g + new_o + new_x
    d_kw = kw_ex - kw_new
    energy_dollars = (kwh_ex - kwh_new) * RATE_KWH
    demand_dollars = d_kw * RATE_KW_MONTH * 12
    save = energy_dollars + demand_dollars
    return dict(ex_g=ex_g, ex_o=ex_o, ex_x=ex_x, new_g=new_g, new_o=new_o, new_x=new_x, kw_ex=kw_ex,
                kw_new=kw_new, kwh_ex=kwh_ex, kwh_new=kwh_new, d_kw=d_kw, energy_dollars=energy_dollars,
                demand_dollars=demand_dollars, dollars=save, cost=lighting_cost, payback=lighting_cost / save)


# --------------------------------------------------------------------------
def run():
    C = fix_numbering(build_circuits())
    for c in C:
        size_branch(c)
    feeders, summaries = {}, {}
    for p in PANELS:
        s = panel_summary(C, p)
        summaries[p] = s
        if p == "EVP-1":   # already sized for the add alternate (6 chargers)
            a = max(s["amps"], 1.25 * s["max_phase_amps"])
            spare = a
        else:            # heavier of balanced demand and heaviest connected phase, plus 20 % spare
            a = max(s["amps"], s["max_phase_amps"])
            spare = 1.2 * a
        feeders[p] = size_feeder(a, FEEDER_LEN[p], va=s["demand"], min_ocpd=spare)
        feeders[p]["demand_amps"] = a
    svc = service_calc(C, False)
    svc_alt = service_calc(C, True)
    ex = existing_check(False)
    ex_alt = existing_check(True)
    fs = fault_study(feeders)
    light, lw, lpa = lighting_calcs()
    return dict(circuits=C, feeders=feeders, panels=summaries, service=svc, service_alt=svc_alt,
                existing=ex, existing_alt=ex_alt, fault=fs, lighting=light, light_w=lw, lpa_w=lpa)


if __name__ == "__main__":
    R = run()
    for c in sorted(R["circuits"], key=lambda c: (c.panel, c.num)):
        print(f"{c.panel:5}{c.num:>3} {c.poles}P {c.ocpd:>3}A {c.base_wire:>4}->{c.wire:>4} EGC {c.egc:>3} "
              f"L={c.length:6.1f} I={c.amps:5.1f} VD={c.vd_pct:4.2f}% {c.conduit:>5} {c.va:8.0f} {c.desc[:50]}")
    for p, s in R["panels"].items():
        f = R["feeders"][p]
        print(p, {k: round(v) for k, v in s["phase_va"].items()}, f"conn {s['connected']:.0f} demand {s['demand']:.0f}"
              f" {s['amps']:.1f} A maxph {s['max_phase_amps']:.1f} -> feeder {f}")
    items, tot, a = R["service"]
    for i in items:
        print(f"  {i[1]:9.0f} {i[2]:9.0f}  {i[0]}")
    print(f"service {tot:.0f} VA {a:.1f} A; with alt {R['service_alt'][1]:.0f} {R['service_alt'][2]:.1f} A")
    print("220.87", R["existing"], R["existing_alt"]["amps"])
    fs = R["fault"]
    print(f"xfmr FLA {fs['xfmr_fla']:.1f} Isc {fs['i_xfmr']:.0f} motor {fs['i_motor']:.0f}")
    for p in fs["points"]:
        print(f"  {p['point']:22} f={p['f']:.3f} M={p['M']:.3f} Isc={p['isc']:.0f} total={p['total']:.0f}")
    for r in R["lighting"]:
        print(f"  {r['num']} {r['name'][:22]:22} RCR {r['rcr']:.2f} {r['fixtures']} fc {r['fc']:.1f}/{r['target']} "
              f"W {r['watts']:.0f} LPD {r['lpd']:.2f}/{r['lpa_wsf']} em {r['em_fc']:.2f}")
    print(f"lighting {R['light_w']:.0f} W vs LPA {R['lpa_w']:.0f} W; {R['light_w'] / 9600:.3f} W/ft2")
