"""Plan sheets of the job-level set: ES-101, ED-101, E-101, E-102, E-103, E-104, E-401, E-402, FA-101.

Every sheet is drawn for one milestone (stage "30", "60", "90" or "100") or for Addendum No. 1 ("A1").  The
60 % sheets carry the conditions the mock 60 % review flags; the 90 % sheets carry the fixes, clouded and
tagged RC-n with the review comment number; the 100 % sheets are clean; the addendum's sheets cloud what it
changes, tagged AD1-n with the addendum item."""
from functools import lru_cache
import jl_cad
from jl_cad import JLSheet, notes, frame, ft_in
import jl_floor
import jl_model as JM
import design as D

VP_B = (0.6, 4.95, 25.6, 23.55)      # building plans at 1/8 in. = 1 ft-0 in.
CTR_B = (80.0, 22.0)
RX0, RW = 25.85, 4.95                 # right-hand notes column


@lru_cache(maxsize=None)
def MODEL(stage):
    return JM.model(stage)


def base(number, title, fname, stage, embed, vp=VP_B, center=CTR_B, scale=96.0, scale_label='1/8" = 1\'-0"',
         first="60", desc=(), plan_title=None, north=(1.3, 22.6), rooms=True):
    s = JLSheet(number, title, scale_label, fname, stage, first=first, ms=scale)
    s.rooms, s.embed = rooms, embed
    if embed:
        blk = s.doc.blocks.new("X-BASE")
        jl_floor.draw_base(blk, stage)
    else:
        s.doc.add_xref_def("X-BASE.dwg", "X-BASE")
    s.msp.add_blockref("X-BASE", (0, 0), dxfattribs={"layer": "G-XREF"})
    s.viewport(*vp, center, scale)
    s.R(*vp[:2], *vp[2:], layer="G-ANNO-VPRT")
    s.title_block(desc)
    if plan_title is not False:
        title_mark(s, vp[0] + 0.15, vp[1] - 0.4, plan_title or title.replace("\n", " "), scale_label, scale)
    if north:
        north_arrow(s, *north)
    return s


def title_mark(s, x, y, title, scale_label, scale, num="1", width=6.6):
    s.C(x + 0.18, y, 0.18, "E-ANNO-SYMB", lw=35)
    s.T(num, x + 0.18, y, 0.16, "MC", True)
    s.L(x + 0.42, y - 0.12, x + width, y - 0.12, "E-ANNO-SYMB", lw=50)
    s.T(title, x + 0.45, y + 0.04, 0.17, "BL", True, maxw=width - 0.5)
    s.T("SCALE: " + scale_label, x + 0.45, y - 0.3, 0.1, "ML")
    ftpi = scale / 12.0
    marks = [0, 1, 2, 4] if ftpi >= 8 else [0, 1, 2, 4]
    gx, gy = x + 2.6, y - 0.3
    for k in marks:
        s.L(gx + k, gy - 0.05, gx + k, gy + 0.05, "E-ANNO-SYMB")
        s.T(f"{k * ftpi:.0f}'", gx + k, gy + 0.13, 0.07, "MC")
    s.L(gx, gy, gx + 4, gy, "E-ANNO-SYMB")
    s.R(gx, gy - 0.03, gx + 1, gy, "E-ANNO-SYMB", fill=7)
    s.R(gx + 2, gy - 0.03, gx + 4, gy, "E-ANNO-SYMB", fill=7)


def north_arrow(s, nx, ny):
    s.C(nx, ny, 0.35, "E-ANNO-SYMB")
    s.P([(nx, ny + 0.45), (nx - 0.15, ny - 0.2), (nx, ny - 0.05), (nx + 0.15, ny - 0.2)], "E-ANNO-SYMB", True)
    s.hatch([(nx, ny + 0.45), (nx - 0.15, ny - 0.2), (nx, ny - 0.05)], "E-ANNO-SYMB")
    s.T("N", nx, ny + 0.6, 0.14, "MC", True)


def kn(s, n, x, y):
    s.insert("KEYNOTE", x, y, "E-ANNO-KEYN", {"NUM": str(n)})


def keynotes(s, items, x, y, w=RW, h=0.08, dy=0.15, wrap=92, title="KEYNOTES"):
    import textwrap
    s.T(title, x, y, 0.11, "BL", True)
    y -= 0.22
    for num, text in items:
        s.insert("KEYNOTE", x + 0.1, y, "E-ANNO-KEYN", {"NUM": str(num)}, paper=True)
        for i, ln in enumerate(textwrap.wrap(text, wrap)):
            s.T(ln, x + 0.25, y - i * dy, h, "ML", maxw=w - 0.3)
        y -= dy * len(textwrap.wrap(text, wrap)) + 0.05
    return y


def label(s, text, x, y, h=0.075, align="ML", layer="E-ANNO-TEXT", bold=False, rot=0):
    return s.mtext(text, x, y, h, layer, align, rot, bold)


def leader(s, p, q, text, h=0.07, layer="E-ANNO-TEXT", align=None):
    s.mline(p, q, layer)
    al = align or ("ML" if q[0] >= p[0] else "MR")
    off = 0.04 * s.ms / 12 * (1 if al == "ML" else -1)
    s.mtext(text, q[0] + off, q[1], h, layer, al)


def box(s, x0, y0, x1, y1, layer, closed=True):
    s.mpoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, closed)


def flip_tags(ref):
    """Put an inserted symbol's tags on its left, mirroring the block's right-hand attribute spots."""
    from ezdxf.enums import TextEntityAlignment as TA
    swap = {TA.MIDDLE_LEFT: TA.MIDDLE_RIGHT, TA.BOTTOM_LEFT: TA.BOTTOM_RIGHT, TA.TOP_LEFT: TA.TOP_RIGHT,
            TA.LEFT: TA.RIGHT}
    ix = ref.dxf.insert.x
    for a in ref.attribs:
        al, p1, p2 = a.get_placement()
        p = p1 if al == TA.LEFT or p2 is None else p2
        a.set_placement((2 * ix - p.x, p.y), align=swap.get(al, al))
    return ref


def tag_above(ref, s, below=False):
    """Put a receptacle's circuit tag centered above (or below) the symbol."""
    from ezdxf.enums import TextEntityAlignment as TA
    for a in ref.attribs:
        a.set_placement((ref.dxf.insert.x, ref.dxf.insert.y + (-0.1 if below else 0.1) * s.ms),
                        align=TA.TOP_CENTER if below else TA.BOTTOM_CENTER)
    return ref


@lru_cache(maxsize=None)
def _base_entities(stage):
    return list(jl_floor.base_doc(stage).modelspace())


def save(s, out):
    if getattr(s, "rooms", False):
        ents = list(s.doc.blocks.get("X-BASE")) if s.embed else _base_entities(s.stage)
        moved = []
        jl_floor.room_names(s.msp, ents, s.ms, moved)
        s.room_moves = [m for m in moved if m[1] or m[2] or m[3]]
    s.save(out / f"{s.fname}.dxf")
    return s


