"""Cost estimate at each milestone (bid/) and the Contract E bid form.

Quantities are taken off the same model that draws the sheets: fixtures and devices by count, conduit and wire by
the routed lengths, equipment by rating.  Unit material costs and labor units are assumptions (RSMeans was not
available); labor is priced at the Albany County electrician prevailing wage.

usage: python jl_estimate.py
"""
import csv
from collections import OrderedDict
import jl_cad  # noqa: F401
import jl_model as JM
from jl_docs import ROOT, head, table, money, write, STAGE_LABEL, wire

# ---------------------------------------------------------------------------------------------------------------
# rates and markups
# ---------------------------------------------------------------------------------------------------------------
WAGE, WAGE_ADD = 46.50, 2.24          # DOL PRC 2024004153, Albany County, District 1: 07/01/2023 and 06/01/2024
SUPP, SUPP_PCT = 29.91, 0.03          # supplemental benefits: $29.91 + 3 % of wage
BURDEN = 0.17                         # FICA 7.65 %, unemployment insurance about 3.5 %, workers' comp about 6 %
ESC_RATE, ESC_YEARS = 0.035, 3.75     # mid-2024 prices to the construction midpoint, March 2028
GC, OH, PROFIT, BOND = 0.10, 0.10, 0.08, 0.02
NG_ALLOWANCE = 40000                  # National Grid's preliminary figure (fictional), carried from the 90 % set
TRENCH_SUB = 18.0                     # $/LF, trench 30 in. deep, sand bed, backfill, warning tape (subcontract)
DUCTBANK_SUB = 85.0                   # $/LF, concrete-encased service duct bank
PCB_BID = 12                          # PCB ballasts priced up to the bid set; ED-101 presumes 17 (JM.PCB_BASE)


def labor_rate():
    supp = SUPP + SUPP_PCT * WAGE
    burden = BURDEN * (WAGE + WAGE_ADD)
    return dict(wage=WAGE, add=WAGE_ADD, supp=supp, package=WAGE + WAGE_ADD + supp, burden=burden,
                rate=WAGE + WAGE_ADD + supp + burden)


RATE = labor_rate()["rate"]
ESC = (1 + ESC_RATE) ** ESC_YEARS - 1
MARKUP = (1 + GC) * (1 + OH) * (1 + PROFIT) * (1 + BOND)       # direct cost to bid price (mid-2024 $)

# unit costs, mid-2024: (material $, labor hours) per foot
EMT = {"3/4": (1.30, 0.070), "1": (2.10, 0.085), "1-1/4": (3.40, 0.110), "1-1/2": (4.10, 0.130),
       "2": (5.60, 0.160), "2-1/2": (11.0, 0.220), "3": (13.0, 0.260)}
PVC = {"3/4": (0.80, 0.035), "1": (1.10, 0.040), "1-1/4": (1.50, 0.050), "1-1/2": (1.80, 0.055),
       "2": (2.40, 0.065), "2-1/2": (3.80, 0.080), "3": (4.60, 0.095), "4": (6.20, 0.120)}
WIRE = {"14": (0.18, 0.0065), "12": (0.25, 0.0075), "10": (0.40, 0.009), "8": (0.70, 0.012), "6": (1.10, 0.015),
        "4": (1.70, 0.018), "3": (2.10, 0.020), "2": (2.60, 0.022), "1": (3.40, 0.026), "1/0": (4.10, 0.029),
        "2/0": (5.10, 0.033), "3/0": (6.30, 0.038), "4/0": (7.80, 0.042), "250": (9.20, 0.047),
        "300": (10.90, 0.052)}
# luminaires: (material, hours)
LUM = {"A": (480, 2.6), "AE": (760, 2.9), "B": (230, 1.4), "C": (180, 1.1), "CE": (360, 1.3), "D": (150, 1.1),
       "DE": (320, 1.3), "X": (110, 1.1), "EM": (220, 1.1), "XL": (380, 1.8), "S1": (720, 3.0), "CL": (850, 3.5)}
LABOR_FACTOR = 1.15                   # occupied building, phased work, after-hours office work

SYSTEMS = ["Service and distribution", "Standby and emergency power", "Fleet charging", "Fuel island",
           "Lighting and controls", "Garage power and equipment connections", "Fire alarm", "Grounding and bonding",
           "Demolition, lamps and ballasts", "Temporary power and phasing",
           "Studies, testing, commissioning and closeout"]


class Takeoff:
    def __init__(self):
        self.items = []

    def add(self, system, item, qty, unit, mat=0.0, hrs=0.0, sub=0.0, alt="", kind=""):
        if qty <= 0:
            return
        self.items.append(dict(system=system, item=item, qty=qty, unit=unit, mat=mat, hrs=hrs, sub=sub, alt=alt,
                               kind=kind))

    def conduit(self, system, size, route, ft, what, alt=""):
        tab = PVC if route == "PVC" else EMT
        m, h = tab[size]
        self.add(system, f"{size} in. {route} conduit, {what}", round(ft), "LF", m, h, alt=alt, kind="race")

    def cable(self, system, size, ft, what, alt=""):
        m, h = WIRE[size]
        self.add(system, f"{wire(size)} THHN/THWN-2 Cu, {what}", round(ft), "LF", m, h, alt=alt, kind="wire")


def pcb_count(st):
    return JM.PCB_BASE if JM.corrected(st) else PCB_BID


def circuit_conductors(c):
    return 2 if c.poles in (1, 2) else 3


