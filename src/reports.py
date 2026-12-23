"""Generate the written deliverables from the design model and the drawing take-offs.

usage: python reports.py <repo_root>

Writes, under docs/:
  calculation-report.md      the seven calculations the brief asks for, with tables
  takeoff.csv                device counts read from the drawing blocks, checked against AutoCAD's own count
  engineers-estimate.md/.csv priced from the take-off
  bid-form.md                lump-sum base bid, add alternate 1, unit prices
  energy-memo.md             existing versus new lighting kW, kWh and simple payback
  submittal-review-log.md    one panelboard product data sheet checked against 26 24 16
  application-wording.md     the brief's application lines with the bracketed values filled
Everything numeric comes from design.py, so the report, the estimate and the sheets agree.
"""
import csv
import re
from string import capwords
import sys
from collections import Counter
from pathlib import Path

import ezdxf

import design as D
from cad import ISSUE_DATE, REPO_URL

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "..")
DOCS = ROOT / "docs"
DXF = ROOT / "dxf"
LOG = ROOT / "build" / "log"
R = D.run()
C = R["circuits"]
FD = R["feeders"]
FS = R["fault"]
PTS = {p["point"]: p for p in FS["points"]}
SPEC_DOC = ("Google Doc \"AutoCAD Project Description: NYS Engineer Trainee (Electrical)\", "
            "main tab, revision 5, last modified 2026-12-09 19:34 UTC")
SPEC_CHECKED = "2026-12-09 at 19:48 UTC"
VENT_CFM = 8000          # EF-1 + EF-2, by the mechanical design (assumed)
BANNER = ("Self-directed portfolio project. The facility is fictional; this document is not for construction "
          f"and has not been reviewed by a licensed engineer or an AHJ. Repository: https://{REPO_URL}")


def money(x):
    return f"${x:,.0f}"


def table(head, rows, align=None):
    align = align or ["l"] + ["r"] * (len(head) - 1)
    sep = ["---:" if a == "r" else (":---:" if a == "c" else "---") for a in align]
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join(sep) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(out)


def kA(a):
    return f"{a / 1000:.1f} kA"


# ==========================================================================
# Take-off: count the blocks in the drawings, and check against AutoCAD's count
# ==========================================================================
SHEET_FILES = {"ED-101": "ED-101_Demolition_Plan", "E-101": "E-101_Lighting_Plan", "E-102": "E-102_Power_Plan"}


def dxf_inserts(sheet):
    doc = ezdxf.readfile(DXF / f"{SHEET_FILES[sheet]}.dxf")
    rows = []
    for e in doc.modelspace().query("INSERT"):
        ckt = e.get_attrib_text("CKT", "") if e.has_attrib("CKT") else ""
        rows.append((e.dxf.name, e.dxf.layer, ckt))
    return rows


def autocad_counts(sheet):
    """Block counts AutoCAD printed while building the DWG (LISP count in acad/sheet.scr)."""
    f = LOG / f"{SHEET_FILES[sheet]}.log"
    if not f.exists():
        return {}
    txt = f.read_text(errors="ignore")
    return {m.group(1): int(m.group(2)) for m in re.finditer(r"COUNT ([A-Z0-9-]+) (\d+)", txt)}


TAKEOFF_ITEMS = [  # sheet, block, layer filter, circuit prefix filter, description
    ("ED-101", "LUM-E-HID", "E-LITE-D", None, "E1 400 W metal-halide high-bay, remove"),
    ("ED-101", "LUM-E-2X4", "E-LITE-D", None, "E2 2x4 fluorescent troffer, remove"),
    ("ED-101", "LUM-E-2X2", "E-LITE-D", None, "E3 2x2 fluorescent troffer, remove"),
    ("ED-101", "LUM-E-STRIP", "E-LITE-D", None, "E4 fluorescent strip, remove"),
    ("ED-101", "EXIT-E", "E-LITE-D", None, "E5 fluorescent exit sign, remove"),
    ("ED-101", "REC-DUP", "E-POWR-D", None, "Garage receptacle at 18 in., remove"),
    ("E-101", "LUM-A", "E-LITE-N", None, "Type A LED high-bay"),
    ("E-101", "LUM-AE", "E-LITE-EMER-N", None, "Type AE LED high-bay with emergency driver"),
    ("E-101", "LUM-B", "E-LITE-N", None, "Type B LED 2x4 troffer"),
    ("E-101", "LUM-C", "E-LITE-N", None, "Type C LED 4 ft strip"),
    ("E-101", "LUM-D", "E-LITE-N", None, "Type D LED 2x2 panel"),
    ("E-101", "EXIT", "E-LITE-EMER-N", None, "Type X LED exit sign"),
    ("E-101", "EMU", "E-LITE-EMER-N", None, "Type EM emergency unit"),
    ("E-101", "SENS-OS", "E-LITE-CTRL-N", None, "Occupancy sensor"),
    ("E-101", "SENS-VS", "E-LITE-CTRL-N", None, "Vacancy sensor"),
    ("E-101", "SENS-DS", "E-LITE-CTRL-N", None, "Daylight sensor"),
    ("E-101", "SW-LV", "E-LITE-CTRL-N", None, "Low-voltage switch station"),
    ("E-101", "SW-1P", "E-LITE-CTRL-N", None, "Toggle switch"),
    ("E-101", "EQ-CONN", "E-LITE-CTRL-N", None, "Lighting control panel LCP-1"),
    ("E-102", "REC-DUP", "E-POWR-N", None, "Duplex receptacle, office wing"),
    ("E-102", "REC-GFI", "E-POWR-N", "PP", "GFCI receptacle, garage, 48 in. AFF"),
    ("E-102", "REC-GFI", "E-POWR-N", "LP", "GFCI receptacle, office wing"),
    ("E-102", "REC-WP", "E-POWR-N", None, "GFCI receptacle, weatherproof in-use cover"),
    ("E-102", "REC-DED", "E-POWR-N", None, "Dedicated receptacle"),
    ("E-102", "REC-CR", "E-POWR-N", None, "Cord reel, 120 V"),
    ("E-102", "REC-650", "E-POWR-N", None, "Welding receptacle NEMA 6-50R"),
    ("E-102", "EQ-MOTOR", "E-POWR-EQPM-N", None, "Motor connection (reconnect existing)"),
    ("E-102", "EQ-CONN", "E-POWR-EQPM-N", None, "Equipment connection (RTU-1, EWH-1)"),
    ("E-102", "DISC", "E-POWR-EQPM-N", None, "Disconnect switch"),
    ("E-102", "EVSE", "E-POWR-N", None, "EV charger pedestal, base bid"),
    ("E-102", "EVSE", "E-DIAG-FUTR", None, "EV charger pedestal, add alternate 1"),
]


def takeoff():
    ins = {s: dxf_inserts(s) for s in SHEET_FILES}
    acad = {s: autocad_counts(s) for s in SHEET_FILES}
    rows = []
    for sheet, blk, lay, pre, desc in TAKEOFF_ITEMS:
        n = sum(1 for b, l, ckt in ins[sheet]
                if b == blk and l == lay and (pre is None or ckt.split("-")[0] == pre))
        total_dxf = sum(1 for b, l, ckt in ins[sheet] if b == blk)
        rows.append(dict(sheet=sheet, block=blk, layer=lay, circuit=pre or "", desc=desc, qty=n,
                         block_total_dxf=total_dxf, block_total_autocad=acad[sheet].get(blk, "")))
    return rows


TO = takeoff()


def q(sheet, block, pre=None, layer=None):
    return sum(r["qty"] for r in TO if r["sheet"] == sheet and r["block"] == block
               and (pre is None or r["circuit"] == pre) and (layer is None or r["layer"] == layer))


# ==========================================================================
# Engineer's estimate
# ==========================================================================
# Installed unit costs (material + labor at an assumed NYS prevailing-wage rate, Albany County, 2026).
# They are the author's planning assumptions, not quotes: check against RSMeans or contractor pricing.
WIRE_RATE = {"12": 14.0, "10": 17.0, "8": 22.0, "6": 27.0}   # $ per ft of 1-phase branch circuit in EMT
FEEDER_RATE = {"4": 40.0, "1": 48.0, "1/0": 58.0}             # $ per ft, 4 wires + EGC in EMT
MARKUPS = [("General conditions", 0.08), ("Overhead and profit", 0.15), ("Design contingency", 0.10),
           ("Performance and payment bonds", 0.02)]


def branch_cost(c):
    rate = WIRE_RATE[c.wire] * (1.25 if c.poles == 3 else 1.0)
    return c.length * rate, rate


def ev_trench_ft(names):
    return 41 + max(D.EV_POS[n][0] for n in names) - 126.5


