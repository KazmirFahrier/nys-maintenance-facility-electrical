"""Diagram and general sheets of the job-level set: E-001, E-002, ED-601, E-601, E-605."""
import textwrap
from jl_cad import JLSheet, notes, frame, wtable, wnotes, cloud_table, REVS
import jl_model as JM
from jl_plans import MODEL
from cad import REPO_URL

SHEETS = [
    ("E-001", "SYMBOLS, NOTES AND DRAWING INDEX", "30"), ("E-002", "CONTRACT SCOPE AND COORDINATION", "60"),
    ("ES-101", "ELECTRICAL SITE PLAN", "30"), ("ED-101", "ELECTRICAL DEMOLITION PLAN", "30"),
    ("ED-601", "EXISTING ONE-LINE DIAGRAM", "30"), ("E-101", "LIGHTING PLAN", "60"), ("E-102", "POWER PLAN", "60"),
    ("E-103", "GROUNDING AND BONDING PLAN", "60"), ("E-104", "PHASING AND TEMPORARY POWER PLAN", "60"),
    ("E-401", "ENLARGED ELECTRICAL ROOM PLAN AND ELEVATIONS", "60"), ("E-402", "ENLARGED REPAIR BAY PLAN", "60"),
    ("E-501", "ELECTRICAL DETAILS", "60"), ("E-502", "FUEL ISLAND AND SITE DETAILS", "60"),
    ("E-601", "ONE-LINE DIAGRAM", "30"), ("E-602", "PANEL SCHEDULES", "60"),
    ("E-603", "LIGHTING FIXTURE AND CONTROL SCHEDULES", "60"), ("E-604", "FEEDER AND EQUIPMENT SCHEDULES", "60"),
    ("E-605", "STANDBY POWER AND CONTROLS RISER", "60"), ("FA-101", "FIRE ALARM PLAN AND RISER", "60"),
]
FIRST = {n: f for n, t, f in SHEETS}
# sheets reissued by an addendum; the other sheets of the bid set stand as issued
REISSUED = {JM.ADDENDUM: ("E-001", "ES-101", "E-101", "E-501", "E-601", "E-602", "E-603", "E-604", "E-605")}


def sheets_in(stage):
    """Sheets issued at a milestone, or reissued by an addendum."""
    if stage in REISSUED:
        return [(n, t) for n, t, f in SHEETS if n in REISSUED[stage]]
    order = list(JM.STAGES)
    return [(n, t) for n, t, f in SHEETS if order.index(f) <= order.index(stage)]


def kA(a):
    return f"{a / 1000:.1f} kA"


# ------------------------------------------------------------------------------------------
# one-line primitives (paper inches)
# ------------------------------------------------------------------------------------------
def brk(s, x, y, label=None, side="R", h=0.08, lay="E-DIAG-N"):
    s.R(x - 0.08, y - 0.08, x + 0.08, y + 0.08, lay, lw=35)
    if label:
        for i, ln in enumerate(label.split("\n")):
            s.T(ln, x + (0.14 if side == "R" else -0.14), y + 0.05 - i * 0.15, h, "ML" if side == "R" else "MR")


def fuse(s, x, y, label=None, side="R", h=0.08):
    s.R(x - 0.05, y - 0.13, x + 0.05, y + 0.13, "E-DIAG-N", lw=35)
    s.L(x, y - 0.13, x, y + 0.13, "E-DIAG-N")
    if label:
        for i, ln in enumerate(label.split("\n")):
            s.T(ln, x + (0.14 if side == "R" else -0.14), y + 0.05 - i * 0.15, h, "ML" if side == "R" else "MR")


def switch(s, x, y0, y1):
    s.L(x, y0, x + 0.14, y1 - 0.04, "E-DIAG-N", lw=35)


def xfmr(s, x, y, label):
    s.C(x, y + 0.17, 0.2, "E-DIAG-N", lw=35)
    s.C(x, y - 0.17, 0.2, "E-DIAG-N", lw=35)
    for i, ln in enumerate(label.split("\n")):
        s.T(ln, x + 0.35, y + 0.15 - i * 0.16, 0.085, "ML")


def gen(s, x, y, r=0.32, label=None):
    s.C(x, y, r, "E-DIAG-N", lw=50)
    s.T("G", x, y, 0.22, "MC", True)
    if label:
        for i, ln in enumerate(label.split("\n")):
            s.T(ln, x + r + 0.12, y + 0.2 - i * 0.16, 0.085, "ML")


def meter(s, x, y, tag):
    s.C(x, y, 0.13, "E-DIAG-N", lw=35)
    s.T("M", x, y, 0.09, "MC", True)
    s.T(tag, x + 0.18, y, 0.08, "ML")


def ground(s, x, y):
    s.L(x, y, x, y - 0.15, "E-GRND-N", lw=35)
    for k, w in enumerate((0.16, 0.1, 0.04)):
        s.L(x - w, y - 0.15 - k * 0.05, x + w, y - 0.15 - k * 0.05, "E-GRND-N", lw=35)


def spd(s, x, y, side=1):
    s.L(x, y, x + 0.3 * side, y, "E-DIAG-N")
    s.R(x + 0.3 * side - (0.0 if side > 0 else 0.3), y - 0.1, x + 0.3 * side + (0.3 if side > 0 else 0.0), y + 0.1,
        "E-DIAG-N")
    s.T("SPD", x + 0.45 * side, y, 0.07, "MC", True)


def panel_box(s, x, y, w, h, lines, lay="E-DIAG-N", bold_first=True, lh=0.075):
    s.R(x - w / 2, y - h, x + w / 2, y, lay, lw=50)
    for i, ln in enumerate(lines):
        s.T(ln, x, y - 0.17 - i * (0.16 if lh <= 0.08 else 0.19), max(0.1, lh) if (i == 0 and bold_first) else lh,
            "MC", i == 0 and bold_first,
            maxw=w - 0.1)


def vtext(s, x, y, text, h=0.075):
    s.T(text, x, y, h, "BL", rot=90)


