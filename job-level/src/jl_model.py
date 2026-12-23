"""Job-level design model: Electrical Rehabilitation and Fleet Charging, Project EM-2027-014
(fictional state vehicle maintenance facility near Albany, NY).

One model drives every milestone.  `model(stage)` returns the design as it stood at the
30, 60, 90 or 100 % submission.  The 60 % model deliberately carries the twelve conditions
that the mock 60 % review flags (see REVIEW in jl_review.py); the 90 % model carries the
fixes, and the 100 % model is the 90 % design with every comment closed.  `model(ADDENDUM)` is
the bid set as corrected by Addendum No. 1, the current design; the four milestones stay as they
were issued.

It reuses the code tables and the architectural geometry of the seven-sheet set
(../../src/design.py) so the two packages describe the same building.

Units: feet for geometry; VA, A, V for electrical; kA for fault current.
"""
from dataclasses import dataclass, field
from math import sqrt, ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
import design as D            # noqa: E402  (seven-sheet tables, rooms, luminaire grid, receptacles)
import arcflash as AF          # noqa: E402

SQ3, V_LL, V_LN = D.SQ3, D.V_LL, D.V_LN
STAGES = ("30", "60", "90", "100")          # the four milestone submissions
ADDENDUM = "A1"                             # Addendum No. 1 to the 100 % bid set
ISSUES = STAGES + (ADDENDUM,)               # everything issued, in order
STAGE_NAME = {"30": "30% SCHEMATIC DESIGN", "60": "60% DESIGN DEVELOPMENT",
              "90": "90% CONSTRUCTION DOCUMENTS", "100": "100% BID SET", ADDENDUM: "ADDENDUM NO. 1"}
STAGE_DATE = {"30": "2027-02-26", "60": "2027-04-30", "90": "2027-06-25", "100": "2027-08-27",
              ADDENDUM: "2027-09-03"}
CONTINGENCY = {"30": 0.20, "60": 0.15, "90": 0.10, "100": 0.05, ADDENDUM: 0.05}
PROJECT = dict(number="EM-2027-014", name="Electrical Rehabilitation and Fleet Charging",
               facility="State Vehicle Maintenance Facility", place="near Albany, New York",
               contract="Contract E (Electrical)", budget_e=1_500_000, budget_gc=400_000,
               construction="October 2027 to July 2028", midpoint="March 2028")

# Table 430.251(B), 208 V column (three-phase locked-rotor current); Table 430.251(A), 208 V (single-phase)
LRA_3PH_208 = {0.75: 27.6, 1: 33.0, 3: 71.0, 10: 179.0}
LRA_1PH_208 = {0.75: 45.8}
FLA_115_1PH = {0.25: 5.8}         # Table 430.248, 115 V column (used at 120 V)
FLA_208_1PH = {0.75: 7.6}         # Table 430.248, 208 V column

# NEC Chapter 9 Table 9, PVC conduit resistance (ohm/1000 ft), copper: used for underground runs
R_PVC = dict(zip(D.SIZES, [3.1, 2.0, 1.2, 0.78, 0.49, 0.31, 0.25, 0.19, 0.15, 0.12, 0.10, 0.077,
                           0.062, 0.052, 0.044, 0.038, 0.033, 0.027, 0.023]))
X_PVC = dict(zip(D.SIZES, [0.058, 0.054, 0.050, 0.052, 0.051, 0.048, 0.047, 0.045, 0.046,
                           0.044, 0.043, 0.042, 0.041, 0.041, 0.041, 0.040, 0.040, 0.039, 0.039]))
EGC_TABLE = D.EGC_TABLE + [(800, "1/0"), (1000, "2/0")]


def stage_n(stage):
    return 101 if stage == ADDENDUM else int(stage)


def fixed(stage):
    """True once the mock 60 % review comments are answered (90 % on)."""
    return stage_n(stage) >= 90


def corrected(stage):
    """True once the errors found in the bid set are corrected (Addendum No. 1 on)."""
    return stage_n(stage) > 100


def stem(stage):
    """File name stem of an issue: 30pct ... 100pct, addendum-01."""
    return "addendum-01" if stage == ADDENDUM else f"{stage}pct"


def label(stage):
    """Short name of an issue for running text: 90 %, Addendum No. 1."""
    return "Addendum No. 1" if stage == ADDENDUM else f"{stage} %"


def set_pdf(stage):
    """File name of the issue's drawing set in milestones/<stage>/."""
    return "Addendum-01_Drawings.pdf" if stage == ADDENDUM else f"{stage}pct_Electrical_Set.pdf"


PCB_BASE = 17                 # ballasts presumed to contain PCBs in the base bid (ED-101); the bid set priced 12


# --------------------------------------------------------------------------
# Site and building additions (feet, origin at the building's south-west corner)
# --------------------------------------------------------------------------
# Room 109 RADIO / IT is the north part of the former mechanical room, partitioned by the owner
# before this project (the seven-sheet floor plan predates it).
ROOM_109 = ("109", "RADIO / IT", 120, 40, 132, 46, 9.0, "Telecom/electrical", 30)
PARTITION_109 = (120, 40, 132, 40)          # new wall line (existing condition in this version)
DOOR_109 = (127, 40, 3, "h", 1, "RADIO / IT")
RACK_109 = (121.0, 44.6, 123.5, 45.8)       # 19 in. rack, UPS in the rack
CU1_INDOOR = (128.0, 45.5)                  # ductless wall cassette
ELEC_ROOM = (120.21, 46.21, 131.79, 59.67)  # interior faces of room 102

# New electrical room layout (plan footprints, ft)
EQUIP_ROOM = {
    "MSB": dict(xy=(121.5, 46.21, 129.0, 48.71), wall="S", h_in=90, desc="Main switchboard, 3 sections"),
    "ATS-S": dict(xy=(131.79 - 1.17, 49.2, 131.79, 51.2), wall="E", h_in=48, desc="Standby transfer switch"),
    "SP-1": dict(xy=(131.79 - 0.5, 51.4, 131.79, 53.07), wall="E", h_in=60, desc="Standby panel"),
    "LP-1": dict(xy=(131.79 - 0.5, 53.3, 131.79, 54.97), wall="E", h_in=72, desc="Lighting and office panel"),
    "PP-1": dict(xy=(131.79 - 0.5, 55.2, 131.79, 56.87), wall="E", h_in=72, desc="Garage power panel"),
    "EVP-1": dict(xy=(131.79 - 0.5, 57.1, 131.79, 58.77), wall="E", h_in=72, desc="EV charging panel"),
    "ATS-E": dict(xy=(120.21, 51.2, 120.21 + 1.0, 52.87), wall="W", h_in=40, desc="Emergency transfer switch"),
    "EP-1": dict(xy=(120.21, 53.1, 120.21 + 0.5, 54.77), wall="W", h_in=50, desc="Emergency panel"),
    "LCP-1": dict(xy=(120.21, 55.2, 120.21 + 0.4, 56.7), wall="W", h_in=36, desc="Lighting control panel"),
}
# Existing equipment as surveyed (removed in phases)
EXISTING_ROOM = {
    "SWBD (E)": dict(xy=(121.0, 57.67, 126.0, 59.67), where="102 north wall"),
    "PP-2 (E)": dict(xy=(127.0, 59.17, 128.7, 59.67), where="102 north wall"),
    "LP-1 (E)": dict(xy=(119.29, 41.0, 119.79, 42.7), where="garage, east wall"),
    "PP-1 (E)": dict(xy=(119.29, 34.5, 119.79, 36.9), where="garage, east wall"),
    "LP-2 (E)": dict(xy=(140.0, 31.33, 141.7, 31.79), where="corridor 101, north wall"),
    "MP-1 (E)": dict(xy=(131.29, 34.0, 131.79, 35.7), where="mechanical 103, east wall"),
}
MSB_DOOR = (120, 47.5, 3)                   # door in the west wall of 102 (hinge at y = 47.5)

XFMR = D.XFMR                               # utility pad-mount transformer (122, 70, 129, 77)
SERVICE_LEN = 35.0                          # transformer to MSB, under the slab in concrete (230.6(1))

FUEL = dict(canopy=(220, 10, 250, 50), island=(233, 16, 237, 44), disp={"D-1": (235, 22), "D-2": (235, 38)},
            ust={"UST-1": (254, 15, 266, 25), "UST-2": (254, 35, 266, 45)},
            stp={"STP-1": (260, 20), "STP-2": (260, 40)}, fip=(221.0, 12.0),
            estop_old=(140.5, 1.5), ess2=(160.7, 20.0))


def estop_xy(stage):
    """ESS-1: 15 ft from D-1 at 60 % (review comment 9); 45 ft at 90 %."""
    return (220.0, 22.0) if not fixed(stage) else (190.0, 22.0)


def dist2(p, q):
    return sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)


GEN_PAD = {"60": (104, 70, 116, 76), "90": (104, 70, 114, 75.5)}
# Temporary generator connection TGC-1 (700.3(F), Addendum No. 1): cabinet and manual switch MTS-1 on the outside
# of room 102's north wall, on the way of the GEN-1 feeder to ATS-E
TGC = (120.0, 60.8)

# EV: 16 stalls in the lot's north row; dual-port pedestals on the curb island at y = -40
PEDESTALS = {f"EVC-{i + 1}": (129.0 + 18 * i, -40.0) for i in range(8)}   # EVC-1..4 now, 5..8 Alt E-1
PED_BASE = [f"EVC-{i}" for i in range(1, 5)]
PED_ALT = [f"EVC-{i}" for i in range(5, 9)]
LOT = dict(rows=[(120, -58, 300, -40), (120, -100, 300, -82)], aisle=(120, -82, 300, -58), stall_w=9.0)
POLES = {f"P-{i + 1}": xy for i, xy in enumerate([(150, -35), (210, -35), (270, -35),
                                                   (150, -104), (210, -104), (270, -104)])}


def euh_xy(stage):
    """EUH-1: ceiling-hung in the switchboard's working space at 60 % (review comment 4); relocated to
    the clear zone between working spaces at 90 %, bottom 7 ft 6 in. AFF."""
    return ((125.5, 50.2), 6.0) if not fixed(stage) else ((126.2, 53.2), 7.5)


def door102(stage):
    """Door 102 swings into the room across the switchboard working space at 60 %; rehung to swing out
    with listed panic hardware at 90 % (110.26(C)(3): 800 A equipment within 25 ft of the door)."""
    return 1 if not fixed(stage) else -1


def ev_route_len(name):
    """EVP-1 up 10 ft, ceiling run south 58 ft to the crew room's south wall, down 12 ft, underground
    40 ft south to the curb island, along the curb to the pedestal, up 4 ft, 4 ft inside the pedestal."""
    x, _ = PEDESTALS[name]
    return 10 + 58 + 12 + 40 + abs(x - 133.0) + 4 + 4