def takeoff(st):
    M = JM.model(st)
    fx, ad = JM.fixed(st), JM.corrected(st)
    T = Takeoff()
    S = SYSTEMS
    F = M["feeders"]

    # 1 service and distribution ------------------------------------------------------------------------------
    s = S[0]
    T.add(s, "Main switchboard MSB, 800 A, 208Y/120 V, 42 kA fully rated, LSI main" +
          (" with ERMS, fused switch for ATS-E" if fx else "") + ", metering section", 1, "EA",
          44500 if fx else 41000, 56)
    for p in ("LP-1", "PP-1", "SP-1"):
        T.add(s, f"Panelboard {p}, 225 A, 42 circuits, 22 kA", 1, "EA", 4200, 18)
    T.add(s, "Panelboard EVP-1, 225 A, 42 circuits, 42 kA", 1, "EA", 5800, 18)
    if fx:
        T.add(s, "Panelboard EP-1, 100 A fusible, Class CF fuses, 18 circuits", 1, "EA", 6000, 14)
    else:
        T.add(s, "Panelboard EP-1, 100 A, 60 A main breaker, 18 circuits", 1, "EA", 2600, 12)
    T.add(s, "Panelboard FIP-1, 125 A, 18 circuits, NEMA 4X", 1, "EA", 3800, 14)
    T.add(s, "Surge protective device at the MSB, Type 1", 1, "EA", 3200, 4)
    T.add(s, "Surge protective device at EP-1 (700.8)", 1, "EA", 1400, 3)
    T.add(s, "Submeter, BMS-readable (EVP-1 and GEN-1 output)", 2, "EA", 1800, 8)
    svc = F["SERVICE"]
    T.add(s, "Service duct bank, 4 x 4 in. PVC, concrete-encased", svc["length"], "LF", sub=DUCTBANK_SUB)
    T.conduit(s, "4", "PVC", 4 * svc["length"], "service lateral (3 sets + 1 spare)")
    T.cable(s, "300", 12 * (svc["length"] + 10), "service lateral")
    for k in ("LP-1", "PP-1", "EVP-1", "ATS-S", "SP-1", "ATS-E", "EP-1", "RTU-1"):
        f = F[k]
        n = 3 if k == "RTU-1" else 4
        sysk = S[1] if k in ("ATS-S", "SP-1", "ATS-E", "EP-1") else s
        T.conduit(sysk, f["conduit"], f["route"], f["length"], f"feeder {k}")
        T.cable(sysk, f["wire"], n * f["sets"] * (f["length"] + 10), f"feeder {k}")
        if f.get("egc"):
            T.cable(sysk, f["egc"], f["length"] + 10, f"feeder {k} EGC")

    # 2 standby and emergency power ---------------------------------------------------------------------------
    s = S[1]
    g = M["gen"]
    T.add(s, f"Generator GEN-1, {g['kw']} kW diesel, Level 1, sound enclosure, {g['tank']} gal double-wall "
             "sub-base tank, battery charger, block heater", 1, "EA", 28000 + 600 * g["kw"], 56 if g["kw"] < 60 else 64)
    if ad:
        T.add(s, f"Sub-base tank of {g['tank']} gal in place of 175 gal (adder)", 1, "EA", 1800)
        T.add(s, "Temporary generator connection TGC-1 with manual transfer switch MTS-1, 60 A, NEMA 3R", 1, "EA",
              3200, 12)
    if fx:
        T.add(s, "Electronic LSI output breakers CB-GE and CB-GS (adder)", 2, "EA", 1250, 1)
        T.add(s, "Load sequencer and generator controls integration", 1, "EA", 2800, 12)
    T.add(s, "Generator rigging and setting (crane)", 1, "LS", sub=3500 if g["kw"] < 60 else 4500)
    T.add(s, "Generator start-up by the manufacturer", 1, "LS", sub=2500)
    T.add(s, "Transfer switch ATS-E, 3-pole, 40 A (100 A frame), Type 10, bypass not required", 1, "EA", 8500, 24)
    T.add(s, "Transfer switch ATS-S, 3-pole, 100 A", 1, "EA", 9500, 24)
    T.add(s, "Remote annunciator (NFPA 110)", 1, "EA", 1500, 6)
    T.add(s, "Generator feeder trench", 30, "LF", sub=TRENCH_SUB)
    for k in ("GEN-ATS-E", "GEN-ATS-S"):
        f = F[k]
        T.conduit(s, f["conduit"], f["route"], f["length"], f"feeder {k}")
        T.cable(s, f["wire"], 4 * (f["length"] + 10), f"feeder {k}")
        T.cable(s, f["egc"], f["length"] + 10, f"feeder {k} EGC")
    T.add(s, "Generator control and annunciator wiring (shielded, in EMT)", 120, "LF", 1.9, 0.07)

    # 3 fleet charging -----------------------------------------------------------------------------------------
    s = S[2]
    peds = list(JM.PEDESTALS)
    base = [p for p in peds if p not in JM.PED_ALT]
    T.add(s, "EV pedestal, dual-port Level 2, 2 x 32 A, networked (EVC-1 to EVC-4)", len(base), "EA", 9500, 12)
    T.add(s, "EV pedestal base, concrete with anchor bolts", len(base), "EA", 900, 4)
    T.add(s, "Energy management system EMS-1 with network module", 1, "EA", 6500, 16)
    T.add(s, "EMS-1 commissioning by the manufacturer", 1, "LS", sub=2500)
    T.add(s, "Handholes HH-1 to HH-4, 17 x 30 in., Tier 15", 4, "EA", 1100, 4)
    under = JM.ev_route_len(peds[-1]) - 80 - 8
    T.add(s, "EV trench from the building to the last pedestal", under, "LF", sub=TRENCH_SUB)
    for r in JM.ev_conduits(st, M["circuits"]):
        T.conduit(s, r["size"], "EMT", 80, f"{r['tag']} inside the building")
        T.conduit(s, r["size"], "PVC", JM.ev_route_len(r["pair"][1]) - 88, f"{r['tag']} underground")
    T.conduit(s, "1", "PVC", under, "EV-D1 data to EMS-1 (empty, pull string)")
    T.conduit(s, "2", "PVC", under, "future spare along the EV trench")
    for c in M["circuits"]:
        if c.panel == "EVP-1" and c.kind == "EV":
            alt = "E-1" if "ALT E-1" in c.desc else ""
            T.cable(s, c.wire, 2 * (c.length + 6), f"{c.desc.split(' ')[0]} circuit", alt=alt)
            T.cable(s, c.egc, c.length + 6, f"{c.desc.split(' ')[0]} EGC", alt=alt)
    alt_n = len(JM.PED_ALT)
    T.add(s, "Alt E-1: EV pedestal, dual-port Level 2 (EVC-5 to EVC-8)", alt_n, "EA", 9500, 12, alt="E-1")
    T.add(s, "Alt E-1: EV pedestal base", alt_n, "EA", 900, 4, alt="E-1")
    T.add(s, "Alt E-1: 2-pole 40 A breakers in EVP-1", 2 * alt_n, "EA", 140, 0.5, alt="E-1")

    # 4 fuel island --------------------------------------------------------------------------------------------
    s = S[3]
    f = F["FIP-1"]
    T.add(s, "Fuel island feeder trench", 141.5, "LF", sub=TRENCH_SUB)
    T.conduit(s, f["conduit"], f["route"], f["length"], "feeder FIP-1")
    T.cable(s, f["wire"], 4 * (f["length"] + 10), "feeder FIP-1")
    T.cable(s, f["egc"], f["length"] + 10, "feeder FIP-1 EGC")
    T.add(s, "Contactor C-FI with emergency shutoff loop relay", 1, "EA", 1400, 8)
    T.add(s, "Emergency shutoff station ESS, maintained, NEMA 4X, with sign", 2, "EA", 650, 4)
    T.add(s, "Sealing fittings (EYS), 3/4 in., poured", 10, "EA", 55, 1.0)
    T.add(s, "FIP-1 equipment rack, stainless strut and hardware", 1, "EA", 1200, 10)
    T.add(s, "Connections to dispensers and submersible pumps", 4, "EA", 120, 3)
    T.add(s, "Bonding at the fuel island (jumpers, bonding locknuts)", 1, "LS", 350, 8)

    # branch circuits by system -------------------------------------------------------------------------------
    for c in M["circuits"]:
        if c.panel == "EVP-1" and c.kind == "EV":
            continue
        if c.kind == "FDR":
            continue
        if c.panel == "FIP-1":
            sysk = S[3]
        elif c.kind == "LTG" or (c.panel == "EP-1" and c.kind != "MISC"):
            sysk = S[4]
        elif c.panel == "EP-1":
            sysk = S[6] if "FACP" in c.desc or "fire" in c.desc.lower() else S[4]
        else:
            sysk = S[5]
        L = c.length
        T.conduit(sysk, c.conduit or "3/4", c.route or "EMT", 0.7 * L, f"branch {c.panel}-{c.num}")
        T.cable(sysk, c.wire, circuit_conductors(c) * (L + 6), f"branch {c.panel}-{c.num}")
        T.cable(sysk, c.egc, L + 6, f"branch {c.panel}-{c.num} EGC")

    # 5 lighting and controls ----------------------------------------------------------------------------------
    s = S[4]
    lc = JM.lum_counts(st)
    for t, (m, h) in LUM.items():
        if t in lc and lc[t]["n"]:
            T.add(s, f"Luminaire type {t}: {JM.FIXTURE_TYPES[t]['desc']}", lc[t]["n"], "EA", m, h)
    T.add(s, "Networked lighting control gateway and programming", 1, "EA", 4500, 24)
    T.add(s, "Networked wall stations", 10, "EA", 180, 1.0)
    T.add(s, "Ceiling and wall occupancy sensors (corridor, lockers, crew room, offices)", 6, "EA", 110, 0.8)
    T.add(s, "UL 924 emergency load control relays (AE, CE, DE zones)", 5, "EA", 220, 1.5)
    T.add(s, "Lot lighting relay panel LCP-1 with photocell and time clock", 1, "EA", 2400, 10)
    T.add(s, "Bucket truck for the pole heads", 1, "LS", sub=1500)
    T.add(s, "Alt E-2: new 25 ft aluminum pole with drilled concrete base (in place of the retrofit)", 6, "EA",
          2800, 8, sub=1800, alt="E-2")
    T.add(s, "Alt E-2: remove existing pole and base", 6, "EA", 0, 3, sub=600, alt="E-2")

    # 6 garage power -------------------------------------------------------------------------------------------
    s = S[5]
    rec = {"GFI": ("GFCI duplex receptacle, 20 A, box and plate", 48, 0.8),
           "DUP": ("Duplex receptacle, 20 A, box and plate", 18, 0.6),
           "CR": ("Ceiling cord reel with GFCI receptacle", 650, 4.0),
           "DED": ("Dedicated receptacle", 35, 0.7),
           "WP": ("Weatherproof GFCI receptacle, in-use cover", 95, 1.0),
           "650": ("Welding receptacle, NEMA 6-50R, 50 A, single-phase (Article 630)", 350, 4.0)}
    cnt = {}
    for kind, *_ in JM.D.RECEPTACLES:
        cnt[kind] = cnt.get(kind, 0) + 1
    for k, (d, m, h) in rec.items():
        T.add(s, d, cnt.get(k, 0), "EA", m, h)
    T.add(s, "Equipment connection with disconnect (doors, unit heaters, fans, lift, compressor, RTU-1, EWH-1, "
             "CU-1)", 17, "EA", 260, 3.5)
    T.add(s, "Exhaust fan interlock and control panel EFC-1", 1, "EA", 1800, 12)
    T.add(s, "Empty conduit with pull string for BMS and EMS connections", 150, "LF", 1.3, 0.055)

    # 7 fire alarm ---------------------------------------------------------------------------------------------
    s = S[6]
    import jl_plans
    FA = jl_plans.FA
    fa = [("Addressable fire alarm control panel FACP-1 with batteries and communicator", 1, 7500, 24),
          ("Manual pull station", len(FA["pulls"]), 120, 1.0), ("Heat detector", len(FA["heat"]), 95, 1.0),
          ("Smoke detector", len(FA["smoke"]), 110, 1.0), ("Horn-strobe", len(FA["hs"]), 160, 1.2),
          ("Strobe", len(FA["st"]), 140, 1.0), ("Duct smoke detector (RTU-1)", 1, 450, 3.0),
          ("Monitor module (GEN-1 and transfer switches)", len(FA["mm"]), 120, 1.0),
          ("Control module (RTU-1 shutdown)", len(FA["cm"]), 130, 1.0)]
    ndev = 0
    for d, n, m, h in fa:
        T.add(s, d, n, "EA", m, h)
        ndev += n
    T.add(s, "Fire alarm cable, FPLP", 55 * ndev, "LF", 0.55, 0.012)
    T.conduit(s, "3/4", "EMT", 0.4 * 55 * ndev, "fire alarm, exposed areas")
    T.add(s, "Programming and NFPA 72 acceptance test by the fire alarm vendor", 1, "LS", sub=4500)
    T.add(s, "Remove the existing two-zone fire alarm system", 1, "LS", 0, 16)

    # 8 grounding ----------------------------------------------------------------------------------------------
    s = S[7]
    T.cable(s, "2/0", 120, "grounding electrode conductors and bonds")
    T.add(s, "Ground rod, 5/8 in. x 10 ft", 3, "EA", 45, 2.0)
    T.add(s, "Exothermic connection", 10, "EA", 38, 0.8)
    T.add(s, "Water-meter bonding jumper", 1, "EA", 90, 2.0)
    T.add(s, "Bond to building steel", 1, "EA", 60, 2.0)
    if not ad:                      # E-103 uses none; dropped by Addendum No. 1
        T.add(s, "Concrete-encased electrode connection at the MSB pad", 1, "EA", 80, 2.0)
    T.add(s, "Intersystem bonding termination", 1, "EA", 95, 1.0)
    T.add(s, "Ground bar in room 102", 1, "EA", 180, 3.0)

    # 9 demolition ---------------------------------------------------------------------------------------------
    s = S[8]
    T.add(s, "Remove the existing 400 A switchboard", 1, "EA", 0, 24, sub=500)
    T.add(s, "Remove existing panels", 5, "EA", 0, 6)
    remove_h = {"E1": 0.8, "E2": 0.4, "E3": 0.4, "E4": 0.35, "E5": 0.3}
    lamps = {"E1": 1, "E2": 3, "E3": 2, "E4": 2, "E5": 0}
    nl = nb = 0
    for t, d, w, n, r in JM.D.EXISTING_LIGHTS:
        T.add(s, f"Remove existing luminaire {t}: {d}", n, "EA", 0, remove_h[t])
        nl += n * lamps[t]
        nb += n if t != "E5" else 0
    T.add(s, "Lamp recycling (fluorescent and metal-halide)", nl, "EA", sub=1.5)
    pcb = pcb_count(st)
    T.add(s, "Non-PCB ballast recycling", nb - pcb, "EA", sub=6.0)
    T.add(s, f"PCB ballast removal and disposal (unit price; {pcb} assumed)", pcb, "EA", 0, 0.3, sub=55)
    T.add(s, "Remove existing wiring, devices and the fuel island feed", 1, "LS", 0, 68)

    # 10 temporary power ---------------------------------------------------------------------------------------
    s = S[9]
    outages = len(__import__("jl_plans").OUTAGES) if fx else 1
    if fx:
        T.add(s, "Temporary generator TG-1, 25 kW towable, one weekend with fuel", 1, "LS", sub=1750)
        T.add(s, "Temporary cords and cam-lok connections", 1, "LS", 1500, 16)
        T.add(s, "Temporary double-throw switch TS-1, 100 A, cam-lok inlet (install and remove)", 1, "EA", 2200, 8)
        T.add(s, "Temporary GFCI distribution box SB-1", 1, "EA", 450, 3)
        T.add(s, "Temporary 400 A feeder, new MSB to SWBD (E) (install and remove)", 1, "LS", 4800, 24)
    T.add(s, f"Saturday outage premium, {outages} outage(s), 6 electricians x 8 h at half the wage",
          outages * 48, "HR", 0, 0, sub=0.5 * (WAGE + WAGE_ADD))

    # 11 studies, testing, closeout ----------------------------------------------------------------------------
    s = S[10]
    T.add(s, "Contractor's short-circuit, coordination and arc-flash studies (26 05 73.13, .16, .19)", 1, "LS",
          sub=9500)
    T.add(s, "Acceptance testing to ANSI/NETA ATS", 1, "LS", sub=12500)
    T.add(s, "Generator acceptance test with load bank (NFPA 110)", 1, "LS", sub=3500)
    T.add(s, "Lighting control functional testing, manufacturer's representative", 1, "LS", 0, 16, sub=2500)
    T.add(s, "Identification, nameplates and arc-flash labels", 1, "LS", 1800, 22)
    T.add(s, "Record drawings, O&M manuals and owner training", 1, "LS", 0, 40)

    # boxes, fittings and supports: 10 % of raceway and wire in each system
    for sysk in S:
        rw = [i for i in T.items if i["system"] == sysk and i["kind"] in ("race", "wire") and not i["alt"]]
        if rw:
            m = sum(i["qty"] * i["mat"] for i in rw) * 0.10
            h = sum(i["qty"] * i["hrs"] for i in rw) * 0.10
            T.add(sysk, "Boxes, fittings, hangers and supports (10 % of raceway and wire)", 1, "LS", m, h)
    return T