def estimate():
    """Returns (base items, alternate items); each item is a dict with div, desc, src, qty, unit, rate."""
    base, alt = [], []

    def add(lst, div, desc, src, qty, unit, rate):
        if qty:
            if isinstance(qty, float) and qty.is_integer():
                qty = int(qty)
            lst.append(dict(div=div, desc=desc, src=src, qty=qty, unit=unit, rate=rate))

    # --- demolition (ED-101 counts)
    add(base, "Demolition", "Remove metal-halide high-bay E1 incl. ballast and whip", "ED-101 LUM-E-HID",
        q("ED-101", "LUM-E-HID"), "ea", 95)
    add(base, "Demolition", "Remove fluorescent troffers and strips E2, E3, E4", "ED-101 LUM-E-2X4/2X2/STRIP",
        q("ED-101", "LUM-E-2X4") + q("ED-101", "LUM-E-2X2") + q("ED-101", "LUM-E-STRIP"), "ea", 55)
    add(base, "Demolition", "Remove fluorescent exit signs E5", "ED-101 EXIT-E", q("ED-101", "EXIT-E"), "ea", 40)
    add(base, "Demolition", "Remove garage receptacles and wiring to source", "ED-101 REC-DUP (E-POWR-D)",
        q("ED-101", "REC-DUP"), "ea", 60)
    add(base, "Demolition", "Remove existing 400 A switchboard MDP", "ED-101 keynote 1", 1, "ls", 4500)
    add(base, "Demolition", "Remove existing panels LP-A and PP-A with feeders", "ED-101 keynote 2", 2, "ea", 900)
    add(base, "Demolition", "Remove existing service lateral conductors", "ED-101 keynote 11", 1, "ls", 1800)
    # --- distribution (E-601)
    add(base, "Distribution", "Switchboard MSB, 400 A, 208Y/120 V, 42 kA, with SPD", "E-601", 1, "ea", 38000)
    add(base, "Distribution", "Panelboard LP-1, 225 A MLO, 42 spaces, 22 kA, with breakers", "E-601, E-602", 1, "ea",
        6800)
    add(base, "Distribution", "Panelboard PP-1, 225 A MLO, 42 spaces, 22 kA, with breakers", "E-601, E-602", 1, "ea",
        6800)
    add(base, "Distribution", "Panelboard EVP-1, 225 A MLO, 24 spaces, 22 kA, lockable EV breakers", "E-601, E-602",
        1, "ea", 5600)
    sets, sl = D.SERVICE["sets"], D.SERVICE_LEN
    add(base, "Distribution", f"Service lateral, {sets} sets 4 #{D.SERVICE['wire']} Cu in 2-1/2 in. PVC (per set-ft)",
        "E-601", sets * sl, "set-ft", 110)
    for p in ("LP-1", "PP-1", "EVP-1"):
        f = FD[p]
        add(base, "Distribution", f"Feeder MSB to {p}: 4 #{f['wire']} + #{f['egc']} G Cu, {f['conduit']} in. EMT",
            "E-601 feeder schedule", f["length"], "ft", FEEDER_RATE[f["wire"]])
    add(base, "Distribution", "Service outage, utility coordination, temporary power for FACP", "E-601 notes", 1,
        "ls", 6000)
    add(base, "Distribution", "Grounding electrode system: rods, Ufer connection, GEC, bonding", "E-501 detail 2", 1,
        "ls", 3800)
    add(base, "Distribution", "Fault-current marking (110.24), arc-flash labels (110.16), panel directories",
        "E-501 detail 6", 1, "ls", 1500)
    # --- lighting (E-101 counts)
    fx = {"LUM-A": ("Type A LED high-bay", 620), "LUM-AE": ("Type AE LED high-bay, emergency driver", 980),
          "LUM-B": ("Type B LED 2x4 troffer", 310), "LUM-C": ("Type C LED 4 ft strip", 210),
          "LUM-D": ("Type D LED 2x2 panel", 260), "EXIT": ("Type X LED exit sign", 260),
          "EMU": ("Type EM emergency unit", 240)}
    nfx = 0
    for blk, (desc, rate) in fx.items():
        n = q("E-101", blk)
        nfx += n
        add(base, "Lighting", desc, f"E-101 {blk}", n, "ea", rate)
    add(base, "Lighting", "Luminaire connection: box, whip, local wiring between luminaires", "E-101 all luminaires",
        nfx, "ea", 185)
    ctl = {"SENS-OS": ("Occupancy sensor", 260), "SENS-VS": ("Vacancy sensor", 180),
           "SENS-DS": ("Daylight sensor", 290), "SW-LV": ("Low-voltage switch station", 220),
           "SW-1P": ("Toggle switch", 120)}
    for blk, (desc, rate) in ctl.items():
        add(base, "Lighting controls", desc, f"E-101 {blk}", q("E-101", blk), "ea", rate)
    add(base, "Lighting controls", "Lighting control panel LCP-1 with time switch and 0-10 V wiring",
        "E-101 EQ-CONN (LCP-1)", q("E-101", "EQ-CONN"), "ea", 4800)
    # --- receptacles (E-102 counts)
    add(base, "Receptacles", "Duplex receptacle, office wing (reuse box, new device, plate, wiring)",
        "E-102 REC-DUP", q("E-102", "REC-DUP"), "ea", 95)
    add(base, "Receptacles", "GFCI receptacle, garage, new box at 48 in. AFF with EMT drop", "E-102 REC-GFI (PP-1)",
        q("E-102", "REC-GFI", "PP"), "ea", 420)
    add(base, "Receptacles", "GFCI receptacle, office wing", "E-102 REC-GFI (LP-1)", q("E-102", "REC-GFI", "LP"),
        "ea", 150)
    add(base, "Receptacles", "GFCI receptacle, weatherproof in-use cover", "E-102 REC-WP", q("E-102", "REC-WP"),
        "ea", 380)
    add(base, "Receptacles", "Dedicated receptacle", "E-102 REC-DED", q("E-102", "REC-DED"), "ea", 260)
    add(base, "Receptacles", "Cord reel, 120 V, ceiling-mounted", "E-102 REC-CR", q("E-102", "REC-CR"), "ea", 780)
    add(base, "Receptacles", "Welding receptacle NEMA 6-50R with 50 A 2-pole GFCI breaker", "E-102 REC-650",
        q("E-102", "REC-650"), "ea", 1350)
    # --- equipment connections
    add(base, "Equipment", "Reconnect existing motor (lift, compressor, fan, door operator, heater)",
        "E-102 EQ-MOTOR", q("E-102", "EQ-MOTOR"), "ea", 650)
    add(base, "Equipment", "Reconnect RTU-1 and EWH-1", "E-102 EQ-CONN", q("E-102", "EQ-CONN"), "ea", 900)
    add(base, "Equipment", "Disconnect switch, non-fused, NEMA 1 or 3R", "E-102 DISC", q("E-102", "DISC"), "ea", 520)
    # --- branch circuits (routed lengths from the design model; EV priced below)
    by = Counter()
    for c in C:
        if c.kind in ("EV", "SPARE", "SPACE"):
            continue
        cost, rate = branch_cost(c)
        by[(c.wire, c.poles == 3, rate)] += c.length
    for (w, three, rate), ft in sorted(by.items(), key=lambda kv: (D.SIZES.index(kv[0][0]), kv[0][1])):
        add(base, "Branch circuits", f"Branch circuit #{w} Cu, {'3-phase' if three else '1-phase'}, in EMT "
            "(homerun length per circuit)", "E-602 panel schedules", round(ft), "ft", rate)
    # --- EV charging, base bid
    ev_base = [e.tag for e in D.EQUIP if e.kind == "EV"]
    ev_all = ev_base + [e.tag for e in D.EQUIP_ALT]
    n_ev = q("E-102", "EVSE", layer="E-POWR-N")
    add(base, "EV charging", "Level 2 EV charger, 32 A, on pedestal (owner-selected, networked)", "E-102 EVSE",
        n_ev, "ea", 5200)
    add(base, "EV charging", "Concrete pedestal base and two steel bollards", "E-501 detail 1", n_ev, "ea", 2400)
    ev_ft = sum(c.length for c in C if c.kind == "EV" and "ALT" not in c.desc)
    add(base, "EV charging", "EV branch circuits 2 #6 + #8 G Cu (upsized for voltage drop)", "E-602, E-601",
        round(ev_ft), "ft", WIRE_RATE["6"])
    tr = ev_trench_ft(ev_all)
    add(base, "EV charging", "Trench, six 1 in. PVC, warning tape, saw-cut and patch pavement", "E-102, E-501 detail 5",
        round(tr), "ft", 65)
    add(base, "EV charging", "Commissioning, network activation and load test per charger", "26 27 43", n_ev, "ea", 600)
    # --- general
    add(base, "General", "Firestopping, patching, cleanup", "General notes", 1, "ls", 2500)
    add(base, "General", "Testing, record drawings, O&M manuals, training", "Div 26 Part 3", 1, "ls", 4500)
    # --- add alternate 1: two more chargers in the conduits the base bid installs
    n_alt = q("E-102", "EVSE", layer="E-DIAG-FUTR")
    add(alt, "EV charging", "Level 2 EV charger, 32 A, on pedestal (EV-5, EV-6)", "E-102 EVSE (dashed)", n_alt, "ea",
        5200)
    add(alt, "EV charging", "Concrete pedestal base and two steel bollards", "E-501 detail 1", n_alt, "ea", 2400)
    alt_ft = sum(c.length for c in C if c.kind == "EV" and "ALT" in c.desc)
    add(alt, "EV charging", "Pull 2 #6 + #8 G Cu in the empty base-bid conduits", "E-602 EVP-1-6, -10",
        round(alt_ft), "ft", 15)
    add(alt, "EV charging", "40 A 2-pole lockable breaker in EVP-1 spaces 6 and 10", "E-602", n_alt, "ea", 450)
    add(alt, "EV charging", "Commissioning, network activation and load test per charger", "26 27 43", n_alt, "ea",
        600)
    return base, alt


def priced(items):
    sub = sum(i["qty"] * i["rate"] for i in items)
    steps, run = [], sub
    for name, pct in MARKUPS:
        amt = run * pct
        steps.append((name, pct, amt))
        run += amt
    return sub, steps, run


BASE, ALT = estimate()
B_SUB, B_STEPS, B_TOTAL = priced(BASE)
A_SUB, A_STEPS, A_TOTAL = priced(ALT)


def round_bid(x):
    return round(x / 100) * 100


def lighting_cost():
    """Installed cost of the lighting retrofit (demolition of old luminaires, new luminaires, controls,
    lighting branch circuits), carried through the same markups as the estimate."""
    lt = [i for i in BASE if i["div"] in ("Lighting", "Lighting controls")
          or (i["div"] == "Demolition" and ("E1" in i["desc"] or "E2" in i["desc"] or "E5" in i["desc"]))]
    sub = sum(i["qty"] * i["rate"] for i in lt)
    lt_ckt = sum(branch_cost(c)[0] for c in C if c.kind == "LTG")
    sub += lt_ckt
    factor = 1.0
    for _, pct in MARKUPS:
        factor *= 1 + pct
    return sub * factor, sub, lt_ckt


# ==========================================================================
# Writers
# ==========================================================================
def write(name, text):
    p = DOCS / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.rstrip() + "\n")
    print("wrote", p.relative_to(ROOT))


def takeoff_csv():
    p = DOCS / "takeoff.csv"
    with p.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sheet", "block", "layer", "circuit_prefix", "description", "quantity",
                    "block_total_in_dxf", "block_total_counted_by_autocad"])
        for r in TO:
            w.writerow([r["sheet"], r["block"], r["layer"], r["circuit"], r["desc"], r["qty"],
                        r["block_total_dxf"], r["block_total_autocad"]])
    print("wrote", p.relative_to(ROOT))


def estimate_files():
    p = DOCS / "engineers-estimate.csv"
    with p.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["schedule", "division", "description", "take-off source", "quantity", "unit", "unit cost",
                    "extended"])
        for sched, items in (("Base bid", BASE), ("Add alternate 1", ALT)):
            for i in items:
                w.writerow([sched, i["div"], i["desc"], i["src"], i["qty"], i["unit"], f"{i['rate']:.2f}",
                            f"{i['qty'] * i['rate']:.2f}"])
    print("wrote", p.relative_to(ROOT))

    def section(items, steps, sub, total):
        rows, out = [], []
        div = None
        for i in items:
            rows.append((i["div"] if i["div"] != div else "", i["desc"], i["src"], f"{i['qty']:,}", i["unit"],
                         money(i["rate"]) if i["rate"] >= 100 else f"${i['rate']:,.2f}",
                         money(i["qty"] * i["rate"])))
            div = i["div"]
        out.append(table(["Division", "Item", "Take-off source", "Qty", "Unit", "Unit cost", "Extended"], rows,
                         ["l", "l", "l", "r", "c", "r", "r"]))
        mk = [("**Direct cost subtotal**", "", money(sub))]
        for name, pct, amt in steps:
            mk.append((name, f"{pct * 100:.0f} %", money(amt)))
        mk.append(("**Total**", "", f"**{money(total)}**"))
        out.append("")
        out.append(table(["", "Rate", "Amount"], mk, ["l", "r", "r"]))
        return "\n".join(out)

    by_div = Counter()
    for i in BASE:
        by_div[i["div"]] += i["qty"] * i["rate"]
    div_rows = [(d, money(v), f"{v / B_SUB * 100:.1f} %") for d, v in by_div.items()]
    txt = f"""# Engineer's estimate

**Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional), near Albany, NY**
Issued for bid {ISSUE_DATE}, drawings E-001 through E-602.

> {BANNER}

## Basis

- Quantities are counted from the drawing blocks: the take-off tables on ED-101, E-101 and E-102, saved in
  [takeoff.csv](takeoff.csv). The script that builds the DWGs also has AutoCAD count every block, and the two
  counts are compared in that file. Branch-circuit footage is the routed homerun length of each circuit on
  E-602; feeder and service lengths are from the E-601 feeder schedule.
- Unit costs are installed costs (material plus labor at an assumed New York State prevailing wage for Albany
  County, 2026). They are planning assumptions made for this exercise, not quotes or published cost data.
  Before using them for a real budget, check them against RSMeans data or contractor pricing.
- Markups are compounded in this order: general conditions 8 %, overhead and profit 15 %, design contingency
  10 %, bonds 2 %.
- Excluded: fire alarm, telecom cabling and the standby generator (not in scope); utility charges for the
  service outage; hazardous-material abatement other than lamp and ballast recycling; and any NYSERDA or utility
  incentives.

## Summary

{table(["Schedule", "Direct cost", "Total with markups", "Rounded"],
       [("Base bid (lump sum)", money(B_SUB), money(B_TOTAL), f"**{money(round_bid(B_TOTAL))}**"),
        ("Add alternate 1: two more Level 2 chargers (EV-5, EV-6)", money(A_SUB), money(A_TOTAL),
         f"**{money(round_bid(A_TOTAL))}**"),
        ("Base bid plus add alternate 1", money(B_SUB + A_SUB), money(B_TOTAL + A_TOTAL),
         f"**{money(round_bid(B_TOTAL) + round_bid(A_TOTAL))}**")],
       ["l", "r", "r", "r"])}

Base-bid direct cost by division:

{table(["Division", "Direct cost", "Share"], div_rows)}

## Base bid

{section(BASE, B_STEPS, B_SUB, B_TOTAL)}

## Add alternate 1: two more Level 2 EV chargers

The base bid installs EVP-1 for six chargers (feeder, bus and spaces) and lays the two extra 1 in. conduits,
with pull strings, in the same trench. So the alternate is only the equipment, the wire and the commissioning.

{section(ALT, A_STEPS, A_SUB, A_TOTAL)}
"""
    write("engineers-estimate.md", txt)


def bid_form():
    unit_prices = [
        ("UP-1", "Add or delete one GFCI receptacle in the garage, at 48 in. AFF, including 25 ft of circuit", "ea",
         420 + 25 * 17),
        ("UP-2", "Add or delete one Type A LED high-bay, connected", "ea", 620 + 185),
        ("UP-3", "Add or delete branch circuit #12 Cu in 3/4 in. EMT", "ft", WIRE_RATE["12"]),
        ("UP-4", "Add or delete branch circuit #6 Cu in 3/4 in. EMT", "ft", WIRE_RATE["6"]),
        ("UP-5", "Extra trench in pavement with one 1 in. PVC, saw-cut and patch", "ft", 55),
    ]
    rows = [(u, d, unit, "$ ________", f"({money(v) if v >= 100 else f'${v:,.2f}'})") for u, d, unit, v in
            unit_prices]
    txt = f"""# Bid form

**Project:** Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional), near Albany, NY
**Contract:** Electrical work (Division 26), single prime
**Drawings:** E-001, ED-101, E-101, E-102, E-501, E-601, E-602, issued for bid {ISSUE_DATE}
**Specifications:** Sections 26 05 19, 26 05 26, 26 05 33, 26 05 53, 26 09 23, 26 24 13, 26 24 16, 26 27 26,
26 27 43 and 26 51 19

> {BANNER}
> This is a sample bid form written for the portfolio package. It is not an actual solicitation.

## 1. Base bid (lump sum)

The bidder agrees to furnish all labor, materials, equipment and services to complete the electrical work
shown on the drawings and described in the specifications, including demolition, the new switchboard and
panelboards, feeders, the LED lighting and controls, receptacles, equipment connections, and four Level 2 EV
chargers with their pedestal bases, for the lump sum of:

Base bid: ____________________________________________ dollars ($ ______________)

## 2. Add alternate 1: two more Level 2 EV chargers

Furnish and install chargers EV-5 and EV-6 (shown dashed on E-102), with their pedestal bases and bollards, and
pull conductors in the two conduits the base bid installs. Add to the base bid:

Add alternate 1: _____________________________________ dollars ($ ______________)

## 3. Unit prices

These prices apply to changes in the work that the engineer orders. They include overhead and profit. The
engineer's planning value is shown in brackets for reference only.

{table(["No.", "Description", "Unit", "Unit price", "Engineer's value"], rows, ["l", "l", "c", "r", "r"])}

## 4. Bidder's statements

1. The bidder has examined the site and the documents listed above. Addenda received: No. ____ dated ______.
2. Prices include New York State prevailing wages for the county of the work (Labor Law Article 8), and all
   taxes that apply.
3. The bid holds for 45 days after the bid opening. The bidder will furnish performance and payment bonds of
   100 % of the contract amount.
4. Construction duration: 120 calendar days from notice to proceed. The service outage is limited to one
   weekend, coordinated with the agency.
5. The bidder will submit its MWBE and SDVOB utilization plan as the solicitation requires.

Bidder: __________________________   Signature: ____________________   Date: __________

## Engineer's estimate (not part of the bid form)

Base bid {money(round_bid(B_TOTAL))}; add alternate 1 {money(round_bid(A_TOTAL))}.
See [engineers-estimate.md](engineers-estimate.md).
"""
    write("bid-form.md", txt)