FIP_ROUTE = ("SP-1 up 10 ft, ceiling run 7.5 ft north to the north wall, down 12 ft to 30 in. cover, "
             "underground 89.5 ft east along the building and drive, 52 ft south to the fuel island rack, "
             "up 4 ft to FIP-1, plus 6 ft in equipment")
FIP_LEN = 10 + 7.5 + 12 + 89.5 + 52 + 4 + 6


# --------------------------------------------------------------------------
# Equipment and loads
# --------------------------------------------------------------------------
@dataclass
class Load:
    tag: str
    desc: str
    kind: str                 # M motor, NL non-linear, R resistive/lighting, EV, HVAC, WH, WELD, MISC
    volts: float
    phase: int
    va: float                 # running VA used in the load and generator calcs
    hp: float = 0.0
    fla: float = 0.0
    lra: float = 0.0
    x: float = 0.0
    y: float = 0.0
    panel: str = ""
    note: str = ""

    @property
    def start_kva(self):
        if self.kind != "M":
            return self.va / 1000
        return self.lra * (SQ3 * V_LL if self.phase == 3 else self.volts) / 1000


def motor(tag, desc, hp, phase, volts, x=0.0, y=0.0, panel="", lra=None, note=""):
    if phase == 3:
        fla = D.FLA_208_3PH[hp]
        lr = lra or LRA_3PH_208[hp]
        va = fla * SQ3 * V_LL
    elif volts == 208:
        fla = FLA_208_1PH[hp]
        lr = lra or LRA_1PH_208[hp]
        va = fla * 208
    else:
        fla = FLA_115_1PH[hp]
        lr = lra or 6.0 * fla
        va = fla * 120
    return Load(tag, desc, "M", volts, phase, va, hp=hp, fla=fla, lra=lr, x=x, y=y, panel=panel, note=note)


UH_XY = [(15, 48), (45, 48), (75, 48), (105, 48), (30, 12), (90, 12)]
STANDBY = (
    [Load("UPS-1", "Radio and IT rack UPS, 3 kVA output, two 120 V inputs", "NL", 120, 1, 3600, x=122.2, y=45.2,
          panel="SP-1", note="Input 2 x 1,800 VA (3 kVA / 0.9 efficiency plus recharge), on two 20 A circuits")]
    + [Load("CU-1", "Ductless cooling unit, radio and IT room (existing), 208 V 1-phase, MCA 12 A, MOCP 15 A",
            "HVAC", 208, 1, 12 * 208, x=CU1_INDOOR[0], y=CU1_INDOOR[1], panel="SP-1",
            note="Inverter compressor: soft start, no locked-rotor step (manufacturer to confirm)")]
    + [Load("D-1", "Dispenser electronics", "NL", 120, 1, 500, x=235, y=22, panel="FIP-1"),
       Load("D-2", "Dispenser electronics", "NL", 120, 1, 500, x=235, y=38, panel="FIP-1"),
       Load("FMS-1", "Fuel management terminal at the island", "NL", 120, 1, 300, x=233.5, y=30, panel="FIP-1"),
       Load("CL-1", "Canopy LED lighting, 4 x 90 W", "R", 120, 1, 360, x=235, y=30, panel="FIP-1")]
    + [motor("STP-1", "Submersible turbine pump, UST-1, 3/4 hp, 208 V 1-phase", 0.75, 1, 208, 260, 20, "FIP-1"),
       motor("STP-2", "Submersible turbine pump, UST-2, 3/4 hp, 208 V 1-phase", 0.75, 1, 208, 260, 40, "FIP-1")]
    + [motor(f"OHD-{i + 1}", f"Overhead door operator, bay {i + 1}, 3/4 hp", 0.75, 3, 208,
             (a + b) / 2, 3, "SP-1") for i, (a, b) in enumerate(D.OH_DOORS)]
    + [motor(f"UH-{i + 1}", "Gas unit heater blower, 1/4 hp, 120 V", 0.25, 1, 120, x, y, "SP-1",
             note="LRA taken as 6 x FLC (Table 430.251(A) starts at 1/2 hp)") for i, (x, y) in enumerate(UH_XY)]
    + [motor("EF-1", "Garage exhaust fan, 1 hp (511.3 ventilation)", 1, 3, 208, 40, 59.6, "SP-1"),
       motor("EF-2", "Garage exhaust fan, 1 hp (511.3 ventilation)", 1, 3, 208, 80, 59.6, "SP-1")]
    + [Load("BC-1", "GEN-1 battery charger, 10 A at 12 V", "NL", 120, 1, 240, panel="SP-1"),
       Load("BH-1", "GEN-1 engine block heater, 1.5 kW", "R", 120, 1, 1500, panel="SP-1",
            note="Thermostat plus a generator-running contact open it: not on the generator while it runs")]
)
EMERGENCY_VA = dict(egress=1450.0, exits=30.0, ext=60.0, facp=360.0)   # refined from the lighting layout
SL = {l.tag: l for l in STANDBY}


def standby_running_kva(include_heater=False):
    return sum(l.va for l in STANDBY if include_heater or l.tag != "BH-1") / 1000


# --------------------------------------------------------------------------
# Circuits and panels
# --------------------------------------------------------------------------
@dataclass
class Ckt:
    panel: str
    num: int
    poles: int
    desc: str
    va: float
    kind: str                 # LTG, REC, DED, M, HVAC, WH, WELD, EV, NL, MISC, FDR, SPARE, SPACE
    ocpd: int = 20
    ocpd_type: str = "CB"     # CB, CB-GFCI, CB-SWD, FUSE-CF, FUSE-J
    wire: str = "12"
    egc: str = "12"
    length: float = 0.0
    route: str = "EMT"        # EMT or PVC (underground)
    continuous: bool = False
    gfci: bool = False
    amps: float = 0.0
    vd_pct: float = 0.0
    base_wire: str = ""
    conduit: str = ""
    note: str = ""
    loads: list = field(default_factory=list)

    @property
    def phases(self):
        return [D.phase_of(self.num + 2 * k) for k in range(self.poles)]

    @property
    def label(self):
        return f"{self.panel}-{self.num}"


def std_ocpd(a):
    return D.std_ocpd_at_least(a)


def egc_for(ocpd):
    return next(s for r, s in EGC_TABLE if ocpd <= r)


def vd_percent(amps, length, wire, poles, route="EMT", pf=0.9, sets=1):
    r = (R_PVC if route == "PVC" else D.R_AC)[wire]
    x = (X_PVC if route == "PVC" else D.X_STEEL)[wire]
    z = r * pf + x * sqrt(1 - pf * pf)
    if poles == 3:
        v = SQ3 * amps * length * z / 1000 / sets
        return v / V_LL * 100
    if poles == 2:                     # 208 V single-phase
        return 2 * amps * length * z / 1000 / sets / V_LL * 100
    return 2 * amps * length * z / 1000 / sets / V_LN * 100


def size_ckt(c, limit, stage, egc_rule=True):
    """Ampacity first; then upsize for voltage drop; then 250.122(B) EGC increase (when egc_rule)."""
    if c.kind in ("SPARE", "SPACE"):
        return c
    if not c.amps:
        c.amps = c.va / (SQ3 * V_LL) if c.poles == 3 else c.va / (V_LL if c.poles == 2 else V_LN)
    c.base_wire = c.wire
    pf = 1.0 if c.kind in ("LTG", "EV", "WH", "REC", "DED", "R") else 0.85
    w = c.wire
    while vd_percent(c.amps, c.length, w, c.poles, c.route, pf) > limit:
        w = D.next_size(w)
    c.wire = w
    c.vd_pct = vd_percent(c.amps, c.length, w, c.poles, c.route, pf)
    if egc_rule:
        c.egc, _ = D.egc_increased(c.egc, c.base_wire, c.wire)
    if D.SIZES.index(c.egc) < D.SIZES.index("12"):
        c.egc = "12"
    ncc = c.poles + (1 if c.poles == 1 else 0)
    table = D.PVC40 if c.route == "PVC" else D.EMT40
    c.conduit, _ = D.conduit_for({c.wire: ncc, c.egc: 1}, table)
    return c



# --------------------------------------------------------------------------
# Lighting, receptacle and control layouts (drive the plans, schedules and take-off)
# --------------------------------------------------------------------------
GARAGE_EGRESS = {(22.5, 30), (52.5, 30), (82.5, 30), (112.5, 30), (7.5, 50), (112.5, 50)}
FIXTURE_TYPES = {
    "A": dict(desc="LED high-bay, wide, 4000 K, 0-10 V, networked sensor (LLLC), IP65", w=185, lm=26000,
              mount="Pendant 18 ft AFF", n_exp=1.5),
    "AE": dict(desc="Type A on EP-1 via UL 924 load control relay (egress path)", w=185, lm=26000,
               mount="Pendant 18 ft AFF", n_exp=1.5),
    "B": dict(desc="LED 2x4 troffer, 4000 K, 0-10 V, networked", w=38, lm=5000, mount="Recessed", n_exp=1.0),
    "C": dict(desc="LED 4 ft enclosed and gasketed strip, 4000 K", w=32, lm=4400, mount="Surface 8 ft 6 in.",
              n_exp=1.0),
    "CE": dict(desc="Type C on EP-1 via UL 924 load control relay", w=32, lm=4400, mount="Surface 8 ft 6 in.",
               n_exp=1.0),
    "D": dict(desc="LED 2x2 flat panel, 3500 K, 0-10 V, networked", w=26, lm=3200, mount="Recessed", n_exp=1.0),
    "DE": dict(desc="Type D on EP-1 via UL 924 load control relay", w=26, lm=3200, mount="Recessed", n_exp=1.0),
    "X": dict(desc="LED exit sign, red, on EP-1 (no battery)", w=3, lm=0, mount="Above door", n_exp=1.0),
    "EM": dict(desc="LED emergency unit, 90-min battery, self-test (backup at the service disconnect)", w=4,
               lm=0, mount="Wall 7 ft 6 in.", n_exp=1.0),
    "XL": dict(desc="LED exterior egress wall light at exit discharge, on EP-1", w=30, lm=2400,
               mount="Wall 9 ft", n_exp=1.0),
    "S1": dict(desc="LED area light, type IV, 21,000 lm, retrofit head on existing 25 ft pole (base bid)", w=150,
               lm=21000, mount="25 ft pole", n_exp=1.0),
    "CL": dict(desc="LED canopy light, 9,000 lm, Class I Div 2 rated, on FIP-1 ahead of C-FI", w=90, lm=9000,
               mount="Canopy 15 ft", n_exp=1.0),
}