# ==========================================================================================
# E-001
# ==========================================================================================
LEGEND = [
    ("LUM-A", "Luminaire, type A LED high-bay (type above, panel-circuit below)"),
    ("LUM-AE", "Type AE: type A on EP-1 through a UL 924 relay (shaded)"),
    ("LUM-B", "Type B, 2x4 recessed troffer"), ("LUM-C", "Type C or CE, 4 ft strip (CE on EP-1)"),
    ("LUM-D", "Type D or DE, 2x2 panel; XL exterior egress light"), ("EXIT", "Exit sign on EP-1"),
    ("EMU", "Emergency battery unit"), ("POLE", "Lot pole with LED head (S1)"),
    ("SENS-OS", "Occupancy sensor"), ("SENS-VS", "Vacancy sensor"), ("SENS-DS", "Daylight sensor"),
    ("SW-LV", "Low-voltage switch station"), ("SW-1P", "Toggle switch"),
    ("REC-DUP", "Duplex receptacle 20 A"), ("REC-GFI", "GFCI duplex receptacle"),
    ("REC-WP", "GFCI, weatherproof in-use cover"), ("REC-DED", "Dedicated receptacle"),
    ("REC-CR", "Cord reel"), ("REC-650", "Welding receptacle NEMA 6-50R"),
    ("EQ-MOTOR", "Motor connection"), ("EQ-CONN", "Equipment connection"), ("DISC", "Disconnect switch"),
    ("EVSE", "Dual-port Level 2 EV pedestal"), ("HANDHOLE", "Handhole"), ("HOMERUN", "Homerun"),
    ("PANEL", "Panelboard"), ("GEN", "Generator"), ("XFMR", "Utility transformer"),
    ("ESS", "Emergency fuel shutoff station"), ("SEAL", "Sealing fitting (Class I)"),
    ("GROD", "Ground rod"), ("TESTWELL", "Ground test well"), ("GNDBAR", "Ground bar or IBT"),
    ("SENS-CO", "CO/NO2 sensor"), ("CTRL", "Controller (EFC-1)"), ("CAMLOK", "Temporary power connection"),
    ("FA-FACP", "Fire alarm control panel"), ("FA-PS", "Manual pull station"), ("FA-HD", "Heat detector"),
    ("FA-SD", "Smoke detector"), ("FA-DD", "Duct smoke detector"), ("FA-HS", "Horn-strobe (candela)"),
    ("FA-ST", "Strobe (candela)"), ("FA-MM", "Monitor module"), ("FA-CM", "Control module"),
    ("KEYNOTE", "Keynote"), ("REVDELTA", "Revision delta and review comment tag RC-n"),
]
ABBR = [("AFC", "Available fault current"), ("AFF", "Above finished floor"), ("AIC", "Interrupting rating"),
        ("ALCR", "Automatic load control relay (UL 924)"), ("ALT", "Alternate"), ("ATS", "Automatic transfer switch"),
        ("BMS", "Building management system"), ("C-FI", "Fuel island contactor"), ("CF", "Class CF fuse"),
        ("EGC", "Equipment grounding conductor"), ("ELEC", "Electrical (room name)"),
        ("EMS", "EV energy management system"),
        ("EP", "Emergency panel (Art. 700)"), ("ERMS", "Energy-reducing maintenance switching"),
        ("ESS", "Emergency fuel shutoff station"), ("EVSE", "EV supply equipment"), ("FACP", "Fire alarm control panel"),
        ("FIP", "Fuel island panel"), ("GEC", "Grounding electrode conductor"), ("HH", "Handhole"),
        ("IBT", "Intersystem bonding termination"), ("LCP", "Lighting control panel"), ("LSI", "Long, short, instantaneous"),
        ("MBJ", "Main bonding jumper"), ("MECH", "Mechanical (room name)"), ("MLO", "Main lugs only"),
        ("MSB", "Main switchboard"),
        ("NAC", "Notification appliance circuit"), ("RC", "60% review comment"), ("SB", "Temporary spider box"),
        ("SDS", "Separately derived system"), ("SLC", "Signaling line circuit"), ("SM", "Submeter"),
        ("SP", "Standby panel (Art. 702)"), ("SPD", "Surge-protective device"), ("STP", "Submersible turbine pump"),
        ("TG", "Temporary generator"), ("TM", "Thermal-magnetic"), ("TS", "Temporary transfer switch"),
        ("UST", "Underground storage tank"), ("VD", "Voltage drop"), ("WP", "Weatherproof")]


LEG_SCALE = {"PANEL": 0.28, "XFMR": 0.32, "GEN": 1.1, "FA-FACP": 1.1, "GNDBAR": 1.2, "POLE": 1.3, "HOMERUN": 1.3,
             "EVSE": 1.3, "HANDHOLE": 1.3, "CAMLOK": 1.3}


def e001(out, stage):
    M = MODEL(stage)
    s = JLSheet("E-001", "SYMBOLS, NOTES AND\nDRAWING INDEX", "NONE", "E-001_Symbols_Notes_Index", stage, first="30")
    s.title_block(["Legend, abbreviations, code basis, general notes", "and the sheet index for each milestone."])
    T = s.T
    T("SYMBOL LEGEND", 0.8, 23.2, 0.14, "BL", True)
    ad = JM.corrected(stage)
    vals = {"TYPE": "A", "CKT": "LP-1-1", "ZONE": "G1", "TAG": "TAG", "NUM": "1", "REV": "1" if ad else "C"}
    per_col = 17
    legend = [(b, "Revision delta and addendum item tag AD1-n" if ad and b == "REVDELTA" else d) for b, d in LEGEND]
    abbr = sorted(ABBR + [("AD1", "Addendum No. 1 item"), ("MTS", "Manual transfer switch"),
                          ("TGC", "Temporary generator connection")]) if ad else ABBR
    for i, (blk, desc) in enumerate(legend):
        col, row = divmod(i, per_col)
        x, y = 0.8 + col * 4.35, 22.75 - row * 0.4
        att = dict(vals)
        if blk in ("LUM-AE", "LUM-B", "LUM-C", "LUM-D"):
            att["TYPE"] = blk.split("-")[1]
        if blk == "PANEL":
            att["TAG"] = ""
        k = LEG_SCALE.get(blk, 1.45)
        r = s.ps.add_blockref(blk, (x + 0.4, y), dxfattribs={"layer": "E-ANNO-SYMB", "xscale": k, "yscale": k})
        if list(s.doc.blocks.get(blk).attdefs()):
            r.add_auto_attribs({kk: v for kk, v in att.items()})
        T(desc, x + 1.2, y, 0.09, "ML", maxw=3.05)
    y = 22.75 - per_col * 0.4 - 0.15
    T("LINE TYPES", 0.8, y, 0.12, "BL", True)
    for i, (lay, desc) in enumerate([("E-POWR-N", "New"), ("E-POWR-E", "Existing to remain"),
                                     ("E-POWR-D", "Existing to remove"), ("E-POWR-UNDR-N", "Underground"),
                                     ("E-DIAG-FUTR", "Future or alternate"), ("E-POWR-TEMP", "Temporary"),
                                     ("E-POWR-HAZD-N", "Classified area boundary"), ("E-GRND-N", "Grounding"),
                                     ("E-FIRE-N", "Fire alarm"), ("E-ANNO-REVS", "Revision cloud (Addendum No. 1)" if ad else
                                      "Revision cloud (90% set)"),
                                     ("E-POWR-CLRN-N", "Working space (110.26)"), ("E-LITE-ZONE-N", "Lighting zone")]):
        col, row = divmod(i, 4)
        x, yy = 0.8 + col * 4.35, y - 0.35 - row * 0.3
        s.L(x + 0.1, yy, x + 1.0, yy, lay, lw=35)
        T(desc, x + 1.2, yy, 0.09, "ML")
    y = y - 0.35 - 4 * 0.3 - 0.25
    T("ABBREVIATIONS", 0.8, y, 0.12, "BL", True)
    third = (len(abbr) + 2) // 3
    for i, (a_, b_) in enumerate(abbr):
        col, row = divmod(i, third)
        cx, cy = 0.8 + col * 4.35, y - 0.32 - row * 0.24
        T(a_, cx, cy, 0.09, "ML", True)
        T(b_, cx + 0.7, cy, 0.09, "ML", maxw=3.5)
    # drawing index with milestone columns
    x = 14.2
    order = list(JM.ISSUES if ad else JM.STAGES)
    hdr = ("SHEET", "TITLE") + tuple("ADD. 1" if st == JM.ADDENDUM else f"{st}%" for st in order)
    rows = [hdr]
    for n, t, f in SHEETS:
        cells = []
        for st in order:
            if st in REISSUED:
                cells.append(REVS[st][0] if n in REISSUED[st] else "-")
            elif order.index(st) > order.index(stage):
                cells.append("")
            elif order.index(f) <= order.index(st):
                cells.append(REVS[st][0])
            else:
                cells.append("-")
        rows.append((n, t) + tuple(cells))
    yb = wtable(s, x, 23.0, [0.85, 4.1 if ad else 4.4, 0.5, 0.5, 0.5, 0.55] + ([0.6] if ad else []), rows, h=0.09,
                title="DRAWING INDEX", aligns=["ML", "ML"] + ["MC"] * len(order), min_rh=0.25)
    if ad:
        s.ad_cloud(x + 6.97, yb - 0.05, x + 7.63, 23.05, 9, label_at=(x + 6.4, 23.3), arc=0.25)
    T("Revision letter issued at each milestone; '-' = not in that submission." if not ad else
      "Revision issued at each milestone and in Addendum No. 1; '-' = not in that issue (the last one stands).",
      x, yb - 0.2, 0.085, "ML")
    g, ls, fs = M["gen"], M["load"], M["fault300"]
    lw = JM.lighting(stage)
    rows = [("ITEM", "DESIGN VALUE"),
            ("Service", f"{ls['rating']} A, 208Y/120 V, 3-phase, 4-wire, from National Grid T-1"),
            ("Load study (220.87)", f"{ls['amps']:.0f} A calculated; {ls['with_spare']:.0f} A with 25 % spare"),
            ("Standard method check", f"{M['std'][2]:.0f} A"),
            ("Fault current at MSB", f"{kA(M['fault']['points']['MSB']['total'])} (225 kVA); "
                                     f"{kA(fs['points']['MSB']['total'])} (300 kVA)"),
            ("Generator", f"{g['kw']} kW / {g['kva']:.0f} kVA diesel, {g['tank']} gal sub-base tank, "
                          f"{g['hours']:.0f} h at full load"),
            ("Transfer switches", "ATS-E (Art. 700) and ATS-S (Art. 702), 3-pole, solid neutral"
             if JM.fixed(stage) else "ATS-E and ATS-S, 3-pole"),
            *([("Temporary source", "TGC-1 inlet cabinet with manual transfer switch MTS-1, 60 A (700.3(F))")]
              if ad else []),
            ("EV charging", "8 ports in the base bid, 8 on Alternate E-1; EMS cap 125 A (45 kVA)"),
            ("Lighting power", f"{lw['total_w']:,.0f} W vs {lw['total_allow']:,.0f} W allowed"),
            ("Emergency load", f"{JM.emergency_kva(stage):.1f} kVA on EP-1")]
    if stage == "30":
        rows = rows[:4] + [("Generator", "Sized at 60%; location reserved north of the garage"),
                           ("Transfer switches", "Concepts A (3-pole) and B (4-pole) on E-601")]
    wtable(s, x, yb - 0.65, [2.0, 5.3], rows, h=0.09, title="DESIGN SUMMARY", aligns=["ML", "ML"], min_rh=0.25)
    if ad:
        cloud_table(s, 1, [5], pad=0.04, addendum=True)
        cloud_table(s, 3, [7], pad=0.04, addendum=True)
        for row in (3, 9):
            cloud_table(s, 5, [row], pad=0.04, addendum=True)
    # code basis and general notes
    x = 22.2
    y = wnotes(s, "CODE BASIS", [
        "2025 Building Code and 2025 Existing Building Code of New York State: alteration of an existing building "
        "(Groups S-1 repair garage and B office).",
        "2025 Fire Code of New York State: fuel island (Chapter 23) and generator fuel storage (Chapter 6).",
        "2025 Energy Conservation Construction Code of New York State: lighting power and controls.",
        "NFPA 70 (NEC) 2023, as referenced by the 2025 Uniform Code; Articles 90 to 450 as applicable, with 445, "
        "511, 514, 625, 630, 700, 702, 750 and 760 for this project.",
        "NFPA 70E (2024) and IEEE 1584-2018 (arc flash); NFPA 72 (fire alarm); NFPA 110 (generator: Level 1, "
        "Type 10, Class 48 for the emergency loads).",
        "National Grid ESB 750 (service); 6 NYCRR Part 613 (petroleum bulk storage).",
    ], x, 23.2, 8.5, h=0.09)
    wnotes(s, "GENERAL NOTES", [
        "1. Self-directed portfolio design for a fictional facility. Not for construction; not reviewed by an AHJ "
        "or a licensed engineer.",
        "2. Contract E is a separate prime contract (State Finance Law 135). Contract G scope is shown for "
        "coordination only (E-002).",
        "3. The facility stays occupied: two repair bays and the office stay in use; outages only per E-104.",
        "4. Copper THHN/THWN-2, 75 C terminations, #12 minimum. Conductors upsized for voltage drop carry EGCs "
        "increased in proportion (250.122(B)).",
        "5. Voltage drop limits: 2 % feeders, 3 % branch circuits, 5 % total (E-604).",
        "6. Equipment rated for the fault current on E-601 for a 300 kVA transformer; service marked per 110.24.",
        "7. Emergency (EP-1) and standby (SP-1) wiring kept independent of all other wiring (700.10(B), 702).",
        "8. The emergency system coordinates selectively with all supply-side devices (700.32), shown in the "
        "coordination study.",
        "9. Raceways: EMT indoors, PVC Schedule 40 below grade, RMC where exposed to damage and in Class I "
        "locations.",
        "10. Take-offs for the estimate come from block counts and measured lengths on these drawings.",
    ], x, y - 0.2, 8.5, h=0.09)
    s.save(out / f"{s.fname}.dxf")
    return s


