"""Plan sheets: ED-101 demolition, E-101 lighting, E-102 power (and its record revision)."""
from collections import Counter
from cad import Sheet, PLAN_SCALE, FT, ISSUE_DATE
import design as D
import floor

VP = (0.6, 4.95, 25.6, 23.55)          # plan viewport on the sheet, paper inches
VP_CENTER = (95.0, 10.5)               # model centre of the viewport, ft
RX0, RX1 = 25.85, 30.85                # right-hand column


def ckt_label(c):
    p, n = c.split("/")
    return f"{p}-{n}"


def plan_base(number, title, fname, embed, rev=None, desc=()):
    s = Sheet(number, title, '1/8" = 1\'-0"', fname, rev)
    if embed:
        blk = s.doc.blocks.new("X-FLOOR")
        floor.draw_floor(blk, s.doc)
    else:
        s.doc.add_xref_def("X-FLOOR.dwg", "X-FLOOR")
    s.msp.add_blockref("X-FLOOR", (0, 0), dxfattribs={"layer": "G-XREF"})
    s.viewport(*VP, VP_CENTER)
    s.R(*VP[:2], *VP[2:], layer="G-ANNO-VPRT")
    s.title_block(desc)
    # plan title, north arrow, graphic scale
    x, y = 0.75, 4.55
    s.C(x + 0.18, y, 0.18, "E-ANNO-SYMB", lw=35)
    s.T("1", x + 0.18, y, 0.16, "MC", True)
    s.L(x + 0.42, y - 0.12, x + 6.6, y - 0.12, "E-ANNO-SYMB", lw=50)
    s.T(title.replace("\n", " "), x + 0.45, y + 0.04, 0.17, "BL", True)
    s.T('SCALE: 1/8" = 1\'-0"', x + 0.45, y - 0.3, 0.1, "ML")
    # graphic scale 0-8-16-32 ft
    gx, gy = x + 2.4, y - 0.3
    for i, ft in enumerate((0, 8, 16, 32)):
        s.L(gx + ft / 8, gy - 0.05, gx + ft / 8, gy + 0.05, "E-ANNO-SYMB")
        s.T(f"{ft}'", gx + ft / 8, gy + 0.13, 0.07, "MC")
    s.L(gx, gy, gx + 4, gy, "E-ANNO-SYMB")
    s.R(gx, gy - 0.03, gx + 1, gy, "E-ANNO-SYMB", fill=7)
    s.R(gx + 2, gy - 0.03, gx + 4, gy, "E-ANNO-SYMB", fill=7)
    # north arrow at the top-left of the viewport
    nx, ny = 1.3, 22.6
    s.C(nx, ny, 0.35, "E-ANNO-SYMB")
    s.P([(nx, ny + 0.45), (nx - 0.15, ny - 0.2), (nx, ny - 0.05), (nx + 0.15, ny - 0.2)], "E-ANNO-SYMB", True)
    s.hatch([(nx, ny + 0.45), (nx - 0.15, ny - 0.2), (nx, ny - 0.05)], "E-ANNO-SYMB")
    s.T("N", nx, ny + 0.6, 0.14, "MC", True)
    return s


def notes_block(s, title, lines, x, y, w, h=0.085, dy=0.155):
    s.T(title, x, y, 0.11, "BL", True)
    y -= 0.2
    for ln in lines:
        s.T(ln, x, y, h, "ML", maxw=w)
        y -= dy
    return y


def keynote_list(s, notes, x, y, w=4.9, h=0.08, dy=0.15, title="KEYNOTES"):
    s.T(title, x, y, 0.11, "BL", True)
    y -= 0.22
    for num, lines in notes:
        s.insert("KEYNOTE", x + 0.1, y, "E-ANNO-KEYN", {"NUM": str(num)}, paper=True)
        for i, ln in enumerate(lines):
            s.T(ln, x + 0.25, y - i * dy, h, "ML", maxw=w - 0.3)
        y -= dy * len(lines) + 0.06
    return y