# ======================================================================================
# ES-101 Electrical site plan
# ======================================================================================
def es101(out, stage, embed=False):
    M = MODEL(stage)
    vp = (0.6, 11.4, 19.6, 23.55)
    s = base("ES-101", "ELECTRICAL SITE PLAN", "ES-101_Electrical_Site_Plan", stage, embed, vp=vp, rooms=False,
             center=(140.0, -8.0), scale=240.0, scale_label='1" = 20\'-0"', first="30",
             desc=["Service, generator, fuel island, fleet EV charging", "and lot lighting. Trench sections below."],
             north=(1.3, 22.6))
    U = "E-POWR-UNDR-N"
    fx = JM.fixed(stage)
    # service lateral and the existing lateral
    s.mpoly([(125.5, 69.0), (125.5, 60.0)], U)
    s.mpoly([(125.5, 60.0), (125.5, 48.7)], "E-POWR-UNDR-N")
    s.mpoly([(123.5, 69.0), (123.5, 59.7)], "E-POWR-D")
    s.insert("XFMR", 125.5, 73.5, "E-POWR-E", {"TAG": "T-1"}, scale=120)
    kn(s, 1, 133, 73.5)
    kn(s, 2, 129.5, 64.5)
    # generator
    if stage != "30":
        g = M["gen"]
        pad = JM.GEN_PAD["90" if fx else "60"]
        gx, gy = (pad[0] + pad[2]) / 2, (pad[1] + pad[3]) / 2
        s.insert("GEN", gx, gy, "E-POWR-EQPM-N", {"TAG": "GEN-1", "CKT": f"{g['kw']} kW"}, scale=120)
        s.mpoly([(pad[2], gy), (121.0, gy), (121.0, 60.3)], U)
        kn(s, 3, gx - 8, gy + 7)
        if JM.corrected(stage):
            tx, ty = JM.TGC
            s.mpoly([(tx - 1.5, ty), (tx + 1.5, ty), (tx + 1.5, ty + 1.2), (tx - 1.5, ty + 1.2)], "E-POWR-EQPM-N", True)
            leader(s, (tx - 1.5, ty + 0.8), (112.0, 65.5), "TGC-1", 0.07)
            kn(s, 11, 101.0, 65.5)
            s.ad_cloud(98.0, 59.9, 123.2, 67.9, 3, paper=False, label_at=(88.0, 64.0), arc=2.0)
    else:
        s.mtext("GEN-1 (LOCATION FOR 30% CONCEPTS)", 110, 80.5, 0.07, "E-ANNO-TEXT", "MC")
        kn(s, 3, 98, 73)
    # fuel island feeder and circuits
    fu = JM.FUEL
    fip = fu["fip"]
    s.mpoly([(131.0, 60.3), (131.0, 64.0), (fip[0], 64.0), (fip[0], fip[1] + 0.6)], U)
    s.insert("PANEL", fip[0] + 0.3, fip[1], "E-POWR-EQPM-N", {"TAG": "FIP-1"}, scale=60)
    for tag, (x, y) in fu["disp"].items():
        s.mpoly([(fip[0], fip[1]), (233.0, fip[1]), (233.0, y), (x - 1.25, y)], U)
        s.insert("SEAL", x - 1.6, y, "E-POWR-SEAL-N", {"TAG": ""}, scale=120)
        s.mtext(tag, x + 2.0, y, 0.07, "E-ANNO-TEXT", "ML", bold=True)
    for tag, (x, y) in fu["stp"].items():
        s.mpoly([(fip[0], fip[1] - 0.6), (x, fip[1] - 0.6), (x, y - 1.5)], U)
        s.insert("SEAL", x, y - 2.0, "E-POWR-SEAL-N", {"TAG": ""}, scale=120, rot=90)
        s.mtext(tag, x + 2.5, y, 0.065, "E-ANNO-TEXT", "ML")
    kn(s, 4, 175, 67.5)
    kn(s, 5, 214, 8)
    # emergency fuel shutoffs
    ess1 = JM.estop_xy(stage)
    d1 = fu["disp"]["D-1"]
    s.insert("ESS", *ess1, "E-POWR-EQPM-N", {"TAG": "ESS-1", "CKT": ""}, scale=120)
    s.insert("ESS", *fu["ess2"], "E-POWR-EQPM-N", {"TAG": "ESS-2", "CKT": ""}, scale=120)
    s.mpoly([(fip[0], fip[1] + 1.2), (ess1[0], fip[1] + 1.2), (ess1[0], ess1[1] - 1.0)], "E-POWR-UNDR-N")
    s.mpoly([(ess1[0], fip[1] + 1.2), (163.0, fip[1] + 1.2), (163.0, fu["ess2"][1]), (161.5, fu["ess2"][1])],
            "E-POWR-UNDR-N")
    dist1 = JM.dist2(ess1, (d1[0] - 1.25, d1[1]))
    s.mdim((ess1[0], ess1[1]), (d1[0] - 1.25, d1[1]), 6.0, f"{ft_in(dist1)} TO D-1 (20 FT MIN, 100 FT MAX)")
    dist2 = JM.dist2(fu["ess2"], (d1[0] - 1.25, d1[1]))
    s.mtext(f"ESS-2 TO D-1: {dist2:.0f} FT", 168, 15.0, 0.065, "E-ANNO-TEXT", "ML")
    kn(s, 6, ess1[0] - 4, ess1[1] - 5)
    if stage == "90":
        s.rc_cloud(ess1[0] - 6, ess1[1] - 5, d1[0] + 3, ess1[1] + 12, 9, paper=False, label_at=(ess1[0] - 4, 38))
    # fleet EV charging
    route = [(133.0, 0.0), (133.0, -37.0), (133.0, -40.0)]
    s.mpoly(route, U)
    xs = [p[0] for p in JM.PEDESTALS.values()]
    s.mpoly([(133.0, -40.6), (xs[3], -40.6)], U)
    s.mpoly([(xs[3], -40.6), (xs[-1], -40.6)], "E-DIAG-FUTR")
    for k, (tag, (x, y)) in enumerate(JM.PEDESTALS.items()):
        lay = "E-POWR-EQPM-N" if tag in JM.PED_BASE else "E-DIAG-FUTR"
        s.insert("EVSE", x, y, lay, {"TAG": tag, "CKT": "" if tag in JM.PED_BASE else "ALT E-1"}, scale=120)
    for k, x in enumerate((133.0, 165.0, 201.0, 237.0)):
        s.insert("HANDHOLE", x, -36.5, "E-POWR-EQPM-N", scale=120)
        s.mtext(f"HH-{k + 1}", x, -33.6, 0.06, "E-ANNO-TEXT", "MC")
    kn(s, 7, 125.5, -20)
    kn(s, 8, 245, -47)
    # lot poles
    for tag, (x, y) in JM.POLES.items():
        s.insert("POLE", x, y, "E-LITE-N", {"TAG": tag, "CKT": "LP-1-15" if y > -50 else "LP-1-19"}, scale=120)
    kn(s, 9, 282, -35)
    # existing fuel island feed and shutoff
    s.mpoly([(127.8, 59.9), (127.8, 66.0), (200.0, 66.0), (200.0, 14.0), (219.0, 14.0)], "E-POWR-D")
    s.insert("ESS", *fu["estop_old"], "E-POWR-D", {"TAG": "", "CKT": ""}, scale=120)
    kn(s, 10, 148, 6)
    # trench section cuts
    for tag, (x, y) in {"A": (190, -40.6), "B": (190, 64.0), "C": (118, 73.0), "D": (125.5, 63.5)}.items():
        s.mline((x - 3, y - 3), (x + 3, y + 3), "E-ANNO-SYMB")
        s.mtext(tag, x + (-4 if tag == "C" else 4), y + 4, 0.09, "E-ANNO-SYMB", "MC", bold=True)  # C: off T-1
    label(s, "MAINTENANCE FACILITY (EXISTING): SEE E-101 AND E-102", 60, 10, 0.09, "MC", bold=True)
    label(s, "FUEL ISLAND", 245, 58.5, 0.08, "MC", bold=True)
    # trench sections (paper)
    trench_sections(s, stage, M)
    ky = keynotes(s, [
        (1, "Utility pad-mount transformer T-1, 225 kVA, 208Y/120 V, owned by National Grid. National Grid "
            "confirms the size and impedance for the 800 A service (ESB 750); the study also checks 300 kVA."),
        (2, "New service lateral: 3 sets of 4 x 300 kcmil Cu in 4 x 4 in. PVC (one spare), concrete-encased "
            "under the slab, rising into the bottom of the MSB (230.6(1)). Existing lateral removed after "
            "outage O-1 (E-104)."),
        (3, "Generator GEN-1 on a concrete pad by Contract G (E-501), 10 ft from the building and 5 ft "
            "from the transformer pad. Feeders and controls underground to room 102 (section C)."),
        (4, f"Fuel island feeder from SP-1: {M['feeders']['FIP-1']['wire']} AWG Cu, "
            f"#{M['feeders']['FIP-1']['egc']} EGC, {M['feeders']['FIP-1']['conduit']} in. PVC, "
            f"{JM.FIP_LEN:.0f} ft (section B). Threaded RMC for the last 2 ft and inside the classified "
            "area (514.8 Exception 2)."),
        (5, "FIP-1 on a rack 4 ft above grade, outside Division 2. Seals at each dispenser and pump "
            "(514.9); details on E-502."),
        (6, "Emergency fuel shutoffs ESS-1 and ESS-2, interconnected; each opens contactor C-FI in FIP-1 "
            "and needs a manual reset (514.11(A), FCNYS 2303.2). Sign: EMERGENCY FUEL SHUTOFF."),
        (7, "Fleet EV trench from EVP-1: 2 x 1-1/4 in. (EV-C1, EV-C2) and 2 x 1-1/2 in. (EV-C3, EV-C4) power, 1 x 1 in. "
            "data and 1 x 2 in. future spare conduit (section A), pedestals EVC-1 to EVC-4 in the base bid."
            if JM.corrected(stage) else
            "Fleet EV trench from EVP-1: 4 x 1-1/4 in. power and 1 x 1 in. data conduit (section A), "
            "pedestals EVC-1 to EVC-4 in the base bid."),
        (8, "EVC-5 to EVC-8 are Alternate E-1. The base bid installs their conduit to capped stubs "
            "with pull strings and marks each stub."),
        (9, "Six existing 25 ft poles: new LED heads (type S1) in the base bid on new conductors in the "
            "existing conduit; Alternate E-2 replaces poles and foundations (E-501)."),
        (10, "Existing fuel island feeder from PP-2 (E) and the shutoff pushbutton in room 108 are "
             "removed after the new feed and shutoffs pass their test (ED-101)."),
    ] + ([
        (11, "TGC-1: permanent connection for a temporary generator (700.3(F)), surface-mounted outside room 102 in the "
             "feeder from CB-GE to ATS-E, with manual transfer switch MTS-1 (E-601, 26 36 00). Keep the working space "
             "and a 10 ft wide truck approach clear."),
    ] if JM.corrected(stage) else []), 20.0, 23.3, w=10.6, wrap=190)
    notes(s, "SITE NOTES", [
        "1. Underground cover: 24 in. minimum under paving and the lot (Table 300.5), 30 in. under drives. "
        "Warning tape 12 in. above every raceway.",
        "2. Contract E trenches, installs raceways, backfills and compacts to subgrade. Contract G restores "
        "paving and curbs over trenches (E-002).",
        "3. Locate existing utilities (Dig Safely New York, 16 NYCRR Part 753) before excavating.",
        "4. Trench quantities on this sheet set the base bid; differences are paid at the unit price per "
        "linear foot of trench with conduit.",
    ], 20.0, ky - 0.25, 10.6, wrap=190)
    # EV conduit and pedestal schedule
    ad = JM.corrected(stage)
    if ad:
        rows = [("CONDUIT", "SERVES", "CONTENT", "PVC SIZE", "FILL", "LENGTH")]
        for r in JM.ev_conduits(stage, M["circuits"]):
            cond = " + ".join(f"{n} #{w}" for w, n in r["phase"].items()) + f" + #{r['egc']} EGC"
            rows.append((r["tag"], ", ".join(r["pair"]), cond if r["pair"][0] in JM.PED_BASE else
                         f"Empty, pull string (Alt E-1: {cond})", r["size"] + " in.", f"{r['fill'] * 100:.0f} %",
                         f"{r['length'] - 18:.0f} ft"))
        rows.append(("EV-D1", "All pedestals", "Cat 6A data to EMS-1 (cable by others)", "1 in.", "-",
                     f"{JM.ev_route_len('EVC-8') - 18:.0f} ft"))
        rows.append(("EV-S1", "Future", "Empty, pull string", "2 in.", "-", f"{JM.ev_route_len('EVC-8') - 18:.0f} ft"))
        yt = s.table(20.0, 7.0, [1.0, 1.5, 4.0, 0.9, 0.6, 0.8], rows, rh=0.2, h=0.075, title="EV CONDUIT SCHEDULE",
                     aligns=["ML", "ML", "ML", "MC", "MC", "MC"])
        s.ad_cloud(19.9, yt - 0.08, 28.9, 7.42, 2, label_at=(29.05, 7.2), arc=0.25)
        s.ad_cloud(19.92, 21.46, 28.6, 21.85, 2, label_at=(28.7, 21.65), arc=0.2)           # keynote 7
        s.ad_cloud(19.92, ky + 0.08, 28.6, ky + 0.47, 3, label_at=(28.7, ky + 0.27), arc=0.2)     # keynote 11
        return save(s, out)
    rows = [("CONDUIT", "SERVES", "CONTENT (BASE BID)", "LENGTH")]
    for k in range(4):
        a, b = list(JM.PEDESTALS)[2 * k], list(JM.PEDESTALS)[2 * k + 1]
        base_ = a in JM.PED_BASE
        rows.append((f"EV-C{k + 1}", f"{a}, {b}", "4 x 2-pole circuits, #6 + #8 EGC" if base_ else
                     "Empty, pull string (Alt E-1 wires it)", f"{JM.ev_route_len(b) - 18:.0f} ft"))
    rows.append(("EV-D1", "All pedestals", "Cat 6A data to EMS-1 (cable by others)", f"{JM.ev_route_len('EVC-8') - 18:.0f} ft"))
    s.table(20.0, 7.0, [1.0, 1.6, 3.6, 0.9], rows, rh=0.2, h=0.075, title="EV CONDUIT SCHEDULE",
            aligns=["ML", "ML", "ML", "MC"])
    return save(s, out)