# ==========================================================================================
# E-002 Contract scope and coordination
# ==========================================================================================
SCOPE = [
    ("Service lateral, MSB, panels, feeders, branch circuits", "All", "-", "National Grid: T-1, secondary terminations"),
    ("Generator GEN-1, transfer switches, sequencer, annunciator", "All", "-", "-"),
    ("Generator pad, MSB housekeeping pad", "Anchors, sleeves, conduit stubs, grounding", "Formwork, rebar, concrete", "-"),
    ("EV pedestal bases, pole bases (Alt E-2)", "Complete, including concrete", "-", "-"),
    ("Trenching, raceways, backfill to subgrade", "All electrical trenches", "-", "-"),
    ("Paving, curb and landscape repair over trenches", "-", "Saw-cut, base, asphalt and concrete repair", "-"),
    ("Cutting and patching walls, slab and roof", "Layout and sleeves", "Cutting, patching, firestopping at rated walls",
     "-"),
    ("Door 102 rehung to swing out, panic hardware (110.26(C)(3))", "-", "All", "-"),
    ("Fuel island equipment (dispensers, pumps, piping)", "Power, controls, seals, bonding", "-",
     "Owner's fuel vendor: dispensers and pumps"),
    ("Fire alarm system", "All, including shop drawings and testing", "-", "Owner: central station contract"),
    ("Telecom and BMS cabling", "Empty conduit with pull strings", "-", "Owner's IT and BMS vendors"),
    ("Lamp and ballast removal, PCB ballast disposal", "All (manifests to the owner)", "-", "-"),
    ("Temporary power and temporary generator TG-1", "All", "-", "-"),
    ("Roof penetrations for RTU-1 and CU-1 circuits", "Conduit and supports", "Flashing and roofing repair", "-"),
]