def price(T):
    for i in T.items:
        i["mat_t"] = i["qty"] * i["mat"]
        i["hrs_t"] = i["qty"] * i["hrs"] * LABOR_FACTOR
        i["lab_t"] = i["hrs_t"] * RATE
        i["sub_t"] = i["qty"] * i["sub"]
        i["total"] = i["mat_t"] + i["lab_t"] + i["sub_t"]
    return T


def roll(T, alt=""):
    out = OrderedDict((s, dict(mat=0.0, hrs=0.0, lab=0.0, sub=0.0, total=0.0)) for s in SYSTEMS)
    for i in T.items:
        if i["alt"] != alt:
            continue
        o = out[i["system"]]
        o["mat"] += i["mat_t"]
        o["hrs"] += i["hrs_t"]
        o["lab"] += i["lab_t"]
        o["sub"] += i["sub_t"]
        o["total"] += i["total"]
    return out


def summary(st, T):
    sysr = roll(T)
    direct = sum(v["total"] for v in sysr.values())
    gc = direct * GC
    oh = (direct + gc) * OH
    pr = (direct + gc + oh) * PROFIT
    bond = (direct + gc + oh + pr) * BOND
    sub24 = direct + gc + oh + pr + bond
    esc = sub24 * ESC
    cont_pct = JM.CONTINGENCY[st]
    cont = (sub24 + esc) * cont_pct
    ng = NG_ALLOWANCE if JM.fixed(st) else 0
    total = sub24 + esc + cont + ng
    alts = {}
    for a in ("E-1", "E-2"):
        d = sum(v["total"] for v in roll(T, a).values())
        if a == "E-2":       # deduct the base-bid retrofit heads' labor and bucket truck, which the new poles replace
            d -= JM.lum_counts(st)["S1"]["n"] * 1.0 * RATE
        alts[a] = d * MARKUP * (1 + ESC) * (1 + cont_pct)
    return dict(sys=sysr, direct=direct, gc=gc, oh=oh, pr=pr, bond=bond, sub24=sub24, esc=esc, cont=cont,
                cont_pct=cont_pct, ng=ng, total=total, alts=alts,
                hours=sum(v["hrs"] for v in sysr.values()))