def energy_memo():
    cost, sub, lt_ckt = lighting_cost()
    m = D.energy_memo(cost)
    ex = D.EXISTING_LIGHTS
    rows_ex = [(t, d, f"{w:g}", n, f"{w * n / 1000:.2f}") for t, d, w, n, a in ex]
    new_counts = Counter(l[0] for l in D.LUMS)
    def short(t):
        d = D.FIXTURES[t].desc.split(",")[0]
        return "LED high-bay with emergency driver" if t == "AE" else d
    rows_new = [(t, short(t), f"{D.FIXTURES[t].watts:g}", n,
                 f"{D.FIXTURES[t].watts * n / 1000:.2f}") for t, n in sorted(new_counts.items())]
    ann = [("Repair garage (100)", f"{m['ex_g']:.2f}", f"{D.HOURS['garage']:,}", f"{m['ex_g'] * D.HOURS['garage']:,.0f}",
            f"{m['new_g']:.2f}", f"{D.HOURS['garage']:,} x {D.CONTROL_FACTOR['garage']:.2f}",
            f"{m['new_g'] * D.HOURS['garage'] * D.CONTROL_FACTOR['garage']:,.0f}"),
           ("Office and crew wing", f"{m['ex_o']:.2f}", f"{D.HOURS['office']:,}", f"{m['ex_o'] * D.HOURS['office']:,.0f}",
            f"{m['new_o']:.2f}", f"{D.HOURS['office']:,} x {D.CONTROL_FACTOR['office']:.2f}",
            f"{m['new_o'] * D.HOURS['office'] * D.CONTROL_FACTOR['office']:,.0f}"),
           ("Exit signs and emergency units", f"{m['ex_x']:.3f}", "8,760", f"{m['ex_x'] * 8760:,.0f}",
            f"{m['new_x']:.3f}", "8,760", f"{m['new_x'] * 8760:,.0f}"),
           ("**Total**", f"**{m['kw_ex']:.2f}**", "", f"**{m['kwh_ex']:,.0f}**", f"**{m['kw_new']:.2f}**", "",
            f"**{m['kwh_new']:,.0f}**")]
    d_kwh = m["kwh_ex"] - m["kwh_new"]
    # avoided relamping (assumed): metal-halide 15,000 h lamp life, $150 per relamp with a lift;
    # fluorescent 24,000 h, $45 per fixture group relamp
    mh = 21 * 150 / (15000 / D.HOURS["garage"])
    fl = 30 * 45 / (24000 / D.HOURS["office"])
    maint = mh + fl
    txt = f"""# Energy memo: lighting replacement

**To:** Facility manager, State Vehicle Maintenance Facility (fictional)
**From:** K. Fahrier, design engineer (self-directed portfolio project)
**Date:** {ISSUE_DATE}
**Subject:** Existing versus new lighting energy and simple payback

> {BANNER}

## Summary

Replacing the metal-halide high-bays and fluorescent troffers with the LED luminaires and controls on E-101
cuts connected lighting load from **{m['kw_ex']:.1f} kW to {m['kw_new']:.1f} kW** ({(1 - m['kw_new'] / m['kw_ex']) * 100:.0f} % less) and annual
lighting energy from **{m['kwh_ex']:,.0f} kWh to {m['kwh_new']:,.0f} kWh** ({d_kwh / m['kwh_ex'] * 100:.0f} % less). At the assumed utility
rates this saves about **{money(m['dollars'])} a year**. With an installed lighting cost of **{money(m['cost'])}**, simple payback is
**{m['payback']:.1f} years**. The new design uses {R['light_w'] / 9600:.2f} W/ft2, under the 2025 ECCCNYS space-by-space
allowance of {R['lpa_w'] / 9600:.2f} W/ft2 (calculation report, section 9).

## Existing lighting (ED-101)

{table(["Type", "Description", "Input W", "Qty", "kW"], rows_ex, ["l", "l", "r", "r", "r"])}

## New lighting (E-101)

{table(["Type", "Description", "Input W", "Qty", "kW"], rows_new, ["l", "l", "r", "r", "r"])}

## Annual energy

The operating hours are assumed: the garage runs 12 h a day and the office wing 10 h a day, 260 days a year.
Exit signs and emergency units burn all year. For the new design, the hours are reduced by an assumed control
factor for occupancy and daylight control (0.70 in the garage and 0.80 in the office wing). Measure the
real hours with loggers before relying on these numbers.

{table(["Area", "Existing kW", "Hours", "Existing kWh", "New kW", "Hours x control factor", "New kWh"], ann)}

## Savings and simple payback

{table(["Item", "Value"], [
        ("Energy saved", f"{d_kwh:,.0f} kWh/yr x ${D.RATE_KWH:.2f}/kWh = {money(m['energy_dollars'])}/yr"),
        ("Demand reduced", f"{m['d_kw']:.2f} kW x ${D.RATE_KW_MONTH:.0f}/kW-month x 12 = {money(m['demand_dollars'])}/yr"),
        ("Total annual savings", f"**{money(m['dollars'])}/yr**"),
        ("Installed lighting cost", f"{money(sub)} direct ({money(lt_ckt)} of it lighting branch circuits), x "
                                    f"{(B_TOTAL / B_SUB):.3f} markups = **{money(m['cost'])}**"),
        ("Simple payback", f"**{m['payback']:.1f} years**"),
        ("Avoided relamping (assumed, see below)", f"{money(maint)}/yr"),
        ("Simple payback counting avoided relamping", f"{m['cost'] / (m['dollars'] + maint):.1f} years")], ["l", "l"])}

The installed cost covers removing the old luminaires, the new luminaires and controls, and the lighting branch
circuits, priced the same way as the [engineer's estimate](engineers-estimate.md). Rates are assumed: $0.16/kWh
blended energy and $12/kW-month demand for an NYS commercial account. The demand saving assumes the lighting is
on during the monthly peak.

## Beyond the simple payback

- **Incentives.** NYSERDA and National Grid offer prescriptive and custom lighting incentives, and these would
  shorten the payback. Apply before ordering, because some programs need pre-approval.
- **Maintenance.** Metal-halide lamps need relamping from a lift every few years. LED luminaires rated L70 at
  60,000 h or more avoid most of that work. The second payback line above counts this, using assumed costs:
  metal-halide lamps last 15,000 h and cost $150 each to replace with a lift ({money(mh)}/yr); fluorescent
  lamps last 24,000 h and cost $45 per fixture to replace ({money(fl)}/yr).
- **Heating and cooling.** Lower lighting load reduces cooling in the office wing and adds a little heating
  load in the garage. Both effects are small and are not counted.
- **Light quality.** The garage goes from aging metal-halide lamps, which lose much of their output over their
  life, to {R['lighting'][0]['fc']:.0f} fc maintained on the floor against an IES target of {R['lighting'][0]['target']} fc.

## Recommendation

Proceed with the LED replacement and controls as drawn. Apply for the utility incentive before bid award, and
add a measurement-and-verification step: log lighting hours for two weeks before and after the work.
"""
    write("energy-memo.md", txt)
    return m