def e002(out, stage):
    s = JLSheet("E-002", "CONTRACT SCOPE AND\nCOORDINATION", "NONE", "E-002_Contract_Scope", stage, first="60")
    s.title_block(["Where Contract E stops and Contract G starts,", "outage rules and utility coordination."])
    rows = [("WORK ITEM", "CONTRACT E (ELECTRICAL)", "CONTRACT G (GENERAL CONSTRUCTION)", "OWNER / UTILITY / OTHERS")]
    rows += SCOPE
    yb = wtable(s, 0.8, 23.0, [6.4, 5.0, 5.2, 4.8], rows, h=0.11, title="SCOPE MATRIX", min_rh=0.4,
                aligns=["ML", "ML", "ML", "ML"], th=0.13)
    y = notes(s, "MULTIPLE PRIME CONTRACTS", [
        "1. Project cost exceeds $500,000 outside New York City and Nassau, Suffolk and Westchester counties, so State "
        "Finance Law 135 requires separate prime contracts. With no HVAC or plumbing work there are two: Contract G "
        "(general construction) and Contract E (electrical).",
        "2. These drawings and the Contract E project manual stand alone for Contract E bidders. Contract G scope "
        "appears here only to show the interfaces.",
        "3. Contract G holds the overall schedule; Contract E submits its outage and phasing schedule within 30 days of "
        "award and attends the weekly coordination meeting.",
    ], 0.8, yb - 0.5, 21.4, h=0.11, dy=0.2, wrap=200)
    y = notes(s, "OUTAGE RULES (OWNER'S REQUIREMENTS)", [
        "1. Planned outages only on Saturdays from 6 a.m. to 2 p.m., no longer than 4 hours, each with 10 business "
        "days' written notice.",
        "2. Two repair bays and the office stay in use in every phase; the radio and IT room and the fuel island keep "
        "power during the service transfer through temporary generator TG-1 (E-104).",
        "3. A method of procedure for each outage goes to the owner with the notice: lockout points, temporary power, "
        "steps, tests and the back-out plan.",
    ], 0.8, y - 0.3, 21.4, h=0.11, dy=0.2, wrap=200)
    notes(s, "UTILITY COORDINATION", [
        "1. Service request to National Grid filed with the 30% submission: 800 A, 208Y/120 V, from the existing "
        "225 kVA pad-mount transformer (300 kVA checked).",
        "2. National Grid's preliminary charges are carried as an owner allowance in the bid form; Contract E pays "
        "the invoices from the allowance and returns any unused balance by change order.",
        "3. Metering: National Grid CTs in the MSB's utility section; meter socket and CT wiring per ESB 750.",
    ], 0.8, y - 0.3, 21.4, h=0.11, dy=0.2, wrap=200)
    notes(s, "HAZARDOUS MATERIALS", [
        "1. Lamps and ballasts are removed and disposed of under Contract E. Ballasts without a 'No PCBs' label are "
        "handled as PCB waste (40 CFR 761) with manifests to the owner; quantity differences at the unit price.",
    ], 22.8, 23.2, 7.9, h=0.11, dy=0.2, wrap=70)
    if stage == "90":
        pass
    s.save(out / f"{s.fname}.dxf")
    return s


# ==========================================================================================
# ED-601 Existing one-line with the survey's code issues
# ==========================================================================================
SURVEY = [
    ("S-1", "Switchboard (1978, 400 A) has no available-fault-current marking.", "110.24(A)", "E-601 (new MSB marked)"),
    ("S-2", "Storage crates block the working space in front of the switchboard.", "110.26(B)",
     "ED-101; new room layout on E-401"),
    ("S-3", "LP-2 (E) and PP-1 (E) are Federal Pacific Stab-Lok panels at end of life.", "110.12(C) condition; owner",
     "E-602 (all panels replaced)"),
    ("S-4", "Several breakers carry two conductors (double taps).", "110.3(B), 110.14(A)", "E-602"),
    ("S-5", "Panel directories no longer match the circuits.", "408.4(A)", "E-602, typed directories"),
    ("S-6", "Garage receptacles at 18 in. AFF, inside the zone Article 511 classifies without ventilation.",
     "Table 511.3(C), 511.4", "E-102, E-402 (48 in., GFCI)"),
    ("S-7", "Exhaust fans on manual switches; ventilation not assured.", "511.3 (classification basis)",
     "E-402 (EFC-1 interlock)"),
    ("S-8", "400 W metal-halide and T8/T12 fluorescent lighting; unlabeled magnetic ballasts may hold PCBs.",
     "40 CFR 761; ECCCNYS", "ED-101, E-101"),
    ("S-9", "Incandescent exit signs; no emergency lighting on the garage egress path or in the electrical room.",
     "BCNYS 1008.3, 1013; NEC 700", "E-101 (EP-1)"),
    ("S-10", "1990s conventional two-zone fire alarm, horns only.", "NFPA 72 Ch. 18; ADA", "FA-101"),
    ("S-11", "Only fuel shutoff is a pushbutton in room 108, 101 ft from D-2 (100 ft maximum).",
     "514.11(A); FCNYS 2303.2", "ES-101, E-502"),
    ("S-12", "No bonding jumper around the water meter.", "250.53(D)(1), 250.68(B)", "E-103"),
    ("S-13", "Grounding electrode conductor corroded where it leaves the slab.", "250.62, 250.64(B)", "E-103"),
]


def ed601(out, stage):
    s = JLSheet("ED-601", "EXISTING ONE-LINE\nDIAGRAM", "NONE", "ED-601_Existing_One-Line", stage, first="30")
    s.title_block(["Existing distribution as surveyed, with each", "code issue tagged to the survey list."])
    T = s.T
    lay = "E-POWR-E"
    xfmr(s, 6.0, 21.6, "UTILITY T-1, 225 kVA\n2.5 % Z (TO BE CONFIRMED)\n208Y/120 V (NATIONAL GRID)")
    s.L(6.0, 21.23, 6.0, 19.6, lay, lw=50)
    T("SERVICE LATERAL (E): 2 SETS 4 x 250 KCMIL CU (ASSUMED)", 6.15, 20.4, 0.08, "ML")
    s.R(1.5, 13.6, 15.5, 19.6, "E-POWR-E", lw=35)
    T("SWBD (E), 400 A, 208Y/120 V, 3PH 4W, FUSIBLE, 1978", 1.7, 19.35, 0.1, "ML", True)
    s.L(6.0, 19.6, 6.0, 18.9, lay, lw=50)
    switch(s, 6.0, 18.9, 18.5)
    fuse(s, 6.0, 18.2, "400 A MAIN SWITCH\n400 A FUSES")
    s.L(6.0, 18.0, 6.0, 17.4, lay, lw=50)
    s.L(2.2, 17.4, 14.8, 17.4, lay, lw=70)
    feeders = [("LP-1 (E)", "100 A / 100 A", 2.8, "Garage lighting, 100 A", "S-4, S-5"),
               ("LP-2 (E)", "100 A / 100 A", 5.3, "Office lighting and receptacles, 100 A, FPE", "S-3, S-4, S-5"),
               ("PP-1 (E)", "400 A / 225 A RK5", 7.8, "Garage power, 225 A, FPE", "S-3, S-4, S-6"),
               ("PP-2 (E)", "100 A / 100 A", 10.3, "Fuel island and lot lighting, 100 A", "S-11"),
               ("MP-1 (E)", "100 A / 100 A", 12.8, "RTU-1 and water heater, 100 A", "S-5")]
    for tag, rating, x, desc, iss in feeders:
        s.L(x, 17.4, x, 16.8, lay, lw=35)
        switch(s, x, 16.8, 16.4)
        fuse(s, x, 16.0, rating.replace(" / ", " SW\n") + " FUSES", h=0.07)
        s.L(x, 15.8, x, 12.6, lay, lw=35)
        panel_box(s, x, 12.6, 2.2, 1.3, [tag, desc], lay)
        T(iss, x, 10.9, 0.085, "MC", True)
    ground(s, 2.0, 17.0)
    T("GEC (E), CORRODED (S-13)", 2.2, 16.6, 0.07, "ML")
    T("NO AFC MARKING (S-1); STORAGE IN WORKING SPACE (S-2)", 1.7, 13.85, 0.08, "ML", True)
    T("LOAD DATA: 12 MONTHS OF 15-MINUTE INTERVAL DATA, PEAK 62 kW IN JANUARY (USED FOR 220.87)", 1.5, 10.2, 0.09,
      "ML")
    rows = [("ITEM", "CONDITION FOUND", "CODE SECTION", "CORRECTED ON")] + [tuple(r) for r in SURVEY]
    wtable(s, 16.3, 23.0, [0.55, 6.2, 2.4, 2.4], rows, h=0.085, title="SURVEY CODE-ISSUE LIST",
           aligns=["MC", "ML", "ML", "ML"], min_rh=0.24)
    notes(s, "NOTES", [
        "1. Survey by the agency's electrical unit; conductor sizes and fuse ratings marked 'assumed' were not visible.",
        "2. Every item is corrected by the new work; temporary corrections while existing panels stay live are on "
        "ED-101 (double taps, directories, working space).",
    ], 1.5, 9.6, 14.0, h=0.09, dy=0.17, wrap=150)
    s.save(out / f"{s.fname}.dxf")
    return s