def unit_prices():
    """Engineer's estimate of the two bid-form unit prices, with all markups and escalation."""
    f = MARKUP * (1 + ESC)
    trench = (TRENCH_SUB + PVC["1-1/4"][0] + PVC["1-1/4"][1] * RATE) * 1.10 * f
    pcb = (55 + 0.3 * RATE) * f
    return trench, pcb


def ve_options(T, st):
    """Value-engineering options with savings (bid price, escalated, with contingency) and what the owner gives up."""
    f = MARKUP * (1 + ESC) * (1 + JM.CONTINGENCY[st])
    al_items = [i for i in T.items if i["kind"] == "wire" and any(
        f" {k}" in i["item"] for k in ("feeder LP-1", "feeder PP-1", "feeder EVP-1", "feeder ATS-S", "feeder SP-1",
                                       "service lateral", "feeder GEN-ATS-S")) and "EGC" not in i["item"]]
    al_save = sum(i["mat_t"] for i in al_items) * 0.45 - 16 * RATE       # copper to aluminum, less extra lugs time
    mc_items = [i for i in T.items if i["kind"] == "race" and "branch LP-1" in i["item"] and "EMT" in i["item"]]
    mc_save = sum(i["lab_t"] for i in mc_items) * 0.35
    sensor_save = 20 * 60 + 6 * RATE
    return [
        ("VE-1", "Aluminum feeders (AA-8000, compression lugs) in place of copper for the service lateral and the "
                 "feeders of 100 A and more", al_save * f,
         "Larger conductors and some larger conduits; terminations need compression lugs and torque checks; "
         "the owner's standard may prefer copper."),
        ("VE-2", "MC cable in place of EMT for concealed office-wing branch circuits on LP-1", mc_save * f,
         "Less mechanical protection and less room to add circuits later; MF24 26 05 33 must allow it."),
        ("VE-3", "Standalone occupancy sensors in place of networked controls in the corridor and the lockers", sensor_save * f,
         "Those rooms drop off the network: no scheduling, trend data or central override there."),
        ("VE-4", "Defer Alternate E-1 (four more pedestals)", 0.0,
         "Already an alternate: the base bid installs the conduit, so the owner can add the pedestals later."),
    ]