def jl_lums(stage):
    """(type, x, y, room, circuit, zone) for every interior luminaire, exit sign and emergency unit."""
    L = []
    for b in range(4):
        for i in (2 * b, 2 * b + 1):
            for y in (10, 30, 50):
                x = 7.5 + 15 * i
                if (x, y) in GARAGE_EGRESS:
                    L.append(("AE", x, y, "100", "EP-1-1" if b < 2 else "EP-1-3", f"G{b + 1}"))
                else:
                    L.append(("A", x, y, "100", f"LP-1-{2 * b + 1}", f"G{b + 1}" + ("-DL" if y == 10 else "")))
    crew = (2, 3) if fixed(stage) else (2, 4)
    offc = (3, 1) if fixed(stage) else (2, 2)
    for (x, y) in D.grid(120, 0, 140, 26, *crew):
        L.append(("B", x, y, "106", "LP-1-9", "Z6-DL" if y < 9 else "Z6"))
    for (x, y) in D.grid(140, 13, 160, 26, *offc):
        L.append(("B", x, y, "107", "LP-1-9", "Z7"))
    for (x, y) in D.grid(140, 0, 160, 13, *offc):
        L.append(("B", x, y, "108", "LP-1-9", "Z8"))
    for k, (x, y) in enumerate(D.grid(120, 26, 160, 32, 3, 1)):
        L.append(("DE" if k == 1 else "D", x, y, "101", "EP-1-5" if k == 1 else "LP-1-11", "Z1"))
    for room, (x0, x1) in (("104", (132, 146)), ("105", (146, 160))):
        for k, (x, y) in enumerate(D.grid(x0, 32, x1, 60, 2, 2)):
            L.append(("DE" if k == 0 else "D", x, y, room, "EP-1-5" if k == 0 else "LP-1-11", "Z4" if room == "104"
                      else "Z5"))
    for k, (x, y) in enumerate([(126.0, 50.4), (126.0, 54.0), (126.0, 57.4)]):
        L.append(("CE" if k != 1 else "C", x, y, "102", "EP-1-5" if k != 1 else "LP-1-11", "SW2"))
    if corrected(stage):                    # two strips on the quarter points: one left the room under its 20 fc target
        L.append(("CE", 123.0, 36.0, "103", "EP-1-5", "SW3"))
        L.append(("C", 129.0, 36.0, "103", "LP-1-11", "SW3"))
    else:
        L.append(("CE", 126.0, 36.0, "103", "EP-1-5", "SW3"))
    L.append(("CE", 124.5, 43.0, "109", "EP-1-5", "SW9"))
    L.append(("C", 129.0, 43.0, "109", "LP-1-11", "SW9"))
    for x, y in [(0.8, 51.5), (119.2, 29.0), (159.2, 29.0)]:
        L.append(("X", x, y, "", "EP-1-2", "UNSW"))
    for x, y in [(131.3, 59.2), (121.0, 45.4)]:
        L.append(("EM", x, y, "", "LP-1-11", "UNSW"))
    return L


EXT_LIGHTS = [("XL", -0.6, 53.8, "EP-1-2"), ("XL", 160.6, 31.4, "EP-1-2")]


def jl_receptacles(stage):
    """(kind, x, y, circuit, note, height_in) from the seven-sheet layout, re-circuited for this version."""
    remap = {"PP-1/14": "PP-1-1", "PP-1/16": "PP-1-3", "PP-1/18": "PP-1-5", "PP-1/20": "PP-1-7",
             "PP-1/22": "PP-1-9", "PP-1/7": "PP-1-13", "LP-1/13": "LP-1-16", "LP-1/15": "LP-1-18",
             "LP-1/17": "LP-1-20"}
    R = []
    for kind, x, y, ckt, note in D.RECEPTACLES:
        if note.startswith("IT rack"):
            continue
        if note == "Electrical":
            x, y = 131.5, 59.3
        if note == "Mechanical":
            x, y = 131.5, 37.0
        c = remap.get(ckt, ckt.replace("/", "-"))
        h = 48 if c.startswith("PP-1") else 18
        if c.startswith("PP-1") and not fixed(stage) and (x, y) in ((30, 0.5), (60, 0.5)):
            h = 18                                   # review comment 5: two bay receptacles left at 18 in.
        if kind == "650":
            h = 48
        R.append((kind, x, y, c, note, h))
    R += [("DED", 121.6, 45.7, "SP-1-1", "UPS-1 input A, NEMA L5-20R", 72),
          ("DED", 123.1, 45.7, "SP-1-3", "UPS-1 input B, NEMA L5-20R", 72),
          ("DUP", 131.5, 42.0, "SP-1-32", "Radio / IT", 18), ("DUP", 120.5, 42.5, "SP-1-32", "Radio / IT", 18)]
    return R


CONTROLS = [c for c in D.CONTROLS if c[3] not in ("SW",)] + [
    ("S", 121.5, 50.9, "SW2", "Toggle switch, electrical room (C405.2.1 exception)"),
    ("S", 124.5, 33.0, "SW3", "Toggle switch, mechanical room"),
    ("S", 128.5, 40.6, "SW9", "Toggle switch, radio and IT room")]
LCP = ("LCP-1", 120.6, 55.9)

def lum_counts(stage):
    """Luminaire count by type, from the layouts (interior, exterior egress, lot)."""
    out = {}
    for t, *_ in jl_lums(stage):
        out[t] = out.get(t, 0) + 1
    out["XL"] = len(EXT_LIGHTS)
    out["S1"] = len(POLES)
    out["CL"] = 4
    b_w = 38 if fixed(stage) else 50
    res = {}
    for t, n in out.items():
        f = dict(FIXTURE_TYPES[t])
        if t == "B":
            f.update(w=b_w, lm=5000 if fixed(stage) else 6300)
        f["n"] = n
        res[t] = f
    return res


def ckt_far(points, panel_xy):
    return max(abs(p[0] - panel_xy[0]) + abs(p[1] - panel_xy[1]) for p in points) + 20.0


