"""Paper-space sheets: E-001 symbols and notes, E-501 details, E-601 one-line, E-602 schedules."""
from cad import Sheet, ISSUE_DATE, REPO_URL
import design as D

R = D.run()
C = R["circuits"]
FD = R["feeders"]
FS = R["fault"]


def kA(a):
    return f"{a / 1000:.1f} kA"


def wire_str(c):
    n = c.poles + (1 if c.poles == 1 else 0)
    return f"{n}#{c.wire}+#{c.egc}G"


SHEETS = [
    ("E-001", "SYMBOLS, NOTES AND DRAWING INDEX"),
    ("ED-101", "ELECTRICAL DEMOLITION PLAN"),
    ("E-101", "LIGHTING PLAN"),
    ("E-102", "POWER PLAN"),
    ("E-501", "ELECTRICAL DETAILS"),
    ("E-601", "ONE-LINE DIAGRAM"),
    ("E-602", "SCHEDULES"),
]


# --------------------------------------------------------------------------
def e001(out):
    s = Sheet("E-001", "SYMBOLS, NOTES AND\nDRAWING INDEX", "NONE", "E-001_Symbols_Notes_Index")
    s.title_block(["Sheet list, legend, abbreviations, code basis", "and general notes for the set."])
    T = s.T
    # ---- symbol legend
    x, y = 0.8, 23.2
    T("SYMBOL LEGEND", x, y, 0.14, "BL", True)
    y -= 0.35
    legend = [
        ("LUM-A", "Luminaire type A, LED high-bay (letter = type, below = panel-circuit)"),
        ("LUM-AE", "Luminaire type AE, high-bay with emergency driver (shaded)"),
        ("LUM-B", "Luminaire type B, 2x4 recessed troffer"), ("LUM-C", "Luminaire type C, 4 ft strip"),
        ("LUM-D", "Luminaire type D, 2x2 recessed panel"), ("EXIT", "Exit sign, battery, shaded face"),
        ("EMU", "Emergency lighting unit, battery"), ("SENS-OS", "Occupancy sensor, ceiling"),
        ("SENS-VS", "Vacancy sensor, wall (manual on)"), ("SENS-DS", "Daylight sensor"),
        ("SW-LV", "Low-voltage switch station"), ("SW-1P", "Single-pole switch"),
        ("REC-DUP", "Duplex receptacle, 20 A, 125 V"), ("REC-GFI", "GFCI duplex receptacle, 20 A"),
        ("REC-WP", "GFCI receptacle, weatherproof in-use cover"), ("REC-DED", "Dedicated receptacle"),
        ("REC-CR", "Retractable cord reel, 120 V"), ("REC-650", "Welding receptacle NEMA 6-50R"),
        ("EQ-MOTOR", "Motor connection (tag above, circuit below)"), ("EQ-CONN", "Equipment connection / junction box"),
        ("DISC", "Disconnect switch, non-fused unless noted"), ("EVSE", "Level 2 EV charger on pedestal"),
        ("HOMERUN", "Homerun to panel, panel-circuit"), ("KEYNOTE", "Keynote"),
        ("REVDELTA", "Revision delta"), ("HANDHOLE", "Handhole / pull box"),
        ("LUM-E-HID", "Existing metal-halide high-bay (demolition)"),
        ("LUM-E-2X4", "Existing fluorescent troffer (demolition)"),
    ]
    vals = {"TYPE": "A", "CKT": "LP-1-1", "ZONE": "G1", "TAG": "TAG", "NUM": "1", "REV": "1"}
    for blk, desc in legend:
        attribs = {k: vals[k] for k in ("TYPE", "CKT", "ZONE", "TAG", "NUM", "REV")}
        if blk in ("LUM-B", "LUM-C", "LUM-D", "LUM-AE"):
            attribs["TYPE"] = blk.split("-")[1]
        if blk == "EXIT":
            attribs["TYPE"] = "X"
        if blk == "EMU":
            attribs["TYPE"] = "EM"
        if blk.startswith("LUM-E"):
            attribs["TYPE"] = "E1" if "HID" in blk else "E2"
        r = s.ps.add_blockref(blk, (x + 0.5, y), dxfattribs={"layer": "E-ANNO-SYMB", "xscale": 1.6, "yscale": 1.6})
        if list(s.doc.blocks.get(blk).attdefs()):
            r.add_auto_attribs(attribs)
        T(desc, x + 1.85, y, 0.1, "ML", maxw=5.8)
        y -= 0.5
    y -= 0.1
    T("LINE TYPES", x, y, 0.12, "BL", True)
    y -= 0.25
    for lay, desc in [("E-POWR-N", "New work"), ("E-POWR-E", "Existing to remain (gray)"),
                      ("E-POWR-D", "Existing to be removed (dashed)"), ("E-POWR-UNDR-N", "Underground raceway"),
                      ("E-DIAG-FUTR", "Future / add alternate"), ("E-LITE-ZONE-N", "Lighting control zone"),
                      ("E-POWR-CLAS-N", "Art. 511 area boundary"), ("E-ANNO-REVS", "Revision cloud")]:
        s.L(x + 0.1, y, x + 1.5, y, lay, lw=35)
        T(desc, x + 1.85, y, 0.1, "ML")
        y -= 0.3
    # ---- drawing index + abbreviations
    x = 8.9
    rows = [("SHEET", "TITLE", "REV")] + [(n, t, "1" if n == "E-102" else "0") for n, t in SHEETS]
    y = s.table(x, 23.0, [1.0, 5.0, 0.6], rows, rh=0.3, h=0.12, title="DRAWING INDEX", aligns=["ML", "ML", "MC"])
    T("E-102 is also issued as revision 1, a record drawing (simulated as-built).", x, y - 0.25, 0.1, "ML")
    y -= 0.8
    T("ABBREVIATIONS", x, y, 0.13, "BL", True)
    ab = [("A", "Ampere"), ("AFF", "Above finished floor"), ("AFC", "Available fault current"), ("AHJ", "Authority having jurisdiction"),
          ("AIC", "Ampere interrupting capacity"), ("ALT", "Alternate"), ("C", "Conduit"), ("CKT", "Circuit"),
          ("CU", "Copper / coefficient of utilization"), ("DL", "Daylight zone"), ("EGC", "Equipment grounding conductor"),
          ("EM", "Emergency"), ("EMT", "Electrical metallic tubing"), ("EVSE", "Electric vehicle supply equipment"),
          ("FACP", "Fire alarm control panel"), ("FC", "Footcandle"), ("FLA", "Full-load amperes"), ("G", "Ground (EGC)"),
          ("GEC", "Grounding electrode conductor"), ("GFCI", "Ground-fault circuit interrupter"), ("HH", "Handhole"),
          ("kAIC", "Kiloampere interrupting capacity"), ("LCP", "Lighting control panel"), ("LPA", "Lighting power allowance"),
          ("LV", "Low voltage"), ("MBJ", "Main bonding jumper"), ("MCA", "Minimum circuit ampacity"),
          ("MLO", "Main lugs only"), ("MOCP", "Maximum overcurrent protection"), ("MSB", "Main switchboard"),
          ("NF", "Non-fused"), ("OCPD", "Overcurrent protective device"), ("OS", "Occupancy sensor"),
          ("PVC", "Rigid PVC conduit"), ("SPD", "Surge-protective device"), ("TYP", "Typical"),
          ("VD", "Voltage drop"), ("VS", "Vacancy sensor"), ("WP", "Weatherproof")]
    y -= 0.25
    half = (len(ab) + 1) // 2
    for i, (a, b) in enumerate(ab):
        cx = x + (0 if i < half else 3.35)
        cy = y - (i if i < half else i - half) * 0.26
        T(a, cx, cy, 0.1, "ML", True)
        T(b, cx + 0.72, cy, 0.1, "ML", maxw=2.55)
    # ---- code basis (as listed in the project brief)
    y -= half * 0.26 + 0.45
    T("CODE BASIS", x, y, 0.14, "BL", True)
    import textwrap as _tw
    cb = ["2025 Building Code of New York State and 2025 Existing Building Code of New York State; "
          "the project is an alteration of an existing building.",
          "NFPA 70, National Electrical Code, 2023 edition: Articles 110, 210, 215, 220, 225, 230, 240, 250, "
          "300, 310, 408, 430, 511, 625, 630 and 700.",
          "2025 Energy Conservation Construction Code of New York State (ECCCNYS), commercial provisions, "
          "for lighting power and lighting controls (NYS ASHRAE 90.1-2025 is the alternate path).",
          "IES recommended illuminance for the repair bays and offices."]
    y -= 0.32
    for item in cb:
        for i, ln in enumerate(_tw.wrap(item, 62)):
            T(("- " if i == 0 else "  ") + ln, x, y, 0.1, "ML", maxw=6.6)
            y -= 0.2
        y -= 0.07
    # ---- general notes
    x = 15.9
    T("GENERAL NOTES", x, 23.2, 0.14, "BL", True)
    gn = [
        "1. This is a self-directed portfolio design package for a fictional state building. It is not for construction and has not been reviewed by an AHJ or a licensed engineer.",
        "2. Work shall comply with NFPA 70-2023 as adopted by the 2025 Uniform Fire Prevention and Building Code of NYS, the 2025 ECCCNYS, NFPA 70E and the Division 26 specifications.",
        "3. The project is an alteration of an existing building under the 2025 Existing Building Code of NYS. Field-verify existing conditions before bid.",
        "4. Conductors: copper, THHN/THWN-2, 75 C terminations. Minimum #12 AWG for power and lighting. Sizes shown are minimums; upsized sizes are for voltage drop.",
        "5. Every branch circuit and feeder has its own insulated copper equipment grounding conductor sized per Table 250.122 and increased per 250.122(B) where phase conductors are upsized.",
        "6. Voltage drop design limits: 3 % on branch circuits and 5 % total from the service to the farthest outlet (210.19 IN 4, 215.2 IN 2).",
        "7. Continuous loads sized at 125 % (210.20, 215.3, 230.42); EV chargers at 125 % (625.42); motor circuits per Article 430.",
        "8. Raceways: EMT indoors, PVC Schedule 40 underground, Schedule 80 where exposed to damage. No raceway or box below 18 in. AFF in the garage.",
        "9. Equipment short-circuit ratings shall be at least the available fault current shown on E-601. Field-mark the service equipment per 110.24.",
        "10. GFCI protection per 210.8(B) for all 125-250 V receptacles in the garage, bathrooms, break-room counter, outdoors and roof.",
        "11. Maintain working space per 110.26 at every panel and switchboard. Panel tops not above 6 ft 7 in. (240.24(A)).",
        "12. Label panels, feeders, EV breakers and disconnects per 26 05 53, 408.4 and 110.22. Provide typed panel directories.",
        "13. Coordinate the single service outage with the utility and the agency. Keep the FACP powered at all times.",
        "14. Device counts used for the bid form were taken from the drawing blocks (take-off tables on ED-101, E-101 and E-102).",
        "15. Fire alarm, telecom cabling and the standby generator are not in scope. The generator is shown as future on E-601.",
    ]
    y = 22.9
    import textwrap
    for n in gn:
        for i, ln in enumerate(textwrap.wrap(n, 66)):
            T(("    " if i else "") + ln, x, y, 0.1, "ML", maxw=7.2)
            y -= 0.2
        y -= 0.09
    # ---- project data
    x = 23.5
    T("PROJECT DESCRIPTION", x, 23.2, 0.14, "BL", True)
    pd = ["Electrical rehabilitation design package for a fictional 9,600 sq ft",
          "state vehicle maintenance facility near Albany, NY: 4-bay repair",
          "garage (7,200 sq ft) and office/crew wing (2,400 sq ft).",
          "Scope: replace end-of-life switchboard and panels; replace metal-",
          "halide and fluorescent lighting with LED and add controls; add four",
          "Level 2 EV chargers for the agency fleet (two more as add alternate).",
          "Self-directed AutoCAD portfolio project. Drawings and calculations:",
          REPO_URL]
    y = 22.9
    for ln in pd:
        T(ln, x, y, 0.1, "ML", maxw=7.2)
        y -= 0.2
    y -= 0.45
    items, tot, amps = R["service"]
    ex = R["existing"]
    lw, lpa = R["light_w"], R["lpa_w"]
    msb = [p for p in FS["points"] if p["point"] == "MSB"][0]
    rows = [("ITEM", "DESIGN VALUE"),
            ("Service", "400 A, 208Y/120 V, 3-phase, 4-wire (existing size kept)"),
            ("Calculated load (Art. 220)", f"{tot / 1000:.1f} kVA, {amps:.0f} A"),
            ("With add alternate 1", f"{R['service_alt'][1] / 1000:.1f} kVA, {R['service_alt'][2]:.0f} A"),
            ("220.87 peak-demand check", f"{ex['total']:.1f} kVA, {ex['amps']:.0f} A"),
            ("Utility transformer", "225 kVA, 2.5 % Z (assumed utility data)"),
            ("Available fault current, MSB", f"{kA(msb['total'])} (MSB rated 42 kA)"),
            ("Lighting power", f"{lw / 9600:.2f} W/ft2 vs {lpa / 9600:.2f} W/ft2 allowed"),
            ("EV chargers", "4 x 32 A Level 2, 208 V; 2 more as add alternate"),
            ("Worst branch voltage drop", f"{max(c.vd_pct for c in C):.2f} % (limit 3 %)")]
    s.table(x, y, [2.4, 4.85], rows, rh=0.28, h=0.095, title="DESIGN SUMMARY", aligns=["ML", "ML"])
    y -= 0.28 * len(rows) + 0.7
    T("DOCUMENTS ISSUED WITH THE DRAWINGS", x, y, 0.12, "BL", True)
    for ln in ["Calculation report (loads, conductors, voltage drop, grounding,",
               "  fault current, lighting)", "Division 26 specifications (10 sections)",
               "Bid form and engineer's estimate", "Lighting energy memo",
               "Panelboard submittal review log", "Record drawing E-102 revision 1"]:
        y -= 0.22
        T(ln, x, y, 0.1, "ML")
    s.save(out / f"{s.fname}.dxf")