def takeoff_table(s, x, y, rows, title):
    data = [("BLOCK", "DESCRIPTION", "COUNT")] + rows
    return s.table(x, y, [1.15, 3.0, 0.7], data, rh=0.16, h=0.075, title=title, aligns=["ML", "ML", "MC"])


def count_inserts(s, names_desc, layers=None):
    c = Counter()
    for e in s.msp.query("INSERT"):
        if layers and e.dxf.layer not in layers:
            continue
        c[e.dxf.name] += 1
    rows = [(n, d, str(c[n])) for n, d in names_desc if c[n]]
    return rows, c


# --------------------------------------------------------------------------
def ed101(out, embed=False):
    s = plan_base("ED-101", "ELECTRICAL\nDEMOLITION PLAN", "ED-101_Demolition_Plan", embed,
                  desc=["Existing systems shown dashed are removed.", "Existing systems shown solid gray remain.",
                        "See E-101 and E-102 for new work."])
    E = D.EXISTING_LIGHT_POS
    for x, y in E["E1"]:
        s.insert("LUM-E-HID", x, y, "E-LITE-D", {"TYPE": "E1"})
    for x, y in E["E2"]:
        s.insert("LUM-E-2X4", x, y, "E-LITE-D", {"TYPE": "E2"})
    for x, y in E["E3"]:
        s.insert("LUM-E-2X2", x, y, "E-LITE-D", {"TYPE": "E3"})
    for x, y in E["E4"]:
        s.insert("LUM-E-STRIP", x, y, "E-LITE-D", {"TYPE": "E4"}, rot=90 if x < 127 else 0)
    for x, y in E["E5"]:
        s.insert("EXIT-E", x + (1.2 if x < 1 else -1.2), y + 1.5, "E-LITE-D", {"TYPE": "E5"})
    # existing distribution to remove
    s.mpoly([(121, 58.3), (124.5, 58.3), (124.5, 60), (121, 60)], "E-POWR-D", True)
    s.mtext("EXISTING MDP", 122.75, 57.3, 0.07, "E-ANNO-TEXT", "MC")
    s.mtext("400 A SWBD", 122.75, 56.3, 0.07, "E-ANNO-TEXT", "MC")
    for (x0, y0, x1, y1), tag in [((131.3, 55, 132, 57), "LP-A"), ((131.3, 50.5, 132, 52.5), "PP-A")]:
        s.mpoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "E-POWR-D", True)
        s.mtext(tag, x0 - 0.5, (y0 + y1) / 2, 0.07, "E-ANNO-TEXT", "MR")
    s.mpoly([(125.5, 70), (125.5, 64), (122.75, 64), (122.75, 60)], "E-POWR-D")
    s.insert("XFMR", 125.5, 73.5, "E-POWR-E", {"TAG": "UTILITY T"})
    # existing garage receptacles (removed) and office boxes (reused)
    for x, y in [(10, 59.5), (30, 59.5), (50, 59.5), (70, 59.5), (90, 59.5), (110, 59.5),
                 (30, 0.5), (60, 0.5), (90, 0.5), (0.5, 25)]:
        s.insert("REC-DUP", x, y, "E-POWR-D", {"CKT": ""})
    for r in D.RECEPTACLES:
        if r[3].startswith("LP-1") and r[0] in ("DUP", "GFI", "DED") and r[2] > 0:
            s.insert("REC-DUP", r[1], r[2], "E-POWR-E", {"CKT": ""})
    # existing equipment to remain
    for e in D.EQUIP:
        if e.kind in ("M", "HVAC", "WH"):
            blk = "EQ-MOTOR" if e.kind == "M" else "EQ-CONN"
            s.insert(blk, e.x, e.y, "E-POWR-E", {"TAG": e.tag, "CKT": ""})
    for x, y in [(0, 20), (0, 40), (40, 60.4), (80, 60.4), (160.4, 45), (160.4, 10), (60, -0.4), (150, -0.4)]:
        s.insert("EQ-CONN", x, y, "E-LITE-E", {"TAG": "WP", "CKT": ""})
    s.insert("EQ-CONN", 129.5, 48.5, "E-POWR-E", {"TAG": "FACP", "CKT": ""})
    # keynote tags on the plan
    tags = [(1, 118.5, 62.5), (2, 134, 54), (3, 27, 20), (4, 129, 9), (5, 3, 47), (6, 20, 57),
            (7, 13, 33), (8, 0, 16), (9, 132.5, 49.5), (10, 129, 77), (11, 129, 66), (12, 128, 3)]
    for n, x, y in tags:
        s.insert("KEYNOTE", x, y, "E-ANNO-KEYN", {"NUM": str(n)})
    kn = [
        (1, ["Remove existing 400 A switchboard MDP (end of life) complete.",
             "Utility disconnects and reconnects the service; schedule the outage",
             "with the agency (one weekend, temporary power for FACP)."]),
        (2, ["Remove existing panels LP-A and PP-A and their feeders."]),
        (3, ["Remove 400 W metal-halide high-bay E1 with ballast, hanger and whip",
             "back to the junction box; box to remain for new type A. Typical of 21."]),
        (4, ["Remove fluorescent troffers and strips E2, E3, E4; ceiling grid",
             "to remain, replace damaged tiles."]),
        (5, ["Remove fluorescent exit signs E5. New LED exit signs on E-101."]),
        (6, ["Remove garage receptacles at 18 in. AFF (10) and their wiring",
             "back to source. New GFCI receptacles at 48 in. AFF on E-102."]),
        (7, ["Equipment to remain (lifts, compressor, fans, door operators, unit",
             "heaters, RTU-1, EWH-1): disconnect at source, pull branch wiring",
             "back; reconnect to the new panels per E-102."]),
        (8, ["Existing exterior wall packs (WP) to remain; reconnect to LP-1-20."]),
        (9, ["Existing fire alarm control panel (not in scope) to remain in",
             "service; provide temporary power during the outage."]),
        (10, ["Existing utility pad-mount transformer, 225 kVA, to remain."]),
        (11, ["Remove existing service lateral conductors; new per E-601."]),
        (12, ["Office wing receptacle boxes to remain; replace devices and plates",
              "and re-circuit per E-102. Typical, shown solid gray."]),
    ]
    y = keynote_list(s, kn, RX0, 23.3)
    rows, _ = count_inserts(s, [("LUM-E-HID", "E1 metal-halide high-bay, remove"),
                                ("LUM-E-2X4", "E2 2x4 fluorescent troffer, remove"),
                                ("LUM-E-2X2", "E3 2x2 fluorescent troffer, remove"),
                                ("LUM-E-STRIP", "E4 fluorescent strip, remove"),
                                ("EXIT-E", "E5 fluorescent exit sign, remove")], {"E-LITE-D"})
    rows2, _ = count_inserts(s, [("REC-DUP", "Receptacle, remove")], {"E-POWR-D"})
    y = takeoff_table(s, RX0, y - 0.3, rows + rows2, "DEMOLITION TAKE-OFF (BLOCK COUNT)")
    notes = ["Field-verify existing conditions before bidding; drawings are based on assumed record information.",
             "Disconnect, make safe and remove all abandoned wiring and raceway back to source (NEC 590, 110.12).",
             "Existing circuits to remain shall stay energized except during the scheduled outage.",
             "Return removed lamps and ballasts for recycling; dispose of any PCB ballasts per NYSDEC rules.",
             "Patch walls and ceilings where devices are removed to match adjacent finishes.",
             "Lockout / tagout per NFPA 70E for all demolition of energized equipment."]
    notes_block(s, "DEMOLITION NOTES", notes, 7.6, 4.55, 17.5)
    s.save(out / f"{s.fname}.dxf")
    return s