def build_circuits(stage):
    S = stage_n(stage)
    C = []
    lc = lum_counts(stage)
    # ---------------- LP-1: lighting (normal) and office power --------------
    lums = jl_lums(stage)
    by = {}
    for t, x, y, room, ckt, zone in lums:
        by.setdefault(ckt, []).append((t, x, y))
    lp_xy, ep_xy = (131.5, 54.1), (120.5, 53.9)

    def lw(t):
        return lc[t]["w"]
    names = {1: "Lighting, garage bay 1 (type A)", 3: "Lighting, garage bay 2 (type A)",
             5: "Lighting, garage bay 3 (type A)", 7: "Lighting, garage bay 4 (type A)",
             9: "Lighting, crew, supervisor, records (type B)",
             11: "Lighting, corridor, lockers, rooms 102, 103, 109 (C, D) and EM units"}
    for n, d in names.items():
        fx = by[f"LP-1-{n}"]
        C.append(Ckt("LP-1", n, 1, d, sum(lw(t) for t, _, _ in fx), "LTG", 20,
                     length=ckt_far([(x, y) for _, x, y in fx], lp_xy), continuous=True))
    C.append(Ckt("LP-1", 13, 1, "Exterior wall packs (existing, reconnect)", 600, "LTG", 20,
                 length=120, continuous=True))
    C.append(Ckt("LP-1", 15, 2, "Lot lighting P-1, P-2, P-3 via contactor C-LOT (LED, 208 V)",
                 3 * lc["S1"]["w"], "LTG", 20, length=330, route="PVC", continuous=True))
    C.append(Ckt("LP-1", 19, 2, "Lot lighting P-4, P-5, P-6 via contactor C-LOT (LED, 208 V)",
                 3 * lc["S1"]["w"], "LTG", 20, length=380, route="PVC", continuous=True))
    rec = {2: ("Receptacles, crew room", 1080, False), 4: ("Receptacles, crew counter (GFCI)", 360, True),
           6: ("Microwave, crew room (GFCI)", 1500, True), 8: ("Refrigerator, crew room (GFCI)", 800, True),
           10: ("Receptacles, supervisor", 720, False), 12: ("Receptacles, records", 720, False),
           14: ("Copier, records", 1500, False), 16: ("Receptacles, corridor and men's (GFCI)", 720, True),
           18: ("Receptacles, women's (GFCI), electrical, mechanical, radio/IT", 900, True),
           20: ("Receptacles, exterior and roof (GFCI, WP; 210.63)", 360, True)}
    for n, (d, va, g) in rec.items():
        C.append(Ckt("LP-1", n, 1, d, va, "REC" if va <= 1080 else "DED", 20, length=60, gfci=g))
    C.append(Ckt("LP-1", 22, 1, "Lighting control panel LCP-1 and network gateway", 250, "MISC", 20, length=12,
                 continuous=True))
    C.append(Ckt("LP-1", 24, 1, "BMS/EMS panel power (cabling by others)", 300, "MISC", 20, length=15, continuous=True))
    C.append(Ckt("LP-1", 26, 2, "EWH-1 water heater 4.5 kW (422.13, 125 %)", 4500, "WH", 30, wire="10", egc="10",
                 length=22, continuous=True))
    C.append(Ckt("LP-1", 23, 2, "EUH-1 electric unit heater, room 102, 3 kW", 3000, "WH", 20, length=14,
                 continuous=True))
    # ---------------- PP-1: garage power --------------------------------------
    gar = {1: ("Receptacles, garage north and west (GFCI, 48 in.)", 900), 3: ("Receptacles, garage north and east "
           "(GFCI, 48 in.)", 720), 5: ("Receptacles, garage south piers and east (GFCI, 48 in.)", 900),
           7: ("Cord reels, bays 1-2 (GFCI)", 360), 9: ("Cord reels, bays 3-4 (GFCI)", 360)}
    for n, (d, va) in gar.items():
        C.append(Ckt("PP-1", n, 1, d, va, "REC", 20, length=110 if n in (1, 7) else 70, gfci=True))
    for n, tag, hp, x in ((2, "L-1", 3, 9), (8, "L-2", 3, 39)):
        fla = D.FLA_208_3PH[hp]
        C.append(Ckt("PP-1", n, 3, f"{tag} vehicle lift, {hp} hp", fla * SQ3 * V_LL, "M", 20, length=dist_ft(
            (131.5, 56), (x, 30)), amps=fla, note=f"FLA {fla} A; 20 A = {20 / fla * 100:.0f} % (430.52)"))
    fla = D.FLA_208_3PH[10]
    C.append(Ckt("PP-1", 14, 3, "AC-1 air compressor, 10 hp", fla * SQ3 * V_LL, "M", 60, wire="6", egc="10",
                 length=dist_ft((131.5, 56), (4, 55)), amps=fla, note="FLA 30.8 A; 60 A = 195 % (430.52)"))
    C.append(Ckt("PP-1", 13, 2, "WR-1 welding receptacle NEMA 6-50R (GFCI, 210.8(B))", 50 * 0.45 * V_LL, "WELD", 50,
                 ocpd_type="CB-GFCI", wire="6", egc="10", length=dist_ft((131.5, 56), (110, 59.5)), gfci=True,
                 amps=22.5, note="630.11(A): 50 A x 0.45"))
    # ---------------- SP-1: optional standby (Article 702) ---------------------
    sp = SL
    C.append(Ckt("SP-1", 1, 1, "UPS-1 input A, radio and IT rack", 1800, "NL", 20, length=dist_ft((131.5, 52.2),
                 (122.2, 45.2)), continuous=True, loads=[sp["UPS-1"]]))
    C.append(Ckt("SP-1", 3, 1, "UPS-1 input B, radio and IT rack", 1800, "NL", 20, length=dist_ft((131.5, 52.2),
                 (122.2, 45.2)), continuous=True))
    C.append(Ckt("SP-1", 5, 2, "CU-1 ductless cooling unit (MCA 12 A, MOCP 15 A; 440.14 disconnect at unit)",
                 12 * 208, "HVAC", 15, length=40, amps=12 / 1.25, loads=[sp["CU-1"]]))
    for i, n in enumerate((9, 15, 21, 27)):
        e = sp[f"OHD-{i + 1}"]
        C.append(Ckt("SP-1", n, 3, f"{e.tag} overhead door operator, 3/4 hp", e.va, "M", 15, length=dist_ft(
            (131.5, 52.2), (e.x, e.y)), amps=e.fla, loads=[e], note="430.53(A) group; FLA 3.5 A"))
    for n, tag in ((10, "EF-1"), (16, "EF-2")):
        e = sp[tag]
        C.append(Ckt("SP-1", n, 3, f"{tag} garage exhaust fan, 1 hp, interlocked (E-402)", e.va, "M", 15,
                     length=dist_ft((131.5, 52.2), (e.x, e.y)), amps=e.fla, loads=[e]))
    for n, (a, b) in ((22, (0, 1)), (24, (2, 3)), (26, (4, 5))):
        es = [sp[f"UH-{a + 1}"], sp[f"UH-{b + 1}"]]
        C.append(Ckt("SP-1", n, 1, f"Unit heater blowers UH-{a + 1}, UH-{b + 1} (1/4 hp, 5.8 A each)",
                     sum(e.va for e in es), "M", 20, length=max(dist_ft((131.5, 52.2), (e.x, e.y)) for e in es),
                     amps=sum(e.fla for e in es), loads=es, note="430.53(A): each 1 hp or less, 6 A or less"))
    C.append(Ckt("SP-1", 28, 1, "GEN-1 block heater 1.5 kW (off while running)", 1500, "R", 20, length=45,
                 continuous=True, loads=[sp["BH-1"]]))
    C.append(Ckt("SP-1", 30, 1, "GEN-1 battery charger and enclosure light/receptacle", 420, "NL", 20, length=45,
                 continuous=True, loads=[sp["BC-1"]]))
    C.append(Ckt("SP-1", 32, 1, "Radio and IT room receptacles", 360, "REC", 20, length=dist_ft((131.5, 52.2),
                 (126, 41))))
    C.append(Ckt("SP-1", 8, 1, "EFC-1 exhaust fan controller and CO/NO2 sensors", 150, "MISC", 20,
                 length=dist_ft((131.5, 52.2), (3.0, 44.5)), continuous=True))
    fip_va = sum(l.va for l in STANDBY if l.panel == "FIP-1")
    C.append(Ckt("SP-1", 2, 3, "FIP-1 fuel island panel feeder", fip_va, "FDR", 30, wire="10", egc="10",
                 length=FIP_LEN, route="PVC", amps=fip_va / (SQ3 * V_LL) * 1.0, note=FIP_ROUTE))
    # ---------------- FIP-1: fuel island (through contactor C-FI unless noted) -------------
    C.append(Ckt("FIP-1", 1, 1, "D-1 dispenser electronics (via C-FI)", 500, "NL", 20, length=28))
    C.append(Ckt("FIP-1", 3, 1, "D-2 dispenser electronics (via C-FI)", 500, "NL", 20, length=40))
    C.append(Ckt("FIP-1", 5, 1, "FMS-1 fuel management terminal (via C-FI)", 300, "NL", 20, length=30))
    for n, tag in ((7, "STP-1"), (2, "STP-2")):
        e = sp[tag]
        C.append(Ckt("FIP-1", n, 2, f"{tag} submersible pump 3/4 hp (via C-FI)", e.va, "M", 15,
                     length=dist_ft(FUEL["fip"], (e.x, e.y)), route="PVC", amps=e.fla, loads=[e],
                     note="FLC 7.6 A (T430.248); 15 A = 197 % (430.52)"))
    C.append(Ckt("FIP-1", 6, 1, "Canopy lighting CL-1 (ahead of C-FI)", 360, "LTG", 20, length=35, continuous=True))
    C.append(Ckt("FIP-1", 8, 1, "GFCI receptacle at rack, 48 in. (ahead of C-FI)", 180, "REC", 20, length=5,
                 gfci=True))
    C.append(Ckt("FIP-1", 10, 1, "C-FI coil and e-stop loop ESS-1, ESS-2 (ahead of C-FI)", 60, "MISC", 15,
                 wire="14", egc="14", length=150))
    # ---------------- EP-1: emergency (Article 700) ------------------------------
    ept = "FUSE-CF" if fixed(stage) else "CB"
    em = EMERGENCY_VA
    egress = {1: "Egress lighting, garage bays 1-2 (AE high-bays via ALCR)",
              3: "Egress lighting, garage bays 3-4 (AE high-bays via ALCR)",
              5: "Egress lighting, corridor, lockers, rooms 102, 103, 109 (via ALCR)"}
    for n, d in egress.items():
        fx = by[f"EP-1-{n}"]
        C.append(Ckt("EP-1", n, 1, d, sum(lw(t) for t, _, _ in fx), "LTG", 20, ocpd_type=ept,
                     length=ckt_far([(x, y) for _, x, y in fx], ep_xy), continuous=True))
    nx = len(by["EP-1-2"])
    C.append(Ckt("EP-1", 2, 1, "Exit signs and exterior egress lights XL at the two exit discharges",
                 nx * lc["X"]["w"] + len(EXT_LIGHTS) * lc["XL"]["w"], "LTG", 20, ocpd_type=ept, length=190,
                 continuous=True))
    C.append(Ckt("EP-1", 4, 1, "FACP-1 fire alarm control unit (red, lockable; 760.41(B))", em["facp"], "MISC", 20,
                 ocpd_type=ept, length=30, continuous=True))
    C.append(Ckt("EP-1", 6, 1, "Emergency lighting control relays and annunciator power", 60, "MISC", 20,
                 ocpd_type=ept, length=20, continuous=True))
    # ---------------- EVP-1: 16 ports (8 now, 8 on Alternate E-1) ----------------
    n = 1
    for p in PEDESTALS:
        alt = p in PED_ALT
        for port in ("A", "B"):
            C.append(Ckt("EVP-1", n, 2, f"{p}{port} Level 2 port, 32 A" + (" (ALT E-1)" if alt else ""),
                         D.EV_CALC_VA, "EV", 40, wire="8", egc="10", length=ev_route_len(p), route="PVC",
                         amps=32.0, continuous=True, note="625.42: 125 % of 32 A; EMS limits the total (750.30)"))
            n += 2 if n % 4 == 1 else 2
    _renumber_ev(C)
    C.append(Ckt("EVP-1", 33, 1, "EMS-1 energy management controller and network modem", 150, "MISC", 20, length=8,
                 continuous=True))
    # ---------------- MSB distribution -----------------------------------------
    return C


def _renumber_ev(C):
    ev = [c for c in C if c.panel == "EVP-1" and c.kind == "EV"]
    slots = []
    for left in (1, 2):                     # two-pole slots down each side: 1/3, 5/7, ... and 2/4, 6/8, ...
        for k in range(8):
            slots.append(left + 4 * k)
    for c, s in zip(ev, slots):
        c.num = s


def dist_ft(p, q, vertical=20.0):
    return abs(p[0] - q[0]) + abs(p[1] - q[1]) + vertical


PANEL_INFO = {
    "LP-1": dict(desc="Lighting and office power", loc="102 ELECTRICAL, east wall", spaces=42, mount="Surface"),
    "PP-1": dict(desc="Garage power", loc="102 ELECTRICAL, east wall", spaces=42, mount="Surface"),
    "EVP-1": dict(desc="Fleet EV charging (EMS-managed)", loc="102 ELECTRICAL, east wall", spaces=42, mount="Surface"),
    "SP-1": dict(desc="Optional standby (Article 702)", loc="102 ELECTRICAL, east wall", spaces=42, mount="Surface"),
    "EP-1": dict(desc="Emergency (Article 700)", loc="102 ELECTRICAL, west wall", spaces=18, mount="Surface"),
    "FIP-1": dict(desc="Fuel island (4-pole contactor C-FI, 514.11)", loc="Fuel island rack, NEMA 4X",
                  spaces=18, mount="Rack"),
}
CONT_KINDS = {"LTG", "WH", "EV", "NL", "MISC", "R"}
STD_AIC = [10000, 14000, 22000, 42000, 65000, 100000]


def aic_for(total_amps):
    """Smallest standard interrupting rating at least 110 % of the available fault current (300 kVA case)."""
    return next(r for r in STD_AIC if r >= 1.1 * total_amps)


def panel_spec(stage, M=None):
    """Bus, main, spaces and ratings of each new panel.  Spare spaces are counted as room for growth: free spaces
    at least 25 % of the poles in use (not 25 % of the panel, which EVP-1 and SP-1 would miss)."""
    fx = fixed(stage)
    spec = {
        "LP-1": dict(bus=225, main="MLO", spaces=42, fed="MSB"),
        "PP-1": dict(bus=225, main="MLO", spaces=42, fed="MSB"),
        "EVP-1": dict(bus=225, main="MLO", spaces=42, fed="MSB"),
        "SP-1": dict(bus=225, main="MLO", spaces=42, fed="ATS-S"),
        "EP-1": dict(bus=100, main="MLO, fusible (Class CF)" if fx else "60 A MCB", spaces=18, fed="ATS-E"),
        "FIP-1": dict(bus=125, main="30 A MCB, lockable (514.13)", spaces=18, fed="SP-1"),
    }
    if M:
        for p, d in spec.items():
            used = sum(c.poles for c in M["circuits"] if c.panel == p)
            d["used"] = used
            d["free"] = d["spaces"] - used
            d["spare_ok"] = d["free"] >= 0.25 * used
            pt = M["fault300"]["points"][p]
            d["afc"] = pt["total"]
            d["aic"] = 200000 if (p == "EP-1" and fx) else aic_for(pt["total"])
    return spec


def panel_demand(C, panel, ems_va=None):
    cs = [c for c in C if c.panel == panel and c.kind not in ("SPARE", "SPACE")]
    ph = {"A": 0.0, "B": 0.0, "C": 0.0}
    for c in cs:
        for p in c.phases:
            ph[p] += c.va / c.poles
    conn = sum(c.va for c in cs)
    cont = sum(c.va for c in cs if c.continuous or c.kind in CONT_KINDS)
    rec = sum(c.va for c in cs if c.kind == "REC")
    rec_d = min(rec, 10000) + 0.5 * max(0.0, rec - 10000)          # 220.47 (2023)
    mots = [c for c in cs if c.kind == "M"]
    largest = max([max((l.va for l in c.loads), default=c.va) for c in mots], default=0.0)
    other = conn - cont - rec
    demand = 1.25 * cont + rec_d + other + 0.25 * largest
    note = ""
    if panel == "EVP-1" and ems_va:
        ev_conn = sum(c.va for c in cs if c.kind == "EV")
        demand = demand - 1.25 * ev_conn + 1.25 * ems_va          # 220.70 / 625.42(A): EMS setpoint, continuous
        note = f"EV load at the EMS setpoint {ems_va / 1000:.0f} kVA x 1.25 (220.70, 625.42(A))"
    return dict(circuits=cs, phase_va=ph, connected=conn, continuous=cont, receptacles=rec, demand=demand,
                amps=demand / (SQ3 * V_LL), largest_motor=largest, note=note)