def trench_sections(s, stage, M):
    """Sections A to D in paper space at 3/4 in. = 1 ft-0 in."""
    k = 0.75 / 12                       # paper inches per inch
    specs = [
        ("A", "EV TRENCH UNDER CURB ISLAND", [("1-1/4", 2), ("1-1/2", 2), ("1", 1), ("2", 1)] if JM.corrected(stage)
         else [("1-1/4", 4), ("1", 1)], 24, 18),
        ("B", "FUEL ISLAND FEEDER AND E-STOP", [("3/4", 1), ("1", 1)], 30, 14),
        ("C", "GENERATOR FEEDERS AND CONTROLS", [("1-1/4", 1), ("3/4", 1), ("1", 1)], 24, 16),
        ("D", "SERVICE LATERAL UNDER SLAB", [("4", 4)], 0, 24),
    ]
    x = 0.8
    od = {"4": 4.5, "2": 2.375, "1-1/2": 1.90, "1-1/4": 1.66, "1": 1.32, "3/4": 1.05}
    for tag, title, cond, cover, width in specs:
        y0 = 5.4
        frame(s, x - 0.15, 5.0, x + 4.45, 11.05, tag, f"SECTION {tag}: {title}", '3/4" = 1\'-0"')
        g = y0 + 4.6                    # grade line (paper y)
        s.L(x + 0.1, g, x + 4.2, g, "E-ANNO-DETL", lw=35)
        for i in range(10):
            s.L(x + 0.1 + i * 0.41, g, x + 0.3 + i * 0.41, g + 0.12, "E-ANNO-DETL")
        cx = x + 2.15
        dmax = max(od[c] for c, n in cond)
        n_tot = sum(n for c, n in cond)
        depth = (cover + dmax + 6) if tag != "D" else 4 + 2 + dmax + 3
        w = width * k
        d = depth * k
        s.P([(cx - w / 2, g), (cx - w / 2, g - d), (cx + w / 2, g - d), (cx + w / 2, g)], "E-ANNO-DETL")
        if tag == "D":
            s.R(cx - w / 2 + 0.05, g - 0.25 - (dmax + 6) * k, cx + w / 2 - 0.05, g - 0.25, "E-ANNO-DETL")
            s.T("SLAB, 4 IN. MIN (CONTRACT G RESTORES)", cx + w / 2 + 0.1, g - 0.1, 0.07, "ML")
        yc = g - (cover + dmax / 2) * k if tag != "D" else g - 0.25 - (3 + dmax / 2) * k
        pitch = (w - 0.12) / max(n_tot, 1)
        i = 0
        for c, n in cond:
            dd = od[c] * k
            for _ in range(n):
                s.C(cx - w / 2 + 0.06 + pitch * (i + 0.5), yc, dd / 2, "E-ANNO-DETL")
                i += 1
        if tag != "D":
            s.L(cx - w / 2, g - (cover - 12) * k, cx + w / 2, g - (cover - 12) * k, "E-POWR-UNDR-N")
            s.T("WARNING TAPE 12 IN. ABOVE", cx + w / 2 + 0.1, g - (cover - 12) * k, 0.07, "ML")
            s.L(cx - w / 2 - 0.08, g, cx - w / 2 - 0.08, yc, "E-ANNO-DETL")
            for yy in (g, yc):
                s.L(cx - w / 2 - 0.13, yy - 0.05, cx - w / 2 - 0.03, yy + 0.05, "E-ANNO-DETL")
            s.T(f'{cover}" MIN', cx - w / 2 - 0.15, (g + yc) / 2 + 0.08, 0.08, "MR")
            s.T("COVER", cx - w / 2 - 0.15, (g + yc) / 2 - 0.08, 0.08, "MR")
        else:
            s.T("CONCRETE ENCASEMENT, 3 IN. MIN", cx + w / 2 + 0.1, yc, 0.07, "ML")
            s.T("(230.6(1): 2 IN. MIN UNDER SLAB)", cx + w / 2 + 0.1, yc - 0.15, 0.07, "ML")
        desc = ", ".join(f"{n} x {c} in. PVC" for c, n in cond)
        s.T(desc, x + 0.1, 6.0, 0.075, "ML", maxw=4.2)
        if tag == "A":
            s.ad_cloud(cx - w / 2 - 0.05, yc - 0.18, cx + w / 2 + 0.05, yc + 0.18, 2, arc=0.15)
        s.T("Sand bedding, native backfill in 8 in. lifts, 95 % compaction" if tag != "D"
            else "3 sets 4 x 300 kcmil Cu + 1 spare conduit", x + 0.1, 5.82, 0.07, "ML", maxw=4.2)
        x += 4.75


# ======================================================================================
# ED-101 Demolition plan
# ======================================================================================
EXIST_FA = dict(facp=(129.6, 46.6), horns=[(0.6, 30), (60, 59.4), (119.4, 20), (140, 31.6)],
                pulls=[(0.6, 48.5), (159.4, 25.0)])


def ed101(out, stage, embed=False):
    s = base("ED-101", "ELECTRICAL\nDEMOLITION PLAN", "ED-101_Demolition_Plan", stage, embed, first="30",
             desc=["Existing systems shown dashed are removed.", "Gray items stay live until the phase noted.",
                   "Phasing and outages on E-104."])
    E = D.EXISTING_LIGHT_POS
    t12 = set(E["E2"][:6])
    for x, y in E["E1"]:
        s.insert("LUM-E-HID", x, y, "E-LITE-D", {"TYPE": "E1"})
    for x, y in E["E2"]:
        s.insert("LUM-E-2X4", x, y, "E-LITE-D", {"TYPE": "E2M" if (x, y) in t12 else "E2"})
    for x, y in E["E3"]:
        s.insert("LUM-E-2X2", x, y, "E-LITE-D", {"TYPE": "E3"})
    for x, y in E["E4"]:
        s.insert("LUM-E-STRIP", x, y, "E-LITE-D", {"TYPE": "E4M"}, rot=90 if x < 127 else 0)
    for x, y in E["E5"]:
        s.insert("EXIT-E", x + (1.2 if x < 1 else -1.2), y + 1.5, "E-LITE-D", {"TYPE": "E5"})
    # existing distribution, with the phase each item stays live until
    for tag, d in JM.EXISTING_ROOM.items():
        x0, y0, x1, y1 = d["xy"]
        box(s, x0, y0, x1, y1, "E-POWR-D")
    lbl = {"SWBD (E)": ((123.5, 61.6), "MC"), "PP-2 (E)": ((128.5, 63.0), "ML"), "LP-1 (E)": ((117.0, 41.8), "MR"),
           "PP-1 (E)": ((117.0, 35.7), "MR"), "LP-2 (E)": ((140.8, 34.6), "MC"), "MP-1 (E)": ((130.4, 37.8), "MR")}
    for tag, ((x, y), al) in lbl.items():
        label(s, tag, x, y, 0.075, al, bold=True)
    s.mpoly([(125.5, 70), (125.5, 64), (123.5, 64), (123.5, 59.7)], "E-POWR-D")
    s.insert("XFMR", 125.5, 73.5, "E-POWR-E", {"TAG": "T-1"})
    # garage receptacles at 18 in. and exhaust fan switches
    for x, y in [(10, 59.5), (30, 59.5), (50, 59.5), (70, 59.5), (90, 59.5), (110, 59.5),
                 (30, 0.5), (60, 0.5), (90, 0.5), (0.5, 25)]:
        s.insert("REC-DUP", x, y, "E-POWR-D", {"CKT": ""})
    for x, y in [(2.0, 46.0), (2.0, 44.0)]:
        s.insert("SW-1P", x, y, "E-POWR-D", {"ZONE": "EF"})
    for e in D.EQUIP:
        if e.kind in ("M", "HVAC", "WH") and not e.tag.startswith("EV"):
            x = e.x
            near = [a for a, b in E["E1"] if abs(e.x - a) < 2.5 and abs(e.y - b) < 2.0]
            if near:                      # drawn beside the high-bay hung above it, on the side away from it
                x += -3.0 if near[0] >= e.x else 3.0
            s.insert("EQ-MOTOR" if e.kind == "M" else "EQ-CONN", x, e.y, "E-POWR-E", {"TAG": e.tag, "CKT": ""})
    # fire alarm, fuel shutoff, grounding
    s.insert("FA-FACP", *EXIST_FA["facp"], "E-POWR-D", {"TAG": "FACP (E)"})
    for x, y in EXIST_FA["horns"]:
        s.insert("FA-HS", x, y, "E-POWR-D", {"TAG": "", "CKT": ""})
    for x, y in EXIST_FA["pulls"]:
        s.insert("FA-PS", x, y, "E-POWR-D", {"TAG": "", "CKT": ""})
    s.insert("ESS", *JM.FUEL["estop_old"], "E-POWR-D", {"TAG": "PB (E)", "CKT": ""})
    s.insert("GROD", 126.6, 61.2, "E-GRND-N", {"TAG": "GEC (E)"})      # east of the service, clear of SWBD (E)
    tags = [(1, 117.5, 62.5), (2, 113.5, 38.5), (3, 27, 20), (4, 129, 9), (5, 3, 47.5), (6, 20, 57),
            (7, 13, 33), (8, 0.8, 41.5), (9, 133.5, 47.5), (10, 129, 77), (11, 129, 66), (12, 128, 3.0),
            (13, 142.0, 5.8), (14, 6, 44.5), (15, 120.5, 63.5), (16, 133.0, 36.0)]
    for n, x, y in tags:
        kn(s, n, x, y)
    pcb = 6 * 2 + 5
    y = keynotes(s, [
        (1, "SWBD (E), 400 A, 1978: stays live until outage O-1 moves the service to the new MSB; then "
            "back-fed from the MSB through a temporary 400 A feeder until O-4. Remove after O-4."),
        (2, "Panels LP-1 (E), LP-2 (E) (Federal Pacific), PP-1 (E) (Federal Pacific), PP-2 (E), MP-1 (E): "
            "circuits move to the new panels in outages O-2 to O-4; remove each panel and feeder after its "
            "last circuit moves. Correct double taps and directories while they remain (408.4(A))."),
        (3, "Remove 400 W metal-halide high-bays E1 with ballast and hanger; box remains for type A. "
            "Typical of 21, by bay pair in phases 2 and 3."),
        (4, "Remove troffers and strips E2, E2M, E3, E4M; ceiling grid remains, replace damaged tiles."),
        (5, "Remove exit signs E5 (incandescent) after the new exits on EP-1 are lit."),
        (6, "Remove garage receptacles at 18 in. AFF (10) and their wiring; new GFCI receptacles at "
            "48 in. AFF on E-102."),
        (7, "Equipment to remain (lifts, compressor, fans, door operators, unit heaters, RTU-1, EWH-1): "
            "reconnect to the new panels per E-102 during the outage noted on E-104."),
        (8, "Remove the manual exhaust fan switches; new interlocked controls on E-402."),
        (9, "FACP (E) conventional two-zone panel, horns and pull stations: stay in service until the new "
            "system passes its acceptance test (phase 3), then remove. Fire watch for any impairment "
            "(FCNYS 901.7)."),
        (10, "Utility transformer T-1, 225 kVA, remains (National Grid)."),
        (11, "Existing service lateral: National Grid disconnects it at T-1 in O-1; remove conductors."),
        (12, "Office receptacle boxes remain; replace devices and re-circuit per E-102."),
        (13, "Fuel shutoff pushbutton (E) in room 108, 101 ft from D-2: remove after "
             "ESS-1 and ESS-2 pass their test (ES-101)."),
        (14, f"Magnetic ballasts without a 'No PCBs' label (E2M, E4M: {pcb} ballasts) are presumed to "
             "contain PCBs: remove intact, drum, manifest and dispose under 40 CFR 761. Quantity "
             "differences at the unit price per ballast."),
        (15, "Grounding electrode conductor (E), corroded where it leaves the slab: replace (E-103)."),
        (16, "Water meter (E) in room 103 has no bonding jumper: add one (E-103)."),
    ], RX0, 23.3, wrap=92)
    rows = [("TAG", "DESCRIPTION", "QTY", "W EA")]
    for t, d, w, n, a in D.EXISTING_LIGHTS:
        if t == "E2":
            rows.append(("E2", "2x4 3-lamp T8 troffer, electronic ballast", "8", "86"))
            rows.append(("E2M", "2x4 3-lamp T12 troffer, magnetic ballasts", "6", "120"))
        elif t == "E4":
            rows.append(("E4M", "4 ft 2-lamp T12 strip, magnetic ballast", str(n), "86"))
        else:
            rows.append((t, d.split(" (")[0], str(n), str(w)))
    s.table(RX0, y - 0.35, [0.5, 3.3, 0.45, 0.6], rows, rh=0.17, h=0.07, title="EXISTING LUMINAIRES TO REMOVE",
            aligns=["ML", "ML", "MC", "MC"])
    notes(s, "DEMOLITION NOTES", [
        "1. Field-verify existing conditions before bidding; drawings are based on the survey and assumed record information.",
        "2. Disconnect, make safe and remove abandoned wiring and raceway back to source; no abandoned conductors left in place.",
        "3. Two repair bays and the office stay in use in every phase; only the outages on E-104 de-energize occupied areas.",
        "4. Lamps go to a recycler under the NYS universal waste rules (6 NYCRR Part 374-3); keep lamps intact.",
        "5. Lockout and tagout per NFPA 70E for every demolition step; verify absence of voltage before touching conductors.",
    ], 7.4, 4.55, 18.0, wrap=150)
    return save(s, out)