SYS_SHORT = {s: s.split(",")[0] for s in SYSTEMS}


def addendum_changes(T, sm):
    """What Addendum No. 1 does to the base bid, change by change, against the 100 % takeoff."""
    groups = OrderedDict([
        ("260 gal sub-base tank in place of 175 gal", ("Sub-base tank", "Generator GEN-1")),
        ("Temporary generator connection TGC-1 with MTS-1", ("TGC-1",)),
        ("EV-C3 and EV-C4 in 1-1/2 in. conduit", ("EV-C3", "EV-C4")),
        ("Second strip in mechanical room 103", ("Luminaire type C:",)),
        ("17 PCB ballasts in the base bid in place of 12", ("ballast",)),
        ("Concrete-encased electrode connection removed", ("Concrete-encased electrode",))])
    rest = "Boxes, fittings and supports on the changed conduit (10 %)"
    diff = {k: 0.0 for k in [*groups, rest]}
    for sign, t in ((1, T), (-1, price(takeoff("100")))):
        for i in t.items:
            if not i["alt"]:
                k = next((g for g, words in groups.items() if any(w in i["item"] for w in words)), rest)
                diff[k] += sign * i["total"]
    f = MARKUP * (1 + ESC) * (1 + sm["cont_pct"])
    rows = [(k, f"{v:+,.0f}", f"{v * f:+,.0f}") for k, v in diff.items()]
    rows.append(("**Total**", f"**{sum(diff.values()):+,.0f}**", f"**{sum(diff.values()) * f:+,.0f}**"))
    return ["## What the addendum changes", "",
            "Prices of the tank and of TGC-1 are assumptions, like the other unit costs.", "",
            table(["Change", "Direct cost, $", "In the base bid, $"], rows, ["l", "r", "r"]), "",
            "The CB-GS setting, the sequence times and the corrected wording cost nothing.", ""]