# EV energy management: 16 vehicles x 25 kWh per night over a 12 h dwell (fleet duty-cycle assumption)
EV_KWH_PER_NIGHT = 25.0
EV_DWELL_H = 12.0
EV_PORTS = 16
EMS_AMPS = 125.0
EMS_VA = EMS_AMPS * SQ3 * V_LL                  # 45.0 kVA


def ems_check():
    need_kwh = EV_PORTS * EV_KWH_PER_NIGHT / 0.90          # 90 % charger and battery efficiency
    hours = need_kwh / (EMS_VA / 1000 * 0.99)
    return dict(need_kwh=need_kwh, hours=hours, unmanaged_kva=EV_PORTS * D.EV_CALC_VA / 1000,
                setpoint_kva=EMS_VA / 1000, per_port_a=EMS_VA / EV_PORTS / V_LL)     # each port is single-phase, 208 V


# --------------------------------------------------------------------------
# Feeders
# --------------------------------------------------------------------------
FEEDER_LEN = {"LP-1": 20.0, "PP-1": 22.0, "EVP-1": 24.0, "ATS-S": 16.0, "SP-1": 6.0, "ATS-E": 18.0, "EP-1": 6.0,
              "RTU-1": 45.0, "GEN-ATS-E": 40.0, "GEN-ATS-S": 52.0, "HP-1": 0.0}


def size_feeder(name, demand_amps, length, stage, sets=1, limit=2.0, min_ocpd=None, route="EMT", spare=1.25,
                fixed_ocpd=None, egc_rule=True, poles=3, neutral=True):
    ocpd = fixed_ocpd or std_ocpd(max(demand_amps * spare, min_ocpd or 0))
    base = D.wire_for_ampacity(ocpd / sets, minimum="8" if ocpd > 30 else "10")
    w = base
    while vd_percent(demand_amps, length, w, 3, route, 0.9, sets) > limit:
        w = D.next_size(w)
    egc0 = egc_for(ocpd)
    egc = D.egc_increased(egc0, base, w)[0] if egc_rule else egc0
    table = D.PVC40 if route == "PVC" else D.EMT40
    cond, area = D.conduit_for({w: 4 if neutral else 3, egc: 1}, table)
    return dict(name=name, ocpd=ocpd, wire=w, base=base, egc=egc, egc_base=egc0, sets=sets, length=length,
                vd=vd_percent(demand_amps, length, w, 3, route, 0.9, sets), demand_amps=demand_amps,
                conduit=cond, route=route, ampacity=D.AMP75[w] * sets)


# --------------------------------------------------------------------------
# Generator, transfer switches and coordination devices
# --------------------------------------------------------------------------
GEN_SIZES_KW = [30, 40, 50, 60, 80, 100, 125]
GEN_FUEL_GPH = {30: 2.6, 40: 3.3, 50: 3.9, 60: 4.6, 80: 5.9, 100: 7.2, 125: 8.8}   # 100 % load, typical
GEN_FOOTPRINT = {30: (7.0, 3.1), 40: (7.5, 3.2), 50: (8.0, 3.3), 60: (8.5, 3.4), 80: (9.5, 3.6),
                 100: (10.5, 3.7), 125: (11.0, 3.9)}             # enclosure L x W, ft (typical)
GEN_ENCL_HT_IN = {30: 46, 40: 48, 50: 50, 60: 54, 80: 56, 100: 58, 125: 62}
TANK_NOMINAL = [75, 100, 130, 175, 210, 260, 300, 400, 500]
FUEL_MARGIN = 1.33                     # NFPA 110 5.5.3: main tank at least 133 % of the fuel for the class
XD_PRIME, XD_2PRIME = 0.25, 0.12       # transient / subtransient reactance, per unit (assumed)
DIP_LIMIT = 0.15


def dip(step_kva, gen_kva):
    s = step_kva / gen_kva
    return XD_PRIME * s / (1 + XD_PRIME * s)


def emergency_kva(stage="90"):
    """EP-1 connected load: egress luminaires, exits, exterior egress lights, FACP, relays."""
    lc = lum_counts(stage)
    va = sum(lc[t]["w"] * lc[t]["n"] for t in ("AE", "CE", "DE", "X", "XL") if t in lc)
    return (va + EMERGENCY_VA["facp"] + 60) / 1000


def gen_steps(stage="90"):
    """Step sequence at 90 %: ATS-E first (10 s), then ATS-S with a load sequencer."""
    nonmotor = [l for l in STANDBY if l.kind != "M" and l.tag not in ("BH-1",)]
    return [
        ("1", "ATS-E: egress lighting, exits, FACP (Type 10)", [], emergency_kva(stage)),
        ("2", "ATS-S: UPS-1, CU-1, dispensers, FMS, canopy, charger + STP-1, STP-2",
         ["STP-1", "STP-2"], sum(l.va for l in nonmotor) / 1000),
        ("3", "Sequencer: EF-1 and EF-2", ["EF-1", "EF-2"], 0.0),
        ("4", "Sequencer: unit heater blowers UH-1 to UH-6", [f"UH-{i}" for i in range(1, 7)], 0.0),
        ("5", "One overhead door operator starts (doors run one at a time)", ["OHD-1"], 0.0),
    ]


def generator(stage):
    run_kva = standby_running_kva() + emergency_kva(stage)
    run_kw = run_kva * 0.90
    if not fixed(stage):
        # 60 % method (review comment 3): every load starts at once
        start = sum(l.start_kva for l in STANDBY if l.kind == "M") + sum(
            l.va for l in STANDBY if l.kind != "M" and l.tag != "BH-1") / 1000 + emergency_kva(stage)
        kw = next(k for k in GEN_SIZES_KW if k / 0.8 >= start * 0.9)       # "starting kVA within 110 % of rating"
        hours_target = 24
        steps = [("1", "All standby and emergency loads start together", start, None)]
        method = "All loads started at once; generator kVA taken as about the total starting kVA"
    else:
        steps = []
        for num, desc, mots, extra in gen_steps(stage):
            kva = extra + sum(SL[m].start_kva for m in mots)
            steps.append((num, desc, kva, None))
        largest = max(s[2] for s in steps)
        kw = next(k for k in GEN_SIZES_KW
                  if all(dip(s[2], k / 0.8) <= DIP_LIMIT for s in steps) and run_kva <= 0.8 * k / 0.8 * 1.0
                  and run_kw <= 0.8 * k)
        hours_target = 48
        method = "Stepped: ATS-E, then ATS-S with a load sequencer; dip = X'd S / (1 + X'd S)"
    kva = kw / 0.8
    steps = [(n, d, k, dip(k, kva)) for n, d, k, _ in steps]
    gph = GEN_FUEL_GPH[kw]
    # 60 %: 24 h of fuel computed on the nominal tank size (no allowance for unusable fuel);
    # 90 %: 48 h on the usable volume (95 % of nominal), NFPA 110 Class 48
    need = gph * hours_target / (0.95 if fixed(stage) else 1.0)
    if corrected(stage):                                     # Addendum No. 1: NFPA 110 5.5.3
        need = max(need, FUEL_MARGIN * gph * hours_target)
    tank = next(t for t in TANK_NOMINAL if t >= need)
    L, W = GEN_FOOTPRINT[kw]
    tank_ht_in = ceil((tank / 7.48 / (L * W * 0.85)) * 12 / 2) * 2 + 2    # structure and containment rim
    tank_ht_in = max(tank_ht_in, 10)
    pad_in = 6
    breaker_in = pad_in + tank_ht_in + 36                    # output breakers about 36 in. above the skid base
    i_rated = kw * 1000 / (0.8 * SQ3 * V_LL)
    return dict(kw=kw, kva=kva, run_kva=run_kva, run_kw=run_kw, load_pct=run_kw / kw * 100, steps=steps,
                method=method, gph=gph, hours_target=hours_target, need=need, tank=tank, hours=tank * 0.95 / gph,
                tank_ht_in=tank_ht_in, pad_in=pad_in, breaker_in=breaker_in,
                top_in=pad_in + tank_ht_in + GEN_ENCL_HT_IN[kw], footprint=(L, W), i_rated=i_rated,
                i_fault=i_rated / XD_2PRIME, i_sustained=3 * i_rated, nfpa110="Level 1, Type 10, Class "
                + str(48 if fixed(stage) else 24))


# Overcurrent devices on the emergency path, by stage (review comment 2)
def devices(stage, gen):
    if not fixed(stage):
        return dict(
            msb_main=dict(tag="MSB main", type="LSI", In=800, Ir=1.0, Isd=6, tsd=0.3, Ii=12, desc="800 A LSI"),
            ats_e_feed=dict(tag="MSB-ATS-E", type="TM", In=60, Im=10, desc="60 A TM breaker"),
            ep1_main=dict(tag="EP-1 main", type="TM", In=60, Im=10, desc="60 A TM main breaker"),
            ep1_branch=dict(tag="EP-1 branch", type="TM", In=20, Im=10, desc="20 A TM breaker"),
            cb_ge=dict(tag="CB-GE", type="TM", In=100, Im=10, desc="100 A TM breaker on GEN-1"),
            cb_gs=dict(tag="CB-GS", type="TM", In=250, Im=10, desc="250 A TM breaker on GEN-1"))
    return dict(
        msb_main=dict(tag="MSB main", type="LSI", In=800, Ir=1.0, Isd=6, tsd=0.3, Ii=12, desc="800 A LSI with ERMS"),
        ats_e_feed=dict(tag="MSB-ATS-E", type="FUSE-J", In=40, desc="40 A Class J time-delay fuses in fused switch"),
        ep1_main=None,
        ep1_branch=dict(tag="EP-1 branch", type="FUSE-CF", In=20, desc="20 A Class CF time-delay fuses"),
        cb_ge=dict(tag="CB-GE", type="LSI", In=40, Ir=1.0, Isd=8, tsd=0.3, Ii=None,
                   desc="40 A electronic LSI, STPU 8x, STD 0.3 s, inst. OFF"),
        cb_gs=dict(tag="CB-GS", type="LSI", In=100, Ir=1.0, Isd=3, tsd=0.3, Ii=None,
                   desc="100 A electronic LSI, STPU 3x, STD 0.3 s, inst. OFF") if corrected(stage) else
        dict(tag="CB-GS", type="LSI", In=100, Ir=1.0, Isd=6, tsd=0.3, Ii=None,
             desc="100 A electronic LSI, instantaneous OFF"))