# ==========================================================================================
# E-601 One-line diagram
# ==========================================================================================
def e601(out, stage):
    if stage == "30":
        return e601_concepts(out, stage)
    M = MODEL(stage)
    fx = JM.fixed(stage)
    s = JLSheet("E-601", "ONE-LINE DIAGRAM", "NONE", "E-601_One-Line", stage, first="30")
    s.title_block(["Service, switchboard, generator, transfer switches", "and panels with sizes, fault current",
                   "and surge protection."])
    T = s.T
    F, dev, fs2, fs3 = M["feeders"], M["devices"], M["fault"]["points"], M["fault300"]["points"]
    spec = JM.panel_spec(stage, M)
    DN = "E-DIAG-N"

    def afc(bus):
        return f"AFC {kA(fs2[bus]['total'])} / {kA(fs3[bus]['total'])}" if fx else ""

    def fdr(name, n="4"):
        f = F[name]
        egc = f" #{f['egc']}G" if f.get("egc") else ""
        return f"{n} #{f['wire']}{egc}, {f['conduit']} IN. C, {f['length']:.0f} FT"

    # ---- utility and service -------------------------------------------------------------
    ux = 3.5
    xfmr(s, ux, 22.55, "T-1, 225 kVA, 2.5 % Z, 208Y/120 V (NATIONAL GRID)\n300 kVA SENSITIVITY CASE IN THE STUDY")
    s.L(ux, 22.18, ux, 21.0, DN, lw=50)
    T("SERVICE LATERAL: 3 SETS 4 x 300 KCMIL CU IN 4 x 4 IN. PVC (1 SPARE),", ux + 0.15, 21.65, 0.08, "ML")
    T("CONCRETE-ENCASED UNDER THE SLAB (230.6(1)), 35 FT", ux + 0.15, 21.48, 0.08, "ML")
    s.R(1.0, 16.6, 24.6, 21.0, DN, lw=35, lt="DASHED")
    T("MSB: 800 A, 208Y/120 V, 3PH 4W, 3 SECTIONS" + (", 42 kA FULLY RATED" if fx else ""), 3.75, 20.8, 0.1,
      "ML", True)
    if fx:
        T(f"110.24 MARKING: AVAILABLE FAULT CURRENT {kA(fs3['MSB']['total'])}, DATE OF CALCULATION", 9.6, 20.8,
          0.085, "ML", True)
    meter(s, ux + 0.55, 20.35, "NATIONAL GRID CT METERING (ESB 750)")
    s.C(ux, 20.35, 0.08, DN)
    s.L(ux, 21.0, ux, 19.75, DN, lw=50)
    main = dev["msb_main"]
    brk(s, ux, 19.55, main["desc"].upper() + ("\nSTPU 6x, STD 0.3 S, INST 12x" if fx else ""), h=0.08)
    s.L(ux, 19.4, ux, 18.7, DN, lw=50)
    s.L(1.5, 18.7, 24.2, 18.7, DN, lw=70)
    T("MSB BUS  " + afc("MSB"), 4.0, 18.85, 0.085, "ML", True)
    spd(s, 1.9, 18.7, -1)
    s.L(1.25, 18.7, 1.25, 17.6, "E-GRND-N")
    ground(s, 1.25, 17.6)
    T("MBJ 2/0 + GEC" if fx else "MBJ + GEC", 1.45, 17.3, 0.09, "ML")
    T("(ONLY N-G BOND)" if fx else "", 1.45, 17.1, 0.09, "ML")
    cols = [("LP-1", 3.4), ("PP-1", 6.0), ("EVP-1", 8.6), ("RTU-1", 11.2), ("ATS-E", 14.0), ("HP-1", 16.3),
            ("SPARE", 18.0), ("SPACE", 19.7), ("ATS-S", 22.0)]
    for name, x in cols:
        fut = name in ("HP-1", "SPACE")
        s.L(x, 18.7, x, 18.15, "E-DIAG-FUTR" if fut else DN, lw=35)
        if name == "ATS-E":
            switch(s, x, 18.15, 17.8)
            if fx:
                fuse(s, x, 17.45, "60 A SWITCH\n40 A CLASS J TD", h=0.095)
            else:
                brk(s, x, 17.45, f"{F['ATS-E']['ocpd']} A 3P TM", h=0.095)
        elif name == "HP-1":
            brk(s, x, 17.95, "225 A 3P SPACE\nFUTURE HEAT PUMP", h=0.095, lay="E-DIAG-FUTR")
        elif name == "SPARE":
            brk(s, x, 17.95, "100 A 3P\nSPARE", h=0.095)
        elif name == "SPACE":
            brk(s, x, 17.95, "SPACE", h=0.095, lay="E-DIAG-FUTR")
        else:
            brk(s, x, 17.95, f"{F[name]['ocpd']} A 3P", h=0.095)
        if name in ("HP-1", "SPARE", "SPACE"):
            continue
        y_leave = 17.2 if name == "ATS-E" else 17.8
        s.L(x, y_leave, x, 14.0 if name not in ("ATS-E", "ATS-S") else 13.2, DN, lw=35)
        vtext(s, x - 0.15, 14.25 if name not in ("ATS-E", "ATS-S") else 13.45,
              fdr(name, "3" if name == "RTU-1" else "4"), h=0.105)
    meter(s, 8.6, 15.6, "SM-1")
    for name, x in (("LP-1", 3.4), ("PP-1", 6.0), ("EVP-1", 8.6)):
        sp = spec[name]
        panel_box(s, x, 14.0, 2.3, 1.3, [name, f"{sp['bus']} A MLO, {sp['spaces']} SPACES",
                                         f"{sp['aic'] // 1000} kAIC" if fx else "", afc(name)], lh=0.09)
    panel_box(s, 11.2, 14.0, 2.3, 1.0, ["RTU-1", "60 A NF DISCONNECT AT UNIT", afc("RTU-1")], lh=0.09)
    T("EMS-1 LIMITS EVP-1 TO 125 A (750.30)", 8.6, 12.45, 0.08, "MC")
    # ---- transfer switches ---------------------------------------------------------------
    g = M["gen"]

    def ats(x, name, rating, art, e_side):
        s.R(x - 0.6, 11.9, x + 0.6, 13.2, DN, lw=50)
        T(name, x, 12.85, 0.1, "MC", True)
        T(rating, x, 12.6, 0.09, "MC")
        T(art, x, 12.38, 0.09, "MC")
        T("N", x - 0.35, 13.05, 0.07, "MC", True)
        T("E", x + 0.45 * e_side, 12.55, 0.07, "MC", True)
        s.L(x, 11.9, x, 10.9, DN, lw=35)
    ats(14.0, "ATS-E", "40 A, 3-POLE" if fx else "40 A", "ART. 700, 10 S", 1)
    ats(22.0, "ATS-S", "100 A, 3-POLE" if fx else "100 A", "ART. 702", -1)
    sp = spec["EP-1"]
    panel_box(s, 14.0, 10.9, 3.0, 1.15, ["EP-1 EMERGENCY", f"{sp['bus']} A, {sp['main'].upper()}",
                                         (f"200 kA SCCR  " + afc("EP-1")) if fx else "60 A TM MAIN, TM BRANCHES"], lh=0.09)
    spd(s, 15.5, 10.3, 1)
    T("TO EGRESS LIGHTING, EXITS, FACP-1", 14.0, 9.55, 0.08, "MC")
    sp = spec["SP-1"]
    panel_box(s, 22.0, 10.9, 3.0, 1.15, ["SP-1 STANDBY", f"{sp['bus']} A MLO, {sp['spaces']} SPACES",
                                         (f"{sp['aic'] // 1000} kAIC  " + afc("SP-1")) if fx else ""], lh=0.09)
    s.L(22.0, 9.75, 22.0, 7.4, DN, lw=35)
    brk(s, 22.0, 9.3, f"{F['FIP-1']['ocpd']} A 3P", h=0.095)
    T(fdr("FIP-1"), 22.15, 8.4, 0.095, "ML")
    panel_box(s, 22.0, 7.4, 3.0, 1.15, ["FIP-1 FUEL ISLAND", "125 A, 30 A MCB, LOCKABLE, NEMA 4X",
                                        "C-FI 4-POLE CONTACTOR, ESS-1 / ESS-2"], lh=0.09)
    # ---- generator -----------------------------------------------------------------------
    gx, gy = 18.0, 5.4
    gen(s, gx, gy, r=0.4)
    for i, ln in enumerate([f"GEN-1 {g['kw']} kW / {g['kva']:.0f} kVA, 208Y/120 V, DIESEL",
                            f"{g['tank']} GAL SUB-BASE TANK, {g['hours']:.0f} H AT FULL LOAD",
                            g["nfpa110"].upper()]):
        T(ln, gx + 0.6, gy + 0.15 - i * 0.17, 0.08, "ML")
    s.L(gx, gy + 0.4, gx, 7.0, DN, lw=35)
    meter(s, gx, 6.4, "SM-2")
    s.L(17.4, 7.0, 18.6, 7.0, DN, lw=35)
    ce, cs_ = dev["cb_ge"], dev["cb_gs"]
    for x, c, side in ((17.4, ce, "L"), (18.6, cs_, "R")):
        if side == "L" and JM.corrected(stage):              # MTS-1 in this feeder, drawn below
            s.L(x, 7.0, x, 8.95, DN, lw=35)
            s.L(x, 9.95, x, 12.55, DN, lw=35)
        else:
            s.L(x, 7.0, x, 12.55, DN, lw=35)
        brk(s, x, 7.8, None)
        lab = c["desc"].upper().replace(" BREAKER ON GEN-1", "").replace("ELECTRONIC ", "")
        T(c["tag"], x + (-0.15 if side == "L" else 0.15), 8.05, 0.08, "MR" if side == "L" else "ML", True)
        parts = lab.split(", ")
        for i, ln in enumerate([parts[0], ", ".join(parts[1:])] if len(parts) > 1 else [lab]):
            if ln:
                T(ln, x + (-0.15 if side == "L" else 0.15), 7.83 - i * 0.18, 0.09, "MR" if side == "L" else "ML")
    s.L(17.4, 12.55, 14.6, 12.55, DN, lw=35)
    s.L(18.6, 12.55, 21.4, 12.55, DN, lw=35)
    T(fdr("GEN-ATS-E"), 16.0, 12.7, 0.095, "MC")
    T(fdr("GEN-ATS-S"), 20.0, 12.7, 0.095, "MC")
    T("CB-GE IN ITS OWN COMPARTMENT (700.10(B)(5))", 17.25, 8.6, 0.09, "MR")
    if JM.corrected(stage):
        # permanent connection for a temporary generator (700.3(F)): MTS-1 in the GEN-1 to ATS-E feeder
        s.R(16.8, 8.95, 18.0, 9.95, DN, lw=50)
        T("MTS-1", 17.4, 9.72, 0.09, "MC", True)
        T("60 A, 3-POLE", 17.4, 9.52, 0.075, "MC")
        T("DOUBLE THROW", 17.4, 9.37, 0.075, "MC")
        T("T", 16.92, 9.12, 0.07, "MC", True)
        T("P", 17.55, 9.05, 0.07, "MC", True)
        s.L(11.9, 9.12, 16.8, 9.12, DN, lw=35)
        fuse(s, 12.5, 9.12, None)
        T("40 A CLASS J, FACTORY WIRED", 12.75, 9.24, 0.075, "ML")
        panel_box(s, 9.9, 9.75, 4.0, 1.3, ["TGC-1 TEMPORARY GENERATOR CONNECTION", "NEMA 3R, 5 CAM-TYPE INLETS, LISTED WITH MTS-1",
                                           "SIGN: PHASE ROTATION A-B-C; NEUTRAL BONDED AT",
                                           "SERVICE, REMOVE THE PORTABLE UNIT'S N-G BOND"], lh=0.08)
        for i, ln in enumerate(["PERMANENT CONNECTION FOR A TEMPORARY SOURCE", "WHILE GEN-1 IS OUT OF SERVICE (700.3(F)).",
                                "MTS-1 AUX CONTACT TO RA-1: GEN-1 DISCONNECTED (E-605)"]):
            T(ln, 7.9, 8.3 - i * 0.16, 0.08, "ML")
    if fx:
        T("GEN-1 IS NOT A SEPARATELY DERIVED SYSTEM: SOLID NEUTRAL THROUGH 3-POLE TRANSFER SWITCHES, NO N-G BOND AT "
          "GEN-1 (250.30, 250.35(B))", 6.0, 4.3, 0.08, "ML", True)
    else:
        T("GEN-1: NEUTRAL BONDED TO GROUND AT THE GENERATOR (DETAIL 1, E-501)", 6.0, 4.3, 0.08, "ML", True)
    # ---- fault current table and notes ---------------------------------------------------
    rows = [("BUS", "225 kVA", "300 kVA", "RATING")]
    for bus in ("MSB", "LP-1", "PP-1", "EVP-1", "ATS-S", "SP-1", "ATS-E", "EP-1", "RTU-1", "FIP-1"):
        rating = "42 kA" if bus == "MSB" else (f"{spec[bus]['aic'] // 1000} kA" if bus in spec else
                                                ("22 kA WCR" if bus.startswith("ATS") else "5 kA SCCR"))
        if bus == "EP-1":
            rating = "200 kA (CF)"
        rows.append((bus, kA(fs2[bus]["total"]) if fx else "-", kA(fs3[bus]["total"]) if fx else "-",
                     rating if fx else "-"))
    rows.append(("GEN-1 terminals", kA(g["i_fault"]), "", "Subtransient"))
    yb = wtable(s, 25.2, 22.9, [1.4, 1.05, 1.05, 1.15], rows, h=0.085, title="AVAILABLE FAULT CURRENT",
                aligns=["ML", "MC", "MC", "MC"], min_rh=0.21)
    if stage == "90":
        cloud_table(s, 1)
        s.rc_cloud(9.4, 20.55, 17.6, 21.08, 1, label_at=(17.75, 21.3), arc=0.2)
        s.rc_cloud(13.2, 17.15, 15.5, 18.1, 2, label_at=(15.55, 18.05))
        s.rc_cloud(14.35, 7.4, 17.7, 8.9, 2, label_at=(13.65, 8.75), arc=0.22)
        s.rc_cloud(21.75, 8.1, 24.45, 8.7, 6, label_at=(21.0, 8.7))
        s.rc_cloud(5.75, 4.0, 23.9, 4.6, 7, label_at=(24.0, 4.5), arc=0.22)
    if JM.corrected(stage):
        s.ad_cloud(18.5, 5.05, 21.9, 5.72, 1, label_at=(22.0, 5.6), arc=0.22)
        s.ad_cloud(7.75, 7.77, 12.15, 9.92, 3, label_at=(7.8, 10.1), arc=0.3)
        s.ad_cloud(16.62, 8.8, 18.15, 10.1, 3, label_at=(15.95, 10.02), arc=0.25)
        s.ad_cloud(18.38, 7.48, 21.0, 8.22, 4, label_at=(19.6, 8.4), arc=0.2)
        s.ad_cloud(25.1, yb - 1.85, 30.2, yb - 1.42, 9, label_at=(30.27, yb - 1.55), arc=0.1)        # note 3
    wnotes(s, "NOTES", [
        "1. Fault current by the point-to-point method from T-1 (225 kVA, 2.5 % Z x 0.9, infinite primary) plus motor "
        "contribution at 4 x FLA; checked again for a 300 kVA unit. Equipment rated for the higher case with 10 % "
        "margin.",
        "2. Emergency system devices coordinate selectively with every supply-side device on both sources (700.32): "
        "see the coordination study (26 05 73.16).",
        "3. SPDs: Type 1 on the MSB (by choice; 230.67 requires one only for dwelling-type occupancies), Type 2 on EP-1 "
        "(700.8)." if JM.corrected(stage) else "3. SPDs: Type 1 on the MSB (230.67), Type 2 on EP-1 (700.8).",
        "4. Submeters SM-1 (EVP-1) and SM-2 (GEN-1 output) report to the BMS over BACnet (E-605).",
        "5. Conductors copper, 75 C; feeder sizes and voltage drop on E-604.",
    ], 25.2, yb - 0.45, 5.5, h=0.085)
    s.save(out / f"{s.fname}.dxf")
    return s