def calc_report():
    # the feeder-neutral paragraph in section 1 quotes these values; stop if the design moves away from them
    lp = FD["LP-1"]
    assert (lp["wire"], lp["ocpd"], round(lp["demand_amps"])) == ("4", 80, 61), lp
    out = []
    A = out.append
    svc_items, svc_va, svc_a = R["service"]
    _, alt_va, alt_a = R["service_alt"]
    ex, exa = R["existing"], R["existing_alt"]
    A(f"""# Calculation report

**Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional), near Albany, NY**
Issued for bid {ISSUE_DATE}. Matches drawings E-001 to E-602 and the record revision of E-102.

> {BANNER}

The calculations are made by [`src/design.py`](../src/design.py). The same model draws the sheets, so every
number in this report also appears on the drawings. The design follows the project brief, the {SPEC_DOC}.

## Contents

1. Design basis and inputs
2. Service and feeder loads (NEC Article 220), with the 220.87 cross-check
3. Conductors and breakers (Table 310.16 at 75 C, 125 % continuous, Articles 430, 440, 422, 625, 630)
4. Voltage drop (3 % branch, 5 % total; the EV runs govern)
5. Equipment grounding conductors (Table 250.122, increased per 250.122(B))
6. Grounding electrode system and bonding (250.66, 250.102)
7. Available fault current (point-to-point method), equipment ratings and the 110.24 label
8. Repair-bay area classification (Article 511)
9. Illuminance (lumen method) and lighting power (space-by-space method)
10. Raceway fill
11. Results and open items
""")
    # ------------------------------------------------------------- 1
    A("## 1. Design basis and inputs\n")
    A(table(["Item", "Input (from the brief)"], [
        ("Building", "9,600 ft2, single story: 4-bay repair garage 7,200 ft2 (20 ft to structure) and office/crew wing "
                     "2,400 ft2 (9 ft ceilings)"),
        ("Existing service", "208Y/120 V, 3-phase, 4-wire, 400 A switchboard at end of life; utility pad-mount "
                             "transformer 225 kVA, 2.5 % Z (assumed utility data)"),
        ("Existing demand", "12-month peak 62 kW from utility bills (assumed)"),
        ("Garage equipment", "2 lifts 3 hp, air compressor 10 hp, 2 exhaust fans 1 hp, 4 door operators 3/4 hp, all "
                             "208 V 3-phase; welding receptacle 208 V 1-phase 50 A; 6 gas unit heaters, 120 V blowers"),
        ("Office/crew wing", "RTU-1 208 V 3-phase MCA 38 A, MOCP 50 A; water heater 4.5 kW 208 V 1-phase; general "
                             "and workstation receptacles"),
        ("Fleet charging", "4 Level 2 chargers, 208 V 1-phase, 32 A each, about 150 ft from the electrical room; "
                           "2 more as add alternate 1"),
        ("Not in scope", "Fire alarm, telecom cabling, standby generator (shown as future on E-601)")], ["l", "l"]))
    A("""
**Codes:** NFPA 70 (NEC) 2023 as adopted by the 2025 Uniform Code of New York State, the 2025 Existing
Building Code of NYS (alteration), the 2025 ECCCNYS (lighting power and controls), and IES recommended
illuminance.

**Design assumptions**

- Copper THHN/THWN-2 conductors. Ampacity is taken from the 75 C column of Table 310.16, because the
  terminations are rated 75 C (110.14(C)).
- Ambient temperature is 30 C or less. Rooftop raceway to RTU-1 runs on supports at least 7/8 in. above the
  roof, so no rooftop temperature adder applies (310.15(B)(2)).
- Each branch circuit has its own raceway and its own neutral where it needs one, so no branch raceway carries
  more than three current-carrying conductors and no adjustment factor applies.
- Feeders: the LP-1 neutral counts as a current-carrying conductor, because a major part of its load is LED
  drivers and other nonlinear loads (310.15(E)(3)). That makes four, and the 80 % adjustment of Table
  310.15(C)(1) applies to the 90 C THHN ampacity: #4 gives 95 A x 0.80 = 76 A. This is at least the 61 A
  demand plus 20 % spare (73 A), and 240.4(B) permits the next standard breaker, 80 A. The PP-1 and EVP-1
  neutrals carry only unbalanced current (310.15(E)(1)); EVP-1 serves only 208 V line-to-line chargers.
- All equipment terminations are rated 75 C, so the 75 C column still limits every conductor (110.14(C)).
- Power factor is 1.0 for lighting, receptacles, resistance heat and EV chargers, and 0.85 for motors and
  feeders, in the voltage-drop calculation.
- Lengths are one-way routed lengths. Each is the Manhattan distance on the plan plus 20 ft of vertical runs
  and drops (25 ft for the roof unit). EV routes follow the path drawn on E-102.
""")
    # ------------------------------------------------------------- 2
    A("## 2. Service and feeder loads (Article 220)\n")
    A("### 2.1 Service load, standard method\n")
    rows = [(t, f"{c:,.0f}", f"{d:,.0f}") for t, c, d in svc_items]
    rows.append(("**Total, base bid**", "", f"**{svc_va:,.0f} VA = {svc_a:.1f} A**"))
    rows.append(("Add alternate 1: two more chargers, 2 x 7,200 VA x 1.25", "", f"+{alt_va - svc_va:,.0f}"))
    rows.append(("**Total with add alternate 1**", "", f"**{alt_va:,.0f} VA = {alt_a:.1f} A**"))
    A(table(["Load", "Connected VA", "Calculated VA"], rows))
    A(f"""
Current is I = VA / (1.732 x 208 V). The general lighting load is the Table 220.12 unit load for an automotive
facility, 1.5 VA/ft2 x 9,600 ft2 = 14,400 VA. That governs over the connected LED load of
{R['light_w']:,.0f} W, as 220.12 requires. Each EV charger counts at the larger of 7,200 VA and its nameplate
(220.57): 32 A x 208 V = 6,656 VA, so 7,200 VA governs. The chargers are continuous loads, so they count at
125 % (625.42). The welder counts at 50 A x 0.45, the Table 630.11(A) multiplier for a 20 % duty cycle.

**Service decision.** Keep the 400 A service size. The calculated load is {svc_a:.0f} A for the base bid and
{alt_a:.0f} A with add alternate 1, both under 400 A. The new switchboard MSB replaces the end-of-life unit at
400 A. The service conductors are 2 sets of 4 #3/0 Cu: 2 x 200 A = 400 A at 75 C, which is at least the
calculated load (230.42(A)). They run in 2-1/2 in. PVC Schedule 80, 40 ft from the pad-mount transformer.
""")
    A("### 2.2 Cross-check from the 12-month peak demand (220.87)\n")
    A(table(["Step", "Base bid", "With add alternate 1"], [
        ("12-month peak demand", f"{ex['peak_kw']:.0f} kW", f"{exa['peak_kw']:.0f} kW"),
        ("At assumed PF 0.90", f"{ex['kva']:.1f} kVA", f"{exa['kva']:.1f} kVA"),
        ("x 1.25 (220.87)", f"{ex['base']:.1f} kVA", f"{exa['base']:.1f} kVA"),
        ("New EV load, 7,200 VA x 1.25 each", f"{ex['new']:.1f} kVA", f"{exa['new']:.1f} kVA"),
        ("**Total**", f"**{ex['total']:.1f} kVA = {ex['amps']:.0f} A**", f"**{exa['total']:.1f} kVA = {exa['amps']:.0f} A**")],
        ["l", "r", "r"]))
    A(f"""
Both methods land under 400 A. The cross-check is conservative, for two reasons. It takes no credit for the
lighting retrofit, which removes {(D.energy_memo(1)['kw_ex'] - D.energy_memo(1)['kw_new']):.1f} kW of connected
load. And it carries the EV load at 125 %. Under 220.87 the peak must cover a full year of demand data; the
62 kW figure is an assumed value from the brief.
""")
    A("### 2.3 Panel loads and feeders\n")
    rows = []
    for p in ("LP-1", "PP-1", "EVP-1"):
        s, f = R["panels"][p], FD[p]
        ph = s["phase_va"]
        rows.append((p, f"{ph['A']:,.0f} / {ph['B']:,.0f} / {ph['C']:,.0f}", f"{s['demand']:,.0f}", f"{s['amps']:.1f}",
                     f"{s['max_phase_amps']:.1f}", f"{f['demand_amps']:.1f}", f"{f['ocpd']} A",
                     f"4 #{f['wire']} + #{f['egc']} G", f"{f['conduit']} in. EMT", f"{f['length']:.0f}", f"{f['vd']:.2f}"))
    A(table(["Panel", "Connected VA, phase A / B / C", "Demand VA", "Demand A (balanced)", "Heaviest phase A",
             "Design A", "Breaker", "Conductors", "Raceway", "Ft", "VD %"], rows))
    rtu = [c for c in C if c.panel == "MSB"][0]
    A(f"""
Panel demand is calculated as 125 % of continuous loads, plus 100 % of the rest, plus 25 % of the largest motor
(215.2(A)(1), 430.24). For each feeder, the design current is the larger of the balanced demand and the
heaviest connected phase. LP-1 and PP-1 then get 20 % spare capacity before the breaker is picked. EVP-1 is
sized for all six chargers at 125 %, so add alternate 1 needs no feeder work. Every feeder conductor's 75 C
ampacity is at least its breaker rating (240.4). Every panel is main-lugs-only, protected by its MSB feeder
breaker, which is no larger than the panel bus rating (408.36).

RTU-1 has its own MSB breaker, as the brief's starting layout shows. That gives {rtu.ocpd} A 3-pole (MOCP
{D.EQ['RTU-1'].mocp:.0f} A) and 3 #{rtu.wire} + #{rtu.egc} G Cu in {rtu.conduit} in. EMT, {rtu.length:.0f} ft,
with a voltage drop of {rtu.vd_pct:.2f} %. #8 is rated 50 A at 75 C, which covers the 38 A MCA (440.33).
The unit has a 60 A non-fused disconnect within sight (440.14).
""")
    # ------------------------------------------------------------- 3
    A("## 3. Conductors and breakers\n")
    A("""Rules applied, in order:

1. **Breaker.** Continuous loads (lighting, water heater, EV, the IT rack, LCP-1, the FACP) count at 125 %
   (210.19(A)(1), 210.20(A)). Motor breakers follow 430.52(C)(1): an inverse-time breaker up to 250 % of
   Table 430.250 FLA. The exception is a motor of 1 hp or less with FLA of 6 A or less, which may sit on a
   15 A circuit (20 A at 120 V) under 430.53(A). RTU-1 uses its nameplate MOCP (440.22). EWH-1 is sized at
   125 % (422.13). WR-1 gets 50 A to match its receptacle rating (630.12). Each EV charger gets 32 A x 1.25 =
   40 A (625.42).
2. **Conductor.** Use the smallest conductor whose 75 C ampacity covers the design current (Table 310.16).
   Motor conductors are sized at 125 % of FLA (430.22). Small conductors are limited by 240.4(D). The
   minimum is #12.
3. **Voltage drop.** Increase the conductor until the branch drop is 3 % or less (section 4).
4. **EGC.** Size from Table 250.122 by breaker rating, then increase it in proportion to any phase-conductor
   increase (section 5).
""")
    rows = []
    for c in sorted(C, key=lambda c: (["MSB", "LP-1", "PP-1", "EVP-1"].index(c.panel), c.num)):
        if c.kind in ("SPARE", "SPACE"):
            continue
        up = f"#{c.base_wire} -> #{c.wire}" if c.wire != c.base_wire else f"#{c.wire}"
        rows.append((c.label, c.desc.replace("|", "/"), f"{c.va:,.0f}", f"{c.amps:.1f}", f"{c.ocpd}/{c.poles}", up,
                     f"#{c.egc}", c.conduit, f"{c.length:.0f}", f"{c.vd_pct:.2f}", c.note or ""))
    A(table(["Circuit", "Load", "VA", "Design A", "Breaker A/poles", "Conductor", "EGC", "EMT in.", "Ft", "VD %",
             "Basis"], rows, ["l", "l", "r", "r", "c", "c", "c", "c", "r", "r", "l"]))
    A("""
The design current is the load current. Motors use Table 430.250 or 430.248 FLA, RTU-1 uses MCA / 1.25, and
each EV charger uses 32 A. "Breaker A/poles" gives the rating and the number of poles.
""")
    # motors detail
    A("### 3.1 Motor circuits (Article 430)\n")
    rows = []
    for e in D.EQUIP:
        if e.kind != "M" or e.phase != 3:
            continue
        c = next(c for c in C if e in c.loads)
        rows.append((e.tag, f"{e.hp:g}", f"{e.fla}", f"{1.25 * e.fla:.1f}", f"#{c.base_wire} ({D.AMP75[c.base_wire]} A)",
                     f"{c.ocpd}", f"{c.ocpd / e.fla * 100:.0f} %", "430.52(C)(1)" if c.ocpd / e.fla <= 2.5 else "430.53(A)"))
    A(table(["Motor", "hp", "FLA (T430.250, 208 V)", "125 % FLA", "Conductor", "Breaker A", "% of FLA", "Rule"], rows))
    A("""
Overload protection is in each motor's controller or is integral to the motor (430.32). Each motor has a
disconnect within sight (430.102(B)), as E-102 shows. The unit heater blowers are 1/6 hp, 115 V, 4.4 A each
(Table 430.248), two per 20 A circuit, under 430.53(A).
""")
    # ------------------------------------------------------------- 4
    A("## 4. Voltage drop\n")
    ev6 = max((c for c in C if c.kind == "EV"), key=lambda c: c.length)
    ev4 = max((c for c in C if c.kind == "EV" and "ALT" not in c.desc), key=lambda c: c.length)
    z8, z6 = D.R_AC["8"], D.R_AC["6"]
    svd = D.SQ3 * svc_a * D.SERVICE_LEN * (D.R_AC["3/0"] * 0.85 + D.X_STEEL["3/0"] * 0.527) / 2 / 1000 / 208 * 100
    A(f"""Voltage drop uses the effective-impedance method with Chapter 9, Table 9 values for copper in a steel
raceway:

VD% = k x I x L x (R cos(theta) + X sin(theta)) / 1000 / V x 100

Here k = 2 for single-phase and 1.732 for three-phase. L is the one-way length in feet, and R and X are in ohms
per 1,000 ft. The limits are 3 % on branch circuits and 5 % in total from the service to the farthest outlet
(informational notes to 210.19(A) and 215.2(A)). The NEC does not make these limits mandatory, but the brief
does.

**The governing case is the EV runs.** Take the longest one, {ev6.label.replace('EVP-1-', 'EVP-1 circuit ')}
({ev6.desc.split()[0]}): I = 32 A, L = {ev6.length:.0f} ft, PF 1.0.

- At the 40 A size, #8 Cu (R = {z8} ohm/kft): VD = 2 x 32 x {ev6.length:.0f} x {z8} / 1000 = {2 * 32 * ev6.length * z8 / 1000:.2f} V
  = **{2 * 32 * ev6.length * z8 / 1000 / 208 * 100:.2f} %**. That is over 3 %, so the conductor is increased.
- At #6 Cu (R = {z6}): VD = 2 x 32 x {ev6.length:.0f} x {z6} / 1000 = {2 * 32 * ev6.length * z6 / 1000:.2f} V =
  **{ev6.vd_pct:.2f} %**, which meets the 3 % limit.

All six EV circuits use #6. Their drops run from {min(c.vd_pct for c in C if c.kind == 'EV'):.2f} % to
{max(c.vd_pct for c in C if c.kind == 'EV'):.2f} % over {min(c.length for c in C if c.kind == 'EV'):.0f} to
{max(c.length for c in C if c.kind == 'EV'):.0f} ft. The worst base-bid charger is {ev4.desc.split()[0]} at
{ev4.vd_pct:.2f} %.
""")
    rows = []
    worst = sorted(C, key=lambda c: -((FD[c.panel]["vd"] if c.panel in FD else 0) + c.vd_pct))[:6]
    for c in worst:
        fv = FD[c.panel]["vd"] if c.panel in FD else 0.0
        rows.append((c.label, c.desc[:44], f"{svd:.2f}", f"{fv:.2f}", f"{c.vd_pct:.2f}",
                     f"**{svd + fv + c.vd_pct:.2f}**"))
    A("**Total voltage drop, the six worst paths** (service at the calculated base-bid load, feeder at design current):\n")
    A(table(["Circuit", "Load", "Service %", "Feeder %", "Branch %", "Total %"], rows))
    A(f"""
Every path is within 5 %. The service lateral drop uses the calculated load of {svc_a:.0f} A on 2 sets of #3/0.
The circuits upsized for voltage drop are listed in section 5.
""")
    # ------------------------------------------------------------- 5
    A("## 5. Equipment grounding conductors\n")
    A("""Every circuit has its own insulated copper EGC, sized from Table 250.122 by the breaker rating. Where the
phase conductors are increased for voltage drop, 250.122(B) requires the EGC to increase in proportion to the
circular-mil area of the phase conductors:

required EGC cmil = Table 250.122 EGC cmil x (new phase cmil / minimum phase cmil)
""")
    rows = []
    for c in C:
        if c.wire == c.base_wire or c.kind in ("SPARE", "SPACE"):
            continue
        e0 = D.egc_for(c.ocpd)
        ratio = D.CMIL[c.wire] / D.CMIL[c.base_wire]
        need = D.CMIL[e0] * ratio
        rows.append((c.label, f"{c.ocpd} A", f"#{c.base_wire} ({D.CMIL[c.base_wire]:,})", f"#{c.wire} ({D.CMIL[c.wire]:,})",
                     f"{ratio:.3f}", f"#{e0} ({D.CMIL[e0]:,})", f"{need:,.0f}", f"**#{c.egc}** ({D.CMIL[c.egc]:,})"))
    A(table(["Circuit", "Breaker", "Minimum phase (cmil)", "Installed phase (cmil)", "Ratio", "T250.122 EGC (cmil)",
             "Required cmil", "EGC installed"], rows))
    A("""
Example, EV circuits: #8 to #6 is 26,240 / 16,510 = 1.589. The Table 250.122 EGC for a 40 A breaker is #10
(10,380 cmil). 10,380 x 1.589 = 16,497 cmil, so the EGC is #8 (16,510 cmil). The feeders were not upsized for
voltage drop, so their EGCs come straight from Table 250.122.
""")
    # ------------------------------------------------------------- 6
    A("## 6. Grounding electrode system and bonding\n")
    A(table(["Item", "Basis", "Size"], [
        ("Grounding electrode conductor to the building steel, water pipe and concrete-encased electrode",
         "Table 250.66: service 2 x 3/0 = 335,600 cmil (over 3/0 through 350 kcmil)", "#2 Cu"),
        ("GEC to ground rods (sole connection)", "250.66(A)", "#6 Cu"),
        ("GEC to concrete-encased electrode (sole connection)", "250.66(B)", "#4 Cu"),
        ("Main bonding jumper in MSB", "250.28(D), Table 250.102(C)(1)", "#2 Cu"),
        ("Supply-side bonding jumper", "250.102(C)(1)", "#2 Cu"),
        ("Ground rods", "250.52(A)(5); 250.53(A)(2) and (A)(3): two rods at least 6 ft apart, so no 25-ohm "
                        "test is needed", "2 x 5/8 in. x 10 ft"),
        ("EV pedestal", "The charger has a listed personnel protection system (625.22). The pedestal is bonded by "
                        "the circuit EGC; no auxiliary electrode is required", "#8 Cu EGC")], ["l", "l", "c"]))
    A("\nE-501 detail 2 shows the system. The neutral is bonded to ground only in MSB (250.24(A)(5)).\n")
    # ------------------------------------------------------------- 7
    A("## 7. Available fault current (point-to-point method)\n")
    A(f"""Method: Eaton Bussmann point-to-point, with an infinite primary.

- Transformer full-load current: 225,000 / (1.732 x 208) = {FS['xfmr_fla']:.1f} A.
- Secondary short-circuit current, with the nameplate %Z reduced by 10 % for the UL 1561 tolerance (worst
  case): I = FLA x 100 / (2.5 x 0.9) = {FS['i_xfmr']:,.0f} A.
- At each point: f = 1.732 x L x I / (C x n x E) and M = 1 / (1 + f), so I(point) = I(upstream) x M. C is from
  the Bussmann table for copper, 600 V. Nonmagnetic (PVC) values apply to the service and steel values to the
  feeders.
- Motor contribution: 4 x the total FLA of the motors and RTU-1 that can run together, 4 x {FS['motor_fla']:.1f} A =
  {FS['i_motor']:.0f} A, added at every point as a conservative step.
""")
    rows = []
    for p in FS["points"]:
        rating = D.RATINGS.get(p["point"])
        rows.append((p["point"], f"{p['L']:.0f}" if p["L"] else "--", p["wire"] or "--", f"{p['C']:,}" if p["C"] else "--",
                     f"{p['f']:.3f}", f"{p['M']:.3f}", f"{p['isc']:,.0f}", f"**{p['total']:,.0f}**",
                     f"{rating / 1000:.0f} kA" if rating else "--",
                     (f"OK, {rating / p['total']:.1f}x" if rating else "")))
    A(table(["Point", "L ft", "Conductors", "C", "f", "M", "Isc A", "With motors A", "Equipment rating", "Check"],
            rows))
    A(f"""
Every piece of equipment is fully rated above the available fault current (110.9, 110.10). The switchboard
is rated 42 kA against {kA(PTS['MSB']['total'])} available, and each panelboard 22 kA against
{kA(max(PTS[p]['total'] for p in ('LP-1', 'PP-1', 'EVP-1')))} at most. Series ratings are not used. If the
utility later installs a larger transformer, or one with lower impedance, the available fault current rises,
and these ratings leave margin for that.

**110.24 marking.** Field-mark MSB with the maximum available fault current, {PTS['MSB']['total']:,.0f} A, and
the date of the calculation, {ISSUE_DATE} (E-501 detail 6). Update the label if the utility changes the
transformer.
""")
    # ------------------------------------------------------------- 8
    vol = 120 * 60 * 20
    cfm = VENT_CFM
    A("## 8. Repair-bay area classification (Article 511)\n")
    A(f"""The garage is a **major repair garage** (511.2): the agency does engine and drivetrain work on fleet
vehicles. The vehicles run on gasoline and diesel. No lighter-than-air fuel (CNG, hydrogen) is serviced, so the
ceiling-area rule in 511.3(C)(2) does not apply. The lifts are above the floor, so there are no pits.

**Ventilation** (by the mechanical design, keynote 7 on E-102): exhaust fans EF-1 and EF-2 at 4,000 cfm
each, {cfm:,} cfm in total, with pickups within 12 in. of the floor and makeup air across the bays.

{table(["Criterion (511.3(C)(1)(a))", "Required", "Provided", "Result"], [
        ("Exchanged air per ft2 of floor area", f"1.0 cfm/ft2 x 7,200 ft2 = 7,200 cfm", f"{cfm:,} cfm = {cfm / 7200:.2f} cfm/ft2", "Met"),
        ("or four air changes per hour", f"4 x {vol:,} ft3 / 60 = {4 * vol / 60:,.0f} cfm", f"{cfm * 60 / vol:.2f} ACH", "Not needed; either criterion is enough")],
        ["l", "l", "l", "l"])}

**Result.** With this ventilation, the floor area is **unclassified** (511.3(C)(1)(a)). Without it, the floor
area up to 18 in. would be Class I, Division 2 (511.3(C)(1)(b)). Even so, the design keeps every receptacle and
every piece of electrical equipment out of that zone. That way, the classification does not hinge on the
fans running:

- Garage receptacles are at 48 in. AFF. Disconnects are above 18 in. The lift power units sit on the posts.
- The high-bay luminaires are at 18 ft, more than 12 ft above the floor (511.7(B)(1)(b)).
- 125 V, 15 A and 20 A receptacles where diagnostic equipment and hand tools are used are GFCI-protected
  (511.12, 210.8(B)).
- Recommendation to the mechanical designer: run EF-1 and EF-2 whenever the garage is occupied, and give
  them a failure alarm, because the unclassified status depends on the ventilation.

E-501 detail 4 shows the section, and E-102 shows the boundary.
""")
    # ------------------------------------------------------------- 9
    A("## 9. Illuminance and lighting power\n")
    A(f"""**Lumen method:** E = sum(lumens x CU) x LLF / area, where RCR = 5 x h_rc x (L + W) / (L x W). The
work plane is at {D.WORKPLANE} ft and LLF = {D.LLF} (lamp lumen depreciation 0.90 x dirt depreciation 0.95). The
CU values are typical catalogue values for 80/50/20 reflectances. They are assumed for this exercise, so check
them against the selected products' IES files, or run DIALux evo.

**Lighting power:** the space-by-space method (2025 ECCCNYS C405.3.2), with the allowances listed below.
""")
    rows = []
    for r in R["lighting"]:
        fx = ", ".join(f"{n} {t}" for t, n in sorted(r["fixtures"].items()))
        rows.append((r["num"], capwords(r["name"].lower()), f"{r['area']:,.0f}", f"{r['rcr']:.2f}", fx, f"{r['fc']:.0f}",
                     f"{r['target']}", f"{r['watts']:.0f}", f"{r['lpd']:.2f}", f"{r['lpa_wsf']:.2f}", f"{r['lpa']:,.0f}"))
    rows.append(("", "**Building**", "9,600", "", "", "", "", f"**{R['light_w']:,.0f}**",
                 f"**{R['light_w'] / 9600:.2f}**", f"{R['lpa_w'] / 9600:.2f}", f"**{R['lpa_w']:,.0f}**"))
    A(table(["Room", "Space", "ft2", "RCR", "Luminaires", "fc", "IES target fc", "W", "W/ft2", "LPA W/ft2",
             "Allowance W"], rows))
    g = R["lighting"][0]
    A(f"""
Every space meets or exceeds its IES target. The building's connected interior lighting is
{R['light_w']:,.0f} W against an allowance of {R['lpa_w']:,.0f} W, so the design **complies**
({R['light_w'] / R['lpa_w'] * 100:.0f} % of the allowance). Under the space-by-space method the allowances add
up across the building. Electrical room 102 is above its own allowance because it needs 30 fc for equipment
work, and the total still complies. Exit signs and emergency units count toward their rooms.

**Controls** (C405.2, keynotes on E-101):

- Garage bays: one zone per bay, high-bay occupancy sensors (on at 100 %, off 15 min after vacancy), and
  manual-off LV stations.
- South rows: continuous daylight dimming from the glazed overhead doors.
- Offices: vacancy sensors (manual on to 50 %).
- Crew room: occupancy sensor plus daylight dimming of the sidelit row.
- Toilets and corridor: occupancy sensors.
- LCP-1: building time switch and exterior photocell plus schedule.
- Electrical and mechanical rooms: manual switches only. Lighting there must stay on while people work on
  equipment.

**Emergency egress lighting** (BCNYS 1008.3, 700.12(I)(2)): the six type AE high-bays have
2,500 lm emergency drivers, giving {g['em_fc']:.2f} fc average on the garage floor against the 1 fc average
required. The office wing uses type EM units and exit signs with 90-minute batteries. Check the 0.1 fc minimum
point and the 40:1 uniformity with a point-by-point calculation in DIALux evo.
""")
    # ------------------------------------------------------------- 10
    A("## 10. Raceway fill\n")
    rows = []
    for name, n_w, egc, cond in [("EV branch, EMT", ("6", 2), "8", "3/4"), ("RTU-1, EMT", (rtu.wire, 3), rtu.egc, rtu.conduit)] + \
            [(f"Feeder {p}, EMT", (FD[p]["wire"], 4), FD[p]["egc"], FD[p]["conduit"]) for p in ("LP-1", "PP-1", "EVP-1")]:
        area = D.AREA_THHN[n_w[0]] * n_w[1] + D.AREA_THHN[egc]
        cap = dict(D.EMT40)[cond]
        rows.append((name, f"{n_w[1]} #{n_w[0]} + #{egc}", f"{area:.4f}", f"{cond} in.", f"{cap:.3f}",
                     f"{area / cap * 40:.0f} %"))
    A(table(["Run", "Conductors (THHN)", "Wire area in2", "EMT", "40 % area in2", "Fill"], rows))
    A("""
Wire areas are from Chapter 9 Table 5, and the 40 % raceway areas from Table 4 (EMT). The EV underground runs
are one circuit per 1 in. PVC Schedule 40 conduit at 24 in. cover (Table 300.5), six conduits in all; two are
empty with pull strings for add alternate 1.
""")
    # ------------------------------------------------------------- 11
    worst_branch = max(c.vd_pct for c in C)
    worst_total = max(svd + (FD[c.panel]["vd"] if c.panel in FD else 0) + c.vd_pct for c in C)
    A("## 11. Results and open items\n")
    A(table(["Result", "Value"], [
        ("Service", f"400 A, 208Y/120 V, 3-phase, 4-wire (existing size kept); calculated {svc_a:.0f} A, "
                    f"{alt_a:.0f} A with add alternate 1"),
        ("220.87 cross-check", f"{ex['amps']:.0f} A ({exa['amps']:.0f} A with add alternate 1)"),
        ("Feeders", ", ".join(f"{p} {FD[p]['ocpd']} A, 4 #{FD[p]['wire']}" for p in ("LP-1", "PP-1", "EVP-1"))
                    + f"; RTU-1 {rtu.ocpd} A, 3 #{rtu.wire}"),
        ("Worst voltage drop", f"branch {worst_branch:.2f} %, total {worst_total:.2f} % (EV-6)"),
        ("Available fault current", f"MSB {kA(PTS['MSB']['total'])}; panels "
                                    f"{kA(min(PTS[p]['total'] for p in ('LP-1', 'PP-1', 'EVP-1')))} to "
                                    f"{kA(max(PTS[p]['total'] for p in ('LP-1', 'PP-1', 'EVP-1')))}"),
        ("Article 511", "Floor area unclassified by ventilation (1.11 cfm/ft2); no devices below 18 in."),
        ("Lighting", f"{R['light_w']:,.0f} W = {R['light_w'] / 9600:.2f} W/ft2 against {R['lpa_w'] / 9600:.2f} W/ft2 allowed; "
                     f"garage {g['fc']:.0f} fc maintained")], ["l", "l"]))
    A("""
**Open items for a real project:** see [audit-log.md](audit-log.md). In short:

- Confirm the utility transformer data and the 12-month demand.
- Confirm the lighting power allowances against the adopted 2025 ECCCNYS text.
- Confirm the Article 511 wording in the 2023 NEC itself.
- Run DIALux evo with the selected products' photometric files.
- Confirm the mechanical ventilation rates with the mechanical engineer.
""")
    write("calculation-report.md", "\n".join(out))