def cb_gs_check(M):
    """CB-GS on a bolted fault at the generator's sustained current: clearing time at the 100 % setting (6 x, above
    that current) and at the addendum's (3 x), when the decaying current falls under the 6 x pickup, and the most
    load current the breaker ever carries (every standby load running plus the largest starting step)."""
    g = M["gen"]
    old, new = devices("100", g)["cb_gs"], devices(ADDENDUM, g)["cb_gs"]
    pickup = old["Isd"] * old["In"]
    t = 0.0
    while gen_source_current(g, t) > pickup:
        t += 0.001
    load = (standby_running_kva() + max(s[2] for s in g["steps"])) * 1000 / (SQ3 * V_LL)
    return dict(t_old=tcc(old, g["i_sustained"]), t_new=tcc(new, g["i_sustained"]), t_below=t, load=load,
                pickup_old=pickup, pickup_new=new["Isd"] * new["In"])


# --------------------------------------------------------------------------
# Time-current models (representative; replace with manufacturer curves in the 90 % study)
# --------------------------------------------------------------------------
def tcc(dev, i, band="clear"):
    """Seconds to clear (band='clear') or to start opening (band='min') at current i (A). None = no trip."""
    t = dev["type"]
    In = dev["In"]
    m = i / In
    if t == "TM":
        if m <= 1.05:
            return None
        if m >= dev.get("Im", 10) * (0.8 if band == "min" else 1.2):
            return 0.008 if band == "min" else 0.025
        k = 60.0 if band == "min" else 200.0
        return max(k / (m * m - 1), 0.03 if band == "min" else 0.04)
    if t == "LSI":
        Ir = dev.get("Ir", 1.0) * In
        mr = i / Ir
        if mr <= 1.05:
            return None
        if dev.get("Ii") and i >= dev["Ii"] * In * (0.9 if band == "min" else 1.1):
            return 0.01 if band == "min" else 0.05
        if i >= dev["Isd"] * Ir * (0.9 if band == "min" else 1.1):
            return dev["tsd"] * (0.8 if band == "min" else 1.0) + (0.0 if band == "min" else 0.05)
        k = 16.0 if band == "min" else 24.0                  # long-time I2t band, about 6 s at 6 x Ir
        return max(k * 36.0 / (mr * mr - 1.0), 0.4)
    if t in ("FUSE-J", "FUSE-CF"):
        # time-delay Class J / CF, normalised: 500 % holds >= 10 s (UL 248-8 time-delay marking)
        pts = [(1.35, 3000.0), (2.0, 200.0), (3.0, 60.0), (5.0, 12.0), (8.0, 1.0), (10.0, 0.35), (15.0, 0.05),
               (20.0, 0.012), (30.0, 0.004)]
        f = 0.7 if band == "min" else 1.0
        if m < pts[0][0]:
            return None
        if m >= pts[-1][0]:
            return 0.004 * f
        for (m0, t0), (m1, t1) in zip(pts, pts[1:]):
            if m0 <= m <= m1:
                from math import log10 as lg
                tt = 10 ** (lg(t0) + (lg(t1) - lg(t0)) * (lg(m) - lg(m0)) / (lg(m1) - lg(m0)))
                return tt * f
    return None


def selective(down, up, i_max):
    """Downstream clears before the upstream device starts to open, for all currents up to i_max.
    Fuse pairs use the manufacturer's 2:1 selectivity ratio for time-delay Class J/CF."""
    if down["type"].startswith("FUSE") and up["type"].startswith("FUSE"):
        return up["In"] / down["In"] >= 2.0, "ratio"
    i = down["In"] * 1.5
    while i <= i_max:
        td = tcc(down, i, "clear")
        tu = tcc(up, i, "min")
        if tu is not None and (td is None or td >= tu * 0.98):
            return False, i
        i *= 1.05
    return True, i_max


# --------------------------------------------------------------------------
# Fault current (point-to-point)
# --------------------------------------------------------------------------
def fault_study(F, xfmr_kva=225.0, z_pct=2.5, motors_fla=0.0):
    fla = xfmr_kva * 1000 / (SQ3 * V_LL)
    i_x = fla * 100 / (z_pct * 0.9)
    i_m = 4 * motors_fla
    pts = {"XFMR": dict(isc=i_x, total=i_x + i_m, f=0, M=1, upstream=None)}
    svc = F["SERVICE"]
    f = SQ3 * svc["length"] * i_x / (D.C_NONMAG[svc["wire"]] * svc["sets"] * V_LL)
    m = 1 / (1 + f)
    pts["MSB"] = dict(isc=i_x * m, total=i_x * m + i_m, f=f, M=m, upstream="XFMR")
    order = [("LP-1", "MSB"), ("PP-1", "MSB"), ("EVP-1", "MSB"), ("ATS-S", "MSB"), ("SP-1", "ATS-S"),
             ("ATS-E", "MSB"), ("EP-1", "ATS-E"), ("RTU-1", "MSB"), ("FIP-1", "SP-1")]
    for bus, up in order:
        fd = F[bus]
        cmap = D.C_NONMAG if fd["route"] == "PVC" else D.C_STEEL
        start = pts[up]["isc"]
        f = SQ3 * fd["length"] * start / (cmap[fd["wire"]] * fd["sets"] * V_LL)
        m = 1 / (1 + f)
        pts[bus] = dict(isc=start * m, total=start * m + i_m, f=f, M=m, upstream=up)
    return dict(xfmr_kva=xfmr_kva, z=z_pct, fla=fla, i_x=i_x, i_m=i_m, points=pts)


EQUIP_SCCR = {"MSB": 65000, "LP-1": 22000, "PP-1": 22000, "EVP-1": 22000, "ATS-S": 22000, "SP-1": 22000,
              "ATS-E": 22000, "EP-1": 100000, "RTU-1": 5000, "FIP-1": 10000}


# --------------------------------------------------------------------------
# Load study (Article 220)
# --------------------------------------------------------------------------
PEAK_KW = 62.0
PF_EXISTING = 0.90
HEAT_PUMP_KW = 60.0


def load_study(C, stage):
    ex_kva = 1.25 * PEAK_KW / PF_EXISTING                       # 220.87
    items = [("Existing load, 12-month interval peak 62 kW at 125 % (220.87), PF 0.90", ex_kva)]
    items.append(("EV charging at the EMS setpoint, 125 A = 45 kVA, continuous x 1.25 (220.70, 625.42(A))",
                  1.25 * EMS_VA / 1000))
    items.append(("Generator auxiliaries (block heater 1.5 kW, charger) x 1.25", 1.25 * (1.5 + 0.42)))
    items.append(("New emergency lighting, exits, EUH-1 (3 kW) x 1.25", 1.25 * (0.2 + 3.0)))
    items.append(("Future heat-pump conversion of garage heat, 60 kW reserve (PF 1.0)", HEAT_PUMP_KW))
    sub = sum(v for _, v in items)
    amps = sub * 1000 / (SQ3 * V_LL)
    spare_amps = amps * 1.25
    rating = next(r for r in (400, 600, 800, 1000, 1200) if r >= spare_amps)
    credit = lighting_credit(stage)
    return dict(items=items, kva=sub, amps=amps, with_spare=spare_amps, rating=rating, credit=credit,
                note="Lighting savings are not subtracted from the existing peak (conservative)")


def lighting_credit(stage):
    """kW removed by the LED retrofit (not credited in the service size)."""
    old = sum(w * n for t, _, w, n, a in D.EXISTING_LIGHTS)
    new_w = sum(v["n"] * v["w"] for k, v in lum_counts(stage).items() if k not in ("X", "EM", "XL"))
    return (old - new_w) / 1000


def standard_method(C, stage):
    """Cross-check: Part III calculated load for the whole new building (all panels), with the EMS cap."""
    tot = 0.0
    rows = []
    for p in ("LP-1", "PP-1", "SP-1", "EP-1", "EVP-1"):
        d = panel_demand(C, p, EMS_VA if p == "EVP-1" else None)
        rows.append((p, d["demand"]))
        tot += d["demand"]
    rtu = 38 * SQ3 * V_LL
    rows.append(("RTU-1 at MCA", rtu))
    tot += rtu
    rows.append(("Future heat pump 60 kW", HEAT_PUMP_KW * 1000))
    tot += HEAT_PUMP_KW * 1000
    return rows, tot, tot / (SQ3 * V_LL)


# --------------------------------------------------------------------------
# Arc flash (IEEE 1584-2018), per bus
# --------------------------------------------------------------------------
BUS_EQUIP = {"MSB": ("LV switchboard", None), "LP-1": ("LV panelboard", "LP-1"), "PP-1": ("LV panelboard", "PP-1"),
             "EVP-1": ("LV panelboard", "EVP-1"), "ATS-S": ("LV panelboard", "ATS-S"),
             "SP-1": ("LV panelboard", "SP-1"), "ATS-E": ("LV panelboard", "ATS-E"),
             "EP-1": ("LV panelboard", "EP-1"), "FIP-1": ("LV panelboard (shallow)", "FIP-1")}


def arc_flash(fs, F, dev, stage, maintenance=False):
    out = {}
    main = dict(dev["msb_main"])
    if maintenance:
        main.update(Ii=2.0)                                       # ERMS: instantaneous at 2 x In while on
    feeders = {"LP-1": F["LP-1"]["ocpd"], "PP-1": F["PP-1"]["ocpd"], "EVP-1": F["EVP-1"]["ocpd"],
               "ATS-S": F["ATS-S"]["ocpd"], "SP-1": F["ATS-S"]["ocpd"], "FIP-1": F["FIP-1"]["ocpd"]}
    for bus, (cls, _) in BUS_EQUIP.items():
        p = fs["points"]["MSB" if bus == "MSB" else bus]
        ibf = p["isc"] / 1000
        eq = AF.EQUIP_CLASS[cls]
        if bus == "MSB":
            up = main
        elif bus in ("ATS-E", "EP-1"):
            up = dev["ats_e_feed"]
        elif bus in feeders:
            up = dict(type="TM" if feeders[bus] < 250 else "LSI", In=feeders[bus], Im=10, Ir=1.0, Isd=6, tsd=0.3,
                      Ii=12)
        r0 = AF.study(0.208, ibf, "VCB", eq["G"], eq["D"], eq["h"], eq["w"], eq["d"], 1.0, 1.0)
        t1 = tcc(up, r0["iarc"] * 1000, "clear") or 2.0
        t2 = tcc(up, r0["iarc_min"] * 1000, "clear") or 2.0
        t1, t2 = min(t1, 2.0), min(t2, 2.0)
        r = AF.study(0.208, ibf, "VCB", eq["G"], eq["D"], eq["h"], eq["w"], eq["d"], t1 * 1000, t2 * 1000)
        r.update(bus=bus, cls=cls, device=up.get("desc", f"{up['In']} A {up['type']}"), t1=t1, t2=t2)
        out[bus] = r
    # line side of the MSB main: cleared only by the utility's primary fuse; 2 s cap (IEEE 1584 B.1.2)
    p = fs["points"]["MSB"]
    eq = AF.EQUIP_CLASS["LV switchboard"]
    r = AF.study(0.208, p["isc"] / 1000, "VCB", eq["G"], eq["D"], eq["h"], eq["w"], eq["d"], 2000, 2000)
    r.update(bus="MSB line side", cls="LV switchboard", device="Utility primary fuse (curve not available): 2 s",
             t1=2.0, t2=2.0)
    out["MSB line side"] = r
    return out


