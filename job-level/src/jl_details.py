"""Detail sheets of the job-level set: E-501 electrical details, E-502 fuel island and site details.

Details are drawn in paper space at the scale named in each frame (k = paper inches per real inch)."""
from jl_cad import JLSheet, frame, wnotes, wtable
import jl_model as JM
from jl_plans import MODEL

DL = "E-ANNO-DETL"


def hatch_rect(s, x0, y0, x1, y1, pattern="AR-CONC", scale=0.02, layer=DL):
    s.hatch([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, pattern, scale)


def grade(s, x0, x1, y, n=None):
    s.L(x0, y, x1, y, DL, lw=35)
    n = n or int((x1 - x0) / 0.35)
    for i in range(n):
        xa = x0 + i * (x1 - x0) / n
        s.L(xa, y, xa + 0.12, y - 0.12, DL)


def callout(s, p, q, text, h=0.08, w=None):
    """Leader from p (arrow end) to q, text beside q."""
    s.L(p[0], p[1], q[0], q[1], DL)
    s.C(p[0], p[1], 0.025, DL)
    right = q[0] >= p[0]
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        s.T(ln, q[0] + (0.06 if right else -0.06), q[1] - i * h * 1.6 + (len(lines) - 1) * h * 0.8, h,
            "ML" if right else "MR", maxw=w)


def dim_v(s, x, y0, y1, text, side=1, h=0.08):
    s.L(x, y0, x, y1, DL)
    for y in (y0, y1):
        s.L(x - 0.06, y - 0.06, x + 0.06, y + 0.06, DL)
    s.T(text, x + 0.08 * side, (y0 + y1) / 2, h, "ML" if side > 0 else "MR")


def dim_h(s, y, x0, x1, text, h=0.08, above=True):
    s.L(x0, y, x1, y, DL)
    for x in (x0, x1):
        s.L(x - 0.06, y - 0.06, x + 0.06, y + 0.06, DL)
    s.T(text, (x0 + x1) / 2, y + (0.1 if above else -0.1), h, "MC")


def conduit_v(s, x, y0, y1, d=0.06, layer="E-POWR-N"):
    s.L(x - d / 2, y0, x - d / 2, y1, layer)
    s.L(x + d / 2, y0, x + d / 2, y1, layer)


# ==========================================================================================
# E-501
# ==========================================================================================
def e501(out, stage):
    M = MODEL(stage)
    fx = JM.fixed(stage)
    g = M["gen"]
    s = JLSheet("E-501", "ELECTRICAL DETAILS", "AS NOTED", "E-501_Electrical_Details", stage, first="60")
    s.title_block(["Generator pad and sub-base tank, pedestal and", "pole bases, duct bank, mounting, supports",
                   "and grounding details."])
    T = s.T
    # ---- 1: generator pad and sub-base tank (double width) ----
    x0, y0, x1, y1 = 0.6, 12.0, 15.5, 23.5
    frame(s, x0, y0, x1, y1, 1, "GENERATOR PAD AND SUB-BASE TANK", '1/2" = 1\'-0"')
    k = 1 / 24.0
    L_ft, W_ft = g["footprint"]
    pad = JM.GEN_PAD["90" if fx else "60"]
    pad_l, pad_w = (pad[2] - pad[0]) * 12, (pad[3] - pad[1]) * 12
    bx, by = x0 + 0.8, y0 + 3.2                                  # grade at the pad's front edge
    grade(s, bx - 0.5, bx + pad_l * k + 0.6, by)
    s.R(bx, by - 2 * k, bx + pad_l * k, by + g["pad_in"] * k, DL, lw=35)        # pad, 6 in. above grade
    hatch_rect(s, bx, by - 2 * k, bx + pad_l * k, by + g["pad_in"] * k)
    gx = bx + (pad_l - L_ft * 12) / 2 * k
    ty = by + g["pad_in"] * k
    s.R(gx, ty, gx + L_ft * 12 * k, ty + g["tank_ht_in"] * k, DL, lw=35)        # tank
    T(f"{g['tank']} GAL DOUBLE-WALL SUB-BASE TANK (UL 142)", gx + L_ft * 6 * k, ty + g["tank_ht_in"] * k / 2,
      0.08, "MC", True, maxw=L_ft * 12 * k - 0.1)
    ey = ty + g["tank_ht_in"] * k
    s.R(gx, ey, gx + L_ft * 12 * k, ey + JM.GEN_ENCL_HT_IN[g["kw"]] * k, DL, lw=35)      # enclosure
    T(f"GEN-1 {g['kw']} kW, SOUND-ATTENUATED ENCLOSURE", gx + L_ft * 6 * k, ey + JM.GEN_ENCL_HT_IN[g["kw"]] * k / 2,
      0.08, "MC", True, maxw=L_ft * 12 * k - 0.1)
    brk_y = by + g["breaker_in"] * k
    s.R(gx + 0.25, brk_y - 0.08, gx + 0.55, brk_y + 0.08, DL)
    callout(s, (gx + 0.55, brk_y), (gx + 1.2, ey + JM.GEN_ENCL_HT_IN[g["kw"]] * k + 0.55),
            f"CB-GE / CB-GS HANDLES {g['breaker_in']} IN. ABOVE GRADE\n(79 IN. MAX, 240.24(A))", w=4.0)
    dim_v(s, bx + pad_l * k + 0.35, by, by + g["pad_in"] * k, f"{g['pad_in']}\"", h=0.075)
    dim_v(s, gx + L_ft * 12 * k + 0.15, ty, ey, f"{g['tank_ht_in']}\" TANK", h=0.075)
    dim_v(s, gx + L_ft * 12 * k + 0.15, ey, ey + JM.GEN_ENCL_HT_IN[g["kw"]] * k, f"{JM.GEN_ENCL_HT_IN[g['kw']]}\"",
          h=0.075)
    dim_h(s, by - 0.35, bx, bx + pad_l * k, f"PAD {pad_l / 12:.1f} FT (CONTRACT G)", above=False)
    # conduit stub-ups through the pad into the generator's stub-up area
    for i in range(3):
        cx = gx + 0.6 + i * 0.22
        conduit_v(s, cx, by - 0.9, ty)
        s.P([(cx - 0.03, by - 0.9), (cx - 0.03, by - 1.0), (cx - 0.35, by - 1.0)], "E-POWR-N")
    callout(s, (gx + 1.04, by - 0.6), (gx + 1.6, by - 1.45), "FEEDERS AND CONTROLS IN 3 PVC STUB-UPS,\n"
            "RMC ELBOWS (SECTION C, ES-101)", w=3.6)
    # grounding at the generator
    rx = bx + pad_l * k + 0.15
    s.L(rx, by, rx, by - 1.3, "E-GRND-N", lw=35)
    s.L(rx - 0.05, by - 1.3, rx + 0.05, by - 1.3, "E-GRND-N")
    if fx:
        callout(s, (rx, by - 0.9), (rx + 0.35, by - 0.6), "GR-3 AUX ROD, #6 CU TO FRAME\nONLY (250.54); NO N-G BOND",
                w=2.6)
    else:
        callout(s, (rx, by - 0.9), (rx + 0.35, by - 0.6), "GEC TO GR-3; NEUTRAL BONDED TO\nGROUND AT GENERATOR", w=2.6)
    # plan of the pad
    px, py = x0 + 8.4, y0 + 6.2
    s.R(px, py, px + pad_l * k, py + pad_w * k, DL, lw=35)
    gxp = px + (pad_l - L_ft * 12) / 2 * k
    gyp = py + (pad_w - W_ft * 12) / 2 * k
    s.R(gxp, gyp, gxp + L_ft * 12 * k, gyp + W_ft * 12 * k, DL)
    T("GEN-1", gxp + L_ft * 6 * k, gyp + W_ft * 6 * k, 0.09, "MC", True)
    dim_h(s, py + pad_w * k + 0.2, px, px + pad_l * k, f"{pad_l / 12:.1f} FT")
    dim_v(s, px + pad_l * k + 0.2, py, py + pad_w * k, f"{pad_w / 12:.1f} FT", h=0.075)
    T("PLAN", px, py + pad_w * k + 0.55, 0.1, "ML", True)
    s.L(px + 0.2, py + 0.15, px + 0.5, py + 0.15, DL)
    T("CONDUIT STUB-UP AREA", px + 0.55, py + 0.15, 0.075, "ML")
    rows = [("ITEM", "60% (REV B)" if not fx else "VALUE"), ("Generator", f"{g['kw']} kW / {g['kva']:.0f} kVA"),
            ("Fuel at full load", f"{g['gph']} gal/h"),
            ("Tank, nominal", f"{g['tank']} gal" + (f" ({g['need']:.0f} gal needed: 133 % of the {g['hours_target']} h fuel, "
                                                    "NFPA 110 5.5.3)" if JM.corrected(stage) else "")),
            ("Runtime", f"{g['hours']:.0f} h on 95 % usable" if fx else f"{g['tank'] / g['gph']:.0f} h on the nominal "
             "volume"),
            ("NFPA 110", g["nfpa110"]), ("Tank height", f"{g['tank_ht_in']} in."),
            ("Top of enclosure", f"{g['top_in']} in. above grade"), ("Breaker handles", f"{g['breaker_in']} in.")]
    wtable(s, x0 + 8.4, y0 + 5.4, [1.6, 2.7], rows, h=0.085, title="GENERATOR AND TANK DATA",
           aligns=["ML", "ML"], min_rh=0.2)
    if stage == "90":
        s.rc_cloud(x0 + 8.25, s.wt["bottom"] - 0.08, x0 + 12.85, s.wt["top"] + 0.08, 11,
                   label_at=(x0 + 12.95, s.wt["top"]))
    s.ad_cloud(x0 + 8.25, s.wt["bottom"] - 0.08, x0 + 12.85, s.wt["top"] + 0.08, 1, arc=0.25,
               label_at=(x0 + 12.95, s.wt["top"]))
    s.ad_cloud(gx - 0.08, ty - 0.06, gx + L_ft * 12 * k + 0.75, ey + 0.06, 1, arc=0.2,
               label_at=(gx + L_ft * 12 * k + 0.85, ey))
    wnotes(s, "NOTES", [
        "1. Pad by Contract G: 6 in. above grade, 12 in. beyond the enclosure on each side; Contract E furnishes "
        "anchors, sleeves and stub-ups and sets them before the pour.",
        "2. Clearances: 5 ft from the building wall openings and the transformer pad, per manufacturer's listing "
        "and NFPA 37.",
        "3. Tank: double-wall, UL 142, leak detection to the generator controller, overfill alarm at 90 % and "
        "fill limited to 95 %.",
        "4. Petroleum bulk storage (6 NYCRR Part 613): the property is already a registered facility (fuel island "
        "USTs). The sub-base tank is a new aboveground tank system: notify DEC at least 30 days before installing it "
        "(613-1.9(h)) and get a revised registration certificate before the first fuel delivery (613-1.9(a)). "
        "Label the tank with its design capacity and inspect it monthly (Subpart 613-4).",
    ], x0 + 0.3, y1 - 0.35, 7.6, h=0.085)
    if stage == "90":
        s.rc_cloud(x0 + 0.2, y1 - 3.0, x0 + 8.0, y1 - 0.15, 11, label_at=(x0 + 8.05, y1 - 0.3))
        s.rc_cloud(rx - 0.15, by - 1.4, rx + 2.6, by - 0.25, 7, label_at=(rx + 2.65, by - 0.35))
    # ---- 2: EV pedestal base ----
    x0, x1 = 15.7, 23.1
    frame(s, x0, 12.0, x1, 23.5, 2, "EV PEDESTAL BASE (EVC-1 TO EVC-8)", '1" = 1\'-0"')
    k = 1 / 12.0
    gy = 18.2
    cx = x0 + 3.0
    grade(s, x0 + 0.4, x1 - 0.4, gy)
    s.R(cx - 1.0, gy - 36 * k, cx + 1.0, gy + 4 * k, DL, lw=35)
    hatch_rect(s, cx - 1.0, gy - 36 * k, cx + 1.0, gy + 4 * k)
    s.R(cx - 0.5, gy + 4 * k, cx + 0.5, gy + 4 * k + 48 * k, DL, lw=35)
    T("EV", cx, gy + 4 * k + 30 * k, 0.12, "MC", True)
    T("PEDESTAL", cx, gy + 4 * k + 22 * k, 0.08, "MC")
    for dx in (-0.25, 0.0, 0.25):
        conduit_v(s, cx + dx, gy - 30 * k, gy + 4 * k)
    s.P([(cx - 0.25, gy - 30 * k), (cx - 0.25, gy - 33 * k), (cx - 1.4, gy - 33 * k)], "E-POWR-N")
    for bxo in (-0.4, 0.4):
        s.L(cx + bxo, gy + 4 * k, cx + bxo, gy - 18 * k, DL, lw=25)
    callout(s, (cx + 0.4, gy - 10 * k), (cx + 1.6, gy - 0.4), "4 ANCHOR BOLTS PER\nMANUFACTURER'S TEMPLATE", w=3.0)
    callout(s, (cx + 1.0, gy - 20 * k), (cx + 1.6, gy - 1.6), "24 x 24 x 36 IN. CONCRETE BASE,\n4,000 PSI, 4 IN. "
            "ABOVE GRADE", w=3.0)
    ad = JM.corrected(stage)
    callout(s, (cx - 0.25, gy - 31 * k), (cx - 0.8, gy - 3.6), "2 POWER (IN AND OUT), 1-1/4 IN. AT\nEVC-1 TO EVC-4, "
            "1-1/2 IN. AT EVC-5\nTO EVC-8; 1 x 1 IN. DATA; RMC ELBOWS" if ad else
            "2 x 1-1/4 IN. POWER, 1 x 1 IN.\nDATA, RMC ELBOWS", w=2.5)
    callout(s, (cx + 0.5, gy + 30 * k), (cx + 1.6, gy + 2.6), "PEDESTAL WITH LOCKABLE\nDISCONNECT (BY CHOICE; "
            "625.43\nASKS FOR ONE ABOVE 60 A OR\n150 V TO GROUND)" if ad else
            "PEDESTAL WITH LOCKABLE\nDISCONNECT (625.43)", w=3.0)
    s.ad_cloud(x0 + 0.15, gy - 3.98, cx - 0.55, gy - 3.25, 2, label_at=(x0 + 0.3, gy - 3.05), arc=0.2)
    s.ad_cloud(cx + 1.53, gy + 2.22, cx + 3.45, gy + 2.95, 9, label_at=(cx + 1.6, gy + 3.15), arc=0.2)
    s.R(cx + 1.25, gy, cx + 1.45, gy + 42 * k, DL)
    callout(s, (cx + 1.45, gy + 30 * k), (cx + 1.6, gy + 1.5), "WHEEL STOP 3 FT FROM BASE", w=3.0)
    wnotes(s, None, ["Contract E furnishes the complete base. Bond the pedestal to the circuit EGC; no ground rod "
                     "at the pedestal."], x0 + 0.3, 13.3, 6.8, h=0.085)
    # ---- 3: lot pole base (Alternate E-2) ----
    x0, x1 = 23.3, 30.7
    frame(s, x0, 12.0, x1, 23.5, 3, "LOT POLE BASE (ALTERNATE E-2)", '1/2" = 1\'-0"')
    k = 1 / 24.0
    gy = 20.0
    cx = x0 + 2.6
    grade(s, x0 + 0.4, x1 - 0.4, gy)
    s.R(cx - 12 * k, gy - 72 * k, cx + 12 * k, gy + 30 * k, DL, lw=35)
    hatch_rect(s, cx - 12 * k, gy - 72 * k, cx + 12 * k, gy + 30 * k)
    s.R(cx - 4 * k, gy + 30 * k, cx + 4 * k, gy + 30 * k + 2.4, DL, lw=35)
    T("25 FT POLE", cx + 0.25, gy + 30 * k + 1.8, 0.08, "ML")
    conduit_v(s, cx, gy - 40 * k, gy + 30 * k)
    s.P([(cx - 0.03, gy - 40 * k), (cx - 0.03, gy - 44 * k), (cx - 1.2, gy - 44 * k)], "E-POWR-N")
    callout(s, (cx + 12 * k, gy - 30 * k), (cx + 1.1, gy - 1.0), "24 IN. DIA DRILLED PIER, 6 FT\nDEEP, 30 IN. "
            "ABOVE GRADE IN\nTHE LOT (BUMPER HEIGHT)", w=3.6)
    callout(s, (cx, gy - 42 * k), (cx + 1.1, gy - 2.3), "1 IN. PVC FROM THE LOT\nHANDHOLE, RMC ELBOW", w=3.6)
    callout(s, (cx + 4 * k, gy + 30 * k + 0.2), (cx + 1.1, gy + 1.6), "ANCHOR BOLTS, LEVELING NUTS,\nGROUT-FREE "
            "BASE COVER", w=3.6)
    wnotes(s, None, ["Base bid: retrofit LED heads (type S1) on the existing poles and foundations; new conductors "
                     "in the existing conduits. Alternate E-2 replaces poles and bases as shown. Foundation design "
                     "by the pole manufacturer for 115 mph wind (BCNYS 1609)."], x0 + 0.3, 14.0, 6.8, h=0.085)
    # ---- 4: service duct bank under the slab ----
    x0, x1 = 0.6, 8.05
    frame(s, x0, 0.6, x1, 11.8, 4, "SERVICE DUCT BANK UNDER SLAB", '1-1/2" = 1\'-0"')
    k = 1.5 / 12
    cx, top = x0 + 3.2, 10.0
    s.R(x0 + 0.4, top - 4 * k, x1 - 0.4, top, DL, lw=35)
    hatch_rect(s, x0 + 0.4, top - 4 * k, x1 - 0.4, top)
    T("SLAB (SAW-CUT AND RESTORED BY CONTRACT G)", x0 + 0.5, top + 0.12, 0.08, "ML")
    w_in = 4 * 4.5 + 3 * 3 + 2 * 3
    bt = top - 4 * k - 2 * k
    s.R(cx - w_in / 2 * k, bt - (4.5 + 6) * k, cx + w_in / 2 * k, bt, DL, lw=35)
    hatch_rect(s, cx - w_in / 2 * k, bt - (4.5 + 6) * k, cx + w_in / 2 * k, bt, "AR-CONC", 0.03)
    for i in range(4):
        ccx = cx - w_in / 2 * k + (3 + 2.25 + i * 7.5) * k
        s.C(ccx, bt - (3 + 2.25) * k, 2.25 * k, "E-POWR-N", lw=35)
        if i < 3:
            for a in range(4):
                s.C(ccx + (-0.6 + a * 0.4) * k * 2, bt - (3 + 2.25) * k, 0.55 * k * 2, "E-POWR-N")
    callout(s, (cx + w_in / 2 * k, bt - 3 * k), (cx + 1.9, bt - 0.9), "4 x 4 IN. PVC SCH 40: 3 SETS OF\n4 x 300 "
            "KCMIL CU + 1 SPARE", w=3.0)
    callout(s, (cx - w_in / 2 * k, bt - 8 * k), (cx - 0.4, bt - 2.6), "CONCRETE ENCASEMENT, 3 IN. MIN\nAROUND "
            "EVERY CONDUIT (230.6(1))", w=3.0)
    dim_v(s, cx + w_in / 2 * k + 0.3, bt, top - 4 * k, "2 IN. MIN", h=0.075)
    wnotes(s, None, ["Service conductors under at least 2 in. of concrete beneath the building are outside the "
                     "building (230.6(1)); the encasement continues to the MSB pull section. Spare conduit capped "
                     "with a pull string."], x0 + 0.3, 3.0, 7.0, h=0.085)
    # ---- 5: MSB housekeeping pad ----
    x0, x1 = 8.25, 15.7
    frame(s, x0, 0.6, x1, 11.8, 5, "MSB HOUSEKEEPING PAD AND ANCHORAGE", '3/4" = 1\'-0"')
    k = 0.75 / 12
    fy = 4.0
    s.L(x0 + 0.4, fy, x1 - 0.4, fy, DL, lw=50)
    hatch_rect(s, x0 + 0.4, fy - 0.3, x1 - 0.4, fy, "AR-CONC", 0.02)
    px0 = x0 + 1.0
    s.R(px0, fy, px0 + 90 * k + 6 * k, fy + 4 * k, DL, lw=35)
    hatch_rect(s, px0, fy, px0 + 96 * k, fy + 4 * k)
    s.R(px0 + 3 * k, fy + 4 * k, px0 + 93 * k, fy + 4 * k + 90 * k, DL, lw=35)
    for i in (1, 2):
        s.L(px0 + 3 * k + i * 30 * k, fy + 4 * k, px0 + 3 * k + i * 30 * k, fy + 4 * k + 90 * k, DL)
    T("MSB 800 A, 3 SECTIONS, 90 IN. HIGH", px0 + 48 * k, fy + 4 * k + 45 * k, 0.085, "MC", True, maxw=5.3)
    callout(s, (px0 + 90 * k, fy + 2 * k), (px0 + 2.4, fy - 0.9), "4 IN. PAD, CHAMFERED, 3 IN. BEYOND\n"
            "THE BASE ALL AROUND (CONTRACT G)", w=3.4)
    callout(s, (px0 + 6 * k, fy + 4 * k), (px0 + 0.4, fy - 1.7), "1/2 IN. WEDGE ANCHORS, 4 PER SECTION,\nPER "
            "MANUFACTURER", w=3.6)
    # ---- 6: supports ----
    x0, x1 = 15.9, 23.35
    frame(s, x0, 0.6, x1, 11.8, 6, "CONDUIT TRAPEZE AND PANEL SUPPORT", '1" = 1\'-0"')
    k = 1 / 12.0
    ty = 9.8
    s.R(x0 + 0.8, ty, x0 + 4.2, ty + 0.15, DL, lw=35)
    T("ROOF JOIST (EXISTING)", x0 + 4.3, ty + 0.07, 0.08, "ML")
    for xr in (x0 + 1.2, x0 + 3.8):
        s.L(xr, ty, xr, ty - 2.2, DL, lw=25)
    s.R(x0 + 1.0, ty - 2.35, x0 + 4.0, ty - 2.2, DL, lw=35)
    for i in range(4):
        s.C(x0 + 1.55 + i * 0.6, ty - 2.2 + 0.09, 0.09, "E-POWR-N")
    callout(s, (x0 + 3.8, ty - 1.2), (x0 + 4.4, ty - 0.9), "3/8 IN. ALL-THREAD RODS,\nBEAM CLAMPS", w=2.8)
    callout(s, (x0 + 4.0, ty - 2.28), (x0 + 4.4, ty - 2.0), "1-5/8 IN. STRUT, CONDUIT\nSTRAPS; 10 FT MAX "
            "SPACING,\n3 FT FROM BOXES (358.30)", w=2.8)
    wy = 5.0
    s.L(x0 + 0.8, wy - 1.6, x0 + 0.8, wy + 2.2, DL, lw=50)
    hatch_rect(s, x0 + 0.6, wy - 1.6, x0 + 0.8, wy + 2.2, "ANSI31", 0.03)
    for yy in (wy - 1.0, wy + 1.6):
        s.R(x0 + 0.8, yy - 0.08, x0 + 0.95, yy + 0.08, DL)
    s.R(x0 + 0.95, wy - 1.3, x0 + 1.35, wy + 1.9, DL, lw=35)
    T("PANEL", x0 + 1.15, wy + 0.3, 0.08, "MC", rot=90)
    callout(s, (x0 + 0.95, wy + 1.6), (x0 + 1.9, wy + 1.9), "STRUT ON 1/4 IN. SPACERS (WET\nLOCATIONS: 1/4 IN. "
            "AIR SPACE,\n312.2), TOGGLE OR WEDGE ANCHORS", w=3.2)
    callout(s, (x0 + 1.35, wy - 1.3), (x0 + 1.9, wy - 1.5), "TOP OF PANEL 78 IN. AFF; HIGHEST\nHANDLE 79 IN. MAX "
            "(240.24(A))", w=3.2)
    # ---- 7: grounding ----
    x0, x1 = 23.55, 30.7
    frame(s, x0, 0.6, x1, 11.8, 7, "GROUND ROD, TEST WELL, WATER PIPE GEC", '1" = 1\'-0"')
    k = 1 / 12.0
    gy = 8.2
    cx = x0 + 1.6
    grade(s, x0 + 0.4, x0 + 3.4, gy)
    s.R(cx - 0.4, gy - 12 * k, cx + 0.4, gy, DL, lw=35)
    s.L(cx, gy - 0.2, cx, gy - 0.2 - 2.6, "E-GRND-N", lw=50)
    T("5/8 x 10 FT", cx + 0.1, gy - 2.0, 0.075, "ML")
    T("CU-BONDED ROD", cx + 0.1, gy - 2.18, 0.075, "ML")
    callout(s, (cx + 0.4, gy - 0.3), (cx + 0.9, gy + 0.6), "TEST WELL, 10 IN. PVC\nWITH TRAFFIC LID (GR-1)", w=2.5)
    callout(s, (cx, gy - 0.6), (cx + 0.9, gy - 0.9), "EXOTHERMIC WELD; #6 CU\nGEC TO MSB (250.66(A))", w=2.5)
    wx, wy = x0 + 4.3, 5.4
    s.R(wx - 0.6, wy - 0.08, wx + 1.6, wy + 0.08, DL, lw=35)
    s.R(wx + 0.2, wy - 0.18, wx + 0.8, wy + 0.18, DL, lw=35)
    T("METER", wx + 0.5, wy + 0.3, 0.075, "MC")
    s.P([(wx - 0.4, wy + 0.08), (wx - 0.4, wy + 0.55), (wx + 1.4, wy + 0.55), (wx + 1.4, wy + 0.08)], "E-GRND-BOND-N",
        lw=35)
    callout(s, (wx + 0.5, wy + 0.55), (wx - 0.2, wy + 1.4), "BONDING JUMPER AROUND\nMETER (250.53(D)(1))", w=2.3)
    s.L(wx - 0.4, wy - 0.08, wx - 0.4, wy - 1.2, "E-GRND-N", lw=50)
    callout(s, (wx - 0.4, wy - 0.9), (wx + 0.1, wy - 1.5), "GEC CLAMP WITHIN 5 FT OF\nENTRY (250.68(C)(1)), "
            "ACCESSIBLE", w=2.3)
    wnotes(s, None, ["Grounding electrode conductors in PVC where exposed to damage (250.64(B)); bonding "
                     "connections listed for the purpose (250.70)."], x0 + 0.3, 3.2, 6.6, h=0.085)
    s.save(out / f"{s.fname}.dxf")
    return s


# ==========================================================================================
# E-502
# ==========================================================================================
def e502(out, stage):
    M = MODEL(stage)
    fx = JM.fixed(stage)
    s = JLSheet("E-502", "FUEL ISLAND AND\nSITE DETAILS", "AS NOTED", "E-502_Fuel_Island_Details", stage, first="60")
    s.title_block(["Emergency fuel shutoff, sealing fittings and", "conduit routing at the dispensers (Article 514)",
                   "and bonding details."])
    T = s.T
    fu = JM.FUEL
    # ---- 1: enlarged fuel island electrical plan (double width) ----
    x0, y0, x1, y1 = 0.6, 12.0, 15.5, 23.5
    frame(s, x0, y0, x1, y1, 1, "FUEL ISLAND ELECTRICAL PLAN", '3/16" = 1\'-0"')
    k = 3 / 16.0                                     # paper inches per foot at 3/16 in. = 1 ft
    ox, oy = x0 + 1.4 - 210 * k, y0 + 1.5 - 6 * k    # model ft (210, 6) near the frame's lower left

    def P(x, y):
        return (ox + x * k, oy + y * k)
    c0, c1 = P(*fu["canopy"][:2]), P(*fu["canopy"][2:])
    s.R(c0[0], c0[1], c1[0], c1[1], DL, lt="DASHED")
    T("CANOPY ABOVE", c0[0] + 0.1, c1[1] - 0.15, 0.08, "ML")
    i0, i1 = P(*fu["island"][:2]), P(*fu["island"][2:])
    s.R(i0[0], i0[1], i1[0], i1[1], DL, lw=35)
    for tag, (x, y) in fu["disp"].items():
        d0, d1 = P(x - 1.25, y - 2.0), P(x + 1.25, y + 2.0)
        s.R(d0[0], d0[1], d1[0], d1[1], DL, lw=50)
        T(tag, d1[0] + 0.1, (d0[1] + d1[1]) / 2, 0.09, "ML", True)
    # Division 2 envelope: 20 ft around both dispensers, to 18 in. above grade
    dx = [v[0] for v in fu["disp"].values()]
    dy = [v[1] for v in fu["disp"].values()]
    e0, e1 = P(min(dx) - 1.25 - 20, min(dy) - 2.0 - 20), P(max(dx) + 1.25 + 20, max(dy) + 2.0 + 20)
    ex0, ey0, ex1, ey1 = max(e0[0], x0 + 0.15), max(e0[1], y0 + 1.15), min(e1[0], x1 - 0.15), min(e1[1], y1 - 0.15)
    s.R(ex0, ey0, ex1, ey1, "E-POWR-HAZD-N", lw=35)
    T("CLASS I, DIV 2 TO 18 IN. ABOVE GRADE (20 FT FROM THE DISPENSERS)", ex0 + 0.1, ey1 - 0.15, 0.08, "ML", True)
    for t in ((254, 15, 266, 25), (254, 35, 266, 45)):
        a, b = P(t[0], t[1]), P(t[2], t[3])
        s.R(a[0], a[1], b[0], b[1], DL, lt="DASHED")
        T("UST (E)", (a[0] + b[0]) / 2, a[1] + 0.15, 0.08, "MC")
    fp = P(*fu["fip"])
    s.R(fp[0] - 0.2, fp[1] - 0.1, fp[0] + 0.2, fp[1] + 0.1, "E-POWR-EQPM-N", lw=35)
    T("FIP-1 / C-FI ON RACK", fp[0] - 0.25, fp[1] - 0.3, 0.08, "ML", True)
    for tag, (x, y) in fu["disp"].items():
        q = P(x - 1.25, y)
        s.P([(fp[0] + 0.2, fp[1]), P(233, fu["fip"][1]), P(233, y), q], "E-POWR-UNDR-N", lw=35)
        s.R(q[0] - 0.12, q[1] - 0.06, q[0], q[1] + 0.06, "E-POWR-SEAL-N", fill=6)
    for tag, (x, y) in fu["stp"].items():
        sp_ = P(x, y)
        s.C(sp_[0], sp_[1], 0.12, "E-POWR-EQPM-N", lw=35)
        T(tag, sp_[0] + 0.18, sp_[1], 0.08, "ML", True)
        s.P([(fp[0] + 0.2, fp[1] - 0.05), (sp_[0], fp[1] - 0.05), (sp_[0], sp_[1] - 0.12)], "E-POWR-UNDR-N", lw=35)
        s.R(sp_[0] - 0.06, sp_[1] - 0.3, sp_[0] + 0.06, sp_[1] - 0.18, "E-POWR-SEAL-N", fill=6)
    e1p = P(*JM.estop_xy(stage))
    if x0 < e1p[0] < x1:
        s.C(e1p[0], e1p[1], 0.1, "E-POWR-EQPM-N", lw=35)
        T("ESS-1", e1p[0] + 0.15, e1p[1], 0.08, "ML", True)
    else:
        s.L(x0 + 0.2, fp[1] + 0.15, fp[0] - 0.2, fp[1] + 0.15, "E-POWR-UNDR-N")
        T(f"E-STOP LOOP TO ESS-1 AND ESS-2 (ES-101)", x0 + 0.25, fp[1] + 0.27, 0.075, "ML")
    T("SEAL (TYPICAL): FIRST FITTING WHERE THE CONDUIT LEAVES GRADE AT EACH DISPENSER AND PUMP SUMP (514.9)",
      x0 + 0.3, y0 + 0.95, 0.08, "ML", True)
    T("DIVISION 2 TO 18 IN. ABOVE GRADE WITHIN 20 FT OF EACH DISPENSER (TABLE 514.3(B)(1))", x0 + 0.3, y0 + 0.78,
      0.08, "ML")
    # ---- 2: classification section ----
    x0, x1 = 15.7, 23.1
    frame(s, x0, 12.0, x1, 23.5, 2, "CLASSIFIED LOCATIONS AT A DISPENSER", '3/16" = 1\'-0"')
    k = 3 / 16.0
    gy = 15.6
    cx = x0 + 3.7
    grade(s, x0 + 0.3, x1 - 0.3, gy)
    s.R(cx - 1.25 * k * 1.0, gy, cx + 1.25 * k, gy + 7 * k, DL, lw=50)
    s.R(cx - 1.6 * k, gy - 3 * k, cx + 1.6 * k, gy, DL)
    T("SUMP", cx + 1.8 * k, gy - 1.5 * k, 0.075, "ML")
    s.R(cx - 1.25 * k - 1.5 * k, gy, cx + 1.25 * k + 1.5 * k, gy + 4 * k, "E-POWR-HAZD-N", lt="DASHED")
    s.R(x0 + 0.4, gy, x1 - 0.4, gy + 1.5 * k, "E-POWR-HAZD-N")
    T("DIV 1: INSIDE THE DISPENSER TO 4 FT", cx + 1.0, gy + 6.0 * k, 0.08, "ML", maxw=2.3)
    T("AND IN THE SUMP", cx + 1.0, gy + 6.0 * k - 0.15, 0.08, "ML", maxw=2.3)
    T("DIV 2: 18 IN. AROUND THE", cx + 1.0, gy + 4.0 * k, 0.08, "ML", maxw=2.3)
    T("ENCLOSURE, DOWN TO GRADE", cx + 1.0, gy + 4.0 * k - 0.15, 0.08, "ML", maxw=2.3)
    T("DIV 2: TO 18 IN. ABOVE GRADE WITHIN 20 FT", x0 + 0.5, gy + 1.5 * k + 0.12, 0.075, "ML")
    s.L(cx, gy + 7 * k, cx, gy + 15 * k, DL)
    s.R(cx - 2.0, gy + 15 * k, cx + 2.0, gy + 15.6 * k, DL, lw=35)
    T("CANOPY 15 FT: UNCLASSIFIED ABOVE THE DIVISION 2 ZONES", cx, gy + 16.3 * k, 0.075, "MC")
    wnotes(s, None, ["Based on NEC 2023 Table 514.3(B)(1) for gasoline dispensers and the UST fill and vent "
                     "openings; confirm against the fuel types and the dispenser listing at submittal."],
           x0 + 0.3, 13.4, 6.9, h=0.085)
    # ---- 3: emergency shutoff station ----
    x0, x1 = 23.3, 30.7
    frame(s, x0, 12.0, x1, 23.5, 3, "EMERGENCY FUEL SHUTOFF STATION", '1" = 1\'-0"')
    k = 1 / 12.0
    gy = 13.5
    cx = x0 + 1.6
    grade(s, x0 + 0.4, x0 + 3.0, gy)
    s.R(cx - 0.08, gy, cx + 0.08, gy + 54 * k, DL, lw=35)
    s.R(cx - 0.3, gy + 54 * k, cx + 0.3, gy + 54 * k + 0.6, DL, lw=50)
    s.C(cx, gy + 54 * k + 0.3, 0.18, DL, lw=50)
    s.R(cx - 0.6, gy + 54 * k + 0.75, cx + 0.6, gy + 54 * k + 1.25, DL)
    T("EMERGENCY FUEL", cx, gy + 54 * k + 1.08, 0.07, "MC", True)
    T("SHUTOFF", cx, gy + 54 * k + 0.92, 0.07, "MC", True)
    dim_v(s, cx - 0.55, gy, gy + 54 * k + 0.3, "54 IN.", side=-1)
    callout(s, (cx + 0.18, gy + 54 * k + 0.3), (cx + 0.9, gy + 54 * k + 0.6), "RED MUSHROOM PUSHBUTTON,\nMAINTAINED, "
            "NEMA 4X, LISTED\nFOR THE LOCATION", w=3.6)
    callout(s, (cx + 0.6, gy + 54 * k + 1.0), (cx + 0.9, gy + 54 * k + 1.7), "SIGN: EMERGENCY FUEL SHUTOFF,\nRED ON "
            "WHITE, 2 IN. LETTERS", w=3.6)
    callout(s, (cx + 0.08, gy + 20 * k), (cx + 0.9, gy + 1.5), "3 IN. GALVANIZED POST IN\nCONCRETE; 3/4 IN. RMC "
            "FROM\nTHE LOOP CONDUIT", w=3.6)
    rows = [("STATION", "LOCATION", "TO D-1")]
    d1 = fu["disp"]["D-1"]
    for tag, xy in (("ESS-1", JM.estop_xy(stage)), ("ESS-2", fu["ess2"])):
        rows.append((tag, "Lot island, in sight of D-1" if tag == "ESS-1" else "East wall of the building",
                     f"{JM.dist2(xy, (d1[0] - 1.25, d1[1])):.0f} FT"))
    wtable(s, x0 + 0.4, 22.6, [0.9, 3.4, 1.0], rows, h=0.085, title="STATIONS (20 FT MIN, 100 FT MAX, 514.11(A))",
           aligns=["MC", "ML", "MC"], min_rh=0.2)
    if stage == "90":
        s.rc_cloud(x0 + 0.3, s.wt["bottom"] - 0.08, x0 + 5.8, s.wt["top"] + 0.08, 9, label_at=(x0 + 5.9, s.wt["top"]))
    # ---- 4: seal at a dispenser ----
    x0, x1 = 0.6, 8.05
    frame(s, x0, 0.6, x1, 11.8, 4, "SEALS AT A DISPENSER", '3/4" = 1\'-0"')
    k = 0.75 / 12
    gy = 6.4
    cx = x0 + 2.6
    grade(s, x0 + 0.4, x1 - 0.4, gy)
    s.R(cx - 15 * k, gy, cx + 15 * k, gy + 6 * k, DL, lw=35)
    T("ISLAND", cx + 15 * k + 0.1, gy + 3 * k, 0.075, "ML")
    s.R(cx - 12 * k, gy + 6 * k, cx + 12 * k, gy + 6 * k + 3.0, DL, lw=50)
    T("DISPENSER D-1", cx, gy + 6 * k + 2.4, 0.09, "MC", True)
    s.R(cx - 14 * k, gy - 20 * k, cx + 14 * k, gy + 6 * k, DL, lt="DASHED")
    T("DISPENSER SUMP", cx - 14 * k + 0.05, gy - 20 * k + 0.12, 0.07, "ML")
    for dx, lab in ((-0.35, "POWER"), (0.0, "DATA"), (0.35, "E-STOP")):
        conduit_v(s, cx + dx, gy - 1.9, gy + 6 * k + 0.6)
        s.R(cx + dx - 0.07, gy + 6 * k + 0.2, cx + dx + 0.07, gy + 6 * k + 0.45, "E-POWR-SEAL-N", fill=6)
        T(lab, cx + dx, gy - 2.05, 0.07, "MC")
    callout(s, (cx + 0.42, gy + 6 * k + 0.33), (cx + 1.6, gy + 6 * k + 1.2), "EYS SEAL IN EACH CONDUIT, FIRST\nFITTING "
            "ABOVE THE ISLAND, INSIDE\nTHE DISPENSER BASE (514.9(A))", w=3.0)
    callout(s, (cx + 0.38, gy - 1.0), (cx + 1.6, gy - 0.9), "RMC LAST 2 FT AND ELBOWS;\nPVC BEYOND WITH EGC "
            "(514.8 EX. 2)", w=3.0)
    wnotes(s, None, ["Seals poured after the conductors pass the insulation test; dams and compound listed with the "
                     "fitting (501.15(C)). No splices inside seals."], x0 + 0.3, 2.3, 7.0, h=0.085)
    # ---- 5: STP sump ----
    x0, x1 = 8.25, 15.7
    frame(s, x0, 0.6, x1, 11.8, 5, "SUBMERSIBLE PUMP SUMP", '1/2" = 1\'-0"')
    k = 1 / 24.0
    gy = 8.4
    cx = x0 + 2.8
    grade(s, x0 + 0.4, x1 - 0.4, gy)
    s.R(cx - 24 * k, gy - 36 * k, cx + 24 * k, gy, DL, lw=35)
    s.R(cx - 30 * k, gy - 36 * k - 2.0, cx + 30 * k, gy - 36 * k, DL, lt="DASHED")
    T("UST (E)", cx, gy - 36 * k - 1.0, 0.09, "MC", True)
    s.R(cx - 6 * k, gy - 30 * k, cx + 6 * k, gy - 18 * k, DL)
    T("STP", cx, gy - 24 * k, 0.07, "MC", True)
    s.P([(cx + 6 * k, gy - 22 * k), (cx + 24 * k, gy - 22 * k)], "E-POWR-N", lw=35)
    s.R(cx + 26 * k, gy - 24 * k, cx + 32 * k, gy - 20 * k, "E-POWR-SEAL-N", fill=6)
    s.P([(cx + 32 * k, gy - 22 * k), (cx + 60 * k, gy - 22 * k)], "E-POWR-N", lw=35)
    callout(s, (cx + 29 * k, gy - 20 * k), (cx + 1.6, gy + 0.6), "SEAL WHERE THE CONDUIT LEAVES THE\nDIVISION 1 "
            "SUMP (514.9(B))", w=3.4)
    callout(s, (cx + 3 * k, gy - 24 * k), (cx + 1.6, gy - 2.2), "PUMP JUNCTION BOX LISTED FOR\nCLASS I, DIV 1 (BY "
            "THE FUEL VENDOR)", w=3.4)
    wnotes(s, None, ["Sump lids gasketed; conduit entries through listed boots. Contract E terminates at the pump "
                     "junction box; the fuel vendor wires the pump."], x0 + 0.3, 2.3, 7.0, h=0.085)
    # ---- 6: control schematic ----
    x0, x1 = 15.9, 23.35
    frame(s, x0, 0.6, x1, 11.8, 6, "FUEL SHUTOFF CONTROL SCHEMATIC", "NONE")
    L1x, Nx = x0 + 0.6, x1 - 0.6
    top = 10.9
    bot = 6.9
    D_ = "E-DIAG-N"
    s.L(L1x, top, L1x, bot, D_, lw=35)
    s.L(Nx, top, Nx, bot, D_, lw=35)
    T("L (FIP-1-10, 15 A)", L1x, top + 0.18, 0.08, "MC")
    T("N", Nx, top + 0.18, 0.08, "MC", True)

    def contact(x, y, label, nc=False):
        s.L(x - 0.08, y - 0.12, x - 0.08, y + 0.12, D_, lw=35)
        s.L(x + 0.08, y - 0.12, x + 0.08, y + 0.12, D_, lw=35)
        if nc:
            s.L(x - 0.14, y - 0.14, x + 0.14, y + 0.14, D_)
        T(label, x, y + 0.27, 0.075, "MC")

    def coil(x, y, label):
        s.C(x, y, 0.15, D_, lw=35)
        T(label, x, y, 0.075, "MC", True)

    def rung(y, items, end):
        """items: list of (x, kind, label); kind 'nc', 'no' or 'coil'; wire drawn between them."""
        xs = [L1x]
        for x, kind, lab in items:
            w = 0.15 if kind == "coil" else 0.08
            s.L(xs[-1], y, x - w, y, D_)
            if kind == "coil":
                coil(x, y, lab)
            else:
                contact(x, y, lab, kind == "nc")
            xs.append(x + w)
        s.L(xs[-1], y, end, y, D_)
    y = 10.1
    rung(y, [(L1x + 0.9, "nc", "ESS-1"), (L1x + 1.8, "nc", "ESS-2"), (L1x + 2.9, "no", "RESET"),
             (Nx - 0.9, "coil", "CR")], Nx)
    # seal-in contact around RESET
    s.L(L1x + 2.45, y, L1x + 2.45, y - 0.55, D_)
    s.L(L1x + 3.35, y, L1x + 3.35, y - 0.55, D_)
    s.L(L1x + 2.45, y - 0.55, L1x + 2.82, y - 0.55, D_)
    s.L(L1x + 2.98, y - 0.55, L1x + 3.35, y - 0.55, D_)
    s.L(L1x + 2.82, y - 0.67, L1x + 2.82, y - 0.43, D_, lw=35)
    s.L(L1x + 2.98, y - 0.67, L1x + 2.98, y - 0.43, D_, lw=35)
    T("CR", L1x + 2.9, y - 0.82, 0.075, "MC")
    T("RESET AT FIP-1", L1x + 2.9, y + 0.45, 0.07, "MC")
    rung(8.8, [(L1x + 1.5, "no", "CR"), (Nx - 0.9, "coil", "C-FI")], Nx)
    rung(7.8, [(L1x + 1.5, "no", "CR"), (Nx - 0.9, "coil", "DR")], Nx)
    T("C-FI: 4-POLE CONTACTOR, DISPENSER AND PUMP CIRCUITS", Nx - 1.1, 8.5, 0.07, "MR")
    T("DR: DATA ISOLATION RELAY, FMS-1 AND DISPENSER DATA", Nx - 1.1, 7.5, 0.07, "MR")
    wnotes(s, None, [
        "1. Pressing ESS-1 or ESS-2 drops CR and C-FI. C-FI's four poles open every conductor of the dispenser and pump "
        "circuits, neutral included; the relay opens the data circuit (514.11(A)).",
        "2. Restart only with the RESET button at FIP-1 after the e-stop is pulled out (514.11(A): manual reset).",
        "3. Canopy lighting, the rack receptacle and the control circuit stay ahead of C-FI.",
        "4. An open wire in the loop drops CR (fail-safe).",
    ], x0 + 0.3, 6.4, 6.9, h=0.085)
    # ---- 7: bonding ----
    x0, x1 = 23.55, 30.7
    frame(s, x0, 0.6, x1, 11.8, 7, "BONDING AT THE FUEL ISLAND", "NONE")
    cx, gy = x0 + 1.6, 7.0
    grade(s, x0 + 0.4, x1 - 0.4, gy)
    s.R(cx - 0.25, gy, cx + 0.25, gy + 3.6, DL, lw=35)
    T("CANOPY COLUMN", cx, gy + 3.75, 0.075, "MC")
    s.L(cx + 0.25, gy + 0.6, cx + 1.4, gy + 0.6, "E-GRND-BOND-N", lw=35)
    s.R(cx + 1.4, gy + 0.3, cx + 2.4, gy + 1.0, DL, lw=35)
    T("FIP-1", cx + 1.9, gy + 0.65, 0.08, "MC", True)
    s.L(cx + 2.4, gy + 0.6, cx + 3.6, gy + 0.6, "E-GRND-BOND-N", lw=35)
    s.R(cx + 3.6, gy, cx + 4.4, gy + 2.2, DL, lw=35)
    T("D-1", cx + 4.0, gy + 1.1, 0.08, "MC", True)
    callout(s, (cx + 0.8, gy + 0.6), (cx + 0.6, gy + 2.6), "#8 CU BONDING JUMPER,\nLISTED LUGS", w=2.5)
    callout(s, (cx + 3.0, gy + 0.6), (cx + 2.6, gy + 2.9), "EGC IN EVERY RACEWAY;\nNO RELIANCE ON RMC\nALONE "
            "(501.30(B))", w=2.5)
    wnotes(s, None, [
        "1. Bonding jumpers with listed fittings around every seal and threaded joint in the classified area; "
        "locknut-bushing connections not relied on (501.30(A)).",
        "2. Bond dispensers, pumps, FIP-1, the canopy steel and the e-stop posts to the EGC system (514.16).",
        "3. Static grounding for fuel delivery is by the fuel vendor's equipment.",
    ], x0 + 0.3, 5.6, 6.8, h=0.085)
    s.save(out / f"{s.fname}.dxf")
    return s


DETAIL_BUILDERS = {"E-501": e501, "E-502": e502}