def submittal_log():
    msb = PTS["MSB"]["total"]
    panel_afc = max(PTS[p]["total"] for p in ("LP-1", "PP-1", "EVP-1"))
    rows = [
        ("1", "Standard", "UL 67 listed panelboard (2.1.A)", "UL 67 listed", "Complies"),
        ("2", "System", "208Y/120 V, 3-phase, 4-wire (2.2.A)", "240 V max, 3-phase 4-wire, 208Y/120 V", "Complies"),
        ("3", "Bus rating", "225 A main lugs (E-602)", "225 A MLO", "Complies"),
        ("4", "Bus material", "Copper, tin-plated (2.2.B)", "Aluminum standard; copper listed as an option, not selected",
         "**Does not comply.** Select the copper bus option"),
        ("5", "Short-circuit rating", f"Fully rated 22 kA symmetrical minimum (2.2.C); available "
                                      f"{panel_afc:,.0f} A at the worst panel", "10 kA standard; 22 kA with series-rated "
                                                                               "main breaker only",
         "**Does not comply.** Series ratings are not accepted (2.2.C); provide fully rated 22 kA breakers"),
        ("6", "Neutral", "100 % rated, full-size (2.2.D)", "100 % neutral", "Complies"),
        ("7", "Ground bar", "Equipment ground bar, copper, bonded (2.2.E)", "Ground bar kit, field-installed",
         "Complies; confirm factory-installed"),
        ("8", "Breakers", "Bolt-on, thermal-magnetic, fully rated 22 kA with the panelboard; HACR where serving "
                          "HVAC (2.3.A)", "Plug-on breakers", "**Does not comply.** Bolt-on required"),
        ("9", "Lockable breakers", "Lock-on devices for EV-1 to EV-6 and the FACP circuit (625.43, 760.41; 2.3.D)",
         "Not listed", "**Clarify.** Add padlock attachments to the bill of materials"),
        ("10", "GFCI breakers", "2-pole 50 A GFCI for WR-1 (2.3.C)", "Offered to 50 A 2-pole", "Complies"),
        ("11", "Spaces", "42 spaces LP-1 and PP-1, 24 spaces EVP-1 (E-602)", "42 and 24 circuit interiors", "Complies"),
        ("12", "Enclosure", "NEMA 1, surface, door-in-door trim, keyed alike (2.4.A)",
         "NEMA 1, surface, standard hinged door", "**Does not comply.** Door-in-door trim required"),
        ("13", "Mounting height", "Top breaker handle not above 6 ft 7 in. (240.24(A); 3.1.B)",
         "Box 50 in. tall for 42 circuits", "Complies when mounted with the top at 78 in."),
        ("14", "Labels", "Field-marked for arc-flash hazard (110.16) and fault current where required (3.3.A)",
         "Not addressed (contractor's work)", "Note: by installer under 26 05 53"),
        ("15", "Documents", "Product data, one-line, breaker schedule, dimensions (1.4.A)",
         "Product data only", "**Resubmit** with breaker schedules for LP-1, PP-1 and EVP-1"),
    ]
    txt = f"""# Submittal review log: panelboards (Section 26 24 16)

> {BANNER}
> The product data sheet reviewed here is a fictional sample written for this exercise. It is reproduced in
> [submittals/panelboard-product-data-SAMPLE.md](submittals/panelboard-product-data-SAMPLE.md). No real
> manufacturer is named or implied.

| Field | Entry |
| --- | --- |
| Project | Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional) |
| Submittal no. | 26 24 16-001, revision 0 |
| Item | Panelboards LP-1, PP-1, EVP-1 |
| From | Electrical contractor (fictional) |
| Received | {ISSUE_DATE} |
| Reviewed by | K. Fahrier, design engineer (portfolio project) |
| **Action** | **REVISE AND RESUBMIT** |

## Review against Section 26 24 16 and the drawings

{table(["#", "Item", "Specified (section paragraph or sheet)", "Submitted", "Review"], rows,
       ["c", "l", "l", "l", "l"])}

## Comments to the contractor

1. **Short-circuit rating (item 5).** The available fault current at the panels is up to {panel_afc:,.0f} A,
   and {msb:,.0f} A at MSB (E-601). The submitted 10 kA standard rating is not acceptable. A series rating
   that depends on an upstream breaker is not acceptable either: Section 26 24 16 requires fully rated
   equipment, and series combinations would need 110.22(C) labels and documented motor-contribution limits
   (240.86(C)). Resubmit with fully rated 22 kA breakers and bus bracing.
2. **Copper bus, bolt-on breakers and door-in-door trim (items 4, 8, 12).** Select the copper bus option,
   bolt-on breakers and door-in-door trim, as 2.2.B, 2.3.A and 2.4.A specify.
3. **Lockable EV breakers (item 9).** List the lock-on hardware for the six EV circuits (625.43) and the fire
   alarm circuit (760.41(B)).
4. **Documents (item 15).** Include breaker schedules matching E-602 and the dimensions of the 42-circuit
   interiors.

The engineer's review is only for general conformance with the design concept and the contract documents.
The contractor remains responsible for quantities, dimensions, fabrication and coordination with other
trades.
"""
    write("submittal-review-log.md", txt)
    sample = f"""# Panelboard product data sheet (FICTIONAL SAMPLE)

> This data sheet is invented for the submittal review exercise in this portfolio project. "Series PB-200"
> and "Sample Electric Co." are fictional. They do not describe any real manufacturer or product.

**Sample Electric Co., Series PB-200 lighting and appliance panelboards**

| Feature | Series PB-200 |
| --- | --- |
| Listing | UL 67, UL 50 enclosures |
| Voltage | 240 V AC maximum; 120/240 V 1-phase, 208Y/120 V 3-phase 4-wire |
| Main | Main lugs only, 100 A to 225 A; main breaker optional |
| Bus | Aluminum standard; tin-plated copper optional |
| Neutral | 100 % rated |
| Ground bar | Kit, field-installed |
| Short-circuit rating | 10 kA symmetrical standard. 22 kA available only as a series rating with a specific upstream main breaker |
| Branch breakers | Plug-on, 1-pole 15 A to 70 A, 2- and 3-pole 15 A to 100 A; 2-pole GFCI to 50 A |
| Interiors | 18, 24, 30, 42 circuits |
| Enclosure | NEMA 1, surface or flush, standard hinged door with lock |
| Box size, 42 circuits | 20 in. W x 50 in. H x 5.75 in. D |

Submitted for: LP-1, PP-1, EVP-1 (225 A MLO, 208Y/120 V), project State Vehicle Maintenance Facility.
"""
    write("submittals/panelboard-product-data-SAMPLE.md", sample)