# Generator source: decaying fault current (assumed typical constants for a small PMG-excited set)
GEN_T2, GEN_T1 = 0.015, 0.15            # subtransient and transient time constants, s (assumed)
GEN_SUSTAIN = 3.0                       # sustained short-circuit current, x rated (PMG excitation support)
GEN_PATH = {"ATS-E": ["GEN-ATS-E"], "EP-1": ["GEN-ATS-E", "EP-1"], "ATS-S": ["GEN-ATS-S"],
            "SP-1": ["GEN-ATS-S", "SP-1"], "FIP-1": ["GEN-ATS-S", "SP-1", "FIP-1"]}


def gen_source_current(gen, t):
    """Bolted three-phase current at the generator terminals, A, t seconds after the fault."""
    ir = gen["i_rated"]
    i2, i1, iss = ir / XD_2PRIME, ir / XD_PRIME, GEN_SUSTAIN * ir
    from math import exp
    return (i2 - i1) * exp(-t / GEN_T2) + (i1 - iss) * exp(-t / GEN_T1) + iss


def at_bus(F, path, i_src):
    """Point-to-point from the generator terminals along the feeders in path."""
    i = i_src
    for k in path:
        fd = F[k]
        cmap = D.C_NONMAG if fd["route"] == "PVC" else D.C_STEEL
        f = SQ3 * fd["length"] * i / (cmap[fd["wire"]] * fd["sets"] * V_LL)
        i = i / (1 + f)
    return i


def gen_arc_flash(F, dev, gen):
    """IEEE 1584-2018 on generator power, stepped in time as the fault current decays.

    Each millisecond the bolted current at the bus is recomputed from the decrement curve; the arcing
    current, the incident-energy rate and the device's progress toward clearing (sum of dt / t_clear) follow
    from it. Done for Iarc and Iarc,min; the larger energy is kept. Capped at 2 s (IEEE 1584-2018, B.1.2)."""
    out = {}
    for bus, path in GEN_PATH.items():
        cls = BUS_EQUIP[bus][0]
        eq = AF.EQUIP_CLASS[cls]
        if bus == "FIP-1":
            o = F["FIP-1"]["ocpd"]
            up = dict(type="TM", In=o, Im=10, desc=f"{o} A TM")
        else:
            up = dev["cb_ge"] if bus in ("ATS-E", "EP-1") else dev["cb_gs"]
        etype, w1, h1, ees, cf = AF.enclosure_cf("VCB", 0.208, eq["h"], eq["w"], eq["d"])
        res = {}
        for case in ("max", "min"):
            t, dt, prog, e = 0.0, 0.001, 0.0, 0.0
            ibf0 = at_bus(F, path, gen_source_current(gen, 0.0)) / 1000
            while t < 2.0 and prog < 1.0:
                ibf = at_bus(F, path, gen_source_current(gen, t + dt / 2)) / 1000
                ia600 = AF.iarc_600("VCB", ibf, eq["G"])
                ia = AF.iarc_lv(0.208, ia600, ibf)
                if case == "min":
                    ia *= 1 - 0.5 * AF.var_cf("VCB", 0.208)
                e += AF.energy_lv("VCB", eq["G"], eq["D"], dt * 1000, ia600, ia, ibf, cf)
                tc = tcc(up, ia * 1000, "clear")
                if tc:
                    prog += dt / tc
                t += dt
            res[case] = dict(t=t, e=e, ibf_end=ibf, ia_end=ia)
        k = "max" if res["max"]["e"] >= res["min"]["e"] else "min"
        e = res[k]["e"]
        out[bus] = dict(bus=bus, cls=cls, device=up.get("desc", f"{up['In']} A {up['type']}"),
                        ibf0=ibf0, ibf_end=res[k]["ibf_end"], iarc_end=res[k]["ia_end"], t=res[k]["t"],
                        capped=res[k]["t"] >= 1.999, e=e, e_cal=e / AF.J_PER_CAL,
                        afb=AF.afb_from_energy("VCB", eq["D"], e), dist=eq["D"], governs=k,
                        in_range=res[k]["ibf_end"] >= 0.5)
    return out


def worst_case(a, b):
    """Per bus, keep the transformer case (225 or 300 kVA) that gives the higher incident energy."""
    out = {}
    for k in a:
        ra, rb = a[k], b[k]
        ra["case"], rb["case"] = "225 kVA", "300 kVA"
        out[k] = ra if ra["e"] >= rb["e"] else rb
    return out


def ppe_category_note(e_cal):
    if e_cal <= 1.2:
        return "Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5"
    if e_cal <= 8:
        return "Arc-rated clothing and face shield at least 8 cal/cm2"
    if e_cal <= 40:
        return "Arc flash suit rated above the incident energy; energized work only with justification (130.2)"
    return "Above 40 cal/cm2: no energized work"


# --------------------------------------------------------------------------
# Assemble a milestone
# --------------------------------------------------------------------------
def model(stage):
    assert stage in ISSUES
    C = build_circuits(stage)
    for c in C:
        limit = 3.0
        size_ckt(c, limit, stage, egc_rule=True)
    # review comment 6: at 60 % the fuel island feeder was upsized for voltage drop but its EGC was not
    fip = next(c for c in C if c.panel == "SP-1" and c.kind == "FDR")
    fip.amps = sum(l.va for l in STANDBY if l.panel == "FIP-1") / (SQ3 * V_LL) + 0.25 * SL["STP-1"].fla
    fip.wire, fip.egc = "10", "10"
    size_ckt(fip, 2.0, stage, egc_rule=fixed(stage))
    P = {p: panel_demand(C, p, EMS_VA if p == "EVP-1" else None) for p in PANEL_INFO}
    F = {}
    F["LP-1"] = size_feeder("MSB to LP-1", P["LP-1"]["amps"], FEEDER_LEN["LP-1"], stage)
    F["PP-1"] = size_feeder("MSB to PP-1", P["PP-1"]["amps"], FEEDER_LEN["PP-1"], stage, min_ocpd=100)
    F["EVP-1"] = size_feeder("MSB to EVP-1", P["EVP-1"]["amps"], FEEDER_LEN["EVP-1"], stage)
    sp1 = P["SP-1"]["amps"]
    F["ATS-S"] = size_feeder("MSB to ATS-S (normal)", sp1, FEEDER_LEN["ATS-S"], stage)
    F["SP-1"] = size_feeder("ATS-S to SP-1", sp1, FEEDER_LEN["SP-1"], stage, fixed_ocpd=F["ATS-S"]["ocpd"])
    ep1 = P["EP-1"]["amps"]
    F["ATS-E"] = size_feeder("MSB to ATS-E (normal)", ep1, FEEDER_LEN["ATS-E"], stage,
                             fixed_ocpd=60 if not fixed(stage) else 40)
    F["EP-1"] = size_feeder("ATS-E to EP-1", ep1, FEEDER_LEN["EP-1"], stage, fixed_ocpd=F["ATS-E"]["ocpd"])
    F["RTU-1"] = size_feeder("MSB to RTU-1", 38 / 1.25, FEEDER_LEN["RTU-1"], stage, fixed_ocpd=50, neutral=False)
    F["FIP-1"] = dict(name="SP-1 to FIP-1", ocpd=fip.ocpd, wire=fip.wire, base=fip.base_wire, egc=fip.egc,
                      egc_base=egc_for(fip.ocpd), sets=1, length=fip.length, vd=fip.vd_pct, demand_amps=fip.amps,
                      conduit=fip.conduit, route="PVC", ampacity=D.AMP75[fip.wire])
    gen = generator(stage)
    F["GEN-ATS-E"] = size_feeder("GEN-1 (CB-GE) to ATS-E", ep1, FEEDER_LEN["GEN-ATS-E"], stage,
                                 fixed_ocpd=40 if fixed(stage) else 100, route="PVC")
    F["GEN-ATS-S"] = size_feeder("GEN-1 (CB-GS) to ATS-S", sp1, FEEDER_LEN["GEN-ATS-S"], stage,
                                 fixed_ocpd=100 if fixed(stage) else 250, route="PVC")
    # service: 800 A, three sets
    ls = load_study(C, stage)
    rating = ls["rating"]
    sets = 3
    wire = D.wire_for_ampacity(rating / sets, minimum="1/0")
    while D.AMP75[wire] * sets < rating:
        wire = D.next_size(wire)
    F["SERVICE"] = dict(name="Transformer to MSB (service lateral)", ocpd=rating, wire=wire, sets=sets,
                        length=SERVICE_LEN, route="PVC", egc=None,
                        vd=vd_percent(ls["amps"], SERVICE_LEN, wire, 3, "PVC", 0.9, sets),
                        conduit=D.conduit_for({wire: 4}, D.PVC40 + [("3-1/2", 3.895), ("4", 5.022)])[0],
                        demand_amps=ls["amps"], ampacity=D.AMP75[wire] * sets)
    F["SERVICE"]["conduit"] = "4"
    F["SERVICE"]["conduits"] = "4 x 4 in. PVC Sch 40 (3 sets + 1 spare), concrete-encased"
    mot = sum(l.fla for l in STANDBY if l.kind == "M" and l.phase == 3) + 2 * 10.6 + 30.8 + 38 / 1.25
    fs = fault_study(F, 225.0, 2.5, mot)
    fs300 = fault_study(F, 300.0, 2.5, mot)
    dev = devices(stage, gen)
    af = worst_case(arc_flash(fs, F, dev, stage), arc_flash(fs300, F, dev, stage)) if stage_n(stage) >= 60 else {}
    af_m = (worst_case(arc_flash(fs, F, dev, stage, True), arc_flash(fs300, F, dev, stage, True))
            if fixed(stage) else {})
    sel = selectivity(dev, fs300, gen)
    af_g = gen_arc_flash(F, dev, gen) if stage_n(stage) >= 60 else {}
    return dict(stage=stage, circuits=C, panels=P, feeders=F, gen=gen, load=ls, fault=fs, fault300=fs300,
                devices=dev, arcflash=af, arcflash_erms=af_m, arcflash_gen=af_g, selectivity=sel, ems=ems_check(),
                std=standard_method(C, stage), lums=lum_counts(stage))