def estimate_doc(st, T, prev=None):
    sm = summary(st, T)
    stem = JM.stem(st)
    lr = labor_rate()
    rows = []
    for k, (s, v) in enumerate(sm["sys"].items(), 1):
        d = ""
        if prev:
            pv = prev["sys"][s]["total"]
            d = f"{v['total'] - pv:+,.0f}" if abs(v["total"] - pv) >= 1 else "0"
        rows.append((k, s, money(v["mat"]), f"{v['hrs']:,.0f}", money(v["lab"]), money(v["sub"]),
                     money(v["total"]), d) if prev else
                    (k, s, money(v["mat"]), f"{v['hrs']:,.0f}", money(v["lab"]), money(v["sub"]), money(v["total"])))
    hdr = ["#", "System", "Material", "Labor hours", "Labor", "Subcontract", "Direct cost"] + (
        [f"Change from {prev['st']} %"] if prev else [])
    tot = ["", "**Direct cost**", money(sum(v["mat"] for v in sm["sys"].values())), f"{sm['hours']:,.0f}",
           money(sum(v["lab"] for v in sm["sys"].values())), money(sum(v["sub"] for v in sm["sys"].values())),
           f"**{money(sm['direct'])}**"] + ([f"{sm['direct'] - prev['direct']:+,.0f}"] if prev else [])
    rows.append(tot)
    budget = JM.PROJECT["budget_e"]
    mk = [("Direct cost (mid-2024 prices)", money(sm["direct"])),
          (f"General conditions, {GC * 100:.0f} %", money(sm["gc"])),
          (f"Overhead, {OH * 100:.0f} %", money(sm["oh"])),
          (f"Profit, {PROFIT * 100:.0f} %", money(sm["pr"])),
          (f"Bonds and insurance, {BOND * 100:.0f} %", money(sm["bond"])),
          ("**Subtotal, mid-2024**", f"**{money(sm['sub24'])}**"),
          (f"Escalation to the construction midpoint (March 2028), {ESC_RATE * 100:.1f} %/yr for "
           f"{ESC_YEARS} years = {ESC * 100:.1f} %", money(sm["esc"])),
          (f"Design contingency, {sm['cont_pct'] * 100:.0f} %", money(sm["cont"])),
          ("National Grid service upgrade allowance (bid form)",
           money(sm["ng"]) if sm["ng"] else "**Not carried** (no figure from National Grid yet)"),
          ("**Estimated base bid**", f"**{money(sm['total'])}**"),
          ("Electrical budget", money(budget)),
          ("**Margin under (over) the budget**", f"**{money(budget - sm['total'])}** "
                                                  f"({(budget - sm['total']) / budget * 100:.0f} %)")]
    alts = [("Alternate E-1: four more dual-port pedestals on the base-bid conduit", money(sm["alts"]["E-1"])),
            ("Alternate E-2: new lot poles and bases in place of LED heads on the existing poles",
             money(sm["alts"]["E-2"])),
            ("**Base bid with both alternates**", f"**{money(sm['total'] + sum(sm['alts'].values()))}**")]
    up_t, up_p = unit_prices()
    agg = OrderedDict()
    for i in T.items:
        if i["kind"] in ("race", "wire"):
            key = (i["system"], i["item"].split(", ")[0], i["alt"])
        else:
            key = (i["system"], i["item"], i["alt"], id(i))
        a = agg.setdefault(key, dict(i, qty=0.0, total=0.0, runs=0))
        a["qty"] += i["qty"]
        a["total"] += i["total"]
        a["runs"] += 1
    items = []
    for key, i in agg.items():
        name = i["item"] if i["kind"] not in ("race", "wire") else (
            f"{key[1]} ({i['runs']} run{'s' if i['runs'] > 1 else ''})")
        if i["alt"] and "Alt" not in name:
            name += f" (Alt {i['alt']})"
        items.append((SYSTEMS.index(i["system"]) + 1, name, f"{i['qty']:,.0f}" if i["qty"] >= 10 else f"{i['qty']:g}",
                      i["unit"], f"{i['mat']:,.2f}" if i["mat"] else "",
                      f"{i['hrs']:.3f}".rstrip("0").rstrip(".") if i["hrs"] else "",
                      f"{i['sub']:,.2f}" if i["sub"] else "", money(i["total"])))
    items.sort(key=lambda r: r[0])
    over = sm["total"] > budget
    ve = ve_options(T, st)
    ve_rows = [(k, d, money(s) if s else "n/a", g) for k, d, s, g in ve]
    text = [head(f"Cost estimate, {STAGE_LABEL[st]}", st,
                 f"Engineer's estimate of the Contract E base bid, alternates and unit prices, with "
                 f"{sm['cont_pct'] * 100:.0f} % design contingency."),
            "## Result", "",
            f"Estimated base bid **{money(sm['total'])}** against the **{money(budget)}** electrical budget: "
            + ("**over budget**; value-engineering options are listed below." if over else
               f"**{money(budget - sm['total'])} under**, with both alternates "
               + ("affordable." if sm["total"] + sum(sm["alts"].values()) <= budget else
                  "together above the budget.")),
            "",
            table(["Item", "Amount"], mk, ["l", "r"]),
            ""] + (addendum_changes(T, sm) if JM.corrected(st) else []) + [
            "## Direct cost by system", "",
            "Each system in the brief's scope has its own line. Labor is priced at the rate built up below; "
            "subcontract covers trenching, rentals, testing agencies and manufacturers' services.",
            "",
            table(hdr, rows, ["r", "l", "r", "r", "r", "r", "r"] + (["r"] if prev else [])),
            "",
            "## Alternates and unit prices", "",
            table(["Item", "Estimate"], alts, ["l", "r"]),
            "",
            table(["Unit price", "Engineer's estimate"], [
                ("Trench with one 1-1/4 in. PVC conduit, 30 in. cover, per linear foot (quantities that differ "
                 "from the drawings)", f"${up_t:,.2f}/LF"),
                ("Removal and disposal of a PCB ballast, each", f"${up_p:,.2f}")], ["l", "r"]),
            "",
            "## Labor rate", "",
            "Albany County is in the Department of Labor's District 1 for electricians (prevailing rate schedule "
            "PRC 2024004153, Albany County, published April 2024). Labor Law Article 8 requires these rates on this "
            "public work.",
            "",
            table(["Component", "$/h"], [
                ("Journeyman wage (07/01/2023)", f"{lr['wage']:.2f}"),
                ("Increase from 06/01/2024, allocation between wage and supplements pending (carried as wage)",
                 f"{lr['add']:.2f}"),
                ("Supplemental benefits, $29.91 + 3 % of the wage", f"{lr['supp']:.2f}"),
                ("**Prevailing wage package**", f"**{lr['package']:.2f}**"),
                (f"Payroll burden on the wage, {BURDEN * 100:.0f} % (FICA, unemployment insurance, workers' "
                 "compensation)", f"{lr['burden']:.2f}"),
                ("**Cost per labor hour, mid-2024**", f"**{lr['rate']:.2f}**"),
                ("At the construction midpoint (escalated)", f"{lr['rate'] * (1 + ESC):.2f}"),
            ], ["l", "r"]),
            "",
            "Every hour is priced at the journeyman rate. Registered apprentices at the schedule's ratios would "
            "lower the blended rate, so this is on the high side. Saturday outage work carries a separate premium "
            "line (system 10); the schedule calls for double time after 10 hours on a Saturday, which the "
            "4-hour outage windows avoid. Get the current schedule from the Department of Labor for the actual "
            "bid date: the 2024 rates here are out of date and the escalation only approximates the change.",
            "",
            "## Value engineering", "",
            ("The estimate is over the budget. These options close the gap:" if over else
             "The estimate is under the budget, so nothing has to be cut. These options are priced and held in "
             "reserve in case bids come in high:"),
            "",
            table(["Option", "Change", "Saving", "What the owner gives up"], ve_rows, ["l", "l", "r", "l"]),
            "",
            "## Basis and limits", "",
            "- **Quantities** come from the design model that draws the sheets: luminaires, devices and equipment by "
            "count, conduit and wire by routed length plus 10 ft of make-up for each feeder and 6 ft for each branch "
            "circuit, branch-circuit conduit at 70 % of the circuit length for shared home runs, trenches by "
            "measured length. The full takeoff is in the CSV next to this file. AutoCAD counted the blocks in every "
            "DWG during the build and matched the drawings block for block, and each plan DWG carries a COUNT table "
            "(dwg/autocad-build-log.md)." + (" The sheets the addendum reissues have not been through that count unless "
                                             "the build log lists them." if JM.corrected(st) else ""),
            "- **Unit costs are assumptions.** The brief calls for RSMeans unit costs adjusted with the Albany city "
            "cost index. RSMeans was not available, so material prices are typical mid-2024 distributor prices and "
            "labor units are typical installation hours, both set by judgment. Replace them with RSMeans "
            "(Electrical Costs, with the Albany city cost index) before relying on the totals. Labor is priced "
            "directly at the prevailing wage, which takes the place of the city cost index for labor.",
            f"- **Labor factor.** Every labor unit is multiplied by {LABOR_FACTOR:.2f} for work in an occupied "
            "building: phased areas, after-hours work in the office wing and protection of the bays in use.",
            "- **Sales tax** is not included: materials for a capital improvement to a state facility are exempt.",
            "- **Not in Contract E:** concrete pads, paving and curb repair, cutting and patching, and door "
            "hardware (Contract G, E-002); National Grid's own work, except through the allowance.",
            "- **Alternates** carry the same markups, escalation and contingency as the base bid. Alternate E-2 is "
            "the added cost of new poles over the base-bid retrofit heads.",
            ""]
    if st == "30":
        text.append("- **Quantities at 30 %.** Lighting, power and fire alarm have no plans yet; their quantities come "
                    "from the preliminary layouts behind the load study and lighting check.")
    if st in ("30", "60"):
        text.append("- **National Grid's charges are not included.** The service request asks National Grid for "
                    "a preliminary figure; until it arrives the estimate carries nothing for it (review comment 12 "
                    "at 60 %).\n")
    else:
        text.append(f"- **National Grid allowance** of {money(NG_ALLOWANCE)} is the utility's preliminary figure "
                    "for the service upgrade (fictional, in answer to the service request), carried as a fixed "
                    "allowance on the bid form with no markup or escalation (01 21 00).\n")
    text += ["## Takeoff", "",
             f"Mid-2024 unit prices; labor hours before the {LABOR_FACTOR:.2f} factor. Conduit and wire are "
             f"summed by size here; every run is listed in [estimate-{stem}-takeoff.csv](estimate-{stem}-takeoff.csv).",
             "",
             table(["Sys", "Item", "Qty", "Unit", "Material/unit", "Hours/unit", "Sub/unit", "Direct cost"], items,
                   ["r", "l", "r", "l", "r", "r", "r", "r"]), ""]
    write(f"bid/estimate-{stem}.md", "\n".join(text))
    with open(ROOT / "bid" / f"estimate-{stem}-takeoff.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["system", "item", "alternate", "qty", "unit", "material_per_unit", "labor_hours_per_unit",
                    "subcontract_per_unit", "material", "labor_hours", "labor", "subcontract", "direct_cost"])
        for i in T.items:
            w.writerow([i["system"], i["item"], i["alt"], round(i["qty"], 1), i["unit"], round(i["mat"], 2),
                        round(i["hrs"], 3), round(i["sub"], 2), round(i["mat_t"], 2), round(i["hrs_t"], 2),
                        round(i["lab_t"], 2), round(i["sub_t"], 2), round(i["total"], 2)])
    sm["st"] = st
    return sm