# --------------------------------------------------------------------------
LUM_BLOCK = {"A": "LUM-A", "AE": "LUM-AE", "B": "LUM-B", "C": "LUM-C", "D": "LUM-D", "X": "EXIT", "EM": "EMU"}
CTRL_BLOCK = {"OS": "SENS-OS", "DS": "SENS-DS", "VS": "SENS-VS", "LV": "SW-LV", "S": "SW-1P"}


def e101(out, embed=False):
    s = plan_base("E-101", "LIGHTING PLAN", "E-101_Lighting_Plan", embed,
                  desc=["LED lighting with occupancy and daylight control.",
                        "Circuit shown at each luminaire as panel-circuit.", "Fixture types: schedule on E-602."])
    for tag, x, y, room, ckt, zone in D.LUMS:
        lay = "E-LITE-EMER-N" if tag in ("AE", "X", "EM") else "E-LITE-N"
        rot = 90 if (tag == "C" and room in ("102", "103")) else 0
        s.insert(LUM_BLOCK[tag], x, y, lay, {"TYPE": tag if tag not in ("X", "EM") else tag,
                                              "CKT": ckt_label(ckt), "ZONE": zone}, rot=rot)
    for tag, x, y, zone, _ in D.CONTROLS:
        s.insert(CTRL_BLOCK[tag], x, y, "E-LITE-CTRL-N", {"ZONE": zone})
    s.insert("EQ-CONN", D.LCP[1], D.LCP[2], "E-LITE-CTRL-N", {"TAG": "LCP-1", "CKT": "LP-1-18"})
    s.mpoly([(131.3, 55), (132, 55), (132, 57), (131.3, 57)], "E-POWR-N", True)
    s.mtext("LP-1", 130.8, 56, 0.07, "E-ANNO-TEXT", "MR", bold=True)
    # control zones
    for b in range(4):
        x0, x1 = 30 * b + 1, 30 * b + 29
        s.mpoly([(x0, 1), (x1, 1), (x1, 59), (x0, 59)], "E-LITE-ZONE-N", True)
        s.mtext(f"ZONE G{b + 1}", x0 + 1, 57.5, 0.075, "E-ANNO-TEXT", "ML", bold=True)
    s.mpoly([(1.5, 2), (118.5, 2), (118.5, 18), (1.5, 18)], "E-LITE-ZONE-N", True)
    s.mtext("DAYLIGHT ZONE G-DL (SOUTH ROW, SIDELIT BY GLAZED DOORS)", 60, 16.2, 0.07, "E-ANNO-TEXT", "MC")
    s.mpoly([(121, 1), (139, 1), (139, 9), (121, 9)], "E-LITE-ZONE-N", True)
    s.mtext("Z6-DL", 121.5, 8, 0.065, "E-ANNO-TEXT", "ML")
    # homeruns
    hr = [("LP-1-1", 22.5, 52.5), ("LP-1-3", 52.5, 52.5), ("LP-1-5", 82.5, 52.5), ("LP-1-7", 112.5, 52.5),
          ("LP-1-9", 130.5, 24.6), ("LP-1-11", 130, 30.8)]
    for c, x, y in hr:
        s.insert("HOMERUN", x, y, "E-LITE-CIRC-N", {"CKT": c}, rot=0)
    kn = [(1, ["Garage high-bays: each bay is one zone, controlled by its",
               "high-bay occupancy sensor (on at 100 %, off 15 min after vacancy),",
               "manual off from LV stations. C405.2.1."]),
          (2, ["South row in each bay dims by the daylight sensor DS (0-10 V,",
               "continuous dimming to off). C405.2.4."]),
          (3, ["Type AE and exit signs on the unswitched leg of the area circuit;",
               "emergency drivers sense loss of normal power (700.12(I)(2))."]),
          (4, ["Offices: vacancy sensors, manual on to 50 %, auto off 20 min.",
               "Crew room: occupancy sensor plus daylight dimming of the",
               "sidelit row."]),
          (5, ["LCP-1: time switch for the building (C405.2.2) and the",
               "exterior wall packs (photocell plus schedule, C405.2.7)."]),
          (6, ["Electrical and mechanical rooms: manual switches (exempt for",
               "safety; lighting must stay on while staff work on equipment)."])]
    for n, x, y in [(1, 30, 42), (2, 64, 4.5), (3, 26, 33), (4, 148, 22.5), (5, 129, 45.6), (6, 127.5, 49.5)]:
        s.insert("KEYNOTE", x, y, "E-ANNO-KEYN", {"NUM": str(n)})
    y = keynote_list(s, kn, RX0, 23.3)
    rows, cnt = count_inserts(s, [("LUM-A", "Type A LED high-bay"), ("LUM-AE", "Type AE high-bay, emergency driver"),
                                  ("LUM-B", "Type B 2x4 troffer"), ("LUM-C", "Type C 4 ft strip"),
                                  ("LUM-D", "Type D 2x2 panel"), ("EXIT", "Type X exit sign"),
                                  ("EMU", "Type EM emergency unit"), ("SENS-OS", "Occupancy sensor"),
                                  ("SENS-VS", "Vacancy sensor"), ("SENS-DS", "Daylight sensor"),
                                  ("SW-LV", "Low-voltage switch station"), ("SW-1P", "Toggle switch")])
    y = takeoff_table(s, RX0, y - 0.3, rows, "LIGHTING TAKE-OFF (BLOCK COUNT)")
    lc, lw, lpa = D.lighting_calcs()
    rows = [("ROOM", "FC", "TGT", "W/SF", "LPA")]
    for r in lc:
        rows.append((f"{r['num']} {r['name'][:17]}", f"{r['fc']:.0f}", f"{r['target']}", f"{r['lpd']:.2f}",
                     f"{r['lpa_wsf']:.2f}"))
    rows.append(("BUILDING TOTAL", "", "", f"{lw / 9600:.2f}", f"{lpa / 9600:.2f}"))
    s.table(RX0, y - 0.35, [2.35, 0.6, 0.6, 0.65, 0.65], rows, rh=0.15, h=0.072,
            title="ILLUMINANCE AND LIGHTING POWER", aligns=["ML", "MC", "MC", "MC", "MC"], bold_rows=(len(rows) - 1,))
    notes = [f"Connected interior lighting {lw:,.0f} W = {lw / 9600:.2f} W/ft2; space-by-space allowance {lpa:,.0f} W "
             f"(2025 ECCCNYS C405.3.2). Complies.",
             "Illuminance by the lumen method (LLF 0.85, typical CU); verify with the manufacturer's IES files in DIALux.",
             "Garage egress lighting: 6 type AE at 2,500 lm emergency output give about "
             f"{lc[0]['em_fc']:.1f} fc average (IBC 1008.3.5: 1 fc average, 0.1 fc minimum).",
             "Mount high-bays at 18 ft AFF on aircraft cable, clear of lift arms and door tracks.",
             "Emergency units and exit signs: 90-minute battery, monthly self-test (NFPA 101 / IFC 1203).",
             "Provide 0-10 V dimming wiring (Class 2) in the same raceway only where listed for it (725.136)."]
    notes_block(s, "LIGHTING NOTES", notes, 7.6, 4.55, 17.6)
    s.save(out / f"{s.fname}.dxf")
    return s, cnt