def selectivity(dev, fs, gen):
    """700.32: emergency OCPDs selective with every supply-side device, on both sources."""
    rows = []
    i_ep1 = fs["points"]["EP-1"]["total"]          # with motor contribution: the most a device can see
    i_msb = fs["points"]["MSB"]["total"]
    br = dev["ep1_branch"]
    ups_normal = [d for d in (dev["ep1_main"], dev["ats_e_feed"], dev["msb_main"]) if d]
    chain = [br] + ups_normal
    for down, up in zip(chain, chain[1:]):
        i_max = i_ep1 if up is not dev["msb_main"] else i_msb
        ok, at = selective(down, up, i_max)
        rows.append(dict(source="Normal", down=down["desc"], up=up["desc"], i_max=i_max, ok=ok, at=at))
    for down in [br] + ([dev["ep1_main"]] if dev["ep1_main"] else []):
        ok, at = selective(down, dev["cb_ge"], gen["i_fault"])
        rows.append(dict(source="Generator", down=down["desc"], up=dev["cb_ge"]["desc"], i_max=gen["i_fault"],
                         ok=ok, at=at))
    return rows


if __name__ == "__main__":
    for st in ISSUES:
        M = model(st)
        g = M["gen"]
        print(st, "service", M["load"]["rating"], "A", f"{M['load']['amps']:.0f} A calc,",
              f"x1.25 {M['load']['with_spare']:.0f} A;", "gen", g["kw"], "kW", f"run {g['run_kva']:.1f} kVA",
              f"tank {g['tank']} gal {g['hours']:.0f} h", "steps", [(s[0], round(s[2], 1), round(s[3] * 100, 1))
                                                                     for s in g["steps"]])
        for k, f in M["feeders"].items():
            print("   ", k, f.get("ocpd"), f.get("wire"), f.get("egc"), f"{f.get('vd', 0):.2f}%", f.get("conduit"),
                  round(f.get("demand_amps", 0), 1))
        for p, d in M["panels"].items():
            print("   panel", p, f"{d['demand']:.0f} VA {d['amps']:.1f} A", d["note"])
        print("   fault", {k: round(v["isc"]) for k, v in M["fault300"]["points"].items()})
        for r in M["selectivity"]:
            print("   sel", r["source"], r["down"], "|", r["up"], r["ok"], r["at"] if r["at"] != "ratio" else "")
        for b, r in M["arcflash"].items():
            print("   af", b, r["case"], f"Ibf {r['ibf']:.1f} kA Iarc {r['iarc']:.1f} t {r['t1']:.3f}/{r['t2']:.3f} s "
                  f"E {r['e_cal']:.2f} cal AFB {r['afb'] / 25.4:.0f} in")
        for b, r in M["arcflash_erms"].items():
            print("   ERMS", b, r["case"], f"E {r['e_cal']:.2f} cal")
        print("   fault225", {k: round(v["isc"]) for k, v in M["fault"]["points"].items()})
        print("   std", round(M["std"][2]), "A", "ems", M["ems"])


# --------------------------------------------------------------------------
# Lighting: lumen method, point-by-point (direct component), lighting power
# --------------------------------------------------------------------------
LLF_GARAGE = 0.81            # LLD 0.90 x LDD 0.90 (dirty: vehicle repair)
LLF_OFFICE = 0.85            # LLD 0.90 x LDD 0.95
ROOMS_JL = [r for r in D.ROOMS if r[0] != "103"] + [
    ("103", "MECHANICAL", 120, 32, 132, 40, 9.0, "Electrical/mechanical", 20), ROOM_109]
LPA_JL = dict(D.LPA, **{"Telecom/electrical": 0.43})


def intensity(t, theta_cos, lm):
    """Candela toward an angle with cosine theta_cos below the luminaire: I0 cos^n, with I0 set so the
    downward hemisphere carries the rated lumens (I0 = lm (n + 1) / 2 pi)."""
    n = FIXTURE_TYPES[t]["n_exp"]
    from math import pi
    return lm * (n + 1) / (2 * pi) * theta_cos ** n


def point_by_point(stage, room, step=2.0, workplane=2.5):
    num, name, x0, y0, x1, y1, ceil_h, space, target = room
    lc = lum_counts(stage)
    fx = [(t, x, y) for t, x, y, r, *_ in jl_lums(stage) if r == num and lc[t]["lm"] > 0]
    mount = 18.0 if num == "100" else ceil_h
    h = mount - workplane
    llf = LLF_GARAGE if num == "100" else LLF_OFFICE
    pts = []
    yy = y0 + step / 2
    while yy < y1:
        xx = x0 + step / 2
        row = []
        while xx < x1:
            e = 0.0
            for t, fx_, fy in fx:
                r2 = (xx - fx_) ** 2 + (yy - fy) ** 2 + h * h
                c = h / sqrt(r2)
                e += intensity(t, c, lc[t]["lm"]) * c / r2
            row.append(e * llf)
            xx += step
        pts.append(row)
        yy += step
    flat = [v for r in pts for v in r]
    return dict(grid=pts, avg=sum(flat) / len(flat), mn=min(flat), mx=max(flat), step=step, llf=llf)


def lighting(stage):
    lc = lum_counts(stage)
    rows = []
    tot_w = tot_a = 0.0
    for room in ROOMS_JL:
        num, name, x0, y0, x1, y1, ceil_h, space, target = room
        L, W = x1 - x0, y1 - y0
        area = L * W
        hrc = (18.0 if num == "100" else ceil_h) - D.WORKPLANE
        rcr = 5 * hrc * (L + W) / area
        fx = [(t, x, y) for t, x, y, r, *_ in jl_lums(stage) if r == num]
        watts = sum(lc[t]["w"] for t, _, _ in fx)
        for t, x, y, r, *_ in jl_lums(stage):
            if r == "" and x0 <= x <= x1 and y0 <= y <= y1:
                watts += lc[t]["w"]
        llf = LLF_GARAGE if num == "100" else LLF_OFFICE
        lm = sum(lc[t]["lm"] * D.cu({"AE": "A", "CE": "C", "DE": "D"}.get(t, t), rcr) for t, _, _ in fx)
        fc = lm * llf / area
        pbp = point_by_point(stage, room, 2.0 if area < 2000 else 3.0)
        allow = LPA_JL[space] * area
        tot_w += watts
        tot_a += allow
        cnt = {}
        for t, _, _ in fx:
            cnt[t] = cnt.get(t, 0) + 1
        rows.append(dict(num=num, name=name, area=area, rcr=rcr, fixtures=cnt, fc=fc, pbp_avg=pbp["avg"],
                         pbp_min=pbp["mn"], pbp_max=pbp["mx"], target=target, watts=watts, lpd=watts / area,
                         space=space, lpa=LPA_JL[space], allow=allow, llf=llf))
    return dict(rooms=rows, total_w=tot_w, total_allow=tot_a, complies=tot_w <= tot_a)


def egress_check(stage):
    """BCNYS 1008.3.5: 1 fc average, 0.1 fc minimum along the egress path at the floor, on emergency power.
    Garage centre aisle (y = 30, x 0 to 120) lit by the AE high-bays alone, floor level."""
    lc = lum_counts(stage)
    fx = [(t, x, y) for t, x, y, r, c, z in jl_lums(stage) if t == "AE"]
    vals = []
    for k in range(0, 121, 4):
        xx, yy = float(k), 30.0
        e = 0.0
        for t, fx_, fy in fx:
            r2 = (xx - fx_) ** 2 + (yy - fy) ** 2 + 18.0 ** 2
            c = 18.0 / sqrt(r2)
            e += intensity(t, c, lc[t]["lm"]) * c / r2
        vals.append(e * LLF_GARAGE)
    return dict(avg=sum(vals) / len(vals), mn=min(vals), mx=max(vals), ratio=max(vals) / min(vals))


# --------------------------------------------------------------------------
# Grounding and bonding (Table 250.66, 250.102(C)(1), 250.122)
# --------------------------------------------------------------------------
def grounding(M):
    svc = M["feeders"]["SERVICE"]
    total_kcmil = D.CMIL[svc["wire"]] / 1000 * svc["sets"]
    # Table 250.66 (copper): over 600 through 1100 kcmil -> 2/0; 250.102(C)(1) same range -> 2/0
    gec = "2/0" if 600 < total_kcmil <= 1100 else "3/0"
    return dict(total_kcmil=total_kcmil, gec=gec, mbj=gec, water_jumper=gec, rod_gec="6", ufer_gec="4",
                building_steel=gec, gen_egc_e=M["feeders"]["GEN-ATS-E"]["egc"],
                gen_egc_s=M["feeders"]["GEN-ATS-S"]["egc"], fip_egc=M["feeders"]["FIP-1"]["egc"],
                ibt="Intersystem bonding termination at the MSB (250.94)")


# --------------------------------------------------------------------------
# Raceway fill (Chapter 9 Table 1) and pull boxes (314.28)
# --------------------------------------------------------------------------
TRADE_IN = {"1/2": 0.5, "3/4": 0.75, "1": 1.0, "1-1/4": 1.25, "1-1/2": 1.5, "2": 2.0, "2-1/2": 2.5, "3": 3.0,
            "3-1/2": 3.5, "4": 4.0}


def pull_box(straight_in=None, angle=None):
    """314.28(A): straight pull 8 x the largest raceway; angle pull 6 x the largest plus the others in the row."""
    if straight_in:
        return 8 * TRADE_IN[straight_in]
    largest, others = angle
    return 6 * TRADE_IN[largest] + sum(TRADE_IN[o] for o in others)


def box_fill(n_12=0, n_10=0, devices=0, clamps=False, egc=True):
    """314.16(B): volume allowances, cubic inches (#12: 2.25, #10: 2.50)."""
    big = 2.50 if n_10 else 2.25
    vol = n_12 * 2.25 + n_10 * 2.50 + devices * 2 * big + (big if clamps else 0) + (big if egc else 0)
    return vol


def ev_conduits(stage, circuits):
    """EV-C1 to EV-C4: each carries the four 2-pole circuits of two pedestals (8 current-carrying conductors, 70 %
    adjustment) and one shared EGC sized for the largest of them (250.122(C)).  1-1/4 in. for all four up to the bid
    set; from Addendum No. 1 the size follows the 40 % fill limit, which the longer #4 runs of EV-C3 and EV-C4 need."""
    rows = []
    for k in range(4):
        pair = list(PEDESTALS)[2 * k:2 * k + 2]
        cs = [c for c in circuits if c.panel == "EVP-1" and c.kind == "EV" and c.desc.split(" ")[0][:-1] in pair]
        n = {}
        for c in cs:
            n[c.wire] = n.get(c.wire, 0) + 2
        egc = max((c.egc for c in cs), key=D.SIZES.index)
        n_all = dict(n)
        n_all[egc] = n_all.get(egc, 0) + 1
        fit, area = D.conduit_for(n_all, [s for s in D.PVC40 if s[0] not in ("3/4", "1")])
        size = fit if corrected(stage) else "1-1/4"
        fill = area / (dict(D.PVC40)[size] / 0.40)
        rows.append(dict(tag=f"EV-C{k + 1}", pair=pair, phase=n, egc=egc, area=area, size=size, fill=fill,
                         length=max(c.length for c in cs)))
    return rows
