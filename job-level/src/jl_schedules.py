"""Schedule sheets of the job-level set: E-602 panel schedules, E-603 lighting, E-604 feeders and equipment."""
import re
from jl_cad import JLSheet, notes, wtable, wnotes, cloud_table
import jl_model as JM
from jl_plans import MODEL

PH = "ABC"


def kA(a):
    return f"{a / 1000:.1f} kA"


def phase_of(n):
    return PH[((n - 1) // 2) % 3]


ABBR = [("Receptacles", "Recept."), ("Lighting", "Ltg"), ("overhead door operator", "OH door"),
        ("garage exhaust fan", "exhaust fan"), ("air compressor", "air compressor"), ("vehicle lift", "lift"),
        ("Level 2 port", "L2 port"), ("Unit heater blowers", "UH blowers"), ("ductless cooling unit", "cooling"),
        ("dispenser electronics", "dispenser"), ("fuel management terminal", "fuel mgmt"),
        ("submersible pump", "STP"), ("garage", "gar."), ("supervisor", "superv."), ("energy management", "EV mgmt"),
        ("controller", "ctrl"), ("Egress lighting", "Egress ltg"), ("exterior egress lights", "ext. egress"),
        ("fire alarm control unit", "fire alarm"), ("Emergency lighting control relays", "ALCR relays"),
        ("welding receptacle NEMA 6-50R", "welding 6-50R"), ("water heater", "water heater"),
        ("electric unit heater", "unit heater"), ("Lot lighting", "Lot ltg"), ("Exterior wall packs", "Wall packs"),
        ("network gateway", "gateway"), ("Lighting control panel", "LCP")]


def short(c):
    d = c.desc
    flags = []
    if c.gfci and "GFCI" not in d.split(" (")[0]:
        flags.append("GFCI")
    if "ALT E-1" in d:
        flags.append("ALT E-1")
    if "via C-FI" in d:
        flags.append("C-FI")
    base = d.split(" (")[0]
    for a, b in ABBR:
        base = base.replace(a, b)
    return base + (" (" + ", ".join(flags) + ")" if flags else "")


def wire_str(c):
    return f"#{c.wire}" + (f" #{c.egc}G" if c.egc != c.wire else "")


def bkr_str(c):
    t = {"FUSE-CF": "F", "CB-GFCI": "GF"}.get(c.ocpd_type, "")
    return f"{c.ocpd}/{c.poles}{t}"


def panel_schedule(s, x, y, M, spec, name, cloud=None):
    info = JM.PANEL_INFO[name]
    sp = spec[name]
    pm = M["panels"][name]
    fd = M["feeders"].get(name)
    afc = M["fault300"]["points"][name]["total"]
    cs = {c.num: c for c in M["circuits"] if c.panel == name}
    occ = {}
    for c in cs.values():
        for k in range(c.poles):
            occ[c.num + 2 * k] = (c, k)
    W = [0.3, 2.35, 0.48, 0.5, 0.72]
    tot = sum(W) * 2 + 0.26
    s.R(x, y - 0.72, x + tot, y, "E-ANNO-TABL", lw=35)
    s.T(f"PANEL {name}", x + 0.08, y - 0.17, 0.14, "ML", True)
    s.T(f"{info['desc'].upper()}   {info['loc'].upper()}", x + 1.5, y - 0.17, 0.085, "ML", maxw=tot - 1.6)
    s.T(f"208Y/120 V 3PH 4W   {sp['bus']} A BUS   {sp['main'].upper()}   {sp['aic'] // 1000 if sp['aic'] < 200000 else 200} "
        f"kA {'SCCR' if name == 'EP-1' and JM.fixed(M['stage']) else 'AIC'}   {info['mount'].upper()}",
        x + 0.08, y - 0.4, 0.085, "ML", maxw=tot - 0.16)
    if fd:
        egc = f" + #{fd['egc']}G" if fd.get("egc") else ""
        src = sp["fed"]
        s.T(f"FED FROM {src}: {fd['ocpd']} A, 4 #{fd['wire']}{egc} CU IN {fd['conduit']} IN.   AFC {kA(afc)} (300 kVA)",
            x + 0.08, y - 0.6, 0.085, "ML", maxw=tot - 0.16)
    rows = [("CKT", "DESCRIPTION", "VA", "BKR", "WIRE", "PH", "WIRE", "BKR", "VA", "DESCRIPTION", "CKT")]
    for r in range(info["spaces"] // 2):
        L, R = 2 * r + 1, 2 * r + 2
        cells = []
        for n in (L, R):
            if n in occ:
                c, k = occ[n]
                cells.append((str(n), short(c) if k == 0 else "  --", f"{c.va / c.poles:,.0f}",
                              bkr_str(c) if k == 0 else "", wire_str(c) if k == 0 else ""))
            else:
                spare = n <= info["spaces"] - 6
                cells.append((str(n), "SPARE" if spare else "SPACE", "", "20/1" if spare else "", ""))
        a, b = cells
        rows.append((a[0], a[1], a[2], a[3], a[4], phase_of(L), b[4], b[3], b[2], b[1], b[0]))
    cols = W + [0.26] + W[::-1]
    yb = s.table(x, y - 0.72, cols, rows, rh=0.19, h=0.08,
                 aligns=["MC", "ML", "MR", "MC", "MC", "MC", "MC", "MC", "MR", "ML", "MC"])
    ph = pm["phase_va"]
    used, free = sp["used"], sp["free"]
    spare_cap = 1 - pm["amps"] / sp["bus"]
    s.T(f"CONNECTED: A {ph['A']:,.0f}  B {ph['B']:,.0f}  C {ph['C']:,.0f} VA   TOTAL {pm['connected']:,.0f} VA",
        x + 0.08, yb - 0.17, 0.085, "ML", maxw=tot)
    s.T(f"DEMAND {pm['demand']:,.0f} VA = {pm['amps']:.0f} A (125 % CONTINUOUS, "
        f"{'220.47' if JM.corrected(M['stage']) else '220.44'}, 25 % LARGEST MOTOR)"
        + (" AT EMS SETPOINT" if name == "EVP-1" else ""), x + 0.08, yb - 0.36, 0.085, "ML", maxw=tot)
    s.T(f"SPARE CAPACITY {spare_cap * 100:.0f} % OF {sp['bus']} A BUS ({'OK' if spare_cap >= 0.25 else 'BELOW 25 %'})."
        f"  SPACES: {used} POLES USED, {free} FREE = {free / used * 100:.0f} % "
        f"({'OK' if sp['spare_ok'] else 'BELOW 25 %'})", x + 0.08, yb - 0.55, 0.085, "ML", True, maxw=tot)
    if name == "LP-1":                       # Addendum No. 1: the second strip in room 103 is on LP-1-11
        s.ad_cloud(x - 0.05, y - 0.75 - 7 * 0.19, x + sum(W) + 0.03, y - 0.69 - 6 * 0.19, 5, arc=0.15,
                   label_at=(x - 0.05, y + 0.12))
        s.ad_cloud(x - 0.05, yb - 0.47, x + tot + 0.05, yb - 0.02, 5, arc=0.15, label_at=(x + tot - 0.75, yb - 0.6))
    if cloud:
        s.rc_cloud(x - 0.12, yb - 0.75, x + tot + 0.12, y + 0.12, cloud, label_at=(x + tot - 0.2, y + 0.3))
    return yb - 0.66, tot


def msb_schedule(s, x, y, M):
    F, dev = M["feeders"], M["devices"]
    fs = M["fault300"]["points"]
    fx = JM.fixed(M["stage"])
    ls = M["load"]
    rows = [("SECT.", "DEVICE", "RATING", "LOAD SERVED", "FEEDER", "DESIGN A")]
    rows.append(("1", "Utility metering (National Grid CTs, ESB 750)", "-", "-", "-", "-"))
    rows.append(("2", dev["msb_main"]["desc"] + (", LSI, STPU 6x, STD 0.3 s, INST 12x" if fx else ""), "800 A 3P",
                 "Whole building", "3 sets 4 x 300 kcmil", f"{ls['amps']:.0f}"))
    feeds = [("LP-1", "Panel LP-1, lighting and office power"), ("PP-1", "Panel PP-1, garage power"),
             ("EVP-1", "Panel EVP-1, fleet EV charging (EMS)"), ("RTU-1", "RTU-1 rooftop unit (MCA 38 A)"),
             ("ATS-S", "ATS-S, optional standby (Art. 702)"), ("ATS-E", "ATS-E, emergency (Art. 700)")]
    for k, (n, d) in enumerate(feeds):
        f = F[n]
        rat = f"{f['ocpd']} A 3P" if n != "ATS-E" else (
            f"60 A SW, {f['ocpd']} A J" if fx else f"{f['ocpd']} A 3P")
        egc = f" #{f['egc']}G" if f.get("egc") else ""
        rows.append(("3", d, rat, n, f"4 #{f['wire']}{egc}" if n != "RTU-1" else f"3 #{f['wire']}{egc}",
                     f"{f['demand_amps']:.0f}"))
    rows.append(("3", "Space with bus provisions: 60 kW heat pump (owner's 10-year plan)", "225 A 3P", "Future",
                 "-", "(in study)"))
    rows.append(("3", "Spare breaker", "100 A 3P", "-", "-", "-"))
    rows.append(("3", "SPD, Type 1, 200 kA SCCR (by choice, not required by 230.67)" if JM.corrected(M["stage"]) else
                 "SPD, Type 1, 200 kA SCCR (230.67)", "60 A 3P", "-", "-", "-"))
    yb = wtable(s, x, y, [0.55, 5.2, 1.3, 1.1, 1.75, 0.8], rows, h=0.085,
                title="SWITCHBOARD MSB: 800 A, 208Y/120 V, 3PH 4W, " + ("42 kA FULLY RATED" if fx else "RATING TBD")
                + f", AFC {kA(fs['MSB']['total'])}", aligns=["MC", "ML", "MC", "MC", "MC", "MC"], min_rh=0.2)
    cloud_table(s, 9, [len(rows) - 1], pad=0.03, addendum=True)
    spare = 1 - ls["amps"] / 800
    s.T(f"SERVICE LOAD (220.87): {ls['amps']:.0f} A CALCULATED, {ls['with_spare']:.0f} A WITH 25 % SPARE; "
        f"SPARE CAPACITY {spare * 100:.0f} % OF 800 A", x, yb - 0.2, 0.09, "ML", True)
    return yb - 0.3


def e602(out, stage):
    M = MODEL(stage)
    s = JLSheet("E-602", "PANEL SCHEDULES", "NONE", "E-602_Panel_Schedules", stage, first="60")
    s.title_block(["Switchboard and every panel, with loads,", "spare spaces and 25 % spare capacity."])
    spec = JM.panel_spec(stage, M)
    y0 = 23.2
    x = 0.8
    b1 = []
    for name in ("LP-1", "PP-1", "EVP-1"):
        yb, w = panel_schedule(s, x, y0, M, spec, name)
        b1.append(yb)
        x += w + 0.35
    y1 = min(b1) - 0.4
    x = 0.8
    b2 = []
    for name in ("SP-1", "EP-1", "FIP-1"):
        cl = {"EP-1": 2, "FIP-1": 6}.get(name) if stage == "90" else None
        yb, w = panel_schedule(s, x, y1, M, spec, name, cloud=cl)
        b2.append((yb, x, w))
        x += w + 0.35
    # MSB under the two short schedules
    yb_ep = b2[1][0]
    ym = msb_schedule(s, b2[1][1], yb_ep - 0.45, M)
    if stage == "90":
        s.rc_cloud(b2[1][1] - 0.15, ym - 0.15, b2[1][1] + 10.85, yb_ep - 0.12, 1, label_at=(b2[1][1] + 10.95, yb_ep - 0.2))
    notes(s, "NOTES", [
        "1. Breaker column: trip/poles; F = Class CF fuse in a fusible panelboard; GF = GFCI breaker. Wire column shows "
        "the phase conductor and, where different, the EGC.",
        "2. Conductors upsized for voltage drop carry EGCs increased in proportion (250.122(B)). Voltage drop on E-604.",
        "3. Every panel keeps free spaces for at least 25 % more poles than it uses, and 25 % of its bus rating unused."
        if JM.corrected(stage) else
        "3. Every panel keeps at least 25 % of its used poles free as spaces and 25 % of its bus rating unused.",
        "4. Panelboard short-circuit ratings exceed the 300 kVA case at each bus by at least 10 % (E-601).",
        "5. Typed directories in each panel (408.4(A)); EP-1 and SP-1 marked as emergency and standby (700.10(A)).",
    ], 0.8, b2[0][0] - 0.35, 9.1, h=0.085, dy=0.16, wrap=100)
    s.save(out / f"{s.fname}.dxf")
    return s


# ==========================================================================================
# E-603 Lighting fixture and control schedules
# ==========================================================================================
FIX_CTRL = {
    "A": ("Zone G1-G4: luminaire sensors (occupancy, daylight in the south row), LCP-1 schedule, LV stations",
          "-"),
    "AE": ("Same as A through ALCR", "Full output on loss of normal power to its zone (UL 924 ALCR, EP-1)"),
    "B": ("Occupancy (crew) or vacancy (offices), daylight dimming in the sidelit zone", "-"),
    "C": ("Toggle switch (electrical, mechanical, radio/IT rooms)", "-"),
    "CE": ("Toggle switch through ALCR", "EP-1, on at full on loss of normal"),
    "D": ("Occupancy sensor, 20 min time delay", "-"), "DE": ("Same as D through ALCR", "EP-1"),
    "X": ("Unswitched", "EP-1, LED, no battery"), "EM": ("Unswitched, self-test", "90-minute battery"),
    "XL": ("Unswitched", "EP-1"), "S1": ("LCP-1 astronomic schedule via contactor C-LOT, 50 % after 11 p.m.", "-"),
    "CL": ("Photocell at FIP-1, ahead of C-FI", "-"),
}
ZONES = [
    ("G1-G4", "Repair garage, one zone per bay", "A, AE", "Occupancy: on to 100 % with occupancy, to 20 % after 15 min "
     "vacant, off after 30 min outside the LCP-1 schedule. South row dims with daylight (continuous dimming). LV "
     "stations at both garage entries: on, off and raise/lower. AE units follow the zone, full on if normal fails."),
    ("Z1", "Corridor 101", "D, DE", "Occupancy: on to 100 %, to 50 % after 15 min vacant (C405.2.1.3 corridor)."),
    ("Z4, Z5", "Men's and women's lockers", "D, DE", "Occupancy: auto on, off 20 min after vacancy."),
    ("Z6", "Crew room 106", "B", "Occupancy: auto on to 50 %, raise at the switch; daylight dimming in the sidelit row."),
    ("Z7, Z8", "Supervisor 107, records 108", "B", "Vacancy: manual on, auto off 20 min after vacancy; daylight "
     "dimming where sidelit."),
    ("SW2, SW3, SW9", "Rooms 102, 103, 109", "C, CE", "Toggle switches (C405.2.1 exception for electrical and "
     "mechanical rooms); CE strips go to full on loss of normal."),
    ("LOT", "Lot poles P-1 to P-6", "S1", "Astronomic on at dusk, 50 % from 11 p.m. to 5 a.m. (C405.2.6), off at dawn."),
    ("CANOPY", "Fuel island canopy", "CL", "Photocell on, owner's schedule override; stays on when C-FI opens."),
]


def e603(out, stage):
    M = MODEL(stage)
    s = JLSheet("E-603", "LIGHTING FIXTURE AND\nCONTROL SCHEDULES", "NONE", "E-603_Lighting_Schedules", stage,
                first="60")
    s.title_block(["Fixture types with wattage and lumens,", "emergency units, control sequences and the",
                   "lighting power and illuminance checks."])
    lc = JM.lum_counts(stage)
    rows = [("TYPE", "DESCRIPTION", "LUMENS", "WATTS", "VOLTS", "MOUNTING", "CONTROL", "EMERGENCY", "QTY")]
    for t in ("A", "AE", "B", "C", "CE", "D", "DE", "X", "EM", "XL", "S1", "CL"):
        if t not in lc:
            continue
        f = lc[t]
        ctl, em = FIX_CTRL[t]
        rows.append((t, f["desc"], f"{f['lm']:,}" if f["lm"] else "-", str(f["w"]),
                     "208" if t == "S1" else "120", f["mount"], ctl, em, str(f["n"])))
    yb = wtable(s, 0.8, 23.0, [0.55, 5.6, 0.8, 0.65, 0.65, 1.8, 6.6, 3.6, 0.55], rows, h=0.1,
                title="LUMINAIRE SCHEDULE", aligns=["MC", "ML", "MC", "MC", "MC", "ML", "ML", "ML", "MC"],
                min_rh=0.3, th=0.13)
    cloud_table(s, 5, [i for i, r in enumerate(rows) if r[0] == "C"], pad=0.03, addendum=True)
    if stage == "90":
        bi = [i for i, r in enumerate(rows) if r[0] == "B"]
        cloud_table(s, 8, rows=bi)
    rows = [("ZONE", "AREA", "TYPES", "SEQUENCE")] + [tuple(z) for z in ZONES]
    yz = wtable(s, 0.8, yb - 0.6, [1.3, 2.9, 0.8, 16.0], rows, h=0.1, title="CONTROL ZONES AND SEQUENCES",
                aligns=["MC", "ML", "MC", "ML"], min_rh=0.3, th=0.13)
    L = JM.lighting(stage)
    rows = [("ROOM", "NAME", "SPACE TYPE (ECCCNYS)", "AREA FT2", "W", "W/FT2", "ALLOWED W/FT2", "ALLOWED W",
             "TARGET FC", "AVG FC", "MIN FC")]
    for r in L["rooms"]:
        rows.append((r["num"], r["name"], r["space"], f"{r['area']:,.0f}", f"{r['watts']:,.0f}", f"{r['lpd']:.2f}",
                     f"{r['lpa']:.2f}", f"{r['allow']:,.0f}", str(r["target"]), f"{r['pbp_avg']:.0f}",
                     f"{r['pbp_min']:.0f}"))
    rows.append(("", "TOTAL (SPACE-BY-SPACE, C405.3.2)", "", "", f"{L['total_w']:,.0f}", "", "",
                 f"{L['total_allow']:,.0f}", "", "", ""))
    yl = wtable(s, 0.8, yz - 0.6, [0.6, 2.8, 2.6, 1.0, 0.8, 0.75, 1.2, 1.0, 0.9, 0.8, 0.8], rows, h=0.1,
                title="LIGHTING POWER AND ILLUMINANCE", aligns=["MC", "ML", "ML", "MR", "MR", "MR", "MR", "MR", "MC",
                                                                "MC", "MC"], min_rh=0.28, th=0.13,
                bold_rows=(len(rows) - 1,))
    lp_tbl = dict(s.wt)
    cloud_table(s, 5, [i for i, r in enumerate(rows) if r[0] == "103"], pad=0.03, addendum=True)
    cloud_table(s, 5, [len(rows) - 1], pad=0.03, addendum=True)
    ok = L["complies"]
    s.T(("COMPLIES: " if ok else "DOES NOT COMPLY: ") + f"{L['total_w']:,.0f} W INSTALLED VS {L['total_allow']:,.0f} W "
        "ALLOWED" + ("" if ok else " (OPEN ITEM: OFFICE LAYOUT AND TYPE B WATTAGE TO BE REVISED)"), 0.8, yl - 0.2,
        0.11, "ML", True)
    if stage == "90":
        s.wt = lp_tbl
        s.rc_cloud(lp_tbl["x"] - 0.1, yl - 0.35, lp_tbl["x"] + lp_tbl["w"] + 0.1, lp_tbl["top"] + 0.1, 8,
                   label_at=(lp_tbl["x"] + lp_tbl["w"] + 0.22, lp_tbl["top"]))
    eg = JM.egress_check(stage)
    notes(s, "EGRESS ILLUMINATION (BCNYS 1008.3.5)", [
        f"Garage egress aisles on EP-1 only (AE units), point-by-point at floor level: average {eg['avg']:.1f} fc, "
        f"minimum {eg['mn']:.1f} fc, maximum-to-minimum {eg['ratio']:.1f}:1.",
        "Required at the start of the 90-minute duration: 1 fc average, 0.1 fc minimum, 40:1 maximum. Complies.",
        "Point-by-point grids at 2 ft spacing, direct component only (reflected light left out, on the safe side); light "
        "loss factors 0.81 garage, 0.85 offices." if JM.corrected(stage) else
        "Point-by-point grids at 2 ft spacing, direct component plus a reflected allowance; light loss factors 0.81 "
        "garage, 0.85 offices.",
    ], 15.3, yz - 0.4, 6.6, h=0.1, dy=0.19, wrap=68)
    s.ad_cloud(15.2, yz - 2.15, 18.8, yz - 1.52, 9, arc=0.2, label_at=(18.9, yz - 1.7))
    notes(s, "NOTES", [
        "1. Fixtures listed for the location: garage high-bays IP65 above the 12 ft line (511.7(B)(1)(b)); canopy "
        "lights listed for Class I, Division 2 where within the classified space (514.3).",
        "2. UL 924 automatic load control relays (ALCR) for AE, CE and DE; transfer within 10 s (700.12).",
        "3. Lighting controls tested and commissioned per ECCCNYS C408.3; the contractor submits the functional test "
        "report.",
        "4. Basis of design manufacturers named in section 26 51 19; substitutions with photometric files and "
        "recalculation.",
    ], 22.4, yz - 0.4, 8.3, h=0.1, dy=0.19, wrap=86)
    s.save(out / f"{s.fname}.dxf")
    return s


# ==========================================================================================
# E-604 Feeder and equipment schedules
# ==========================================================================================
FEEDER_ORDER = ["SERVICE", "LP-1", "PP-1", "EVP-1", "RTU-1", "ATS-S", "SP-1", "ATS-E", "EP-1", "GEN-ATS-E",
                "GEN-ATS-S", "FIP-1"]
FEEDER_NAME = {"SERVICE": ("T-1", "MSB"), "GEN-ATS-E": ("GEN-1 CB-GE", "ATS-E"), "GEN-ATS-S": ("GEN-1 CB-GS", "ATS-S"),
               "FIP-1": ("SP-1", "FIP-1")}
EQUIP = [
    ("L-1", "Vehicle lifts L-1, L-2, 3 hp", "208/3", "10.6 FLA", "Lockable disconnect on post"),
    ("AC-1", "Air compressor, 10 hp", "208/3", "30.8 FLA", "60 A NF disconnect in sight; motor box sealed (E-402)"),
    ("WR-1", "Welding receptacle NEMA 6-50R", "208/1", "50 A", "GFCI breaker (210.8(B))"),
    ("OHD-1", "Overhead door operators, 3/4 hp", "208/3", "3.5 FLA", "Disconnect at each operator"),
    ("EF-1", "Garage exhaust fans, 1 hp", "208/3", "4.6 FLA", "Starters in EFC-1; disconnect at fan"),
    ("UH-1", "Unit heater blowers, 1/4 hp (gas heat)", "120/1", "5.8 FLA", "Motor switch at each heater"),
    ("CU-1", "Ductless cooling unit, radio/IT", "208/1", "MCA 12, MOCP 15", "Disconnect at unit (440.14)"),
    ("UPS-1", "Radio/IT rack UPS, 3 kVA, dual input", "120/1", "2 x 15 A", "L5-20R receptacles at 72 in."),
    ("RTU-1", "Rooftop unit (existing)", "208/3", "MCA 38, MOCP 50", "60 A NF disconnect at unit"),
    ("EWH-1", "Water heater, 4.5 kW", "208/1", "21.6 A", "Disconnect in sight (422.31)"),
    ("EUH-1", "Electric unit heater, room 102, 3 kW", "208/1", "14.4 A", "Integral disconnect, 7 ft 6 in. min"),
    ("STP-1", "Submersible turbine pumps, 3/4 hp", "208/1", "7.6 FLC", "Through C-FI; seals at sump (E-502)"),
    ("D-1", "Fuel dispenser electronics", "120/1", "500 VA", "Through C-FI; seals at dispenser"),
    ("FMS-1", "Fuel management terminal", "120/1", "300 VA", "Through C-FI; data relay isolates"),
    ("BH-1", "GEN-1 block heater 1.5 kW", "120/1", "12.5 A", "Off while running"),
    ("BC-1", "GEN-1 battery charger", "120/1", "240 VA", "-"),
    ("EVC-1A", "Fleet Level 2 ports, 32 A (EVC-5 to EVC-8 Alt E-1)", "208/1", "32 A", "Pedestal disconnect (625.43)"),
    ("EMS-1", "EV energy management controller", "120/1", "150 VA", "-"),
    ("EFC-1", "Exhaust fan controller and sensors", "120/1", "150 VA", "-"),
    ("FACP-1", "Fire alarm control unit", "120/1", "360 VA", "Red, lockable (760.41(B))"),
    ("LCP-1", "Lighting control panel", "120/1", "250 VA", "-"),
]


EQUIP_ADDENDUM = [
    ("TGC-1", "Temporary generator connection with manual transfer switch MTS-1 (700.3(F))", "208/3", "40 A",
     "NEMA 3R, outside room 102; 60 A 3-pole double-throw, solid neutral; 40 A Class J fuses on the temporary side"),
]


def find_ckt(M, tag):
    pat = re.compile(r"\b" + re.escape(tag) + r"\b")
    hits = [c for c in M["circuits"] if pat.search(c.desc)]
    return hits[0] if hits else None


def e604(out, stage):
    M = MODEL(stage)
    s = JLSheet("E-604", "FEEDER AND EQUIPMENT\nSCHEDULES", "NONE", "E-604_Feeder_Equipment_Schedules", stage,
                first="60")
    s.title_block(["Feeders with conductors, conduit and voltage", "drop; equipment connections; generator loads",
                   "and starting steps."])
    F = M["feeders"]
    rows = [("FEEDER", "FROM", "TO", "OCPD A", "SETS", "PHASE + N", "EGC", "CONDUIT", "LENGTH FT", "DESIGN A",
             "AMPACITY", "VD %")]
    for k in FEEDER_ORDER:
        f = F[k]
        ad = JM.corrected(stage)
        fr, to = FEEDER_NAME.get(k, f["name"].replace("MSB to ", "MSB|").split("|") if "MSB to" in f["name"]
                                 else f["name"].split(" to "))
        if ad and k == "GEN-ATS-E":
            fr, to = "GEN-1 CB-GE", "ATS-E via MTS-1"
        to = to.replace(" (normal)", "")
        sets = f.get("sets", 1)
        nn = "3" if k == "RTU-1" else "4"
        egc = "-" if k == "SERVICE" else f"#{f['egc']}"
        conduit = f.get("conduits") or f"{f['conduit']} in. {'PVC' if f.get('route') == 'PVC' else 'EMT'}"
        rows.append((k, fr, to, str(f["ocpd"]), str(sets), f"{nn} x {'#' if f['wire'][0] != '3' or len(f['wire']) < 3 else ''}"
                     f"{f['wire']}{' kcmil' if f['wire'] in ('250', '300', '350', '500', '600') else ''}",
                     egc, conduit, f"{f['length']:.0f}", f"{f['demand_amps']:.0f}", str(f.get("ampacity", "")),
                     f"{f['vd']:.2f}"))
    yb = wtable(s, 0.8, 23.0, [1.1, 1.3, 1.0, 0.65, 0.5, 1.45, 0.55, 3.55, 0.8, 0.75, 0.85, 0.55], rows, h=0.095,
                title="FEEDER SCHEDULE (COPPER, THHN/THWN-2, 75 C)", aligns=["ML", "ML", "ML", "MC", "MC", "MC",
                                                                         "MC", "ML", "MC", "MC", "MC", "MC"],
                min_rh=0.26)
    cloud_table(s, 3, [FEEDER_ORDER.index("GEN-ATS-E") + 1], pad=0.03, addendum=True)
    if stage == "90":
        cloud_table(s, 6, rows=[FEEDER_ORDER.index("FIP-1") + 1], pad=0.06)
    # voltage drop summary per panel
    up = {"LP-1": ["LP-1"], "PP-1": ["PP-1"], "EVP-1": ["EVP-1"], "SP-1": ["ATS-S", "SP-1"], "EP-1": ["ATS-E", "EP-1"],
          "FIP-1": ["ATS-S", "SP-1", "FIP-1"]}
    rows = [("PANEL", "FEEDERS", "FEEDER VD %", "WORST BRANCH", "BRANCH VD %", "TOTAL %")]
    for p, chain in up.items():
        fv = sum(F[c]["vd"] for c in chain)
        cs = [c for c in M["circuits"] if c.panel == p]
        w = max(cs, key=lambda c: c.vd_pct)
        rows.append((p, " + ".join(chain), f"{fv:.2f}", f"{p}-{w.num}", f"{w.vd_pct:.2f}", f"{fv + w.vd_pct:.2f}"))
    yv = wtable(s, 15.0, 23.0, [0.7, 1.9, 0.9, 1.1, 0.9, 0.75], rows, h=0.095,
                title="VOLTAGE DROP (2 % FEEDER, 3 % BRANCH, 5 % TOTAL)", aligns=["MC", "ML", "MC", "MC", "MC", "MC"],
                min_rh=0.26)
    # equipment connection schedule
    rows = [("TAG", "DESCRIPTION", "V/PH", "LOAD", "CIRCUIT", "OCPD", "CONDUCTORS", "DISCONNECT / REMARKS")]
    for tag, d, vph, load, rem in EQUIP + (EQUIP_ADDENDUM if ad else []):
        c = find_ckt(M, tag)
        if ad and tag == "EVC-1A":
            rem = "Pedestal disconnect (by choice; 625.43 asks for one above 60 A or 150 V to ground)"
        if tag == "TGC-1":
            f = F["GEN-ATS-E"]
            rows.append((tag, d, vph, load, "ATS-E (E)", "40/3 J", f"4 #{f['wire']} #{f['egc']}G", rem))
            continue
        if tag == "RTU-1":
            f = F["RTU-1"]
            rows.append((tag, d, vph, load, "MSB", f"{f['ocpd']}/3", f"3 #{f['wire']} #{f['egc']}G", rem))
            continue
        if tag in ("BH-1", "BC-1"):
            c = next((x for x in M["circuits"] if ("block heater" if tag == "BH-1" else "battery charger") in x.desc),
                     None)
        if c is None:
            rows.append((tag, d, vph, load, "-", "-", "-", rem))
            continue
        rows.append((tag + (" ETC." if tag in ("L-1", "OHD-1", "EF-1", "UH-1", "STP-1", "D-1", "EVC-1A") else ""), d, vph, load,
                     f"{c.panel}-{c.num}", f"{c.ocpd}/{c.poles}", f"{c.poles + (1 if vph.endswith('/1') and vph.startswith('120') else 0)} "
                     f"#{c.wire} #{c.egc}G", rem))
    ye = wtable(s, 0.8, yb - 0.6, [1.05, 4.1, 0.6, 1.25, 0.85, 0.6, 1.35, 4.25], rows, h=0.095,
                title="EQUIPMENT CONNECTION SCHEDULE", aligns=["ML", "ML", "MC", "MC", "MC", "MC", "MC", "ML"],
                min_rh=0.26)
    cloud_table(s, 9, [i for i, r in enumerate(rows) if r[0].startswith("EVC-1A")], pad=0.03, addendum=True)
    cloud_table(s, 3, [len(rows) - 1], pad=0.03, addendum=True)
    # generator
    g = M["gen"]
    rows = [("STEP", "LOADS", "START kVA", "DIP %")]
    for n, d, kva, dp in g["steps"]:
        rows.append((n, d, f"{kva:.1f}", f"{dp * 100:.1f}"))
    yg = wtable(s, 15.0, yv - 0.6, [0.5, 4.5, 0.85, 0.6], rows, h=0.095,
                title=f"GENERATOR STARTING STEPS (GEN-1 {g['kw']} kW / {g['kva']:.0f} kVA)",
                aligns=["MC", "ML", "MC", "MC"], min_rh=0.26)
    if stage == "90":
        cloud_table(s, 3)
    rows = [("ITEM", "VALUE"),
            ("Running load", f"{g['run_kva']:.1f} kVA / {g['run_kw']:.1f} kW = {g['load_pct']:.0f} % of rating"),
            ("Method", g["method"]),
            ("Voltage dip limit", f"{JM.DIP_LIMIT * 100:.0f} % at any step (X'd {JM.XD_PRIME} pu assumed; "
                                  "manufacturer's software to confirm)"),
            ("Fuel", f"{g['gph']} gal/h at full load; {g['tank']} gal sub-base tank = {g['hours']:.0f} h"
                     + (f". Needed: 133 % of the {g['hours_target']} h fuel = {g['need']:.0f} gal (NFPA 110 5.5.3)" if ad
                        else f" (target {g['hours_target']} h)")),
            ("NFPA 110", g["nfpa110"]),
            ("Output breakers", "CB-GE (emergency) and CB-GS (standby) in separate compartments (700.10(B)(5))")]
    if ad:
        gs = M["devices"]["cb_gs"]
        rows.append(("CB-GS setting", f"Short-time pickup {gs['Isd']} x = {gs['Isd'] * gs['In']} A, delay {gs['tsd']} s: "
                     f"below the {g['i_sustained']:.0f} A GEN-1 sustains into a bolted fault; confirm with the "
                     "manufacturer's curves"))
    yg2 = wtable(s, 15.0, yg - 0.6, [1.4, 5.05], rows, h=0.095, title="GENERATOR SIZING", aligns=["ML", "ML"],
                 min_rh=0.26)
    if ad:
        cloud_table(s, 1, [4], pad=0.03, addendum=True)
        cloud_table(s, 4, [7], pad=0.03, addendum=True)
    if stage == "90":
        cloud_table(s, 11)
    notes(s, "NOTES", [
        "1. Ampacity from Table 310.16 at 75 C; feeders with 125 % of continuous load plus 25 % spare where noted "
        "on the load study.",
        "2. EGCs sized per Table 250.122 and increased in proportion where the phase conductors were upsized for "
        "voltage drop (250.122(B)).",
        "3. Motor circuits: branch-circuit protection per 430.52 (inverse-time breakers at up to 250 %), conductors at "
        "125 % FLC (430.22).",
        "4. Lengths are measured on the plans plus 10 % for vertical runs and terminations.",
    ], 22.4, 23.2, 8.3, h=0.095, dy=0.18, wrap=88)
    s.save(out / f"{s.fname}.dxf")
    return s


SCHED_BUILDERS = {"E-602": e602, "E-603": e603, "E-604": e604}