# ======================================================================================
# E-101 Lighting plan
# ======================================================================================
LUM_BLOCK = {"A": "LUM-A", "AE": "LUM-AE", "B": "LUM-B", "C": "LUM-C", "CE": "LUM-C", "D": "LUM-D",
             "DE": "LUM-D", "X": "EXIT", "EM": "EMU", "XL": "LUM-D"}
CTRL_BLOCK = {"OS": "SENS-OS", "DS": "SENS-DS", "VS": "SENS-VS", "LV": "SW-LV", "S": "SW-1P"}


def e101(out, stage, embed=False):
    s = base("E-101", "LIGHTING PLAN", "E-101_Lighting_Plan", stage, embed,
             desc=["LED luminaires, egress lighting on EP-1, exit signs,", "control zones, sensors and network devices.",
                   "Schedules and control sequences on E-603."])
    for t, x, y, room, ckt, zone in JM.jl_lums(stage):
        rot = 90 if (t in ("C", "CE") and room in ("102", "103", "109")) else 0
        s.insert(LUM_BLOCK[t], x, y, "E-LITE-EMER-N" if t in ("AE", "CE", "DE", "X", "EM") else "E-LITE-N",
                 {"TYPE": t, "CKT": ckt, "ZONE": zone}, rot=rot)
    for t, x, y, ckt in JM.EXT_LIGHTS:
        s.insert("LUM-D", x, y, "E-LITE-EMER-N", {"TYPE": "XL", "CKT": ckt, "ZONE": "EXT"})
    for kind, x, y, zone, desc in JM.CONTROLS:
        s.insert(CTRL_BLOCK[kind], x, y, "E-LITE-CTRL-N", {"ZONE": zone})
    lx, ly = JM.LCP[1], JM.LCP[2]
    s.insert("PANEL", lx + 0.6, ly, "E-LITE-CTRL-N", {"TAG": ""}, scale=40)
    leader(s, (lx + 0.6, ly), (108.0, 66.0), "LCP-1 (E-401)")
    for b in range(4):
        box(s, 30 * b + 0.8, 0.8, 30 * b + 29.2, 59.2, "E-LITE-ZONE-N")
        label(s, f"ZONE G{b + 1}", 30 * b + 15, 56.0, 0.08, "MC", bold=True)
    box(s, 1.5, 1.5, 118.5, 18.5, "E-LITE-ZONE-N")
    label(s, "DAYLIGHT ZONE G-DL (SOUTH ROW)", 60, 17.0, 0.07, "MC")
    for x0, y0, x1, y1, z in [(120.8, 0.8, 139.2, 25.2, "Z6"), (140.8, 13.8, 159.2, 25.2, "Z7"),
                              (140.8, 0.8, 159.2, 12.2, "Z8")]:
        box(s, x0, y0, x1, y1, "E-LITE-ZONE-N")
    for k, (x, y) in enumerate([(60.0, 31.5), (30, 31.5), (90, 31.5)]):
        pass
    kn(s, 1, 22.5, 33.5)
    kn(s, 2, 3.0, 53.5)
    kn(s, 3, 128.0, 62.0)
    kn(s, 4, 112.0, 66.0)
    kn(s, 5, 60, 23.5)
    kn(s, 6, 138.8, 17.3)
    kn(s, 7, -3.5, 56.5)
    kn(s, 8, 126.0, 44.0)
    if stage == "90":
        s.rc_cloud(120.6, 0.6, 159.6, 25.6, 8, paper=False, label_at=(161.5, 21.5))
    s.ad_cloud(120.7, 32.3, 131.4, 39.8, 5, paper=False, label_at=(132.5, 40.6), arc=1.2)
    y = keynotes(s, [
        (1, "Type AE: type A high-bay on EP-1 through a UL 924 load control relay. It follows its zone "
            "normally and goes to full output when normal power to the zone fails (700.26). Six AE units "
            "light the garage egress aisles at 22 fc average and 6.9 fc minimum (E-603)."),
        (2, "Exit signs on EP-1-2, no batteries; directional arrows as shown."),
        (3, "Room 102: CE strips on EP-1 plus two battery units (EM) at the service disconnecting means "
            "and transfer switches (700.16), so the room stays lit if EP-1 itself fails."),
        (4, "LCP-1: networked lighting control panel and gateway. Time schedules, BMS interface (BACnet/IP; "
            "cabling by others, conduit by Contract E). Relay outputs for lot lighting contactor C-LOT."),
        (5, "Type A luminaires carry integral occupancy and daylight sensors (luminaire-level control); "
            "zone sensors shown are the zone leaders. South row is the daylight zone (overhead door glazing)."),
        (6, "Office zones: occupancy (crew, corridor, lockers) or vacancy (offices) sensing with daylight "
            "dimming in the sidelit zones (ECCCNYS C405.2)."),
        (7, "Exterior egress lights XL at both exit discharges on EP-1-2 (BCNYS 1008.3.2, exterior landings)."),
        (8, ("Room 103: one CE strip on EP-1 and one C strip on LP-1-11. Room 109: one CE strip on EP-1;"
             if JM.corrected(stage) else "Rooms 103 and 109: one CE strip each on EP-1;")
            + " electrical room 102 is a required emergency-lit room (BCNYS 1008.3.3)."),
    ], RX0, 23.3)
    lc = JM.lum_counts(stage)
    rows = [("TYPE", "DESCRIPTION", "QTY", "W")]
    for t in ("A", "AE", "B", "C", "CE", "D", "DE", "X", "EM", "XL"):
        if t in lc:
            rows.append((t, lc[t]["desc"].split(",")[0], str(lc[t]["n"]), str(lc[t]["w"])))
    s.ad_cloud(RX0 - 0.05, y + 0.08, RX0 + 4.8, y + 0.48, 5, label_at=(RX0 + 2.4, y - 0.12), arc=0.2)      # keynote 8
    ytab, rc = y - 0.35, [r[0] for r in rows].index("C")
    y = s.table(RX0, ytab, [0.45, 3.4, 0.45, 0.55], rows, rh=0.17, h=0.07, title="LUMINAIRE TAKE-OFF",
                aligns=["ML", "ML", "MC", "MC"])
    s.ad_cloud(RX0 - 0.03, ytab - 0.17 * (rc + 1) - 0.02, RX0 + 4.88, ytab - 0.17 * rc + 0.02, 5, arc=0.15,
               label_at=(RX0 + 4.15, ytab + 0.12))
    if stage == "90":
        s.rc_cloud(RX0 - 0.1, y - 0.05, RX0 + 4.95, y + 0.17 * 5, 8, label_at=(RX0 + 3.3, y - 0.25))
    notes(s, "GENERAL NOTES", [
        "1. Luminaire tags: type above, panel-circuit below. Emergency items are drawn heavier (EP-1).",
        "2. Garage luminaires mount at 18 ft AFF, above the 12 ft line of 511.7(B)(1)(b).",
        "3. Control zones, sequences and the lighting power check are on E-603.",
        "4. Lot lighting and canopy lighting are on ES-101 and E-502.",
    ], 7.4, 4.55, 18.0, wrap=150)
    return save(s, out)


# ======================================================================================
# E-102 Power plan
# ======================================================================================
REC_BLOCK = {"GFI": "REC-GFI", "DUP": "REC-DUP", "DED": "REC-DED", "CR": "REC-CR", "650": "REC-650", "WP": "REC-WP"}