def e601_concepts(out, stage):
    M = MODEL(stage)
    s = JLSheet("E-601", "ONE-LINE DIAGRAM\n(CONCEPTS A AND B)", "NONE", "E-601_One-Line", stage, first="30")
    s.title_block(["30% concepts: 3-pole versus 4-pole transfer", "switches and where the neutral is bonded.",
                   "Preliminary sizes from the load study."])
    T = s.T
    ls = M["load"]
    for k, (title, pole, sds) in enumerate([("CONCEPT A (RECOMMENDED): 3-POLE ATS, SOLID NEUTRAL", 3, False),
                                            ("CONCEPT B: 4-POLE ATS, GENERATOR SEPARATELY DERIVED", 4, True)]):
        x0 = 0.9 + k * 12.6
        T(title, x0, 23.1, 0.13, "BL", True)
        xfmr(s, x0 + 1.5, 21.9, "T-1 225 kVA")
        s.L(x0 + 1.5, 21.53, x0 + 1.5, 20.6, "E-DIAG-N", lw=50)
        brk(s, x0 + 1.5, 20.3, f"{ls['rating']} A MAIN")
        s.L(x0 + 1.5, 20.15, x0 + 1.5, 19.6, "E-DIAG-N", lw=50)
        s.L(x0 + 0.5, 19.6, x0 + 9.0, 19.6, "E-DIAG-N", lw=70)
        T("MSB BUS", x0 + 0.5, 19.75, 0.08, "ML", True)
        ground(s, x0 + 0.6, 19.3)
        T("N-G BOND", x0 + 0.8, 18.95, 0.07, "ML")
        for name, x in (("ATS-S", x0 + 4.0), ("ATS-E", x0 + 7.0)):
            s.L(x, 19.6, x, 17.9, "E-DIAG-N", lw=35)
            s.R(x - 0.6, 16.6, x + 0.6, 17.9, "E-DIAG-N", lw=50)
            T(name, x, 17.5, 0.1, "MC", True)
            T(f"{pole}-POLE", x, 17.2, 0.08, "MC")
            T("N SOLID" if pole == 3 else "N SWITCHED", x, 16.95, 0.07, "MC")
            s.L(x, 16.6, x, 15.6, "E-DIAG-N", lw=35)
            panel_box(s, x, 15.6, 2.0, 0.6, ["SP-1" if name == "ATS-S" else "EP-1"])
        gen(s, x0 + 10.0, 17.3, label="GEN-1")
        s.L(x0 + 10.0, 16.98, x0 + 10.0, 16.2, "E-DIAG-N", lw=35)
        s.L(x0 + 4.6, 16.2, x0 + 10.0, 16.2, "E-DIAG-N", lw=35)
        s.L(x0 + 4.6, 16.2, x0 + 4.6, 16.6, "E-DIAG-N")
        s.L(x0 + 7.6, 16.2, x0 + 7.6, 16.6, "E-DIAG-N")
        if sds:
            ground(s, x0 + 10.6, 16.8)
            T("N-G BOND + GEC AT GEN-1 (250.30(A))", x0 + 8.2, 15.9, 0.075, "ML")
        else:
            T("NO N-G BOND AT GEN-1; FRAME BONDED BY EGC", x0 + 8.2, 15.9, 0.075, "ML")
    rows = [("CRITERION", "CONCEPT A: 3-POLE", "CONCEPT B: 4-POLE"),
            ("Neutral-to-ground bond", "One, at the service (250.24(A)(5))", "At the service and at GEN-1 (250.30(A)(1))"),
            ("Generator is separately derived", "No (250.35(B) EGC sizing)", "Yes: GEC and electrode at GEN-1 (250.30(C))"),
            ("Ground-fault protection", "None required: 800 A at 208Y/120 V (230.95 does not apply)",
             "Only reason to isolate neutrals; not needed here"),
            ("Equipment cost (2 ATS)", "Base", "About $6,000 more (4-pole switches, GES at GEN-1)"),
            ("Risks", "None identified", "Neutral switching contacts to maintain; parallel neutral paths if miswired"),
            ("Signs", "700.7(B), 702.7 at the service and GEN-1", "Same"),
            ("Recommendation", "Use Concept A", "")]
    y = wtable(s, 0.9, 14.4, [3.4, 7.6, 7.6], rows, h=0.09, title="TRANSFER SWITCH DECISION", min_rh=0.26,
               aligns=["ML", "ML", "ML"])
    rows = [("ITEM", "kVA")] + [(d, f"{v:.1f}") for d, v in ls["items"]] + [
        ("Total", f"{ls['kva']:.1f}"), ("Amperes at 208 V", f"{ls['amps']:.0f} A"),
        ("With 25 % spare", f"{ls['with_spare']:.0f} A -> {ls['rating']} A service")]
    wtable(s, 19.6, 14.4, [8.6, 1.2], rows, h=0.085, title="PRELIMINARY LOAD STUDY (220.87)", aligns=["ML", "MR"],
           min_rh=0.24, bold_rows=(len(rows) - 1,))
    notes(s, "30% NOTES", [
        "1. Generator size, coordination devices and fault current come at 60% once the starting steps and the "
        "utility's transformer data are known.",
        "2. Both concepts keep emergency (ATS-E, EP-1) and standby (ATS-S, SP-1) on separate transfer switches.",
    ], 0.9, y - 0.4, 18.0, h=0.09, dy=0.17, wrap=200)
    s.save(out / f"{s.fname}.dxf")
    return s