def lighting_cost(T, st):
    """Installed cost of the interior lighting retrofit for the energy memo (bid price, escalated, no contingency)."""
    f = MARKUP * (1 + ESC)
    d = sum(i["total"] for i in T.items if not i["alt"] and (
        (i["system"] == SYSTEMS[4] and "pole" not in i["item"] and "Bucket" not in i["item"]
         and "type S1" not in i["item"] and "type CL" not in i["item"] and "LCP-1" not in i["item"])
        or (i["system"] == SYSTEMS[8] and ("luminaire" in i["item"] or "ballast" in i["item"]
                                           or "Lamp" in i["item"]))))
    return d * f


def bid_form(sm):
    up_t, up_p = unit_prices()
    p = JM.PROJECT
    text = [head("Contract E bid form", JM.ADDENDUM, "Form of proposal for the electrical prime contract, as revised by "
                 "Addendum No. 1. Bidders fill in the blanks; the engineer's estimate for each line is in the "
                 "right-hand column for the portfolio reader and is not part of the form."),
            f"**Project:** {p['name']}, {p['facility']} (fictional), Project {p['number']}  ",
            "**Contract:** E, Electrical (separate prime contract under State Finance Law 135)  ",
            "**Bidder:** ______________________________  **Date:** ______________",
            "",
            "The bidder has examined the Contract E drawings (E-001 to FA-101, 19 sheets) and the Contract E project "
            "manual, including Addenda ____ to ____, and proposes to furnish all labor, materials, equipment and "
            "services for the Contract E work for the sums below.",
            "",
            "## 1. Base bid (lump sum)", "",
            table(["Item", "Bidder's price", "Engineer's estimate"], [
                ("All Contract E work shown and specified, **excluding** the allowance in section 3", "$__________",
                 money(sm["total"] - sm["ng"]))], ["l", "r", "r"]),
            "",
            "## 2. Alternates (add to the base bid; 01 23 00)", "",
            table(["Alternate", "Description", "Bidder's add", "Engineer's estimate"], [
                ("E-1", "Furnish and install four more dual-port Level 2 pedestals (EVC-5 to EVC-8) on the conduit "
                        "installed under the base bid, with bases, conductors and breakers in EVP-1", "$__________",
                 money(sm["alts"]["E-1"])),
                ("E-2", "Furnish and install six new 25 ft lot poles on new drilled bases, with LED heads, in place "
                        "of the LED retrofit heads on the existing poles; remove the existing poles and bases",
                 "$__________", money(sm["alts"]["E-2"]))], ["c", "l", "r", "r"]),
            "",
            "The owner may accept the alternates in any order, within 60 days of the bid opening.",
            "",
            "## 3. Allowance (included in the contract sum; 01 21 00)", "",
            table(["Allowance", "Amount", "Use"], [
                ("National Grid service upgrade charges", f"{money(NG_ALLOWANCE)} (fixed by the owner)",
                 "National Grid's charges for the 800 A service: CT metering, secondary terminations at T-1, the "
                 "work order and a contingency for a transformer change. Paid at National Grid's invoice with no "
                 "markup; the unused balance returns to the owner by change order.")]),
            "",
            "**Total of base bid and allowance:** $__________",
            "",
            "## 4. Unit prices (01 21 00)", "",
            "The brief's section list has no 01 22 00, so the unit prices are administered under 01 21 00. Each "
            "includes overhead and profit.", "",
            table(["Unit price", "Unit", "Add", "Deduct", "Engineer's estimate"], [
                ("Trench with one 1-1/4 in. PVC conduit, 30 in. cover, warning tape and backfill, for lengths that "
                 "differ from the drawings", "LF", "$______", "$______", f"${up_t:,.2f}"),
                ("Removal, packaging and disposal of a ballast containing PCBs, with the manifest to the owner "
                 f"(base bid includes {JM.PCB_BASE})", "EA", "$______", "$______", f"${up_p:,.2f}")],
                  ["l", "c", "r", "r", "r"]),
            "",
            "## 5. Prevailing wage", "",
            "This is public work under Labor Law Article 8. The bidder shall pay at least the prevailing rates in the "
            "Department of Labor schedule for this project (Albany County; PRC number issued for the project), "
            "including supplements, and shall keep certified payrolls.",
            "",
            "## 6. Participation goals", "",
            table(["Program", "Goal (assumed for this exercise)", "Basis"], [
                ("Minority-owned business enterprises (MBE)", "15 %", "Executive Law Article 15-A"),
                ("Women-owned business enterprises (WBE)", "15 %", "Executive Law Article 15-A"),
                ("Service-disabled veteran-owned businesses (SDVOB)", "6 %", "Executive Law Article 17-B"),
            ]),
            "",
            "The agency sets the actual goals for each contract; these values are placeholders for the exercise. The "
            "bidder submits a utilization plan with the bid.",
            "",
            "## 7. Bidder's statements", "",
            "- [ ] Bid bond or certified check for 5 % of the base bid attached.",
            "- [ ] Non-collusive bidding certification (State Finance Law 139-d).",
            "- [ ] Iran Divestment Act certification (State Finance Law 165-a).",
            "- [ ] MWBE utilization plan and SDVOB utilization plan.",
            "- [ ] Prior non-responsibility determinations disclosed (State Finance Law 139-j and 139-k).",
            "",
            "Signed: ______________________________  Title: ______________________",
            ""]
    write("bid/bid-form.md", "\n".join(text))