# --------------------------------------------------------------------------
def detail_frame(s, x0, y0, x1, y1, num, title, scale="NOT TO SCALE"):
    s.R(x0, y0, x1, y1, "E-ANNO-DETL", lw=25)
    s.C(x0 + 0.35, y0 + 0.35, 0.2, "E-ANNO-SYMB", lw=35)
    s.T(str(num), x0 + 0.35, y0 + 0.35, 0.16, "MC", True)
    s.T(title, x0 + 0.65, y0 + 0.42, 0.14, "ML", True)
    s.T(scale, x0 + 0.65, y0 + 0.2, 0.085, "ML")
    s.L(x0 + 0.62, y0 + 0.31, x1 - 0.3, y0 + 0.31, "E-ANNO-DETL", lw=35)


def e501(out):
    s = Sheet("E-501", "ELECTRICAL DETAILS", "NOT TO SCALE", "E-501_Details")
    s.title_block(["EV pedestal, trench, grounding, mounting heights,", "Article 511 section and equipment labels."])
    T, L, Rr, P = s.T, s.L, s.R, s.P
    W, H = 10.0, 11.3
    cols = [0.6, 10.75, 20.9]
    rows = [12.1, 0.6]
    # ---- 1 EV pedestal
    x0, y0 = cols[0], rows[0]
    detail_frame(s, x0, y0, x0 + W, y0 + H, 1, "EV CHARGER PEDESTAL AND CONDUIT")
    g = y0 + 4.0                         # grade line
    bxl, bxr = x0 + 2.95, x0 + 6.05      # bollards
    clear = [(x0 + 3.5, x0 + 5.5), (bxl - 0.3, bxl + 0.3), (bxr - 0.3, bxr + 0.3)]
    L(x0 + 0.5, g, x0 + 3.6, g, lw=50)
    L(x0 + 5.4, g, x0 + 9.5, g, lw=50)
    for k in range(18):
        xa, xb = x0 + 0.35 + k * 0.5, x0 + 0.6 + k * 0.5
        if not any(xa < b and xb > a for a, b in clear):
            L(xb, g, xa, g - 0.25, lw=13)
    Rr(x0 + 3.6, g - 2.6, x0 + 5.4, g + 0.3, lw=35)                        # concrete base
    s.hatch([(x0 + 3.6, g - 2.6), (x0 + 5.4, g - 2.6), (x0 + 5.4, g + 0.3), (x0 + 3.6, g + 0.3)],
            pattern="AR-CONC", scale=0.04)
    Rr(x0 + 4.0, g + 0.3, x0 + 5.0, g + 5.0, lw=50)                         # pedestal
    Rr(x0 + 4.15, g + 3.6, x0 + 4.85, g + 4.7, lw=25)
    T("CHARGER", x0 + 4.5, g + 4.15, 0.08, "MC")
    P([(x0 + 4.85, g + 3.4), (x0 + 5.6, g + 3.0), (x0 + 6.4, g + 3.0)], lw=25)
    T("CONNECTOR HOLSTER, 48 IN. MAX ABOVE GRADE", x0 + 6.45, g + 3.0, 0.075, "ML")
    for bx in (bxl, bxr):
        Rr(bx - 0.18, g - 1.2, bx + 0.18, g + 2.6, lw=35)
    T("6 IN. STEEL PIPE BOLLARD,", bxr + 0.4, g + 2.3, 0.075, "ML")
    T("CONCRETE FILLED, 2 PER STALL", bxr + 0.4, g + 2.15, 0.075, "ML")
    T("FINISHED GRADE / PAVEMENT", bxr + 0.4, g + 0.12, 0.075, "ML")
    P([(x0 + 4.5, g + 0.3), (x0 + 4.5, g - 2.0), (x0 + 0.8, g - 2.0)], lw=50)
    T("1 IN. PVC SCH 80 ELBOW AND RISER", x0 + 0.7, g - 1.75, 0.075, "ML")
    P([(x0 + 2.65, g - 1.75), (x0 + 4.4, g - 1.9)], lw=13)
    T("1 IN. PVC SCH 40, 24 IN. MIN COVER", x0 + 0.7, g - 2.25, 0.075, "ML")
    T("2 #6 + 1 #8 EGC CU THWN-2", x0 + 0.7, g - 2.45, 0.075, "ML")
    L(x0 + 0.8, g - 1.0, bxl - 0.3, g - 1.0, lt="DASHED")
    T("WARNING TAPE 12 IN. ABOVE", x0 + 0.7, g - 0.85, 0.075, "ML")
    P([(x0 + 5.4, g - 1.65), (bxr + 0.35, g - 1.65)], lw=13)
    T("24 IN. SQ CONCRETE BASE, 4500 PSI AIR-ENTRAINED,", bxr + 0.4, g - 1.5, 0.075, "ML")
    T("BOTTOM BELOW FROST DEPTH; CONDUIT ELBOW CAST IN;", bxr + 0.4, g - 1.65, 0.075, "ML")
    T("ANCHOR BOLTS PER CHARGER MANUFACTURER", bxr + 0.4, g - 1.8, 0.075, "ML")
    ev = [c for c in C if c.panel == "EVP-1"]
    nt = ["NOTES:", "1. Charger: 32 A, 208 V, 1-phase, UL 2594, networked, OCPP 1.6J or later.",
          "2. Branch circuit 40 A 2-pole in EVP-1 (625.42, 125 %); lockable breaker is the",
          "   disconnect (625.43). Personnel protection built into the EVSE (625.22).",
          f"3. #8 base size increased to #6 for voltage drop (runs of {min(c.length for c in ev):.0f} to "
          f"{max(c.length for c in ev):.0f} ft, {min(c.vd_pct for c in ev):.1f} % to {max(c.vd_pct for c in ev):.1f} %);",
          "   EGC increased from #10 to #8 in proportion (250.122(B)).",
          "4. Output cable 25 ft max unless the EVSE has a listed cable management system",
          "   (625.17). Hang the connector in the holster, off the pavement."]
    for i, ln in enumerate(nt):
        T(ln, x0 + 0.5, y0 + H - 0.4 - i * 0.18, 0.08, "ML", i == 0, maxw=9.0)
    # ---- 2 grounding electrode system
    x0 = cols[1]
    detail_frame(s, x0, y0, x0 + W, y0 + H, 2, "GROUNDING ELECTRODE SYSTEM")
    bx, by = x0 + 3.5, y0 + 6.2
    Rr(bx - 1.5, by, bx + 1.5, by + 3.2, lw=50)
    T("MSB 400 A", bx, by + 2.95, 0.1, "MC", True)
    L(bx - 1.1, by + 2.4, bx + 1.1, by + 2.4, lw=70)
    T("NEUTRAL BAR", bx + 1.2, by + 2.4, 0.07, "ML")
    L(bx - 1.1, by + 0.6, bx + 1.1, by + 0.6, lw=70)
    T("GROUND BAR", bx + 1.2, by + 0.6, 0.07, "ML")
    L(bx - 0.6, by + 2.4, bx - 0.6, by + 0.6, lw=50)
    T("MBJ #2 CU (250.28(D))", bx - 0.5, by + 1.5, 0.075, "ML")
    for i, (lab, x) in enumerate([("METAL WATER PIPE, WITHIN 5 FT", x0 + 0.8),
                                  ("BUILDING STEEL", x0 + 3.0), ("CONCRETE-ENCASED", x0 + 5.2),
                                  ("2 GROUND RODS", x0 + 7.6)]):
        P([(bx + (i - 1.5) * 0.4, by + 0.6), (bx + (i - 1.5) * 0.4, by - 0.6 - i * 0.25), (x + 0.6, by - 0.6 - i * 0.25),
           (x + 0.6, y0 + 2.6)], "E-GRND-N", lw=35)
        T(lab, x + 0.6, y0 + 2.4, 0.07, "MC")
    T("#2 CU", x0 + 1.5, y0 + 3.2, 0.07, "ML")
    T("#2 CU", x0 + 3.7, y0 + 3.2, 0.07, "ML")
    T("#4 CU (250.66(B))", x0 + 5.9, y0 + 3.2, 0.07, "ML")
    T("#6 CU (250.66(A))", x0 + 8.3, y0 + 3.2, 0.07, "ML")
    for rx in (x0 + 7.9, x0 + 8.5):
        L(rx, y0 + 2.6, rx, y0 + 1.4, "E-GRND-N", lw=50)
    L(x0 + 7.9, y0 + 2.6, x0 + 8.5, y0 + 2.6, "E-GRND-N", lw=35)
    T("5/8 x 10 FT, 6 FT APART (250.53(A))", x0 + 8.2, y0 + 1.25, 0.07, "MC")
    Rr(x0 + 6.6, by + 1.2, x0 + 9.4, by + 2.2, lw=25)
    T("INTERSYSTEM BONDING", x0 + 8.0, by + 1.85, 0.075, "MC")
    T("TERMINATION (250.94)", x0 + 8.0, by + 1.6, 0.075, "MC")
    P([(bx + 1.5, by + 1.7), (x0 + 6.6, by + 1.7)], "E-GRND-N", lw=25)
    nt = ["NOTES:", "1. GEC sized by Table 250.66 for 2 x 3/0 Cu (335.6 kcmil): #2 Cu.",
          "2. Bond all available electrodes together (250.50). Use the concrete-encased",
          "   electrode only if the footing steel is found accessible; otherwise omit.",
          "3. Irreversible compression or exothermic connections below grade (250.70).",
          "4. Bond the EV pedestal bases and bollards through the circuit EGC only."]
    for i, ln in enumerate(nt):
        T(ln, x0 + 0.5, y0 + H - 0.4 - i * 0.18, 0.08, "ML", i == 0, maxw=9.0)
    # ---- 3 mounting heights
    x0 = cols[2]
    detail_frame(s, x0, y0, x0 + W, y0 + H, 3, "MOUNTING HEIGHTS")
    rows3 = [("DEVICE", "HEIGHT", "TO"),
             ("Office receptacle", "18 in.", "Centerline"), ("Garage receptacle (GFCI)", "48 in.", "Centerline"),
             ("Counter receptacle", "44 in.", "Centerline"), ("Welding receptacle WR-1", "48 in.", "Centerline"),
             ("Wall switch / vacancy sensor", "46 in.", "Centerline"), ("LV switch station", "46 in.", "Centerline"),
             ("Exterior / roof receptacle", "24 in.", "Above grade or roof"),
             ("Motor disconnect, garage", "60 in.", "Centerline, min 18 in. bottom"),
             ("Panelboard", "6 ft 7 in. max", "Top of highest breaker handle"),
             ("Exit sign", "7 ft 6 in.", "Bottom, or above door"), ("Emergency unit", "7 ft 6 in.", "Bottom"),
             ("Type C strip", "8 ft 6 in.", "Bottom"), ("Type A high-bay", "18 ft", "Bottom"),
             ("EV connector holster", "48 in. max", "Grade (accessibility)"),
             ("Garage occupancy sensor", "20 ft", "Structure, aimed at floor")]
    s.table(x0 + 0.4, y0 + H - 0.4, [3.4, 1.8, 3.9], rows3, rh=0.3, h=0.09, aligns=["ML", "ML", "ML"])
    T("Garage: no device, box or raceway below 18 in. AFF (see detail 4).", x0 + 0.4, y0 + 1.25, 0.085, "ML")
    T("Accessible devices within 15 in. to 48 in. reach range (ICC A117.1).", x0 + 0.4, y0 + 1.05, 0.085, "ML")
    # ---- 4 Article 511 section
    x0, y0 = cols[0], rows[1]
    detail_frame(s, x0, y0, x0 + W, y0 + H, 4, "ARTICLE 511 AREA CLASSIFICATION, GARAGE SECTION")
    fl = y0 + 1.6
    sc = 0.45                              # paper in. per ft
    L(x0 + 0.6, fl, x0 + 9.4, fl, lw=70)
    L(x0 + 0.8, fl, x0 + 0.8, fl + 20 * sc, lw=50)
    L(x0 + 9.2, fl, x0 + 9.2, fl + 20 * sc, lw=50)
    L(x0 + 0.8, fl + 20 * sc, x0 + 9.2, fl + 20 * sc, lw=50)
    s.hatch([(x0 + 0.8, fl), (x0 + 9.2, fl), (x0 + 9.2, fl + 1.5 * sc), (x0 + 0.8, fl + 1.5 * sc)],
            pattern="ANSI31", scale=0.6)
    L(x0 + 0.8, fl + 1.5 * sc, x0 + 9.2, fl + 1.5 * sc, "E-POWR-CLAS-N", lw=35)
    T("18 IN. AFF: CLASS I DIV 2 ONLY IF THE VENTILATION BELOW IS NOT PROVIDED", x0 + 1.0, fl + 1.5 * sc + 0.12,
      0.075, "ML")
    T("WITH VENTILATION: FLOOR AREA UNCLASSIFIED, 511.3(C)(1)(a)", x0 + 1.0, fl + 1.5 * sc + 0.3, 0.075, "ML", True)
    P([(x0 + 8.6, fl + 0.4), (x0 + 8.6, fl + 15 * sc), (x0 + 9.2, fl + 15 * sc)], lw=35)
    T("EF-1/EF-2 EXHAUST DUCT,", x0 + 8.5, fl + 12 * sc, 0.075, "MR")
    T("PICKUP WITHIN 12 IN. OF FLOOR", x0 + 8.5, fl + 11.6 * sc, 0.075, "MR")
    T("8,000 CFM TOTAL = 1.1 CFM/FT2", x0 + 8.5, fl + 11.2 * sc, 0.075, "MR")
    for xx in (x0 + 2.0, x0 + 5.0):
        s.C(xx, fl + 4 * sc, 0.07, lw=25)
        L(xx - 0.13, fl + 4 * sc + 0.03, xx + 0.13, fl + 4 * sc + 0.03)
        L(xx - 0.13, fl + 4 * sc - 0.03, xx + 0.13, fl + 4 * sc - 0.03)
    T("GFCI RECEPTACLES AT 48 IN. AFF", x0 + 2.2, fl + 4 * sc + 0.25, 0.075, "ML")
    Rr(x0 + 3.2, fl, x0 + 3.5, fl + 11 * sc, lw=35)
    Rr(x0 + 3.5, fl + 3.2 * sc, x0 + 3.85, fl + 5 * sc, lw=25)
    T("LIFT POST; POWER UNIT AND", x0 + 3.95, fl + 5.6 * sc, 0.075, "ML")
    T("DISCONNECT ABOVE 18 IN.", x0 + 3.95, fl + 5.2 * sc, 0.075, "ML")
    s.C(x0 + 6.2, fl + 18 * sc, 0.12, lw=25)
    T("TYPE A HIGH-BAY, 18 FT", x0 + 6.4, fl + 18 * sc, 0.075, "ML")
    Rr(x0 + 1.6, fl + 14 * sc, x0 + 2.6, fl + 15.5 * sc, lw=25)
    T("UNIT HEATER", x0 + 2.7, fl + 14.7 * sc, 0.075, "ML")
    T("NO PITS. Vehicles: gasoline and diesel fleet; no CNG, LNG or hydrogen, so no ceiling", x0 + 0.5,
      y0 + 0.95, 0.08, "ML")
    T("classification (511.3(C)(2)). Ventilation interlock and airflow proof by mechanical.", x0 + 0.5,
      y0 + 0.78, 0.08, "ML")
    # ---- 5 trench section
    x0 = cols[1]
    detail_frame(s, x0, y0, x0 + W, y0 + H, 5, "UNDERGROUND TRENCH SECTION")
    g = y0 + 8.5
    L(x0 + 1.0, g, x0 + 9.0, g, lw=50)
    P([(x0 + 3.5, g), (x0 + 3.5, g - 4.0), (x0 + 6.5, g - 4.0), (x0 + 6.5, g)], lw=35)
    for k in range(6):
        s.C(x0 + 3.95 + k * 0.42, g - 3.55, 0.15, lw=25)
    T("6 x 1 IN. PVC SCH 40 (EV-1 TO EV-6),", x0 + 6.7, g - 3.4, 0.08, "ML")
    T("3 IN. APART, 4 WIRED + 2 SPARE FOR ALT 1", x0 + 6.7, g - 3.58, 0.08, "ML")
    s.hatch([(x0 + 3.5, g - 4.0), (x0 + 6.5, g - 4.0), (x0 + 6.5, g - 3.0), (x0 + 3.5, g - 3.0)],
            pattern="AR-SAND", scale=0.04)
    T("SAND BED AND COVER, 3 IN.", x0 + 6.7, g - 3.9, 0.08, "ML")
    L(x0 + 3.6, g - 1.6, x0 + 6.4, g - 1.6, lt="DASHED", lw=35)
    T("WARNING TAPE, 12 IN. ABOVE CONDUIT", x0 + 6.7, g - 1.6, 0.08, "ML")
    T("COMPACTED BACKFILL", x0 + 6.7, g - 0.8, 0.08, "ML")
    T("PAVEMENT RESTORED TO MATCH", x0 + 6.7, g + 0.15, 0.08, "ML")
    L(x0 + 3.2, g, x0 + 3.2, g - 3.4, lw=13)
    T("24 IN. MIN COVER", x0 + 3.1, g - 1.7, 0.08, "MR")
    T("(TABLE 300.5, COL. 3)", x0 + 3.1, g - 1.88, 0.08, "MR")
    T("Where the run crosses the drive aisle, use PVC Schedule 80 or concrete encasement.", x0 + 0.5, y0 + 1.0,
      0.08, "ML")
    # ---- 6 labels
    x0 = cols[2]
    detail_frame(s, x0, y0, x0 + W, y0 + H, 6, "SERVICE EQUIPMENT AND EV LABELS")
    msb = [p for p in FS["points"] if p["point"] == "MSB"][0]
    labels = [
        ("SERVICE EQUIPMENT  MSB  (110.24)", [f"MAXIMUM AVAILABLE FAULT CURRENT: {msb['total']:,.0f} A",
                                              f"DATE OF CALCULATION: {ISSUE_DATE}",
                                              "208Y/120 V 3-PHASE 4-WIRE   400 A   SCCR 42 kA"]),
        ("WARNING  ARC FLASH HAZARD  (110.16)", ["Nominal system voltage 208 V",
                                                  f"Available fault current {msb['total']:,.0f} A; clearing time per study",
                                                  "Required PPE per NFPA 70E; see posted study"]),
        ("EVP-1  EV CHARGING PANEL  (408.4)", [f"FED FROM MSB, {FD['EVP-1']['ocpd']} A 3-POLE, #{FD['EVP-1']['wire']} CU",
                                             "EV-1 TO EV-4: 40 A 2-POLE, LOCKABLE (625.43)",
                                             "SPACES 6, 10: EV-5, EV-6 (ADD ALTERNATE 1)"]),
        ("EV CHARGER  (625.15, 110.21)", ["208 V 1-PHASE 32 A  CIRCUIT EVP-1-1 (TYPICAL)",
                                          "DISCONNECT: BREAKER IN EVP-1, ELECTRICAL ROOM 102"]),
    ]
    y = y0 + H - 0.7
    for head, lines in labels:
        h = 0.42 + 0.24 * len(lines)
        Rr(x0 + 0.6, y - h, x0 + 9.4, y, lw=35)
        Rr(x0 + 0.6, y - 0.3, x0 + 9.4, y, lw=35, fill=8)
        T(head, x0 + 5.0, y - 0.15, 0.1, "MC", True)
        for i, ln in enumerate(lines):
            T(ln, x0 + 0.8, y - 0.5 - i * 0.24, 0.1, "ML", maxw=8.4)
        y -= h + 0.35
    T("Engraved phenolic, white letters on red for warning, white on black otherwise (26 05 53).", x0 + 0.6, y0 + 1.0,
      0.08, "ML")
    s.save(out / f"{s.fname}.dxf")