def application_wording():
    worst_branch_base = max(c.vd_pct for c in C if "ALT" not in c.desc)
    worst_branch = max(c.vd_pct for c in C)
    svd = D.SQ3 * R["service"][2] * D.SERVICE_LEN * (D.R_AC["3/0"] * 0.85 + D.X_STEEL["3/0"] * 0.527) / 2 / 1000 / 208 * 100
    worst_total = max(svd + (FD[c.panel]["vd"] if c.panel in FD else 0) + c.vd_pct for c in C)
    txt = f"""# Application wording, filled in from the finished set

> {BANNER}

These are the lines from the project brief with the bracketed values replaced by results from the published
set. Each value is followed by the drawing or document that supports it. No line was deleted: every claim is
supported by a file in the repository. The voltage-drop line names both limits the brief sets, so it holds
under either reading.

**How the set was made.** The sheets are generated as DXF by the Python scripts in `src/`, from one design
model that holds every load and sizing rule. AutoCAD Electrical 2027 then opens each sheet, sets the
1/8" = 1'-0" annotation scale, converts the notes to annotative text, counts the blocks, saves the DWG, runs
AUDIT and plots the PDF. Be ready to describe that workflow when you talk about the drafting.

## Resume entry (under Projects)

**Electrical Rehabilitation Design Package, State Vehicle Maintenance Facility (self-directed AutoCAD project)** ·
December 2026 · github.com/KazmirFahrier/nys-maintenance-facility-electrical

- Drafted a 7-sheet AutoCAD construction set (symbols and notes, demolition, lighting, power, details, one-line
  diagram, panel schedules) using xrefs, attribute blocks and NCS layer standards.
- Sized a 400 A, 208Y/120 V service, feeders and branch circuits to the 2023 NEC, including four Level 2 EV
  chargers; held voltage drop to {worst_branch:.1f}% on branch circuits and {worst_total:.1f}% overall, and checked
  {PTS['MSB']['total'] / 1000:.1f} kA available fault current against
  equipment ratings.
- Designed LED lighting with occupancy and daylight controls to IES targets at {R['light_w'] / 9600:.2f} W/sq ft, within the
  2025 NYS Energy Code allowance.
- Wrote 10 Division 26 specification sections, a bid form and a {money(round_bid(B_TOTAL))} engineer's estimate built from COUNT
  take-offs.

| Value | Where it comes from |
| --- | --- |
| December 2026 | Issue date on every sheet, {ISSUE_DATE} |
| 400 A | E-601 one-line; calculation report 2.1 (calculated {R['service'][2]:.0f} A) |
| {worst_branch:.1f}% and {worst_total:.1f}% | Worst branch circuit ({worst_branch:.2f} %, EV-6 in add alternate 1; {worst_branch_base:.2f} % in the base bid) and worst total path from the service ({worst_total:.2f} %), E-602 and calculation report 4. The brief's limits are 3 % and 5 % |
| {PTS['MSB']['total'] / 1000:.1f} kA | Available fault current at MSB, E-601 and calculation report 7 (MSB rated 42 kA, panels 22 kA) |
| {R['light_w'] / 9600:.2f} W/sq ft | E-101 table and calculation report 9 (allowance {R['lpa_w'] / 9600:.2f} W/sq ft) |
| 10 sections | docs/specifications: 26 05 19, 26 05 26, 26 05 33, 26 05 53, 26 09 23, 26 24 13, 26 24 16, 26 27 26, 26 27 43, 26 51 19 |
| {money(round_bid(B_TOTAL))} | Base bid in docs/engineers-estimate.md. Quantities come from the block take-offs, which AutoCAD's own block count matches (docs/takeoff.csv) |

A note on "COUNT take-offs": the take-off tables on the sheets are counted from the drawing blocks, the build
has AutoCAD count every block in each DWG as a check, and each plan DWG carries a COUNT table that AutoCAD's
COUNTTABLE command placed beside the plan. If an interviewer asks, say the counts were generated from the blocks
and checked in AutoCAD, with AutoCAD's own COUNT table in each plan drawing.

## Cover letter sentence

"To prepare for this role, I completed an AutoCAD design package for rehabilitating a state maintenance
facility, designed to the 2023 NEC and the 2025 NYS Energy Code. It includes plans, a one-line diagram, panel
schedules, Division 26 specifications, a bid form and an estimate:
https://github.com/KazmirFahrier/nys-maintenance-facility-electrical."

## Interview talking point

**Upsizing the EV charger circuits.** Each charger draws 32 A continuously, so the breaker is 40 A (625.42)
and the minimum conductor is #8 Cu. The longest run is 183 ft. On #8 the drop would be 4.4 %, over the 3 %
branch limit, so every EV circuit went to #6 (2.1 % to 2.8 %). Because the phase conductors grew from 16,510
to 26,240 cmil, 250.122(B) required the #10 EGC to grow in the same ratio: 10,380 x 1.589 = 16,497 cmil, so
#8. The EV panel was sized for six chargers, and the trench carries two empty conduits. That makes the add
alternate a wire pull, not a second excavation.
"""
    write("application-wording.md", txt)