# --------------------------------------------------------------------------
REC_BLOCK = {"DUP": "REC-DUP", "GFI": "REC-GFI", "WP": "REC-WP", "CR": "REC-CR", "DED": "REC-DED", "650": "REC-650"}


def cloud(s, x0, y0, x1, y1, arc=2.0):
    """Revision cloud (bulged polyline) around a model rectangle, feet."""
    pts = []
    for (ax, ay), (bx, by) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        L = abs(bx - ax) + abs(by - ay)
        n = max(2, int(L / arc))
        for k in range(n):
            t = k / n
            pts.append(((ax + (bx - ax) * t) * FT, (ay + (by - ay) * t) * FT, 0, 0, -0.6))
    s.msp.add_lwpolyline(pts, format="xyseb", close=True, dxfattribs={"layer": "E-ANNO-REVS", "lineweight": 50})


def e102(out, embed=False, record=False):
    rev = [("0", ISSUE_DATE, "ISSUED FOR BID")]
    if record:
        rev.append(("1", ISSUE_DATE, "RECORD DRAWING (SIMULATED AS-BUILT)"))
    fname = "E-102_Power_Plan" + ("_R1_Record" if record else "")
    s = plan_base("E-102", "POWER PLAN", fname, embed, rev=rev,
                  desc=["Receptacles, equipment connections and EV chargers.",
                        "Circuit shown at each device as panel-circuit.",
                        "Article 511 classification: note 7 and E-501."])
    ev_pos = dict(D.EV_POS)
    moved = {}
    if record:
        ev_pos["EV-4"] = (166, -40)
        moved = {"EV-4": (166, -40)}
    for kind, x, y, ckt, note in D.RECEPTACLES:
        if record and (x, y) == (52, 59.5):
            x = 56
        s.insert(REC_BLOCK[kind], x, y, "E-POWR-N", {"CKT": ckt_label(ckt)})
    ckt_of = {}
    for c in D.run()["circuits"]:
        for e in c.loads:
            if hasattr(e, "tag"):
                ckt_of[e.tag] = c.label
    for e in D.EQUIP + D.EQUIP_ALT:
        if e.kind == "WELD":
            continue
        x, y = ev_pos.get(e.tag, (e.x, e.y))
        if e.kind == "EV":
            lay = "E-POWR-N" if e not in D.EQUIP_ALT else "E-DIAG-FUTR"
            s.insert("EVSE", x, y, lay, {"TAG": e.tag + (" (ALT 1)" if e in D.EQUIP_ALT else ""),
                                          "CKT": ckt_of[e.tag]})
            continue
        blk = "EQ-MOTOR" if e.kind == "M" else "EQ-CONN"
        s.insert(blk, x, y, "E-POWR-EQPM-N", {"TAG": e.tag, "CKT": ckt_of[e.tag]})
        if not e.tag.startswith("UH"):
            dx = 1.6 if x < 150 else -1.6
            s.insert("DISC", x + dx, y - 1.2, "E-POWR-EQPM-N")
    # panels and switchboard
    s.mpoly([(121, 58.3), (124.5, 58.3), (124.5, 60), (121, 60)], "E-POWR-N", True)
    s.msp.add_hatch(color=256, dxfattribs={"layer": "E-POWR-N"}).paths.add_polyline_path(
        [(121 * FT, 58.3 * FT), (124.5 * FT, 58.3 * FT), (124.5 * FT, 60 * FT)], is_closed=True)
    s.mtext("MSB", 122.75, 57.6, 0.075, "E-ANNO-TEXT", "MC", bold=True)
    for (x0, y0, x1, y1), tag, ha in [(D.EVP_XY, "EVP-1", "MC"), (D.LP1_XY, "LP-1", "MR"), (D.PP1_XY, "PP-1", "MR")]:
        s.mpoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "E-POWR-N", True)
        s.msp.add_hatch(color=256, dxfattribs={"layer": "E-POWR-N"}).paths.add_polyline_path(
            [(x0 * FT, y0 * FT), (x1 * FT, y0 * FT), (x1 * FT, y1 * FT)], is_closed=True)
        if ha == "MC":
            s.mtext(tag, (x0 + x1) / 2, y0 - 0.8, 0.075, "E-ANNO-TEXT", "MC", bold=True)
        else:
            s.mtext(tag, x0 - 0.4, (y0 + y1) / 2, 0.075, "E-ANNO-TEXT", "MR", bold=True)
    # working clearances 110.26(A)
    for x0, y0, x1, y1 in [(121, 55.3, 124.5, 58.3), (125.5, 56.3, 127.5, 59.3),
                           (128.3, 54.7, 131.3, 57.3), (128.3, 50.2, 131.3, 52.8)]:
        s.mpoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "E-POWR-CLRN-N", True)
    # service lateral and transformer
    s.insert("XFMR", 125.5, 73.5, "E-POWR-E", {"TAG": "UTILITY T, 225 kVA"})
    s.mpoly([(125.5, 70), (125.5, 64), (122.75, 64), (122.75, 60)], "E-POWR-UNDR-N")
    s.mtext("SERVICE LATERAL: 2 SETS (4) 3/0 CU IN 2-1/2 IN. PVC, 40 FT", 127, 66.5, 0.07, "E-ANNO-TEXT", "ML")
    s.mpoly([(104, 70), (116, 70), (116, 76), (104, 76)], "E-DIAG-FUTR", True)
    s.mtext("FUTURE GENERATOR PAD", 110, 73.6, 0.07, "E-ANNO-TEXT", "MC")
    s.mtext("(NOT IN CONTRACT)", 110, 72.2, 0.065, "E-ANNO-TEXT", "MC")
    s.mpoly([(116, 73), (121.5, 73), (121.5, 60)], "E-DIAG-FUTR")
    # grounding electrodes outside the north wall
    for x in (118, 124):
        s.msp.add_circle(s.F(x, 63), 0.6 * FT, dxfattribs={"layer": "E-GRND-N"})
    s.mpoly([(122, 60), (122, 63), (118, 63)], "E-GRND-N")
    s.mtext("GROUND RODS, 6 FT APART (E-501)", 117, 64.6, 0.065, "E-ANNO-TEXT", "MR")
    # EV route
    route = [(126.5, 59.3), (126.5, 0)]
    s.mpoly(route, "E-POWR-CIRC-N")
    ug = [(126.5, 0), (126.5, -38), (max(ev_pos[n][0] for n in ev_pos), -38)]
    s.mpoly(ug, "E-POWR-UNDR-N")
    for n, (x, y) in ev_pos.items():
        s.mline((x, -38), (x, y + 0.7), "E-POWR-UNDR-N")
    s.mtext("EV BRANCH CIRCUITS IN CEILING, 3/4 IN. EMT EACH", 125.9, 36, 0.065, "E-ANNO-TEXT", "ML", rot=90)
    s.mtext("6 x 1 IN. PVC (4 WIRED, 2 EMPTY FOR ALT 1), 24 IN. COVER", 136, -36.6, 0.065, "E-ANNO-TEXT", "ML")
    s.mtext("EACH: 2 #6 + 1 #8 EGC CU (UPSIZED FOR VOLTAGE DROP)", 136, -35.2, 0.065, "E-ANNO-TEXT", "ML")
    if record:
        s.insert("HANDHOLE", 126.5, -38, "E-POWR-N")
        s.mtext("HH-1 ADDED", 124.5, -38, 0.065, "E-ANNO-TEXT", "MR")
    # homeruns for receptacle circuits (one per circuit)
    seen = set()
    for kind, x, y, ckt, note in D.RECEPTACLES:
        if ckt in seen:
            continue
        seen.add(ckt)
        if ckt.startswith("PP-1") and kind != "650":
            s.insert("HOMERUN", x + 1, y - (1.5 if y > 50 else -1.5), "E-POWR-CIRC-N", {"CKT": ckt_label(ckt)})
    # Article 511 boundary note
    s.mpoly([(0.8, 0.8), (119.2, 0.8), (119.2, 59.2), (0.8, 59.2)], "E-POWR-CLAS-N", True)
    s.mtext("ART. 511 MAJOR REPAIR GARAGE: FLOOR AREA UNCLASSIFIED BY VENTILATION, NOTE 7", 60, 44.5, 0.075,
            "E-ANNO-TEXT", "MC", bold=True)
    s.mtext("NO DEVICE OR EQUIPMENT BELOW 18 IN. AFF IN BAYS 1-4", 60, 43.1, 0.07, "E-ANNO-TEXT", "MC")
    kn = [(1, ["New 400 A switchboard MSB, 208Y/120 V, 42 kA, in the place of",
               "the removed MDP. Mark available fault current (110.24)."]),
          (2, ["New panels LP-1, PP-1 and EVP-1, surface-mounted, 22 kA.",
               "Keep 36 in. working space (dashed) clear, 110.26(A)."]),
          (3, ["EV pedestal on a concrete base with two bollards; see E-501",
               "detail 1. Lockable breaker in EVP-1 (625.43)."]),
          (4, ["Add alternate 1: EV-5 and EV-6 (dashed). Base bid installs",
               "their two empty 1 in. conduits with pull strings."]),
          (5, ["Welding receptacle WR-1, NEMA 6-50R at 48 in. AFF, on a",
               "50 A 2-pole GFCI breaker (210.8(B)(8))."]),
          (6, ["Disconnect within sight of each motor (430.102), mounted",
               "above 18 in. AFF; lift power units on the posts."]),
          (7, ["Exhaust EF-1/EF-2, 4,000 cfm each (8,000 cfm, 1.1 cfm/ft2) with",
               "pickups within 12 in. of the floor, by mechanical: floor area",
               "unclassified (511.3(C)(1)(a)). All garage receptacles at 48 in."]),
          (8, ["All 125-250 V receptacles in the garage, toilets, crew room",
               "counter, exterior and roof are GFCI (210.8(B))."])]
    for n, x, y in [(1, 118.5, 62.5), (2, 134.3, 51.5), (3, 140, -44.5), (4, 186, -44.5), (5, 108, 56.5),
                    (6, 12, 26), (7, 60, 47), (8, 92, 57)]:
        s.insert("KEYNOTE", x, y, "E-ANNO-KEYN", {"NUM": str(n)})
    if record:
        kn.append((9, ["RECORD: EV-4 installed 4 ft east of design (light pole);",
                       "run now 169 ft, voltage drop rechecked 2.55 %, under 3 %."]))
        kn.append((10, ["RECORD: north-wall receptacle moved 4 ft east, clear of",
                        "the EF-1 duct. Handhole HH-1 added at the turn."]))
        s.insert("KEYNOTE", 170, -44.5, "E-ANNO-KEYN", {"NUM": "9"})
        s.insert("KEYNOTE", 58.5, 55.5, "E-ANNO-KEYN", {"NUM": "10"})
        cloud(s, 159, -46, 173, -36)
        cloud(s, 52, 55, 61, 61.5)
        cloud(s, 121, -41, 129.5, -35)
        for x, y in [(174.5, -35.5), (62, 62.5), (130.5, -34.5)]:
            s.insert("REVDELTA", x, y, "E-ANNO-REVS", {"REV": "1"})
    y = keynote_list(s, kn, RX0, 23.3, dy=0.145)
    rows, cnt = count_inserts(s, [("REC-DUP", "Duplex receptacle 20 A"), ("REC-GFI", "GFCI duplex receptacle 20 A"),
                                  ("REC-WP", "GFCI receptacle, WP in-use cover"),
                                  ("REC-DED", "Dedicated receptacle"), ("REC-CR", "Cord reel, 120 V"),
                                  ("REC-650", "Welding receptacle 6-50R"),
                                  ("EQ-MOTOR", "Motor connection"), ("EQ-CONN", "Equipment connection"),
                                  ("DISC", "Disconnect switch"), ("EVSE", "EV charger pedestal"),
                                  ("HANDHOLE", "Handhole")])
    alt = sum(1 for e in s.msp.query("INSERT") if e.dxf.name == "EVSE" and e.dxf.layer == "E-DIAG-FUTR")
    rows = [(a, b, c + (f" ({alt} ALT)" if a == "EVSE" else "")) for a, b, c in rows]
    takeoff_table(s, RX0, y - 0.3, rows, "POWER TAKE-OFF (BLOCK COUNT)")
    notes = ["Branch circuits: copper THHN/THWN-2 in EMT indoors, PVC Sch 40 underground, Sch 80 where exposed.",
             "Conductor sizes upsized for voltage drop are listed on E-602; EGCs increased in proportion (250.122(B)).",
             "Garage receptacles at 48 in. AFF; office receptacles at 18 in. AFF; counter receptacles at 44 in.",
             "Install EV underground conduits at 24 in. cover with warning tape 12 in. above (Table 300.5).",
             "Coordinate the shutdown of each existing motor with the facility manager before reconnection.",
             "Label every panel, disconnect and EV breaker per 26 05 53; arc-flash labels per 110.16."]
    notes_block(s, "POWER NOTES", notes, 7.6, 4.55, 17.6)
    s.save(out / f"{s.fname}.dxf")
    return s, cnt