def e102(out, stage, embed=False):
    M = MODEL(stage)
    s = base("E-102", "POWER PLAN", "E-102_Power_Plan", stage, embed,
             desc=["Receptacles, motors and equipment connections,", "standby loads on SP-1, exhaust fan interlocks.",
                   "Enlarged room 102 on E-401, bays on E-402."])
    fx = JM.fixed(stage)
    for kind, x, y, ckt, note, h in JM.jl_receptacles(stage):
        blk = REC_BLOCK.get(kind, "REC-DUP")
        if (note, x, y) == ("Corridor", 135, 26.5):
            # back to back with the crew counter GFI: drawn 2 ft along the wall, tag in the corridor
            tag_above(s.insert(blk, x - 2.0, y, "E-POWR-N", {"CKT": ckt}), s)
            continue
        # the two UPS-1 inputs drawn apart along the wall so the first one's tag clears the second
        dx = {"UPS-1 input A, NEMA L5-20R": -0.4, "UPS-1 input B, NEMA L5-20R": 1.9}.get(note, 0.0)
        r = s.insert(blk, x + dx, y, "E-POWR-N", {"CKT": ckt})
        if x == 139.5:                    # crew room side of the wall at 140 ft: tag stays in the room
            flip_tags(r)
        if (note, x, y) in (("Crew counter", 135, 25.5), ("Microwave", 137.5, 25.5)) or note.startswith("UPS-1 input B"):
            tag_above(r, s, below=True)   # three counter receptacles 2.5 ft apart: tags on the counter
        if ckt.startswith("PP-1") and h == 18:
            label(s, '18" AFF', x + 2.0, y + 3.2, 0.075, "ML", "E-ANNO-TEXT", True)
    for e in D.EQUIP:
        if e.tag.startswith("EV") or e.tag in ("WR-1",):
            continue
        if e.tag.startswith("UH-"):
            continue
        ckt = next((c.label for c in M["circuits"] if e.tag in c.desc.split()[0:2] or c.desc.startswith(e.tag)), "")
        r = s.insert("EQ-MOTOR" if e.kind == "M" else "EQ-CONN", e.x, e.y, "E-POWR-EQPM-N", {"TAG": e.tag, "CKT": ckt})
        if e.tag == "EF-2":               # the north-wall GFI sits just east of it
            flip_tags(r)
        if e.kind == "M":
            s.insert("DISC", e.x + 2.2, e.y - 1.4, "E-POWR-EQPM-N")
    for i, (x, y) in enumerate(JM.UH_XY):
        ckt = {0: "SP-1-22", 1: "SP-1-22", 2: "SP-1-24", 3: "SP-1-24", 4: "SP-1-26", 5: "SP-1-26"}[i]
        s.insert("EQ-MOTOR", x, y, "E-POWR-EQPM-N", {"TAG": f"UH-{i + 1}", "CKT": ckt})
    s.insert("REC-650", 110, 59.5, "E-POWR-N", {"CKT": "PP-1-13"})
    (ex, ey), eh = JM.euh_xy(stage)
    s.insert("EQ-CONN", ex, ey, "E-POWR-EQPM-N", {"TAG": "EUH-1", "CKT": "LP-1-23"})
    s.insert("EQ-CONN", *JM.CU1_INDOOR, "E-POWR-EQPM-N", {"TAG": "CU-1", "CKT": "SP-1-5"})
    for k, (x, y) in enumerate([(20, 42), (50, 42), (80, 42), (110, 42)]):
        s.insert("SENS-CO", x, y, "E-POWR-N", {"TAG": f"CO-{k + 1}", "CKT": ""})
    s.insert("CTRL", 3.0, 44.5, "E-POWR-N", {"TAG": "EFC-1", "CKT": "SP-1-8"})
    # panels in room 102 (tags led out of the room)
    for k, (tag, d) in enumerate(JM.EQUIP_ROOM.items()):
        x0, y0, x1, y1 = d["xy"]
        box(s, x0, y0, x1, y1, "E-POWR-EQPM-N")
    leader(s, (125.0, 47.5), (112.0, 70.0), "MSB, ATS-E, EP-1, ATS-S, SP-1,")
    label(s, "LP-1, PP-1, EVP-1, LCP-1: SEE E-401", 112.0 - 0.04 * s.ms / 12, 67.3, 0.07, "MR")   # under line 1
    # homeruns
    for x, y, ckt in [(30, 57.5, "PP-1-1,3"), (16.5, 1.8, "PP-1-5"), (12, 27, "PP-1-2"), (42, 27, "PP-1-8"),
                      (6.5, 52, "PP-1-14"), (108, 57.5, "PP-1-13"), (15, 5, "SP-1-9"), (45, 5, "SP-1-15"),
                      (75, 5, "SP-1-21"), (105, 5, "SP-1-27"), (42, 56.0, "SP-1-10"), (82, 56.0, "SP-1-16")]:
        s.insert("HOMERUN", x, y, "E-POWR-CIRC-N", {"CKT": ckt})
    for n, x, y in [(1, 9, 26), (2, 8.5, 57.5), (3, 106.5, 56.0), (4, 30, 6.5), (5, 22, 46), (6, 46, 57.5),
                    (7, 140, 49), (8, 118.5, 35.5), (9, 126.0, 38.5), (10, 30.0, 3.2), (11, 3.0, 41.5),
                    (12, 124.0, 64.0)]:
        kn(s, n, x, y)
    if stage == "90":
        for x in (30, 60):
            s.rc_cloud(x - 4.0, -1.5, x + 6.0, 5.5, 5, paper=False, label_at=(x + 7.0, 7.5))
        (ex0, ey0), _ = JM.euh_xy("60")
        s.rc_cloud(ex - 3, ey - 3, ex + 6, ey + 3, 4, paper=False, label_at=(ex - 5.5, ey + 1.0))
    y = keynotes(s, [
        (1, "Vehicle lifts L-1, L-2 (3 hp, 10.6 A): 20 A 3-pole, #12, lockable disconnect on the post "
            "above 18 in. (430.102(B))."),
        (2, "Air compressor AC-1 (10 hp, 30.8 A): 60 A 3-pole (195 %, 430.52), #6 Cu, disconnect in sight "
            "at 60 in. AFF. Motor junction box below 18 in.: seal at the boundary (E-402)."),
        (3, "Welding receptacle WR-1, NEMA 6-50R at 48 in.: 50 A 2-pole GFCI breaker (210.8(B), 630.11(A))."),
        (4, "Overhead door operators OHD-1 to OHD-4 on SP-1 (standby): 15 A 3-pole, disconnect at operator."),
        (5, "Unit heater blowers UH-1 to UH-6 (1/4 hp, 5.8 A) on SP-1, two per 20 A circuit (430.53(A)); "
            "toggle motor switch at each heater."),
        (6, "Exhaust fans EF-1, EF-2 (1 hp) on SP-1, started by controller EFC-1 from CO/NO2 sensors CO-1 to "
            "CO-4, the occupancy schedule and a manual override (E-402)."),
        (7, "RTU-1 (MCA 38 A, MOCP 50 A) from the MSB; disconnect at the unit (440.14). Duct smoke detector "
            "on FA-101."),
        (8, "EWH-1 water heater 4.5 kW on LP-1-26 (30 A, 422.13)."),
        (9, "Radio and IT room 109: UPS-1 inputs A and B on SP-1-1 and SP-1-3, NEMA L5-20R at 72 in.; "
            "CU-1 on SP-1-5 with disconnect at the unit."),
        (10, "Garage receptacles: GFCI (210.8(B), 511.12), 48 in. AFF, above the 18 in. zone of Table 511.3(C)."),
        (11, "EFC-1 exhaust fan controller near the garage exit; CO/NO2 sensors at 5 ft AFF."),
        (12, "EUH-1 electric unit heater, room 102, on LP-1-23 (3 kW)."),
    ], RX0, 23.3)
    notes(s, "GENERAL NOTES", [
        "1. Circuit tags: panel-circuit. Homerun arrows mark the circuit's home run; see E-602 for every circuit.",
        "2. Standby loads (SP-1) and emergency loads (EP-1) run in their own raceways, separate from normal "
        "wiring (700.10(B), 702 Part II).",
        "3. Motor circuits per Article 430; disconnects in sight of each motor and its controller.",
    ], 7.4, 4.55, 18.0, wrap=150)
    return save(s, out)


# ======================================================================================
# E-103 Grounding and bonding plan
# ======================================================================================
def e103(out, stage, embed=False):
    M = MODEL(stage)
    s = base("E-103", "GROUNDING AND\nBONDING PLAN", "E-103_Grounding_Bonding_Plan", stage, embed,
             desc=["Grounding electrode system, water meter jumper,", "generator grounding (3-pole transfer switches,",
                   "solid neutral) and fuel island bonding."])
    fx = JM.fixed(stage)
    G = JM.grounding(M)
    ms = (125.0, 46.5)
    s.insert("GNDBAR", 124.0, 46.9, "E-GRND-N", {"TAG": "MSB GND BUS"})
    s.insert("GNDBAR", 129.4, 49.0, "E-GRND-N", {"TAG": "IBT"})
    s.mpoly([ms, (125.0, 38.5), (124.6, 37.6)], "E-GRND-N")                       # to water pipe in 103
    s.insert("EQ-CONN", 124.5, 37.5, "E-GRND-N", {"TAG": "WATER METER (E)", "CKT": ""})
    s.mpoly([(123.6, 36.8), (123.6, 38.4), (125.4, 38.4), (125.4, 36.8)], "E-GRND-BOND-N")
    s.mpoly([(122.0, 46.6), (122.0, 61.5)], "E-GRND-N")                             # to rods
    s.mpoly([(121.5, 61.5), (130.5, 61.5)], "E-GRND-N")
    s.insert("GROD", 122.0, 61.5, "E-GRND-N", {"TAG": "GR-1"})
    s.insert("GROD", 130.5, 61.5, "E-GRND-N", {"TAG": "GR-2"})
    s.insert("TESTWELL", 122.0, 63.2, "E-GRND-N", {"TAG": ""})
    s.mpoly([(121.0, 46.6), (120.3, 46.6), (120.3, 46.0)], "E-GRND-N")             # building steel column
    s.insert("EQ-CONN", 120.0, 46.0, "E-GRND-N", {"TAG": "STEEL", "CKT": ""})
    # generator
    if stage != "30":
        pad = JM.GEN_PAD["90" if fx else "60"]
        gx, gy = (pad[0] + pad[2]) / 2, (pad[1] + pad[3]) / 2
        s.insert("GEN", gx, gy, "E-POWR-EQPM-N", {"TAG": "GEN-1", "CKT": ""})
        s.insert("GROD", pad[0] + 0.8, pad[1] - 1.5, "E-GRND-N", {"TAG": "GR-3"})
        s.mpoly([(pad[0] + 0.8, pad[1] - 1.5), (gx - 1.5, gy)], "E-GRND-N")
        s.mpoly([(pad[2], gy - 1.0), (121.0, gy - 1.0), (121.0, 60.3)], "E-GRND-BOND-N")
        if not fx:
            label(s, "N-G BONDING JUMPER AND GEC AT GEN-1", gx, gy + 7.0, 0.08, "MC", "E-ANNO-TEXT", True)
        if stage == "90":
            s.rc_cloud(pad[0] - 6, pad[1] - 5, pad[2] + 6, pad[3] + 10, 7, paper=False, label_at=(pad[2] + 7, pad[3] + 8))
        kn(s, 5, gx - 10, gy + 3.0)
    # EV pedestals and lot poles
    for tag, (x, y) in list(JM.PEDESTALS.items())[:4]:
        s.insert("EVSE", x, y, "E-POWR-EQPM-N", {"TAG": tag, "CKT": ""})
    for n, x, y in [(1, 117.5, 50.0), (2, 117.0, 37.0), (3, 135.0, 63.5), (4, 116.0, 46.5), (6, 150.5, -36.0),
                    (7, 131.5, 51.5), (8, 133.0, 39.5)]:
        kn(s, n, x, y)
    y = keynotes(s, [
        (1, f"Grounding electrode conductor from the MSB ground bus to the metal underground water pipe: "
            f"{G['gec']} Cu (Table 250.66, {G['total_kcmil']:.0f} kcmil service), connected within 5 ft of "
            "the pipe's entry (250.68(C)(1)). Replace the corroded GEC (E)."),
        (2, f"Bonding jumper around the water meter, {G['water_jumper']} Cu (250.53(D)(1), 250.68(B))."),
        (3, "Two ground rods GR-1, GR-2, 5/8 in. x 10 ft, 8 ft apart, #6 Cu GEC (250.53(A)(2), 250.66(A)); "
            "test well at GR-1."),
        (4, f"Building steel bonded to the MSB ground bus with {G['building_steel']} Cu (250.104(C)). The "
            "footing steel is not accessible and is not used (250.50 Exception)."),
        (5, "GEN-1 is not a separately derived system: 3-pole transfer switches and a solid neutral carry the "
            "neutral to the one bond at the service (250.24(A)(5)). No neutral-to-ground bond at GEN-1. Frame "
            f"bonded through the feeder EGCs (#{G['gen_egc_e']} and #{G['gen_egc_s']}, 250.122); auxiliary rod "
            "GR-3 with #6 Cu to the frame only (250.54)."),
        (6, "Fuel island: EGC in every raceway (514.8 Exception 2), bonding jumpers at seals and threaded "
            "fittings, dispensers, pumps, canopy steel and FIP-1 bonded (514.16, 501.30). Details on E-502."),
        (7, "Intersystem bonding termination at the MSB (250.94); telecom and the radio antenna ground "
            "block bond here (Article 810, field-verify the antenna)."),
        (8, "Room 109: telecom ground bar bonded to the IBT with #6 Cu."),
    ], RX0, 23.3)
    # riser of the grounding electrode system (paper)
    gx0, gy0 = 7.6, 4.6
    s.T("GROUNDING ELECTRODE SYSTEM (SCHEMATIC)", gx0, gy0, 0.11, "BL", True)
    s.R(gx0, gy0 - 0.9, gx0 + 2.0, gy0 - 0.3, "E-ANNO-DETL")
    s.T("MSB: N BUS - MBJ - G BUS", gx0 + 1.0, gy0 - 0.6, 0.08, "MC")
    for i, (lab, sz) in enumerate([("Water pipe", G["gec"]), ("Building steel", G["building_steel"]),
                                   ("Rods GR-1/GR-2", G["rod_gec"]), ("IBT", "6")]):
        xx = gx0 + 2.6 + i * 2.9
        s.L(gx0 + 2.0, gy0 - 0.6, xx, gy0 - 0.6, "E-GRND-N", lw=35)
        s.L(xx, gy0 - 0.6, xx, gy0 - 1.1, "E-GRND-N", lw=35)
        s.T(f"{lab}: {sz} Cu", xx + 0.08, gy0 - 0.95, 0.08, "ML")
    s.T(f"Main bonding jumper {G['mbj']} Cu (250.28, Table 250.102(C)(1)); only neutral-to-ground bond in the "
        "building.", gx0, gy0 - 1.45, 0.08, "ML", maxw=17.5)
    return save(s, out)