# --------------------------------------------------------------------------
def e601(out):
    s = Sheet("E-601", "ONE-LINE DIAGRAM", "NONE (DIAGRAM)", "E-601_One_Line")
    s.title_block(["Service, switchboard, feeders and panels with", "conductor and breaker sizes and available",
                   "fault current (point-to-point method)."])
    T, L, Rr, P = s.T, s.L, s.R, s.P
    pts = {p["point"]: p for p in FS["points"]}
    LW = 50
    # utility transformer
    ux, uy = 7.0, 20.8
    s.C(ux, uy + 0.35, 0.35, "E-DIAG-N", lw=LW)
    s.C(ux, uy - 0.25, 0.35, "E-DIAG-N", lw=LW)
    T("UTILITY PAD-MOUNT TRANSFORMER (EXISTING, UTILITY-OWNED)", ux + 0.6, uy + 0.55, 0.1, "ML", True)
    T("225 kVA, 2.5 % Z, 208Y/120 V SECONDARY (ASSUMED UTILITY DATA)", ux + 0.6, uy + 0.32, 0.09, "ML")
    T(f"AFC AT SECONDARY {kA(pts['Transformer secondary']['total'])} (Z x 0.9, INFINITE PRIMARY,", ux + 0.6, uy + 0.1,
      0.09, "ML")
    T("PLUS MOTOR CONTRIBUTION)", ux + 0.6, uy - 0.1, 0.09, "ML")
    L(ux, uy - 0.6, ux, 17.4, "E-DIAG-N", lw=LW)
    T("SERVICE LATERAL: 2 SETS OF 4 #3/0 CU THWN-2", ux + 0.2, 19.3, 0.09, "ML", True)
    T("IN 2 x 2-1/2 IN. PVC, 40 FT (230.42: 400 A >= 346 A)", ux + 0.2, 19.1, 0.09, "ML")
    Rr(ux - 0.35, 17.9, ux + 0.35, 18.4, "E-DIAG-N", lw=35)
    T("CT / METER", ux + 0.5, 18.15, 0.09, "ML")
    T("(UTILITY)", ux + 0.5, 17.97, 0.08, "ML")
    # MSB
    mx0, mx1, my = 2.0, 21.3, 15.5
    Rr(mx0, my - 0.75, mx1, 17.4, "E-DIAG-N", lw=35)
    T("MSB  MAIN SWITCHBOARD  400 A, 208Y/120 V, 3-PHASE 4-WIRE, 42 kA FULLY RATED, NEMA 1", mx0 + 0.15, 17.2,
      0.11, "ML", True)
    T(f"AFC {kA(pts['MSB']['total'])}  (110.24 LABEL)", mx1 - 0.15, 17.2, 0.1, "MR", True)
    # main breaker
    L(ux, 17.4, ux, 16.5, "E-DIAG-N", lw=LW)
    P([(ux - 0.05, 16.95), (ux + 0.3, 16.7)], "E-DIAG-N", lw=LW)
    T("400 A 3P MAIN BREAKER, LSI", ux + 0.4, 16.85, 0.09, "ML")
    T("GROUND-FAULT PROTECTION NOT REQUIRED (230.95: UNDER 1000 A)", ux + 0.4, 16.65, 0.08, "ML")
    L(mx0 + 0.4, 16.2, mx1 - 0.4, 16.2, "E-DIAG-N", lw=100)
    L(ux, 16.5, ux, 16.2, "E-DIAG-N", lw=LW)
    # grounding at the service
    gx = mx0 + 2.9
    L(gx, 16.2, gx, 15.3, "E-GRND-N", lw=35)
    T("N", gx + 0.1, 16.0, 0.08, "ML")
    T("MBJ #2 CU", gx + 0.1, 15.7, 0.08, "ML")
    L(gx, 15.3, gx, 14.3, "E-GRND-N", lw=35)
    for k, w in enumerate((0.4, 0.27, 0.14)):
        L(gx - w / 2, 14.3 - k * 0.08, gx + w / 2, 14.3 - k * 0.08, "E-GRND-N", lw=35)
    T("GEC #2 CU TO ELECTRODE SYSTEM, E-501 DETAIL 2", gx + 0.15, 14.55, 0.08, "ML")
    # feeders
    branches = [("LP-1", 8.8), ("PP-1", 11.6), ("EVP-1", 14.4)]
    for name, x in branches:
        f = FD[name]
        L(x, 16.2, x, 12.0, "E-DIAG-N", lw=LW)
        P([(x - 0.05, 15.6), (x + 0.3, 15.35)], "E-DIAG-N", lw=LW)
        T(f"{f['ocpd']} A 3P", x + 0.12, 15.85, 0.09, "ML", True)
        lines = [f"4 #{f['wire']} + #{f['egc']} G CU", f"{f['conduit']} IN. EMT, {f['length']:.0f} FT",
                 f"VD {f['vd']:.2f} %"]
        for i, ln in enumerate(lines):
            T(ln, x + 0.12, 14.6 - i * 0.18, 0.08, "ML")
    # SPD, spare, future
    for x, lab, l2 in [(19.0, "SPD", "30 A 3P, TYPE 2"), (20.3, "SPARE", "100 A 3P")]:
        L(x, 16.2, x, 15.25, "E-DIAG-N", lw=LW)
        P([(x - 0.05, 15.6), (x + 0.3, 15.35)], "E-DIAG-N", lw=LW)
        T(lab, x + 0.12, 15.12, 0.09, "ML", True)
        T(l2, x + 0.12, 14.95, 0.075, "ML")
    # RTU-1 on its own switchboard breaker, disconnect at the unit (440.14)
    rtu = [c for c in C if c.panel == "MSB"][0]
    rx = 17.2
    L(rx, 16.2, rx, 11.2, "E-DIAG-N", lw=LW)
    P([(rx - 0.05, 15.6), (rx + 0.3, 15.35)], "E-DIAG-N", lw=LW)
    T(f"{rtu.ocpd} A 3P", rx + 0.12, 15.85, 0.09, "ML", True)
    for i, ln in enumerate([f"3 #{rtu.wire} + #{rtu.egc} G CU", f"{rtu.conduit} IN. EMT, {rtu.length:.0f} FT",
                            f"VD {rtu.vd_pct:.2f} %"]):
        T(ln, rx + 0.12, 14.6 - i * 0.18, 0.08, "ML")
    P([(rx - 0.05, 11.75), (rx + 0.3, 11.5)], "E-DIAG-N", lw=LW)
    T("60 A 3P NF DISCONNECT, NEMA 3R, AT UNIT", rx + 0.12, 11.95, 0.075, "ML")
    Rr(rx - 1.0, 10.4, rx + 1.0, 11.2, "E-DIAG-N", lw=50)
    T("RTU-1 ROOFTOP UNIT", rx, 10.95, 0.1, "MC", True)
    T("208 V 3PH, MCA 38 A, MOCP 50 A", rx, 10.72, 0.075, "MC")
    T("(440.33, 440.22)", rx, 10.54, 0.075, "MC")
    L(2.8, 16.2, 2.8, 15.3, "E-DIAG-FUTR", lw=35)
    T("SPACE, FUTURE 200 A", 2.9, 15.45, 0.08, "ML")
    Rr(1.2, 12.6, 4.2, 13.6, "E-DIAG-FUTR", lw=35)
    T("FUTURE STANDBY GENERATOR", 2.7, 13.3, 0.085, "MC", True)
    T("AND TRANSFER SWITCH", 2.7, 13.1, 0.085, "MC", True)
    T("NOT IN CONTRACT (ART. 702)", 2.7, 12.85, 0.08, "MC")
    P([(2.8, 15.3), (2.8, 13.6)], "E-DIAG-FUTR", lw=35)
    # panels
    for name, x in branches:
        sm = R["panels"][name]
        p = pts[name]
        Rr(x - 1.15, 10.4, x + 1.15, 12.0, "E-DIAG-N", lw=50)
        T(f"PANEL {name}", x, 11.75, 0.11, "MC", True)
        T(f"{D.PANELS[name]['bus']} A BUS, MLO, {D.PANELS[name]['spaces']} SP", x, 11.52, 0.08, "MC")
        T("208Y/120 V 3PH 4W, 22 kA", x, 11.32, 0.08, "MC")
        T(f"DEMAND {sm['demand'] / 1000:.1f} kVA", x, 11.1, 0.08, "MC")
        T(f"AFC {kA(p['total'])}", x, 10.85, 0.09, "MC", True)
        T(D.PANELS[name]["desc"].upper(), x, 10.6, 0.075, "MC")
    T("SEE E-602 FOR PANEL SCHEDULES", 10.2, 10.1, 0.085, "MC")
    # EV branch circuits
    ex = 14.4
    L(ex, 10.4, ex, 9.6, "E-DIAG-N", lw=35)
    L(12.0, 9.6, 20.0, 9.6, "E-DIAG-N", lw=35)
    evs = sorted([c for c in C if c.panel == "EVP-1"], key=lambda c: c.desc)
    for i, c in enumerate(evs):
        x = 12.4 + i * 1.5
        alt = "ALT" in c.desc
        lay = "E-DIAG-FUTR" if alt else "E-DIAG-N"
        L(x, 9.6, x, 7.6, lay, lw=35)
        P([(x - 0.05, 9.2), (x + 0.25, 9.0)], lay, lw=35)
        Rr(x - 0.3, 7.0, x + 0.3, 7.6, lay, lw=35)
        T("EV", x, 7.3, 0.09, "MC", True)
        nm = c.desc.split()[0]
        T(nm + (" ALT" if alt else ""), x, 6.8, 0.08, "MC", True)
        T(c.label, x, 6.62, 0.075, "MC")
        T(f"{c.ocpd}A 2P", x + 0.1, 9.38, 0.07, "ML")
        T(f"2#{c.wire}+#{c.egc}G", x + 0.06, 8.65, 0.07, "ML")
        T(f"{c.length:.0f} FT", x + 0.06, 8.45, 0.07, "ML")
        T(f"VD {c.vd_pct:.2f}%", x + 0.06, 8.25, 0.07, "ML")
    T("EV BRANCH CIRCUITS: #8 BASE (40 A) UPSIZED TO #6 FOR 3 % VOLTAGE DROP; EGC #10 -> #8 (250.122(B))", 12.0,
      6.25, 0.085, "ML", True)
    T("EACH IN 3/4 IN. EMT IN THE BUILDING AND 1 IN. PVC UNDERGROUND; EV-5/EV-6 CONDUITS EMPTY IN BASE BID.", 12.0,
      6.05, 0.08, "ML")
    # feeder schedule
    x0 = 21.6
    rows = [("FEEDER", "OCPD", "CONDUCTORS", "EGC", "RACEWAY", "FT", "DEMAND A", "VD %")]
    rows.append(("SERVICE", "400 A", "2 x 4 #3/0", "--", "2 x 2-1/2 PVC", "40", f"{R['service'][2]:.0f}",
                 f"{0.0:.2f}"))
    for name, _ in branches:
        f = FD[name]
        rows.append((f"MSB-{name}", f"{f['ocpd']} A", f"4 #{f['wire']}", f"#{f['egc']}", f"{f['conduit']} EMT",
                     f"{f['length']:.0f}", f"{f['demand_amps']:.0f}", f"{f['vd']:.2f}"))
    rows.append(("MSB-RTU-1", f"{rtu.ocpd} A", f"3 #{rtu.wire}", f"#{rtu.egc}", f"{rtu.conduit} EMT",
                 f"{rtu.length:.0f}", f"{rtu.amps:.0f}", f"{rtu.vd_pct:.2f}"))
    # service VD
    svd = D.SQ3 * R["service"][2] * 40 * (D.R_AC["3/0"] * 0.85 + D.X_STEEL["3/0"] * 0.527) / 2 / 1000 / 208 * 100
    rows[1] = rows[1][:-1] + (f"{svd:.2f}",)
    y = s.table(x0, 23.0, [1.05, 0.65, 1.1, 0.45, 1.25, 0.4, 0.8, 0.55], rows, rh=0.22, h=0.08,
                title="FEEDER SCHEDULE", aligns=["ML", "MC", "MC", "MC", "MC", "MC", "MC", "MC"])
    path = max(C, key=lambda c: (FD[c.panel]["vd"] if c.panel in FD else 0.0) + c.vd_pct)
    fvd = FD[path.panel]["vd"] if path.panel in FD else 0.0
    T(f"Total VD, worst path ({path.desc.split()[0]}): service {svd:.2f} % + feeder {fvd:.2f} % + "
      f"branch {path.vd_pct:.2f} % = {svd + fvd + path.vd_pct:.2f} % (limit 5 %)",
      x0, y - 0.2, 0.08, "ML", maxw=6.3)
    # fault current table
    rows = [("POINT", "L FT", "CONDUCTOR", "C", "f", "M", "Isc A", "+MOTOR A", "RATING")]
    for p in FS["points"]:
        rating = {"MSB": "42 kA", "LP-1": "22 kA", "PP-1": "22 kA", "EVP-1": "22 kA"}.get(p["point"], "--")
        rows.append((p["point"].replace("Transformer secondary", "XFMR SEC"), f"{p['L']:.0f}" if p["L"] else "--",
                     p["wire"].replace(" Cu,", ""), f"{p['C']:,}" if p["C"] else "--", f"{p['f']:.3f}",
                     f"{p['M']:.3f}", f"{p['isc']:,.0f}", f"{p['total']:,.0f}", rating))
    y = s.table(x0, y - 0.75, [0.85, 0.4, 1.15, 0.6, 0.5, 0.5, 0.7, 0.75, 0.6], rows, rh=0.22, h=0.075,
                title="AVAILABLE FAULT CURRENT, POINT-TO-POINT METHOD",
                aligns=["ML", "MC", "MC", "MC", "MC", "MC", "MC", "MC", "MC"])
    fla = FS["xfmr_fla"]
    for i, ln in enumerate([
            f"Transformer FLA = 225,000 / (1.732 x 208) = {fla:.1f} A; Isc = FLA x 100 / (2.5 x 0.9) = {FS['i_xfmr']:,.0f} A",
            "(infinite primary; marked %Z x 0.9 for the UL 1561 tolerance, worst case).",
            "f = 1.732 x L x I / (C x n x E);  M = 1 / (1 + f);  Isc at point = I x M.",
            f"Motor contribution 4 x {FS['motor_fla']:.1f} A FLA = {FS['i_motor']:.0f} A added at each point.",
            "C values: Bussmann/Eaton, copper, 600 V, PVC (service) and steel (feeders)."]):
        T(ln, x0, y - 0.22 - i * 0.18, 0.078, "ML", maxw=6.6)
    # notes
    notes = ["ONE-LINE NOTES",
             "1. All equipment short-circuit ratings exceed the available fault current shown with margin (MSB 42 kA, panels 22 kA).",
             "2. Field-mark the MSB with the maximum available fault current and date (110.24(A)); update if the utility changes the transformer.",
             "3. Feeder OCPDs sized at the heavier of the panel demand or heaviest connected phase plus 20 % spare; EVP-1 sized for six chargers.",
             "4. Panels are main-lug-only, fed from dedicated MSB breakers in the same room (408.36). RTU-1 has its own MSB breaker. SPD at the MSB (26 43 13 by reference).",
             "5. Existing loads to remain are reconnected to LP-1 and PP-1 as scheduled on E-602."]
    for i, ln in enumerate(notes):
        T(ln, 0.9, 4.8 - i * 0.22, 0.11 if i == 0 else 0.09, "ML", i == 0, maxw=20.0)
    s.save(out / f"{s.fname}.dxf")