def bid_readme(sms):
    rows = []
    for st in JM.ISSUES:
        sm = sms[st]
        rows.append((f"[{STAGE_LABEL[st]}](estimate-{JM.stem(st)}.md)", f"{sm['cont_pct'] * 100:.0f} %",
                     money(sm["total"]), money(JM.PROJECT["budget_e"] - sm["total"]),
                     money(sm["alts"]["E-1"]), money(sm["alts"]["E-2"])))
    write("bid/README.md", "\n".join([
        "# Bid package and estimates", "",
        "> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are "
        "fictional. Not for construction.", "",
        "- [Contract E bid form](bid-form.md): base bid, Alternates E-1 and E-2, unit prices, the National Grid "
        "allowance, prevailing wage and participation goals.",
        "- Estimates at each milestone and for [Addendum No. 1](../milestones/A1/addendum-01.md), each with a takeoff "
        "CSV. The bid form carries the addendum's figures:", "",
        table(["Estimate", "Contingency", "Base bid", "Under budget by", "Alt E-1", "Alt E-2"], rows,
              ["l", "r", "r", "r", "r", "r"]),
        "",
        "Unit costs are assumptions in place of RSMeans (see each estimate's basis section). Labor is at the "
        "Albany County electrician prevailing wage.", ""]))


def main():
    sms, prev = {}, None
    for st in JM.ISSUES:
        T = price(takeoff(st))
        sm = estimate_doc(st, T, prev)
        sms[st] = sm
        prev = sm
        if st == "90":
            import jl_docs
            jl_docs.energy_memo(lighting_cost(T, st))
        print(st, f"direct {sm['direct']:,.0f}  hours {sm['hours']:,.0f}  total {sm['total']:,.0f}  "
                  f"E-1 {sm['alts']['E-1']:,.0f}  E-2 {sm['alts']['E-2']:,.0f}  lighting {lighting_cost(T, st):,.0f}")
    bid_form(sms[JM.ADDENDUM])
    bid_readme(sms)
    return sms


if __name__ == "__main__":
    main()