# ==========================================================================================
# E-605 Standby power and controls riser
# ==========================================================================================
def e605(out, stage):
    M = MODEL(stage)
    s = JLSheet("E-605", "STANDBY POWER AND\nCONTROLS RISER", "NONE", "E-605_Standby_Controls_Riser", stage,
                first="60")
    s.title_block(["Generator, transfer switch and annunciator", "wiring, EV energy management, submeters",
                   "and the BMS interface."])
    T = s.T
    boxes = {
        "GEN-1": (3.0, 19.5, "GEN-1 CONTROLLER", ["NFPA 110 LEVEL 1", "START/STOP, ALARMS", "BATTERY CHARGER BC-1",
                                                   "BLOCK HEATER BH-1"]),
        "RA-1": (3.0, 15.0, "RA-1 REMOTE ANNUNCIATOR", ["CORRIDOR 101 AT FACP-1", "NFPA 110 5.6.6"] + (
            ["GEN-1 DISCONNECTED (MTS-1)"] if JM.corrected(stage) else [])),
        "ESTOP": (3.0, 11.8, "GEN-1 REMOTE STOP", ["OUTSIDE ROOM 102 DOOR,", "GUARDED (NFPA 110 5.6.5.6)"]),
        "ATS-E": (9.0, 19.5, "ATS-E (ART. 700)", ["ENGINE START CONTACT", "EXERCISER, 10 S TRANSFER",
                                                  "AUX: ON EMERGENCY"]),
        "ATS-S": (9.0, 15.0, "ATS-S (ART. 702)", ["ENGINE START CONTACT", "PRE-TRANSFER SIGNAL",
                                                  "LOAD SHED / SEQUENCER"]),
        "SEQ": (9.0, 11.0, "LOAD SEQUENCER", ["STEP 2: 15 S  STEP 3: 25 S", "STEP 4: 35 S  STEP 5: DOORS",
                                             "OUTPUTS TO EFC-1, UH RELAYS"]),
        "FACP": (15.0, 19.5, "FACP-1", ["MM-1 GEN RUNNING", "MM-2 GEN TROUBLE", "MM-3/MM-4 ATS ON EMERG."]),
        "EMS": (15.0, 15.0, "EMS-1 EV ENERGY MGMT", ["CAP 125 A (45 kVA)", "CT ON EVP-1 FEEDER",
                                                    "OCPP TO EVC-1..8"]),
        "SM": (15.0, 11.0, "SUBMETERS", ["SM-1 EVP-1 FEEDER", "SM-2 GEN-1 OUTPUT", "BACNET/IP"]),
        "BMS": (21.0, 15.0, "BMS (BY OTHERS)", ["BACNET/IP", "CABLING BY OWNER'S", "BMS VENDOR"]),
        "FIP": (21.0, 11.0, "FIP-1 / C-FI", ["ESS-1, ESS-2 LOOP", "MANUAL RESET RELAY", "514.11(A)"]),
        "EFC": (21.0, 19.5, "EFC-1 EXHAUST FANS", ["CO/NO2 SENSORS", "AIRFLOW ALARM", "E-402"]),
    }
    if JM.corrected(stage):
        boxes["TGC"] = (3.0, 23.0, "TGC-1 / MTS-1", ["TEMPORARY GENERATOR CONNECTION", "AUX CONTACT: GEN-1 DISCONNECTED",
                                                      "START TERMINALS FROM ATS-E", "700.3(F)"])
        s.P([(0.8, 22.2), (0.52, 22.2), (0.52, 14.2), (0.8, 14.2)], "E-COMM-N", lw=35)
        T("2/C #14, 3/4\" C, TO RA-1", 0.65, 20.45, 0.07, "ML")
        s.ad_cloud(0.38, 21.2, 5.4, 23.2, 3, label_at=(5.5, 23.1), arc=0.3)
        s.ad_cloud(1.4, 13.8, 4.6, 14.1, 3, label_at=(4.62, 13.6), arc=0.15)
        # second engine-start contact on ATS-E, for a temporary generator
        s.P([(8.0, 19.5), (8.0, 21.9), (5.2, 21.9)], "E-COMM-N", lw=35)
        T("2/C #14 START, 3/4\" C", 8.15, 21.0, 0.07, "ML")
        T("(SECOND CONTACT)", 8.15, 20.8, 0.07, "ML")
        s.ad_cloud(7.75, 20.6, 10.3, 21.25, 3, label_at=(10.4, 21.2), arc=0.2)
    for k, (x, y, title, lines) in boxes.items():
        s.R(x - 2.2, y - 1.6, x + 2.2, y, "E-DIAG-N", lw=50)
        T(title, x, y - 0.22, 0.1, "MC", True, maxw=4.2)
        for i, ln in enumerate(lines):
            T(ln, x, y - 0.55 - i * 0.25, 0.08, "MC", maxw=4.2)
    links = [("GEN-1", "ATS-E", "2/C #14 START, 1\" C (SHARED)"), ("GEN-1", "ATS-S", ""),
             ("GEN-1", "RA-1", "RS-485, 3/4\" C"),
             ("ATS-S", "SEQ", "6/C #14"), ("ATS-E", "FACP", "MM-3 AUX CONTACT"),
             ("EMS", "BMS", "CAT 6A (BY OTHERS)"), ("SM", "BMS", "CAT 6A (BY OTHERS)"),
             ("EMS", "SM", "CT LEADS")]
    # links with a box in the straight path, routed round it: GEN-1 to the remote stop (past RA-1), GEN-1 to
    # FACP-1 (over ATS-E), the sequencer to FIP-1 (under the submeters) and on to EFC-1 (east of FIP-1 and the BMS)
    for pts, lab, at in [([(5.2, 18.1), (5.6, 18.1), (5.6, 11.0), (5.2, 11.0)], "2/C #14, 3/4\" C", (5.7, 12.4)),
                         ([(4.0, 19.5), (4.0, 19.9), (14.0, 19.9), (14.0, 19.5)], "", None),
                         ([(10.0, 9.4), (10.0, 9.0), (20.0, 9.0), (20.0, 9.4)], "", None),
                         ([(20.0, 9.0), (23.6, 9.0), (23.6, 18.7), (23.2, 18.7)], "", None)]:
        s.P(pts, "E-COMM-N", lw=35)
        if lab:
            T(lab, *at, 0.07, "ML")
    for a, b, lab in links:
        ax, ay = boxes[a][0], boxes[a][1] - 0.8
        bx, by = boxes[b][0], boxes[b][1] - 0.8
        if ay == by:
            x0, x1 = (ax + 2.2, bx - 2.2) if bx > ax else (ax - 2.2, bx + 2.2)
            s.L(x0, ay, x1, by, "E-COMM-N", lw=35)
            if lab:
                T(lab, (x0 + x1) / 2, ay + 0.12, 0.07, "MC")
        elif ax == bx:
            y0, y1 = (ay - 0.8, by + 0.8) if by < ay else (ay + 0.8, by - 0.8)
            s.L(ax, y0, bx, y1, "E-COMM-N", lw=35)
            if lab:
                T(lab, ax + 0.1, (y0 + y1) / 2, 0.07, "ML")
        else:
            s.P([(ax + 2.2, ay), ((ax + bx) / 2, ay), ((ax + bx) / 2, by), (bx - 2.2, by)], "E-COMM-N", lw=35)
            if lab:
                T(lab, (ax + bx) / 2 + 0.1, (ay + by) / 2, 0.07, "ML")
    rows = [("STEP", "DELAY", "LOADS", "START kVA", "DIP")]
    for n, d, kva, dp in M["gen"]["steps"]:
        rows.append((n, {"1": "10 s", "2": "15 s", "3": "25 s", "4": "35 s", "5": "on demand"}.get(n, ""), d,
                     f"{kva:.1f}", f"{dp * 100:.1f} %"))
    y = wtable(s, 0.9, 8.6, [0.5, 0.9, 7.0, 0.9, 0.7], rows, h=0.085, title="GENERATOR STARTING SEQUENCE",
               aligns=["MC", "MC", "ML", "MC", "MC"], min_rh=0.22)
    notes(s, "NOTES", [
        "1. Control and signal cables per 26 05 23 in their own raceways; emergency circuits stay separate from "
        "normal wiring (700.10(B)).",
        "2. Loss of the generator start circuit (open or short) starts the generator (700.10(D)(3) style "
        "supervision; ATS start contacts fail-safe).",
        "3. EMS-1 rolls charging back to 125 A total and sheds all charging on a BMS demand signal; chargers are "
        "not on standby power.",
        "4. Telecom and BMS cabling are by others: Contract E installs the conduit and boxes with pull strings.",
    ], 12.6, 8.6, 17.9, h=0.085, dy=0.16, wrap=210)
    s.save(out / f"{s.fname}.dxf")
    return s


DIAG_BUILDERS = {"E-001": e001, "E-002": e002, "ED-601": ed601, "E-601": e601, "E-605": e605}