# ==========================================================================
# Design checks and the audit log
# ==========================================================================
def design_checks():
    """Re-check the finished design against the code and brief criteria. Returns rows and failures."""
    rows, fails = [], []

    def add(name, crit, case, ok, info=False):
        rows.append((name, crit, case, "Info" if info else ("Pass" if ok else "**FAIL**")))
        if not ok and not info:
            fails.append(name)

    live = [c for c in C if c.kind not in ("SPARE", "SPACE")]
    base = lambda c: c.base_wire or c.wire
    need = lambda c: c.amps * (1.25 if (c.continuous or c.kind in ("M", "HVAC", "EV", "WH")) else 1.0)
    next_std = lambda a: min(x for x in D.STD_OCPD if x >= a)

    w = min(live, key=lambda c: D.AMP75[base(c)] / max(need(c), 0.1))
    add("Branch conductor ampacity",
        "75 C ampacity (Table 310.16) at least the load, x 1.25 for continuous loads and motors "
        "(210.19(A), 430.22, 440.33, 422.13, 625.42)",
        f"{w.label}: #{base(w)} = {D.AMP75[base(w)]} A for {need(w):.1f} A",
        all(D.AMP75[base(c)] >= need(c) - 1e-6 for c in live))

    lim = {"14": 15, "12": 20, "10": 30}
    nonmotor = [c for c in live if c.kind not in ("M", "HVAC")]
    ok = all(c.ocpd <= (lim[base(c)] if base(c) in lim else next_std(D.AMP75[base(c)])) for c in nonmotor)
    add("Breaker protects its conductors",
        "240.4(D): #12 at 20 A, #10 at 30 A; 240.4(B) next standard size above the ampacity",
        f"{len(nonmotor)} non-motor circuits; EV: 40 A on #8 (50 A) base size", ok)

    mot = [(c, e) for c in live if c.kind == "M" for e in c.loads]
    try:
        for c, e in mot:
            D.motor_ocpd_basis(e, c.ocpd)
        ok = True
    except AssertionError:
        ok = False
    rtu = next(c for c in live if c.kind == "HVAC")
    add("Motor and HVAC breakers",
        "430.52(C)(1) at most 250 % of FLA, or 430.53(A); RTU-1 at or below its nameplate MOCP (440.22)",
        f"{len(mot)} motors; RTU-1 {rtu.ocpd} A against MOCP {rtu.loads[0].mocp:g} A",
        ok and rtu.ocpd <= rtu.loads[0].mocp)

    w = max(live, key=lambda c: c.vd_pct)
    add("Branch voltage drop", "3 % or less (brief; informational note to 210.19(A))",
        f"{w.label} ({w.desc.split(',')[0]}): {w.vd_pct:.2f} %", w.vd_pct <= 3.0)

    svd = D.SQ3 * R["service"][2] * D.SERVICE_LEN * (D.R_AC["3/0"] * 0.85 + D.X_STEEL["3/0"] * 0.527) / 2 / 1000 / 208 * 100
    tot = lambda c: svd + (FD[c.panel]["vd"] if c.panel in FD else 0.0) + c.vd_pct
    w = max(live, key=tot)
    add("Total voltage drop", "5 % or less, service to the farthest outlet (brief; informational note to 215.2(A))",
        f"{w.label}: {tot(w):.2f} %", tot(w) <= 5.0)

    def egc_ok(ocpd, b, inst, egc):
        return D.CMIL[egc] >= D.CMIL[D.egc_for(ocpd)] * D.CMIL[inst] / D.CMIL[b] - 1
    items = [(c.ocpd, base(c), c.wire, c.egc) for c in live] + \
            [(f["ocpd"], f["base"], f["wire"], f["egc"]) for f in FD.values()]
    up = [c for c in live if c.wire != base(c)]
    add("Equipment grounding conductors", "Table 250.122, increased in proportion where phase conductors are "
        "upsized (250.122(B))", f"{len(up)} upsized circuits; EV: 10,380 x 1.589 = 16,497 cmil, #8 = 16,510",
        all(egc_ok(*i) for i in items))

    amp90 = {"4": 95, "1/0": 170}
    worst, ok = None, True
    for p, f in FD.items():
        amp = D.AMP75[f["wire"]]
        if p == "LP-1":                      # neutral counted (310.15(E)(3)): four current-carrying, 80 %
            amp = min(amp, 0.80 * amp90[f["wire"]])
        req = f["demand_amps"] * (1.0 if p == "EVP-1" else 1.2)
        ok &= amp >= req - 1e-6 and f["ocpd"] <= next_std(amp)
        if worst is None or amp / req < worst[1] / worst[2]:
            worst = (p, amp, req, f["ocpd"])
    add("Feeder ampacity and breaker", "215.2(A), 240.4(B); demand plus 20 % spare; LP-1 neutral counted "
        "(310.15(E)(3)) with the 80 % adjustment", f"{worst[0]}: {worst[1]:.0f} A for {worst[2]:.0f} A, "
        f"{worst[3]} A breaker", ok)

    s_a, s_alt = R["service"][2], R["service_alt"][2]
    add("Service size", "Calculated load (Article 220) and the 220.87 check within the 400 A service",
        f"{s_alt:.0f} A with add alternate 1; 220.87: {R['existing_alt']['amps']:.0f} A",
        max(s_a, s_alt, R["existing"]["amps"], R["existing_alt"]["amps"]) <= 400)

    w = max(D.RATINGS, key=lambda p: PTS[p]["total"] / D.RATINGS[p])
    add("Interrupting and short-circuit ratings", "Available fault current at or below the equipment rating "
        "(110.9, 110.10), fully rated", f"{w}: {kA(PTS[w]['total'])} against {D.RATINGS[w] / 1000:.0f} kA",
        all(PTS[p]["total"] <= D.RATINGS[p] for p in D.RATINGS))

    used = {p: sum(c.poles for c in C if c.panel == p and c.kind != "SPACE") for p in D.PANELS}
    add("Panelboard spaces", "Poles used within the spaces scheduled on E-602",
        ", ".join(f"{p} {used[p]}/{D.PANELS[p]['spaces']}" for p in D.PANELS),
        all(used[p] <= D.PANELS[p]["spaces"] for p in D.PANELS))

    runs = [("EV branch", ("6", 2), "8", "3/4"), ("RTU-1", (rtu.wire, 3), rtu.egc, rtu.conduit)] + \
           [(f"feeder {p}", (FD[p]["wire"], 4), FD[p]["egc"], FD[p]["conduit"]) for p in FD]
    fills = [(n, (D.AREA_THHN[nw[0]] * nw[1] + D.AREA_THHN[g]) / dict(D.EMT40)[cd] * 40) for n, nw, g, cd in runs]
    w = max(fills, key=lambda t: t[1])
    add("Raceway fill", "40 % or less for three or more conductors (Chapter 9, Table 1)", f"{w[0]}: {w[1]:.0f} %",
        w[1] <= 40.0)

    add("Interior lighting power", "Connected watts within the space-by-space allowance (C405.3.2)",
        f"{R['light_w']:,.0f} W against {R['lpa_w']:,.0f} W", R["light_w"] <= R["lpa_w"])

    w = min(R["lighting"], key=lambda r: r["fc"] / r["target"])
    add("Maintained illuminance", "At least the IES target in every space (lumen method)",
        f"Room {w['num']}: {w['fc']:.0f} fc against {w['target']} fc", all(r["fc"] >= r["target"] for r in R["lighting"]))

    g = R["lighting"][0]
    add("Egress lighting, garage", "1 fc average on battery (BCNYS 1008.3)", f"{g['em_fc']:.2f} fc",
        g["em_fc"] >= 1.0)

    add("Repair garage ventilation", "At least 1 cfm/ft2 for an unclassified floor area (511.3(C)(1)(a))",
        f"{VENT_CFM:,} cfm / 7,200 ft2 = {VENT_CFM / 7200:.2f} cfm/ft2", VENT_CFM / 7200 >= 1.0)

    def imb(p):
        ph = R["panels"][p]["phase_va"]
        avg = sum(ph.values()) / 3
        return max(abs(v - avg) for v in ph.values()) / avg * 100
    add("Phase balance (for information)", "Largest phase difference from the average, connected load",
        ", ".join(f"{p} {imb(p):.0f} %" for p in D.PANELS), True, info=True)
    return rows, fails


def audit_log():
    rows, fails = design_checks()
    acad = []
    for f in sorted(LOG.glob("*.audit.log")):
        t = f.read_text(errors="ignore").replace("\r", "")
        m = re.search(r"Total errors found (\d+) fixed (\d+)", t)
        x = re.search(r"Total Xref\(s\): (\d+)", t)
        a = re.search(r"ANNOTATIVE TEXT IN MODEL: (\d+)", t)
        ct = re.search(r"COUNT TABLES IN MODEL: (\d+)", t)
        xr = re.findall(r'"([^"]+)"\s+(Attach|Overlay)\s+(\S+)', t)
        acad.append((f.name.replace(".audit.log", ""), f"{m.group(1)} errors, {m.group(2)} fixed" if m else "not found",
                     ", ".join(f"{n} ({k.lower()}, {pth})" for n, k, pth in xr) or ("none" if x else "?"),
                     a.group(1) if a else "?", ct.group(1) if ct else "?"))
    n_err = sum(1 for r in acad if not r[1].startswith("0 errors"))
    mism = [r for r in TO if r["block_total_autocad"] != "" and r["block_total_autocad"] != r["block_total_dxf"]]
    txt = f"""# Audit log

> {BANNER}

This log records what was checked in the set, how it was checked, and what is still open. `src/reports.py`
writes it from the design model and the AutoCAD build logs, so it is regenerated with every build.

## 1. Brief version

The set matches the {SPEC_DOC}. The brief is a living document, and it was last re-checked
{SPEC_CHECKED}. The set was first built to revision 1 (18:16 UTC). Revision 4 (19:14 UTC) kept the main
tab's text and its starting-layout diagram unchanged and added a "Job-level brief" tab, a separate 19-sheet
assignment with standby and emergency power, milestone submissions and construction-phase work. That version
is in [job-level/](../job-level/) and is not part of this set.

Revision 5 (19:34 UTC) changed the main tab in four places, and the set follows each one:

- The deliverables line now names the symbols-and-notes sheet (E-001 was already in the set).
- The Division 26 list is numbered as in the OGS Master Specifications 2024 (MF24), which numbers the AC Level 2
  charger section 26 27 43. The set had used 26 27 46, which MF24 uses for DC chargers, so the section, the
  estimate and the bid form now say 26 27 43.
- Article 110 joins the NEC article list in the code basis on E-001.
- The resume wording names the symbols-and-notes sheet; the application wording follows it.

The starting-layout diagram is unchanged (the image is byte-for-byte the same in revisions 1, 4 and 5).

If the brief changes, update the model in `src/`, rebuild the sheets and run `reports.py` again.

## 2. AutoCAD file checks

Each DWG was opened in AutoCAD 2027 (accoreconsole) after it was saved, and the build ran AUDIT, listed the
xrefs, and counted the annotative text and COUNT tables in model space. The results below are read from `build/log/`.

{table(["Drawing", "AUDIT", "Xrefs (type, path)", "Annotative text in model space", "COUNT tables"], acad, ["l", "l", "l", "r", "r"])}

{"All files audit clean." if n_err == 0 else f"**{n_err} files have AUDIT errors.**"} The plan sheets attach the floor plan as
a relative xref, so the set opens from any folder. Sheets with no model-space text keep their
notes in paper space, so 0 is expected there. Each plan sheet carries one COUNT table, made by AutoCAD's
COUNTTABLE command during the build and placed in model space left of the plan, outside the viewport, so it is in
the DWG but not on the plotted sheet.

## 3. Take-off cross-check

The take-off has {len(TO)} rows. For every block, the count read from the DXF files matches the count AutoCAD
reported while building the DWGs ({len(mism)} mismatches). Both columns are in [takeoff.csv](takeoff.csv).

## 4. Design checks

These checks are recomputed from the finished design each time `reports.py` runs. The script stops with an
error if any check fails.

{table(["Check", "Criterion", "Governing case", "Result"], rows, ["l", "l", "l", "c"])}

## 5. Problems found in review and fixed

- **Brief's starting layout.** The EV panel was named EVP, and RTU-1 was fed from LP-1. The brief's diagram
  shows EVP-1 and RTU-1 on its own switchboard breaker, so both were changed (RTU-1: 50 A, 3 #8 + #10).
- **Motor breaker basis.** The 15 A breakers on the 1 hp exhaust fans and 3/4 hp door operators are 326 % and
  429 % of FLA, beyond the 250 % of 430.52(C)(1). The schedule first cited 430.52 for them. It now cites
  430.53(A), which these motors meet (1 hp or less, 6 A or less, 15 A circuit).
- **RTU-1 disconnect.** The text said "non-fused" and also listed fuses. It now reads 60 A 3P NF, NEMA 3R.
- **EGC on motor circuits.** The 15 A motor circuits had #14 EGCs beside #12 phase conductors. They are now #12,
  to match the #12 minimum.
- **LP-1 feeder neutral.** With LED drivers on LP-1, the neutral counts as current-carrying (310.15(E)(3)). Four
  conductors need the 80 % adjustment: #4 still carries 76 A against 73 A needed, and 80 A is the next standard
  breaker (240.4(B)). This is now in the calculation report.
- **AUDIT errors.** AutoCAD found errors on the paper-space viewport's layer. The DXF writer was fixed, and all
  files now audit clean.
- **Clashes on the sheets.** Room names over luminaires, the EV route note over a room name, pedestal-detail
  labels across the bollards, and dimensions printed in inches ("1920") instead of 160'-0".
- **EV pedestal base.** It was 24 in. deep, shallower than the frost depth around Albany. The detail now calls
  for a base whose bottom is below frost depth, in air-entrained concrete.
- **Specifications against drawings.** The riser material (PVC Schedule 80 on E-501, rigid metal in 26 05 33),
  the panel locations and the handhole note did not match. The sections now follow the drawings.

## 6. Open items and assumptions

| Item | What was done | What would close it |
| --- | --- | --- |
| Lighting power allowances | LPA values in calculation report section 9 are from secondary sources | Check each against Table C405.3.2(2) of the adopted 2025 ECCCNYS |
| Energy-code controls | Subsection numbers in 26 09 23 and the 20-minute occupant-sensor limit follow the 2021 IECC; sensors are set to 15 minutes to stay inside it | Check against the 2025 ECCCNYS text |
| Article 511 | The ventilation criteria of 511.3(C)(1)(a) and the 12 in. pickup were taken from secondary sources; the fan rates (2 x 4,000 cfm) are assumed | Read the 2023 NEC text; confirm the rates with the mechanical engineer |
| Photometrics | Lumen method with typical CU values | Run DIALux evo with the chosen products' IES files; check the 0.1 fc minimum and 40:1 egress uniformity |
| Utility data | 225 kVA, 2.5 % Z transformer, infinite primary; 62 kW 12-month peak for 220.87 | Utility fault-current letter and 12 months of demand data |
| Published tables | Point-to-point C values, Chapter 9 Table 9 R and X, and Table 5 wire areas were entered by hand | Re-check against the current Eaton Bussmann handbook and NEC Chapter 9 |
| Service calculation | Continuous loads (lighting, EV, water heater) carry the 125 % factor inside the calculated load | A conservative way to present it; no change needed |
| Costs | Unit costs are planning assumptions | RSMeans data or contractor pricing |
| Existing conditions | The facility is fictional | A field survey: panel schedules, luminaire counts, meter data |
| Pedestal base | Bottom below frost depth, size per manufacturer | Local frost depth and the selected charger's base drawing |
| Receptacle demand factor on E-602 | The plotted sheet cites 220.44, the number before the 2023 NEC; it is 220.47 now. The calculation report and the source are corrected; the 10 kVA rule and the result are the same | Rebuild and plot E-602 in AutoCAD |
| Section number 26 27 43 | The OGS Master Specifications 2024 (MF24) number AC Level 1 and Level 2 EV service equipment 26 27 43 (file 262743.0 on the OGS MF24 site); 26 27 46 is the DC section, which the set used before revision 5 | Closed: confirmed on the OGS MF24 site |
"""
    write("audit-log.md", txt)
    return fails