# --------------------------------------------------------------------------
SHORT = {"Fire alarm control panel": "FACP (existing), red lockable",
         "WR-1 welding receptacle NEMA 6-50R": "WR-1 welding recept. 6-50R, GFCI",
         "Exterior wall packs": "Exterior wall packs (existing)",
         "RTU-1 rooftop unit": "RTU-1 rooftop unit", "EWH-1 water heater 4.5 kW": "EWH-1 water heater 4.5 kW"}


def short(desc):
    d = desc.split(" (")[0]
    d = SHORT.get(d, d)
    for a, b in [("Receptacles", "Recept."), ("Lighting", "Ltg"), ("Overhead door operator", "OH door oper."),
                 ("Garage exhaust fan", "Exhaust fan"), ("Air compressor, 10 hp, tank-mounted", "Air compressor 10 hp"),
                 ("Vehicle lift", "Lift"), ("Level 2 EV charger, 32 A", "EV charger 32 A"),
                 ("Unit heater blowers", "Unit heaters"), ("garage", "gar."), ("supervisor", "superv.")]:
        d = d.replace(a, b)
    return d + (" ALT 1" if "ADD ALT" in desc else "")


def panel_schedule(s, x, y, name):
    p = D.PANELS[name]
    sm = R["panels"][name]
    f = FD[name]
    pt = [q for q in FS["points"] if q["point"] == name][0]
    cs = {c.num: c for c in C if c.panel == name}
    occ = {}
    for c in cs.values():
        for k in range(c.poles):
            occ[c.num + 2 * k] = (c, k)
    W = [0.32, 2.3, 0.5, 0.48, 0.95]
    tot = sum(W) * 2 + 0.28
    s.R(x, y - 0.7, x + tot, y, "E-ANNO-TABL", lw=35)
    s.T(f"PANEL {name}", x + 0.08, y - 0.17, 0.14, "ML", True)
    s.T(f"{p['desc'].upper()}   LOCATION: {p['loc']}", x + 1.45, y - 0.17, 0.085, "ML", maxw=tot - 1.55)
    s.T(f"208Y/120 V 3PH 4W   {p['bus']} A BUS   MLO   22 kA   {p['mount'].upper()}", x + 0.08, y - 0.39, 0.085,
        "ML")
    s.T(f"FED FROM MSB {f['ocpd']} A 3P: 4 #{f['wire']} + #{f['egc']}G CU   AFC {kA(pt['total'])}", x + 0.08,
        y - 0.58, 0.085, "ML", maxw=tot - 0.2)
    rows = [("CKT", "DESCRIPTION", "VA", "BKR", "WIRE", "PH", "WIRE", "BKR", "VA", "DESCRIPTION", "CKT")]
    for r in range(p["spaces"] // 2):
        L, Rn = 2 * r + 1, 2 * r + 2
        cells = []
        for n in (L, Rn):
            if n in occ:
                c, k = occ[n]
                desc = short(c.desc) if k == 0 else "  --"
                cells.append((str(n), desc, f"{c.va / c.poles:,.0f}",
                              f"{c.ocpd}/{c.poles}" if k == 0 else "", wire_str(c) if k == 0 else ""))
            else:
                sp = "SPACE" if name == "EVP-1" else ("SPARE" if n <= p["spaces"] - 8 else "SPACE")
                cells.append((str(n), sp, "", "20/1" if sp == "SPARE" else "", ""))
        a, b = cells
        rows.append((a[0], a[1], a[2], a[3], a[4], D.phase_of(L), b[4], b[3], b[2], b[1], b[0]))
    cols = W + [0.28] + W[::-1]
    yb = s.table(x, y - 0.7, cols, rows, rh=0.2, h=0.085,
                 aligns=["MC", "ML", "MR", "MC", "MC", "MC", "MC", "MC", "MR", "ML", "MC"])
    ph = sm["phase_va"]
    s.T(f"CONNECTED: A {ph['A']:,.0f}  B {ph['B']:,.0f}  C {ph['C']:,.0f} VA    TOTAL {sm['connected']:,.0f} VA",
        x + 0.08, yb - 0.17, 0.085, "ML", maxw=tot)
    s.T(f"DEMAND (125 % CONTINUOUS + 25 % LARGEST MOTOR): {sm['demand']:,.0f} VA = {sm['amps']:.1f} A;"
        f"  HEAVIEST PHASE {sm['max_phase_amps']:.1f} A", x + 0.08, yb - 0.36, 0.085, "ML", maxw=tot)
    return yb - 0.36


def e602(out):
    s = Sheet("E-602", "SCHEDULES", "NONE", "E-602_Schedules")
    s.title_block(["Panel schedules, light fixture schedule,", "equipment connection schedule and load summary."])
    T = s.T
    y1 = panel_schedule(s, 0.6, 23.4, "LP-1")
    panel_schedule(s, 10.6, 23.4, "PP-1")
    panel_schedule(s, 20.6, 23.4, "EVP-1")
    # service load summary under EVP-1
    items, tot, amps = R["service"]
    rows = [("SERVICE LOAD, NEC 220 STANDARD METHOD", "CONN. VA", "CALC. VA")]
    for d, c, v in items:
        rows.append((d.replace(" (connected LED 4,775 W is lower)", ""), f"{c:,.0f}", f"{v:,.0f}"))
    rows.append((f"TOTAL, BASE BID: {amps:.1f} A at 208 V 3-phase, under 400 A", "", f"{tot:,.0f}"))
    a2 = R["service_alt"]
    rows.append((f"WITH ADD ALTERNATE 1 (+2 EV): {a2[2]:.1f} A, under 400 A", "", f"{a2[1]:,.0f}"))
    y = s.table(20.6, 19.6, [7.25, 0.95, 0.95], rows, rh=0.21, h=0.08,
                aligns=["ML", "MR", "MR"], bold_rows=(len(rows) - 2, len(rows) - 1))
    ex = R["existing"]
    exa = R["existing_alt"]
    for i, ln in enumerate([
            f"220.87 check: peak {ex['peak_kw']:.0f} kW / PF {ex['pf']:.2f} = {ex['kva']:.1f} kVA x 1.25 = {ex['base']:.1f} kVA,"
            f" plus new EV {ex['new']:.1f} kVA = {ex['total']:.1f} kVA = {ex['amps']:.0f} A.",
            f"With the alternate: {exa['total']:.1f} kVA = {exa['amps']:.0f} A. Lighting retrofit savings not credited.",
            "Table 220.12 lighting (14,400 VA) governs over the connected LED load (4,775 W)."]):
        T(ln, 20.6, y - 0.2 - i * 0.19, 0.085, "ML", maxw=9.1)
    # light fixture schedule (left, below LP-1)
    lc, lw, lpa = D.lighting_calcs()
    cnt = {}
    for l in D.LUMS:
        cnt[l[0]] = cnt.get(l[0], 0) + 1
    rows = [("TYPE", "DESCRIPTION", "LUMENS", "WATTS", "VOLTS", "MOUNTING", "QTY")]
    for t, fx in D.FIXTURES.items():
        rows.append((t, fx.desc, f"{fx.lumens:,}" if fx.lumens else "--", f"{fx.watts:g}", fx.volts, fx.mount,
                     str(cnt.get(t, 0))))
    ytop = 15.55
    y = s.table(0.6, ytop, [0.45, 4.6, 0.65, 0.55, 0.65, 1.95, 0.45], rows, rh=0.3, h=0.085,
                title="LIGHT FIXTURE SCHEDULE", aligns=["MC", "ML", "MC", "MC", "MC", "ML", "MC"])
    for i, ln in enumerate(["Basis of design: any listed LED luminaire meeting the lumens and watts, CRI 80+, L70 over",
                            "60,000 h and DLC listing (26 51 19). Or equal.",
                            f"Connected interior lighting {lw:,.0f} W ({lw / 9600:.2f} W/ft2); allowance {lpa:,.0f} W "
                            f"({lpa / 9600:.2f} W/ft2), space-by-space."]):
        T(ln, 0.6, y - 0.2 - i * 0.19, 0.085, "ML", maxw=9.3)
    # equipment connection schedule (right of the fixture schedule)
    rows = [("TAG", "DESCRIPTION", "LOAD", "V/PH", "FLA/MCA", "CKT", "OCPD", "CONDUCTORS", "FT", "VD %", "DISCONNECT")]
    byeq = {}
    for c in C:
        for e in c.loads:
            if hasattr(e, "tag"):
                byeq[e.tag] = c
    for e in D.EQUIP + D.EQUIP_ALT:
        c = byeq[e.tag]
        if e.kind == "M":
            load = f"{e.hp:g} HP" if e.hp >= 0.5 else "1/6 HP"
            amps = f"{e.fla} FLA"
        elif e.kind == "HVAC":
            load, amps = "--", f"{e.mca:g} MCA"
        elif e.kind == "WH":
            load, amps = f"{e.kw} kW", f"{e.kw * 1000 / 208:.1f} A"
        elif e.kind == "WELD":
            load, amps = "50 A RECEPT.", "22.5 A EFF"
        else:
            load, amps = "32 A", "32 A"
        vph = f"{e.volts:g}/{e.phase}"
        rows.append((e.tag, e.desc.replace(" (welder: I1 50 A, 20 % duty)", ""), load, vph, amps,
                     c.label, f"{c.ocpd}/{c.poles}", wire_str(c) + f", {c.conduit}C", f"{c.length:.0f}",
                     f"{c.vd_pct:.2f}", e.disconnect))
    s.table(10.15, ytop, [0.6, 3.6, 0.95, 0.55, 0.8, 0.65, 0.5, 1.6, 0.4, 0.5, 2.7], rows, rh=0.215, h=0.08,
            title="EQUIPMENT CONNECTION SCHEDULE",
            aligns=["ML", "ML", "MC", "MC", "MC", "MC", "MC", "MC", "MC", "MC", "ML"])
    notes = ["SCHEDULE NOTES",
             "1. Wire column: number and size of conductors plus the EGC (G). Sizes above #12 on 20 A circuits are upsized for 3 % voltage drop,",
             "    with the EGC increased in proportion (250.122(B)). Lengths are one-way routed lengths from the panel to the farthest device.",
             "2. Motor circuits: conductors at 125 % of Table 430.250 FLA (430.22); inverse-time breakers within 250 % of FLA (430.52), or 15 A for motors of 1 hp or less with FLA of 6 A or less (430.53(A)).",
             "3. RTU-1 per nameplate MCA and MOCP (440.33, 440.22). EWH-1 at 125 % (422.13). WR-1 per 630.11(A) and 630.12; 2-pole GFCI breaker (210.8(B)).",
             "4. EV chargers: 220.57 load 7,200 VA each; breakers and conductors at 125 % (625.42); lockable breakers (625.43).",
             "5. Spare 20/1 breakers in LP-1 and PP-1; spaces for future use. EVP-1 spaces 6 and 10 receive EV-5 and EV-6 under add alternate 1."]
    for i, ln in enumerate(notes):
        T(ln, 0.6, 3.0 - i * 0.2, 0.11 if i == 0 else 0.085, "ML", i == 0, maxw=29.8)
    s.save(out / f"{s.fname}.dxf")