# ======================================================================================
# E-104 Phasing and temporary power plan
# ======================================================================================
OUTAGES = [
    ("O-1", "Service transfer", "National Grid de-energizes T-1, moves the secondary to the new lateral; new "
     "MSB energized; temporary 400 A feeder from the MSB back-feeds SWBD (E)", "Whole building",
     "Radio/IT (UPS-1 on SB-1); fuel island (PP-2 (E) via TS-1)", 3.5),
    ("O-2", "Lighting and office panels", "LP-1 (E) and LP-2 (E) circuits move to new LP-1; UPS-1 inputs move "
     "to SP-1 one at a time", "Office wing, garage lighting", "Not needed (UPS-1 rides on one input)", 4.0),
    ("O-3", "Garage power panel", "PP-1 (E) circuits move to PP-1 and SP-1 (doors, heater blowers, exhaust "
     "fans)", "Garage power", "Not needed", 4.0),
    ("O-4", "Fuel island and site", "PP-2 (E) and MP-1 (E): fuel island to FIP-1, lot lighting to LP-1, "
     "RTU-1 to the MSB, EWH-1 to LP-1; open and lock the temporary feeder; SWBD (E) removed on weekdays",
     "Fuel island, lot, RTU-1", "Fuel island off about 2 h (fleet fuels Friday)", 3.5),
]


def e104(out, stage, embed=False):
    s = base("E-104", "PHASING AND\nTEMPORARY POWER PLAN", "E-104_Phasing_Temporary_Power", stage, embed,
             vp=(0.6, 11.2, 17.6, 23.55), center=(92.0, 33.0),
             plan_title="TEMPORARY POWER FOR OUTAGE O-1", north=(1.3, 22.6),
             desc=["Phases, Saturday outage windows, temporary", "generator TG-1 and the cutover sequence.",
                   "Method of procedure in construction/."])
    fx = JM.fixed(stage)
    T = "E-POWR-TEMP"
    if fx:
        tg = (142.0, 70.0)
        box(s, tg[0] - 5, tg[1] - 2.5, tg[0] + 5, tg[1] + 2.5, T)
        label(s, "TG-1 25 kW TOWABLE", tg[0], tg[1] + 4.5, 0.08, "MC", T, True)
        s.mpoly([(tg[0] - 5, tg[1]), (131.2, 70.0), (131.2, 60.3)], T)
        s.insert("CAMLOK", 129.8, 58.6, T, {"TAG": "TS-1", "CKT": ""})
        s.mpoly([(131.2, 59.0), (130.3, 58.6)], T)
        s.mpoly([(131.2, 59.5), (131.2, 47.0), (126.0, 47.0), (126.0, 44.2)], T)
        s.insert("CAMLOK", 126.0, 43.2, T, {"TAG": "SB-1", "CKT": ""})
        kn(s, 1, tg[0] + 8, tg[1])
        kn(s, 2, 127.0, 62.0)
        kn(s, 3, 117.5, 43.0)
        s.rc_cloud(116.0, 38.0, 150.0, 76.0, 10, paper=False, label_at=(151.0, 76.0))
    else:
        label(s, "SWITCHBOARD REPLACED IN ONE 4-HOUR SATURDAY OUTAGE", 90, 70, 0.1, "MC", "E-ANNO-TEXT", True)
    # phase key plans (paper)
    k = 1.0 / 40                        # paper inches per foot
    phases = [("PHASE 1", "Oct-Dec 2027: site work, generator, new MSB and panels set in room 102; facility in use",
               []),
              ("PHASE 2", "Jan-Mar 2028: bays 1-2 closed for lighting and power work; bays 3-4 and office in use",
               [(0, 0, 60, 60)]),
              ("PHASE 3", "Mar-May 2028: bays 3-4 closed; bays 1-2 and office in use; new fire alarm accepted",
               [(60, 0, 120, 60)]),
              ("PHASE 4", "May-Jul 2028: office wing room by room after hours; SWBD (E) removed; closeout",
               [(120, 0, 140, 26), (140, 0, 160, 26)])]
    px0, py = 17.95, 23.3
    s.T("CONSTRUCTION PHASES (KEY PLANS, 1\" = 40')", px0, py, 0.11, "BL", True)
    py -= 0.35
    for name, desc, work in phases:
        s.R(px0, py - 60 * k, px0 + 160 * k, py, "E-ANNO-PHAS")
        s.L(px0 + 120 * k, py, px0 + 120 * k, py - 60 * k, "E-ANNO-PHAS")
        for x0, y0, x1, y1 in work:
            pts = [(px0 + x0 * k, py - 60 * k + y0 * k), (px0 + x1 * k, py - 60 * k + y0 * k),
                   (px0 + x1 * k, py - 60 * k + y1 * k), (px0 + x0 * k, py - 60 * k + y1 * k)]
            s.hatch(pts, "E-ANNO-PHAS", "ANSI31", 0.4)
        s.T(name, px0 + 160 * k + 0.15, py - 0.12, 0.1, "ML", True)
        import textwrap
        for i, ln in enumerate(textwrap.wrap(desc, 44)):
            s.T(ln, px0 + 160 * k + 0.15, py - 0.32 - i * 0.16, 0.08, "ML", maxw=8.6 - 160 * k)
        py -= 60 * k + 0.45
    s.T("Hatched: work area, closed to the owner. Unhatched: in use.", px0, py + 0.15, 0.08, "ML")
    # outage table
    rows = [("OUTAGE", "WORK", "WHAT IS SWITCHED", "OFF", "TEMPORARY POWER", "HOURS")]
    if fx:
        for o in OUTAGES:
            rows.append((o[0], o[1], o[2], o[3], o[4], f"{o[5]:.1f}"))
    else:
        rows.append(("O-1", "Switchboard replacement", "Remove SWBD (E), set and connect the new MSB and all panels",
                     "Whole building", "None shown", "4.0"))
    yb = s.table(0.8, 9.5, [0.7, 1.7, 6.6, 1.6, 3.8, 0.6], rows, rh=0.3 if fx else 0.3, h=0.08,
                 title="SATURDAY OUTAGES (6 A.M. TO 2 P.M., 4 HOURS MAXIMUM, 10 BUSINESS DAYS' NOTICE)",
                 aligns=["MC", "ML", "ML", "ML", "ML", "MC"])
    if stage == "90":
        s.rc_cloud(0.65, yb - 0.12, 15.95, 9.8, 10, label_at=(16.05, 9.7))
    y = keynotes(s, [
        (1, "TG-1: rented 25 kW, 208Y/120 V towable generator with cam-lok outputs, parked on the north "
            "drive for O-1 only. Carries UPS-1 (3.6 kVA) and the fuel island (5.9 kVA running, 9.5 kVA "
            "pump start)."),
        (2, "TS-1: temporary 100 A double-throw switch with a cam-lok inlet, installed ahead of PP-2 (E) "
            "during a short fuel-island outage in phase 1; switched to TG-1 for O-1."),
        (3, "SB-1: temporary GFCI distribution box in room 109 with two NEMA L5-20R; UPS-1 input cords "
            "plug into it for O-1. The UPS never loses its battery-backed output."),
    ] if fx else [], 17.95, py - 0.3, w=12.8, wrap=170) if fx else py - 0.3
    notes(s, "OUTAGE RULES (OWNER'S REQUIREMENTS)", [
        "1. Outages only on Saturdays between 6 a.m. and 2 p.m., 4 hours maximum, each with 10 business days' "
        "written notice to the owner; National Grid scheduling for O-1.",
        "2. One service at all times: the new MSB and SWBD (E) are never both fed from T-1 (230.2).",
        "3. Each outage follows the method of procedure: notices, lockout points, temporary power, steps, "
        "tests and the back-out plan (construction/).",
        "4. Fire alarm impairment: notify the fire department and keep a fire watch (FCNYS 901.7).",
    ], 17.95, y - 0.2, 12.8, wrap=170)
    return save(s, out)