def front():
    """Lead with the 19-sheet job-level design; facts are read from its README so the two never disagree."""
    jl = (ROOT / "job-level" / "README.md").read_text()
    res = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", jl, re.M))
    pdf = "job-level/milestones/100/100pct_Electrical_Set.pdf"
    import subprocess
    info = subprocess.run(["pdfinfo", str(ROOT / pdf)], capture_output=True, text=True).stdout
    n = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    rows = [(k, res[k]) for k in ("Service", "Generator", "Emergency system", "Fleet charging", "Arc flash",
                                  "Estimate (Addendum No. 1)", "Review and construction") if k in res]
    return f"""# Electrical Design Portfolio: State Vehicle Maintenance Facility (AutoCAD)

> **Self-directed portfolio project.** The facility is fictional. The sets are not for construction and have not
> been reviewed by a licensed engineer or an authority having jurisdiction.

This repository holds two designs for the same fictional facility near Albany, NY. Start with the first.

## Start here: the {n}-sheet job-level design

**[{pdf}]({pdf})** ({n} sheets, 100% bid set). The design is carried through 30, 60, 90 and 100% submissions:
studies, a Contract E bid package, a mock 60% review whose comments are clouded on the 90% set, and
construction-phase work. A decision can be followed from its calculation to the drawing, the specification and
the estimate. Everything is in **[job-level/](job-level/README.md)**.

**[Addendum No. 1](job-level/milestones/A1/addendum-01.md)** corrects errors found in the bid set after it was issued: the
fuel tank, two EV conduits, a generator breaker setting, a missing connection for a temporary generator, and places where
the documents disagreed. The results below include it.

{table(["Item", "Result"], rows, ["l", "l"])}

![E-601 one-line diagram, 100% bid set](job-level/docs/images/E-601_One-Line_100pct.png)

## Original rehabilitation study (7 sheets)

The first, smaller design: a lighting and distribution rehabilitation with four EV chargers, a 400 A service and
no standby power. The job-level design above expands it. It is kept as a complete set of its own.

"""


def readme():
    svc, alt = R["service"][2], R["service_alt"][2]
    ex, ex_alt = R["existing"]["amps"], R["existing_alt"]["amps"]
    ev = [c for c in C if c.panel == "EVP-1"]
    svd = D.SQ3 * svc * D.SERVICE_LEN * (D.R_AC["3/0"] * 0.85 + D.X_STEEL["3/0"] * 0.527) / 2 / 1000 / 208 * 100
    worst_total = max(svd + (FD[c.panel]["vd"] if c.panel in FD else 0) + c.vd_pct for c in C)
    panels = [p for p in ("LP-1", "PP-1", "EVP-1")]
    m = D.energy_memo(lighting_cost()[0])
    maint = 21 * 150 / (15000 / D.HOURS["garage"]) + 30 * 45 / (24000 / D.HOURS["office"])
    sheets = [("E-001", "Symbols, notes and drawing index", "E-001_Symbols_Notes_Index"),
              ("ED-101", "Electrical demolition plan", "ED-101_Demolition_Plan"),
              ("E-101", "Lighting plan", "E-101_Lighting_Plan"),
              ("E-102", "Power plan", "E-102_Power_Plan"),
              ("E-501", "Electrical details", "E-501_Details"),
              ("E-601", "One-line diagram", "E-601_One_Line"),
              ("E-602", "Schedules", "E-602_Schedules"),
              ("E-102 R1", "Power plan, record drawing (revision 1, not part of the bid set)", "E-102_Power_Plan_R1_Record")]
    rows = [(n, t, f"[PDF](pdf/{f}.pdf)", f"[DWG](dwg/{f}.dwg)") for n, t, f in sheets]
    specs = sorted((DOCS / "specifications").glob("*.md"))
    spec_rows = []
    for f in specs:
        title = f.read_text().splitlines()[0].replace("# SECTION ", "")
        num, name = title.split(": ", 1)
        name = name.capitalize().replace("Led ", "LED ").replace("(level 2)", "(Level 2)").replace("ac level 1 and level 2", "AC Level 1 and Level 2")
        spec_rows.append(f"- [{num}](docs/specifications/{f.name}) {name}")
    txt = f"""**Summary:** A complete electrical design package for rehabilitating a fictional 9,600 sq ft state vehicle
maintenance facility near Albany, NY. The design replaces end-of-life distribution equipment and HID and
fluorescent lighting, and adds four Level 2 EV chargers for the agency fleet. It is drawn in AutoCAD and
designed to the 2023 NEC (adopted through the 2025 NYS Uniform Code) and the 2025 NYS Energy Code.

**Deliverables:** A 7-sheet drawing set (symbols and notes, demolition, lighting, power, details, one-line diagram,
schedules), a calculation report, Division 26 specifications, a bid form and an engineer's estimate.

**One-line version:** AutoCAD electrical design package (plans, one-line diagram, panel schedules,
specifications, estimate) for a state maintenance facility rehabilitation, to the 2023 NEC and NYS codes.

Repository: https://{REPO_URL}

This set matches the project brief as of 2026-12-09 19:34 UTC (revision 5 of the brief's main tab).

## The drawings

Start with the combined set: **[pdf/SVMF-Electrical-Set.pdf](pdf/SVMF-Electrical-Set.pdf)** (7 sheets,
24 x 36 in., 1/8" = 1'-0").

{table(["Sheet", "Title", "PDF", "DWG"], rows, ["l", "l", "l", "l"])}

The plan sheets attach the floor plan [dwg/X-FLOOR.dwg](dwg/X-FLOOR.dwg) as a relative xref, so keep it in the
same folder. The DWGs are saved in AutoCAD 2018 format.

![E-102 power plan](docs/images/E-102_Power_Plan.png)

![E-601 one-line diagram](docs/images/E-601_One_Line.png)

## Results

| Item | Result |
| --- | --- |
| Service | 400 A, 208Y/120 V, 3-phase, 4-wire, replacing the existing switchboard. Calculated load {svc:.0f} A ({alt:.0f} A with add alternate 1); the 220.87 check gives {ex:.0f} A ({ex_alt:.0f} A) |
| Feeders | {", ".join(f"{p} {FD[p]['ocpd']} A, 4 #{FD[p]['wire']}" for p in panels)}; RTU-1 on its own 50 A switchboard breaker |
| EV charging | Four Level 2 chargers at 32 A on 40 A circuits, with two more as add alternate 1. Conductors upsized from #8 to #6 for voltage drop and EGCs from #10 to #8 (250.122(B)) |
| Voltage drop | Worst branch {max(c.vd_pct for c in C):.2f} %, worst total {worst_total:.2f} % (EV-6), against 3 % and 5 % |
| Fault current | {kA(PTS['MSB']['total'])} at the switchboard (rated 42 kA) and {kA(min(PTS[p]['total'] for p in panels))} to {kA(max(PTS[p]['total'] for p in panels))} at the panels (rated 22 kA), marked per 110.24 |
| Repair garage | Floor area unclassified by ventilation (Article 511); no receptacle or equipment within 18 in. of the floor |
| Lighting | {R['light_w']:,.0f} W, {R['light_w'] / 9600:.2f} W/ft2, against a {R['lpa_w']:,.0f} W allowance; garage {R['lighting'][0]['fc']:.0f} fc maintained |
| Energy | {m['kwh_ex']:,.0f} to {m['kwh_new']:,.0f} kWh a year, about {money(m['dollars'])} a year saved; simple payback {m['payback']:.1f} years ({m['cost'] / (m['dollars'] + maint):.1f} counting avoided relamping) |
| Estimate | Base bid {money(round_bid(B_TOTAL))}; add alternate 1 {money(round_bid(A_TOTAL))} |

## Documents

| Document | What it covers |
| --- | --- |
| [Calculation report](docs/calculation-report.md) | Article 220 load with 220.57 and 220.87; conductors at 75 C with 125 % and Article 430; voltage drop; EGCs per 250.122(B); grounding; point-to-point fault current and 110.24; Article 511; lumen method and lighting power; raceway fill |
| [Specifications](docs/specifications/) | Ten Division 26 sections in three-part CSI format, listed below |
| [Bid form](docs/bid-form.md) | Lump-sum base bid, add alternate 1 and unit prices |
| [Engineer's estimate](docs/engineers-estimate.md) | Priced from the take-off ([CSV](docs/engineers-estimate.csv)) |
| [Take-off](docs/takeoff.csv) | Block counts by sheet, with AutoCAD's own count beside each |
| [Energy memo](docs/energy-memo.md) | Existing and new lighting energy, savings and payback |
| [Submittal review log](docs/submittal-review-log.md) | A sample panelboard submittal checked against 26 24 16 and E-602 ([sample data sheet](docs/submittals/panelboard-product-data-SAMPLE.md)) |
| [Audit log](docs/audit-log.md) | AutoCAD AUDIT results, automated design checks, problems found and fixed, open items |
| [Application wording](docs/application-wording.md) | The brief's resume and cover-letter lines, filled in from the set |

Division 26 sections:

{chr(10).join(spec_rows)}

## AutoCAD practices

| Practice | Where it shows |
| --- | --- |
| Xref floor plan | X-FLOOR.dwg is attached with a relative path to ED-101, E-101, E-102 and the record sheet |
| NCS layers | Layer names follow the U.S. National CAD Standard, with status fields -N (new), -E (existing) and -D (demolition), for example E-LITE-D on ED-101 and E-POWR-N on E-102 |
| Attribute blocks | Luminaires, devices and equipment carry TYPE and CKT attributes; the circuit labels and the take-off read them |
| Annotative text | Plan notes are annotative at 1/8" = 1'-0" (counts per sheet in the audit log) |
| Paper-space layouts | Each sheet is a 24 x 36 in. (ARCH D) layout with the title block and a 1/8" = 1'-0" viewport |
| Monochrome plot style | Every PDF is plotted with monochrome.ctb |
| COUNT take-offs | Each plan DWG (ED-101, E-101, E-102 and the record sheet) carries an AutoCAD COUNT table in model space beside the plan; the take-off tables on the sheets count the same blocks, and AutoCAD's count during the build matches every row |
| Record drawing | E-102 R1 shows the as-built changes with a revision cloud, delta and revision block |

## How the set is built

`src/design.py` is the design model: loads, circuits, panels and every sizing rule. `src/floor.py`,
`src/plans.py` and `src/diagrams.py` write each sheet as DXF with ezdxf, using the sheet template in
`src/cad.py` (title block, layers, text styles). AutoCAD Electrical 2027 then runs `acad/sheet.scr` on each
sheet through accoreconsole: it sets the annotation scale, makes the notes annotative, counts the blocks, places
a COUNT table beside each plan, saves
the DWG and plots the PDF. `acad/audit.scr` runs AUDIT on every DWG. `src/reports.py` writes every document in
`docs/` and this README from the same model, so a design change flows through the drawings, the calculations
and the estimate together, and it stops if any design check fails.

To rebuild:

```bash
python3 -m venv venv && venv/bin/pip install -r requirements.txt
cd src && ../venv/bin/python build.py ../dxf
```

Then, on Windows with AutoCAD 2027, copy `dxf/` and `acad/` into one folder and run `acad\\build_set.bat`. It
writes `runs\\<time>\\dwg`, `pdf` and `log`. Copy the logs to `build/log/` and run
`cd src && ../venv/bin/python reports.py ..`.
"""
    txt = txt.replace("\n## ", "\n### ")
    p = ROOT / "README.md"
    p.write_text((front() + txt).rstrip() + "\n")
    print("wrote", p.relative_to(ROOT))


if __name__ == "__main__":
    DOCS.mkdir(exist_ok=True)
    takeoff_csv()
    estimate_files()
    bid_form()
    energy_memo()
    calc_report()
    submittal_log()
    application_wording()
    fails = audit_log()
    readme()
    mism = [r for r in TO if r["block_total_autocad"] != "" and r["block_total_autocad"] != r["block_total_dxf"]]
    print("take-off rows:", len(TO), "AutoCAD count mismatches:", len(mism))
    print(f"base bid {money(B_TOTAL)} (rounded {money(round_bid(B_TOTAL))}); alt 1 {money(A_TOTAL)}")
    print(f"lighting cost {money(lighting_cost()[0])}")
    if fails:
        sys.exit("design checks failed: " + ", ".join(fails))
    print("design checks: all pass")