# ======================================================================================
# E-401 Enlarged electrical room plan and elevations
# ======================================================================================
def e401(out, stage, embed=False):
    s = base("E-401", "ENLARGED ELECTRICAL\nROOM PLAN AND ELEVATIONS", "E-401_Electrical_Room", stage, embed,
             vp=(0.6, 11.0, 5.6, 23.55), center=(126.0, 46.3), scale=48.0, scale_label='1/4" = 1\'-0"',
             plan_title="ROOMS 102, 109, 103", north=(5.1, 22.9),
             desc=["Switchboard, transfer switches, panels and the", "110.26 working space in plan and elevation.",
                   "Handles at most 6 ft 7 in. AFF (240.24(A))."])
    fx = JM.fixed(stage)
    for tag, d in JM.EQUIP_ROOM.items():
        x0, y0, x1, y1 = d["xy"]
        box(s, x0, y0, x1, y1, "E-POWR-EQPM-N")
        s.hatch([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "E-POWR-EQPM-N", "ANSI31", 4.0) if False else None
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if d["wall"] == "S":
            label(s, tag, cx, cy, 0.08, "MC", bold=True)
        elif d["wall"] == "E":
            label(s, tag, x0 - 0.25, cy, 0.07, "MR", bold=True)
        else:
            label(s, tag, x1 + 0.25, cy, 0.07, "ML", bold=True)
    # working spaces (110.26(A)): 3 ft deep at 120 V to ground, width of equipment or 30 in.
    ws = []
    for tag, d in JM.EQUIP_ROOM.items():
        x0, y0, x1, y1 = d["xy"]
        if d["wall"] == "S":
            ws.append((x0, y1, x1, y1 + 3.0))
        elif d["wall"] == "E":
            ws.append((x0 - 3.0, y0, x0, max(y1, y0 + 2.5)))
        else:
            ws.append((x1, y0, x1 + 3.0, max(y1, y0 + 2.5)))
    for x0, y0, x1, y1 in ws:
        box(s, x0, y0, x1, y1, "E-POWR-CLRN-N")
    msb = JM.EQUIP_ROOM["MSB"]["xy"]
    s.mdim((msb[0], msb[3]), (msb[0], msb[3] + 3.0), 0.9, "3'-0\"", h=0.06)
    s.mdim((msb[0], msb[3] + 3.0), (msb[2], msb[3] + 3.0), 0.6, "7'-6\" (MSB WIDTH)", h=0.06)
    label(s, "WORKING SPACE", (msb[0] + msb[2]) / 2, msb[3] + 1.5, 0.06, "MC")
    # existing equipment until O-4
    for tag in ("SWBD (E)", "PP-2 (E)"):
        x0, y0, x1, y1 = JM.EXISTING_ROOM[tag]["xy"]
        box(s, x0, y0, x1, y1, "E-POWR-D")
        label(s, tag, (x0 + x1) / 2, y0 - 0.5, 0.06, "MC")
    (ex, ey), eh = JM.euh_xy(stage)
    box(s, ex - 0.9, ey - 0.6, ex + 0.9, ey + 0.6, "E-POWR-EQPM-N")
    label(s, f"EUH-1, BOTTOM {ft_in(eh)} AFF", ex, ey - 1.0, 0.06, "MC")
    if not fx:
        label(s, "DOOR SWINGS IN", 121.3, 51.2, 0.06, "ML")
    else:
        label(s, "DOOR OUT, PANIC HARDWARE", 116.8, 46.9, 0.06, "MR")
        s.rc_cloud(116.5, 45.5, 128.5, 51.0, 4, paper=False, label_at=(119.0, 44.8))
    # rack and radio room
    label(s, "UPS-1 / RACK", 122.3, 44.3, 0.055, "MC")
    # elevations (paper, 1/2 in. = 1 ft-0 in.)
    k = 0.5
    def elev(x0, y0, wall_len, items, title, num, extra=None):
        s.L(x0, y0, x0 + wall_len * k, y0, "E-ANNO-DETL", lw=50)
        s.L(x0, y0 + 9 * k, x0 + wall_len * k, y0 + 9 * k, "E-ANNO-DETL", lt="DASHED")
        s.T("CEILING 9'-0\"", x0 + wall_len * k + 0.1, y0 + 9 * k, 0.07, "ML")
        for tag, a, b, h_in, bottom_in in items:
            s.R(x0 + a * k, y0 + bottom_in / 12 * k, x0 + b * k, y0 + (bottom_in + h_in) / 12 * k, "E-POWR-EQPM-N",
                lw=35)
            s.T(tag, x0 + (a + b) / 2 * k, y0 + (bottom_in + h_in / 2) / 12 * k, 0.08, "MC", True, maxw=(b - a) * k)
        if extra:
            extra(x0, y0)
        frame(s, x0 - 0.3, y0 - 0.95, x0 + wall_len * k + 1.6, y0 + 9 * k + 0.4, num, title, '1/2" = 1\'-0"')
    # south wall: x along the wall from west (120.21) to east (131.79)
    def south_extra(x0, y0):
        a, b = msb[0] - 120.21, msb[2] - 120.21
        s.R(x0 + a * k, y0, x0 + b * k, y0 + 90 / 12 * k, "E-POWR-CLRN-N", lt="DASHED2")
        s.T("WORKING SPACE HEIGHT 7'-6\" = MSB HEIGHT (110.26(A)(3))", x0 + 0.1, y0 + 8.3 * k, 0.07, "ML")
        s.L(x0 + b * k + 0.15, y0, x0 + b * k + 0.15, y0 + 79 / 12 * k, "E-ANNO-DETL")
        s.T("6'-7\" MAX HANDLE", x0 + b * k + 0.2, y0 + 79 / 12 * k, 0.07, "ML")
        if not fx:
            (ex, ey), eh = JM.euh_xy(stage)
            xa = (ex - 120.21) * k
            s.R(x0 + xa - 0.45, y0 + eh * k, x0 + xa + 0.45, y0 + (eh + 1.2) * k, "E-POWR-EQPM-N")
            s.T("EUH-1 (60%): 6'-0\" AFF IN WORKING SPACE", x0 + xa - 0.45, y0 + (eh + 1.75) * k, 0.07, "ML")
    elev(6.3, 18.3, 11.58, [("MSB: UTILITY CT  |  800 A MAIN  |  DISTRIBUTION", msb[0] - 120.21, msb[2] - 120.21, 90, 0)],
         "SOUTH WALL ELEVATION (MSB)", 2, south_extra)
    east = [(t, d["xy"][1] - 46.21, d["xy"][3] - 46.21, d["h_in"], 78 - d["h_in"] if t != "ATS-S" else 18)
            for t, d in JM.EQUIP_ROOM.items() if d["wall"] == "E"]
    elev(6.3, 12.2, 13.46, east, "EAST WALL ELEVATION", 3)
    west = [(t, d["xy"][1] - 46.21, d["xy"][3] - 46.21, d["h_in"], 78 - d["h_in"] if t != "ATS-E" else 24)
            for t, d in JM.EQUIP_ROOM.items() if d["wall"] == "W"]
    def west_extra(x0, y0):
        s.R(x0 + (47.5 - 46.21) * k, y0, x0 + (50.5 - 46.21) * k, y0 + 7 * k, "A-DOOR")
        s.T("DOOR 102", x0 + (49.0 - 46.21) * k, y0 + 3.5 * k, 0.07, "MC")
    elev(14.2, 18.3, 13.46, west, "WEST WALL ELEVATION", 4, west_extra)
    if stage == "90":
        s.rc_cloud(6.0, 17.2, 13.6, 23.2, 4, label_at=(13.0, 23.35))
    rows = [("EQUIPMENT", "DEPTH", "WIDTH", "HEIGHT", "BASIS")]
    for tag, d in JM.EQUIP_ROOM.items():
        x0, y0, x1, y1 = d["xy"]
        wid = (x1 - x0) if d["wall"] == "S" else (y1 - y0)
        rows.append((tag, "3'-0\"", ft_in(max(wid, 2.5)), ft_in(max(6.5, d["h_in"] / 12)),
                     "110.26(A)(1)-(3), 120 V to ground"))
    y = s.table(RX0, 23.3, [0.8, 0.7, 0.7, 0.7, 2.05], rows, rh=0.19, h=0.072, title="WORKING SPACE (110.26(A))",
                aligns=["ML", "MC", "MC", "MC", "ML"])
    notes(s, "NOTES", [
        "1. Working space is dimensioned clear of every other item: no equipment, heater or door swing inside it.",
        "2. Door 102 opens outward with listed panic hardware: equipment rated 800 A is within 25 ft of it "
        "(110.26(C)(3)). Door rehung by Contract G (E-002).",
        "3. Dedicated electrical space above each panel and the MSB to the structural ceiling: no ducts, "
        "piping or heaters (110.26(E)(1)).",
        "4. Panel tops at 6 ft 6 in.; the highest handle stays at or below 6 ft 7 in. (240.24(A), 404.8(A)).",
        "5. SWBD (E) and PP-2 (E) stay in place until outage O-4; their working space stays clear.",
        "6. Emergency (EP-1, ATS-E) wiring in its own raceways; standby (SP-1, ATS-S) likewise (700.10(B)).",
    ], RX0, y - 0.3, RW, wrap=92)
    return save(s, out)


# ======================================================================================
# E-402 Enlarged repair bay plan
# ======================================================================================
def e402(out, stage, embed=False):
    s = base("E-402", "ENLARGED REPAIR\nBAY PLAN", "E-402_Repair_Bay", stage, embed,
             vp=(0.6, 5.6, 16.6, 23.55), center=(31.0, 30.0), scale=48.0, scale_label='1/4" = 1\'-0"',
             plan_title="BAYS 1 AND 2 (BAYS 3 AND 4 SIMILAR)", north=(1.3, 22.8),
             desc=["Article 511 boundaries, receptacle heights,", "seal locations and exhaust fan controls."])
    fx = JM.fixed(stage)
    for kind, x, y, ckt, note, h in JM.jl_receptacles(stage):
        if x > 62 or y < -1:
            continue
        s.insert(REC_BLOCK.get(kind, "REC-DUP"), x, y, "E-POWR-N", {"CKT": ckt})
        if ckt.startswith("PP-1") and kind != "CR":
            s.mtext(f'{h}" AFF', x + (1.2 if x > 1 else 1.2), y + (1.6 if y < 30 else -1.6), 0.07, "E-ANNO-TEXT",
                    "ML", bold=h == 18)
    for e in D.EQUIP:
        if e.x <= 62 and e.y <= 62 and e.kind == "M" and not e.tag.startswith("UH") and e.tag != "EF-1":
            s.insert("EQ-MOTOR", e.x, e.y, "E-POWR-EQPM-N", {"TAG": e.tag, "CKT": ""})
    s.insert("SEAL", 5.5, 53.2, "E-POWR-SEAL-N", {"TAG": "SEAL AT 18 IN."})
    s.insert("CTRL", 3.0, 44.5, "E-POWR-N", {"TAG": "EFC-1", "CKT": "SP-1-8"})
    for k, (x, y) in enumerate([(20, 42), (50, 42)]):
        s.insert("SENS-CO", x, y, "E-POWR-N", {"TAG": f"CO-{k + 1}", "CKT": ""})
    s.insert("EQ-MOTOR", 40, 59.6, "E-POWR-EQPM-N", {"TAG": "EF-1", "CKT": "SP-1-10"})
    box(s, 0.6, 0.6, 61.0, 59.4, "E-POWR-HAZD-N")
    label(s, "CLASS I, DIV 2 FROM THE FLOOR TO 18 IN. OVER THE WHOLE GARAGE FLOOR (TABLE 511.3(C));", 31, 34.5,
          0.08, "MC", bold=True)
    label(s, "NO CREDIT TAKEN FOR VENTILATION", 31, 33.2, 0.08, "MC", bold=True)
    if stage == "90":
        for x in (30, 60):
            s.rc_cloud(x - 3.0, -0.8, x + 4.5, 3.0, 5, paper=False, label_at=(x + 2.0, 4.3))
    # section through the bay (paper)
    x0, y0 = 17.2, 13.0
    k = 1.0 / 4 / 12 * 12 / 4          # 1/16 in. per inch -> 3/16 in. = 1 ft
    sc = 3 / 16                         # paper inches per foot
    s.L(x0, y0, x0 + 12.5, y0, "E-ANNO-DETL", lw=50)
    s.L(x0, y0 + 1.5 * sc, x0 + 12.5, y0 + 1.5 * sc, "E-POWR-HAZD-N", lw=35)
    s.T("18 IN.: TOP OF CLASS I, DIV 2 (TABLE 511.3(C))", x0 + 6.5, y0 + 1.5 * sc + 0.1, 0.07, "ML")
    s.L(x0, y0 + 12 * sc, x0 + 12.5, y0 + 12 * sc, "E-ANNO-DETL", lt="DASHED")
    s.T("12 FT: SPARK-PRODUCING EQUIPMENT BELOW IS TOTALLY ENCLOSED (511.7(B)(1)(a))", x0 + 0.1, y0 + 12 * sc + 0.1,
        0.07, "ML")
    s.L(x0, y0 + 20 * sc, x0 + 12.5, y0 + 20 * sc, "E-ANNO-DETL")
    s.T("ROOF DECK 20 FT", x0 + 0.1, y0 + 20 * sc + 0.1, 0.07, "ML")
    s.C(x0 + 2.0, y0 + 18 * sc, 0.12, "E-LITE-N")
    s.T("TYPE A AT 18 FT (511.7(B)(1)(b))", x0 + 2.2, y0 + 18 * sc, 0.07, "ML")
    s.R(x0 + 4.0, y0 + 4 * sc - 0.06, x0 + 4.2, y0 + 4 * sc + 0.06, "E-POWR-N")
    s.T('GFCI RECEPTACLE 48" AFF', x0 + 4.3, y0 + 4 * sc, 0.07, "ML")
    s.R(x0 + 8.0, y0 + 0.5 * sc, x0 + 9.2, y0 + 3.5 * sc, "E-POWR-EQPM-N")
    s.T("AC-1 MOTOR BOX 12 IN.", x0 + 8.0, y0 + 3.5 * sc + 0.12, 0.07, "ML")
    s.L(x0 + 9.6, y0 + 1.0 * sc, x0 + 9.6, y0 + 10 * sc, "E-POWR-N", lw=35)
    s.R(x0 + 9.5, y0 + 1.5 * sc + 0.05, x0 + 9.7, y0 + 1.5 * sc + 0.3, "E-POWR-SEAL-N", fill=6)
    s.T("EYS SEAL WITHIN 10 FT OF THE BOUNDARY (511.9, 501.15(B)(2))", x0 + 9.8, y0 + 1.5 * sc + 0.2, 0.07, "ML")
    frame(s, x0 - 0.2, y0 - 0.95, x0 + 12.9, y0 + 20 * sc + 0.6, 2, "SECTION THROUGH BAY 1", '3/16" = 1\'-0"')
    # exhaust fan control diagram
    cy = 9.6
    s.T("EXHAUST FAN CONTROL (EFC-1)", 17.2, cy, 0.11, "BL", True)
    items = [("CO-1..CO-4 CO/NO2 SENSORS", 17.3, cy - 0.5), ("LCP-1 OCCUPANCY SCHEDULE", 17.3, cy - 0.85),
             ("MANUAL OVERRIDE (HOA AT EFC-1)", 17.3, cy - 1.2), ("EF AIRFLOW SWITCHES", 17.3, cy - 1.55)]
    for t, x, yy in items:
        s.T(t, x, yy, 0.075, "ML")
        s.L(x + 2.9, yy, 21.0, yy, "E-ANNO-DETL")
    s.R(21.0, cy - 1.75, 22.6, cy - 0.3, "E-ANNO-DETL", lw=35)
    s.T("EFC-1", 21.8, cy - 1.0, 0.1, "MC", True)
    for t, yy in [("EF-1 STARTER (SP-1-10)", cy - 0.6), ("EF-2 STARTER (SP-1-16)", cy - 1.0),
                  ("ALARM TO BMS (CONDUIT ONLY)", cy - 1.4)]:
        s.L(22.6, yy, 23.4, yy, "E-ANNO-DETL")
        s.T(t, 23.5, yy, 0.075, "ML")
    notes(s, "SEQUENCE", [
        "1. Fans run whenever the occupancy schedule is on, and at any time CO exceeds 35 ppm or NO2 3 ppm "
        "at any sensor; they stop 15 minutes after all readings clear and the schedule is off.",
        "2. A fan that runs without airflow for 60 s raises an alarm to the BMS.",
        "3. HOA switch at EFC-1 overrides to run; the fans are on standby power (SP-1).",
    ], 17.2, cy - 2.1, 13.4, wrap=170)
    notes(s, "NOTES", [
        "1. All receptacles, switches and boxes sit above 18 in. AFF; the only conduit entering the classified "
        "zone is the AC-1 motor feed, sealed at the boundary.",
        "2. GFCI protection on every 125-250 V receptacle in the bays (210.8(B)(8), 511.12).",
        "3. No pits in this garage. Lighter-than-air fuel vehicles are not repaired here (owner), so the "
        "ceiling zone of Table 511.3(D) does not apply.",
        "4. Bays 3 and 4 mirror bays 1 and 2 (E-102).",
    ], 17.2, 5.6 if False else 4.55, 13.4, wrap=170) if False else None
    notes(s, "NOTES", [
        "1. All receptacles, switches and boxes sit above 18 in. AFF; the only conduit entering the classified "
        "zone is the AC-1 motor feed, sealed at the boundary.",
        "2. GFCI protection on every 125-250 V receptacle in the bays (210.8(B)(8), 511.12).",
        "3. No pits. Vehicles on lighter-than-air fuels are not repaired here (owner), so no ceiling zone.",
    ], 17.2, 23.3, 13.4, wrap=170)
    return save(s, out)


# ======================================================================================
# FA-101 Fire alarm plan and riser
# ======================================================================================
FA = dict(
    facp=(156.5, 31.4),
    pulls=[(0.6, 48.5), (119.4, 31.5), (159.4, 25.0)],
    heat=[(x, y) for y in (15, 45) for x in (15, 45, 75, 105)],
    smoke=[(155.0, 29.0), (126.0, 52.5), (126.0, 43.0)],
    hs=[(0.6, 30.0), (30.0, 59.4), (90.0, 59.4), (119.4, 45.0), (119.4, 15.0), (60.0, 0.6), (140.0, 31.6)],
    st=[(139.4, 13.0), (159.4, 20.0), (159.4, 6.0), (139.0, 59.4), (153.0, 59.4), (131.4, 56.0)],
    dd=(140.0, 45.0),
    mm=[("MM-1", "GEN-1 RUNNING", 120.8, 58.0), ("MM-2", "GEN-1 TROUBLE", 120.8, 57.0),
        ("MM-3", "ATS-E ON EMERGENCY", 120.8, 52.0), ("MM-4", "ATS-S ON EMERGENCY", 131.0, 50.0)],
    cm=[("CM-1", "RTU-1 SHUTDOWN", 140.0, 43.2)],
)


def fa101(out, stage, embed=False):
    s = base("FA-101", "FIRE ALARM\nPLAN AND RISER", "FA-101_Fire_Alarm", stage, embed,
             vp=(0.6, 9.2, 25.6, 23.55), center=(80.0, 30.0),
             desc=["Addressable fire alarm, notification with strobes,", "generator and transfer switch supervision."])
    s.insert("FA-FACP", *FA["facp"], "E-FIRE-N", {"TAG": "FACP-1"})
    for x, y in FA["pulls"]:
        s.insert("FA-PS", x, y, "E-FIRE-N", {"TAG": "", "CKT": ""})
    for i, (x, y) in enumerate(FA["heat"]):
        s.insert("FA-HD", x, y, "E-FIRE-N", {"TAG": f"HD-{i + 1}", "CKT": ""})
    for x, y in FA["smoke"]:
        s.insert("FA-SD", x, y, "E-FIRE-N", {"TAG": "", "CKT": ""})
    for x, y in FA["hs"]:
        s.insert("FA-HS", x, y, "E-FIRE-N", {"TAG": "110cd" if x < 121 else "15cd", "CKT": ""})
    for x, y in FA["st"]:
        s.insert("FA-ST", x, y, "E-FIRE-N", {"TAG": "15cd", "CKT": ""})
    s.insert("FA-DD", *FA["dd"], "E-FIRE-N", {"TAG": "DD-1", "CKT": "RTU-1"})
    for tag, d, x, y in FA["mm"]:
        s.insert("FA-MM", x, y, "E-FIRE-N", {"TAG": tag, "CKT": ""})
    for tag, d, x, y in FA["cm"]:
        s.insert("FA-CM", x, y, "E-FIRE-N", {"TAG": tag, "CKT": ""})
    # heat detector spacing dimension
    s.mdim((15, 15), (45, 15), -4.0, "30'-0\" (32 FT MAX AT 20 FT CEILING)")
    for n, x, y in [(1, 160.5, 35.0), (2, 30, 20.5), (3, 133.5, 54.0), (4, 3.0, 26.5), (5, 140, 41.5),
                    (6, 116.0, 56.5)]:
        kn(s, n, x, y)
    # riser (paper)
    rx, ry = 0.9, 7.75
    s.T("FIRE ALARM RISER", rx, ry, 0.12, "BL", True)
    s.R(rx, ry - 1.6, rx + 1.6, ry - 0.5, "E-FIRE-N", lw=50)
    s.T("FACP-1", rx + 0.8, ry - 0.85, 0.1, "MC", True)
    s.T("ADDRESSABLE", rx + 0.8, ry - 1.1, 0.07, "MC")
    s.T("EP-1-4 (RED, LOCKED)", rx + 0.8, ry - 1.35, 0.07, "MC")
    s.L(rx + 1.6, ry - 0.8, rx + 23.5, ry - 0.8, "E-FIRE-N", lw=35)
    s.T("SLC, CLASS B", rx + 1.7, ry - 0.68, 0.07, "ML")
    groups = [("Pull stations", 3), ("Heat detectors, garage", 8), ("Smoke detectors (FACP, 102, 109)", 3),
              ("Duct detector DD-1, RTU-1", 1), ("Monitor modules: GEN-1, ATS-E, ATS-S", 4),
              ("Control module CM-1, RTU-1 shutdown", 1)]
    for i, (g, n) in enumerate(groups):
        xx = rx + 2.4 + i * 3.6
        s.L(xx, ry - 0.8, xx, ry - 1.2, "E-FIRE-N")
        s.R(xx - 0.15, ry - 1.5, xx + 0.15, ry - 1.2, "E-FIRE-N")
        s.T(str(n), xx, ry - 1.35, 0.08, "MC", True)
        s.T(g, xx + 0.22, ry - 1.35, 0.07, "ML", maxw=3.2)
    s.L(rx + 1.6, ry - 1.3, rx + 1.9, ry - 1.3, "E-FIRE-N")
    s.L(rx + 1.9, ry - 1.3, rx + 1.9, ry - 2.3, "E-FIRE-N", lw=35)
    s.L(rx + 1.9, ry - 2.3, rx + 23.5, ry - 2.3, "E-FIRE-CIRC-N", lw=35)
    s.T("NAC-1, NAC-2 (SYNCHRONIZED)", rx + 2.0, ry - 2.18, 0.07, "ML")
    for i, (g, n) in enumerate([("Horn-strobes 110 cd, garage", 6), ("Horn-strobe 15 cd, corridor", 1),
                                ("Strobes 15 cd, offices, lockers, room 102", 6)]):
        xx = rx + 4.4 + i * 6.0
        s.L(xx, ry - 2.3, xx, ry - 2.7, "E-FIRE-CIRC-N")
        s.R(xx - 0.15, ry - 3.0, xx + 0.15, ry - 2.7, "E-FIRE-N")
        s.T(str(n), xx, ry - 2.85, 0.08, "MC", True)
        s.T(g, xx + 0.22, ry - 2.85, 0.07, "ML", maxw=5.4)
    s.T("Communicator to the central station (cellular plus one line); monitoring contract by the owner.", rx,
        ry - 3.45, 0.08, "ML")
    y = keynotes(s, [
        (1, "FACP-1, addressable, at the main entry for fire department access, on EP-1-4: dedicated "
            "circuit, red, locked and labeled FIRE ALARM CIRCUIT (760.41(B)); 24 h standby plus 5 min "
            "alarm on batteries (NFPA 72 10.6.7)."),
        (2, "Heat detectors (fixed 135 F / rate of rise) in the garage, where vehicle exhaust rules out smoke "
            "detection: 50 ft listed spacing x 0.64 for the 20 ft ceiling = 32 ft (NFPA 72 Table 17.6.3.5.1)."),
        (3, "Smoke detector at the FACP location (NFPA 72 10.4.4) and in rooms 102 and 109 (owner)."),
        (4, "Notification: horn-strobes and strobes in the altered areas (NFPA 72 Chapter 18), synchronized."),
        (5, "DD-1 on RTU-1 return (over 2,000 cfm, Mechanical Code of NYS 606.2.1); CM-1 shuts RTU-1 down; "
            "remote test station at the crew room door."),
        (6, "Monitor modules MM-1 to MM-4: GEN-1 running and trouble, ATS-E and ATS-S on emergency, as "
            "supervisory signals at FACP-1."),
    ], RX0, 23.3)
    notes(s, "NOTES", [
        "1. Fire alarm design is in Contract E; the contractor's NICET Level III technician prepares shop "
        "drawings and battery and voltage drop calculations for approval.",
        "2. Keep the existing system in service until the new one passes its acceptance test (NFPA 72 14.4).",
    ], RX0, y - 0.2, RW, wrap=92)
    return save(s, out)


PLAN_BUILDERS = {"ES-101": es101, "ED-101": ed101, "E-101": e101, "E-102": e102, "E-103": e103, "E-104": e104,
                 "E-401": e401, "E-402": e402, "FA-101": fa101}
