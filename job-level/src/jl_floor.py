"""Architectural and site background for the job-level set (external reference X-BASE.dwg).

The building comes from the seven-sheet floor plan, with the survey's changes: room 109 RADIO / IT
partitioned out of the old mechanical room, and door 102 shown as it stands at each milestone.  The
site adds the utility transformer, the generator pad, the 40-space lot, the six existing poles and
the fuel island."""
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
import jl_cad                      # noqa: F401  (registers the job-level layers)
from cad import LAYERS, FT
import design as D
import floor
import jl_model as JM

EXT_T, INT_T = floor.EXT_T, floor.INT_T
WALLS = floor.WALLS + [(120, 40, 132, 40, INT_T, [(127, 130)])]


def F(x, y):
    return (x * FT, y * FT)


def _text(sp, s, x, y, h, bold=False, layer="A-AREA-IDEN", align=TA.MIDDLE_CENTER, rot=0):
    t = sp.add_text(s, dxfattribs={"layer": layer, "height": h, "style": "E-TXT-B" if bold else "E-TXT",
                                   "width": 0.8, "rotation": rot})
    t.set_placement(F(x, y), align=align)
    return t


def draw_building(sp, stage):
    def poly(pts, layer, closed=False):
        sp.add_lwpolyline([F(*p) for p in pts], close=closed, dxfattribs={"layer": layer})

    def line(p, q, layer):
        sp.add_line(F(*p), F(*q), dxfattribs={"layer": layer})

    for x0, y0, x1, y1, t, ops in WALLS:
        h = t / 2
        horiz = y0 == y1
        a, b = (min(x0, x1), max(x0, x1)) if horiz else (min(y0, y1), max(y0, y1))
        if horiz and t == EXT_T:
            a, b = a - h, b + h
        segs, s = [], a
        for o0, o1 in sorted(ops):
            segs.append((s, o0))
            s = o1
        segs.append((s, b))
        for s0, s1 in segs:
            if s1 - s0 > 1e-6:
                if horiz:
                    poly([(s0, y0 - h), (s1, y0 - h), (s1, y0 + h), (s0, y0 + h)], "A-WALL", True)
                else:
                    poly([(x0 - h, s0), (x0 + h, s0), (x0 + h, s1), (x0 - h, s1)], "A-WALL", True)
    for o, c, a, b in floor.WIN:
        for k in (-0.2, 0, 0.2):
            line((a, c + k), (b, c + k), "A-GLAZ") if o == "h" else line((c + k, a), (c + k, b), "A-GLAZ")
    doors = [d for d in D.DOORS if d[5] != "ELECTRICAL"]
    doors.append((120, 47.5, 3, "v", JM.door102(stage), "ELECTRICAL"))
    doors.append(JM.DOOR_109)
    for x, y, w, o, side, _ in doors:
        if o == "v":
            hinge, leaf = (x, y), (x + side * w, y)
            sa, ea = (0, 90) if side > 0 else (90, 180)
        else:
            hinge, leaf = (x, y), (x, y + side * w)
            sa, ea = (0, 90) if side > 0 else (270, 360)
        sp.add_line(F(*hinge), F(*leaf), dxfattribs={"layer": "A-DOOR"})
        sp.add_arc(F(*hinge), w * FT, sa, ea, dxfattribs={"layer": "A-DOOR"})
    for a, b in D.OH_DOORS:
        line((a, 0.6), (b, 0.6), "A-DOOR")
        line((a, 0.6), (a, 14), "A-EQPM")
        line((b, 0.6), (b, 14), "A-EQPM")
    for cx in (15, 45):
        for px in (cx - 6, cx + 6):
            poly([(px - 0.75, 29.25), (px + 0.75, 29.25), (px + 0.75, 30.75), (px - 0.75, 30.75)], "A-EQPM", True)
        poly([(cx - 3.5, 22), (cx + 3.5, 22), (cx + 3.5, 38), (cx - 3.5, 38)], "A-EQPM", True)
    poly([(1, 53), (7, 53), (7, 57.5), (1, 57.5)], "A-EQPM", True)          # air compressor
    poly([(129, 23.8), (139.6, 23.8), (139.6, 25.8), (129, 25.8)], "A-FLOR-CASE", True)
    poly([(121, 33), (124, 33), (124, 36), (121, 36)], "A-EQPM", True)    # water heater
    x0, y0, x1, y1 = JM.RACK_109
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "A-EQPM", True)        # radio / IT rack
    labels = {"100": (40, 40.5), "101": (147, 29.0), "102": (126.2, 56.4), "103": (128.6, 37.6),
              "104": (139, 49.3), "105": (153, 49.3), "106": (130, 17.3), "107": (150, 15.8),
              "108": (150, 10.3), "109": (127.6, 42.3)}
    rooms = [r for r in D.ROOMS if r[0] != "103"] + [("103", "MECHANICAL", 120, 32, 132, 40), JM.ROOM_109[:6]]
    for num, name, *_ in rooms:
        cx, cy = labels[num]
        h = 9 if num != "100" else 12
        words = name.split(" / ") if len(name) > 16 and num != "100" else [name]
        for i, wd in enumerate(words):
            _text(sp, wd, cx, cy + (len(words) - 1 - i) * 1.25 + 0.6, h)
        _text(sp, num, cx, cy - 0.9, h, bold=True)
    for s, x, y in [("BAY 1", 15, 57), ("BAY 2", 45, 57), ("BAY 3", 75, 57), ("BAY 4", 105, 57)]:
        _text(sp, s, x, y, 9)


def draw_site(sp, stage):
    def poly(pts, layer, closed=False):
        sp.add_lwpolyline([F(*p) for p in pts], close=closed, dxfattribs={"layer": layer})

    def line(p, q, layer):
        sp.add_line(F(*p), F(*q), dxfattribs={"layer": layer})

    # pavement: garage apron, lot and drives
    poly([(-6, -30), (120, -30)], "C-PVMT-EDGE")
    poly([(-6, 86), (300, 86), (300, 60), (275, 60), (275, 0), (300, 0), (300, -108), (116, -108), (116, -30),
          (-6, -30)], "C-PVMT-EDGE")
    # lot: curb island with the EV pedestals, two rows of 20 stalls
    poly([(120, -41), (300, -41), (300, -39), (120, -39)], "C-SITE-CURB", True)
    poly([(120, -101), (300, -101), (300, -103), (120, -103)], "C-SITE-CURB", True)
    for k in range(21):
        x = 120 + 9 * k
        line((x, -41), (x, -58), "C-PKNG-STRP")
        line((x, -82), (x, -101), "C-PKNG-STRP")
    for k in range(16):
        _text(sp, "EV", 124.5 + 9 * k, -54, 7)
    _text(sp, "FLEET EV PARKING (16 STALLS)", 192, -63, 10)
    _text(sp, "STAFF AND VISITOR PARKING", 210, -92, 10)
    _text(sp, "GARAGE APRON", 60, -15, 9)
    # existing poles (bases)
    for tag, (x, y) in JM.POLES.items():
        sp.add_circle(F(x, y), 0.9 * FT, dxfattribs={"layer": "C-SITE-PAD"})
    # utility transformer pad
    x0, y0, x1, y1 = JM.XFMR
    poly([(x0 - 1, y0 - 1), (x1 + 1, y0 - 1), (x1 + 1, y1 + 1), (x0 - 1, y1 + 1)], "C-SITE-PAD", True)
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "A-EQPM", True)
    # generator pad and enclosure
    if stage == "30":
        x0, y0, x1, y1 = JM.GEN_PAD["60"]
        poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "C-SITE-PAD", True)
    else:
        x0, y0, x1, y1 = JM.GEN_PAD["60" if not JM.fixed(stage) else "90"]
        poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "C-SITE-PAD", True)
        g = JM.generator(stage)
        L, W = g["footprint"]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        poly([(cx - L / 2, cy - W / 2), (cx + L / 2, cy - W / 2), (cx + L / 2, cy + W / 2), (cx - L / 2, cy + W / 2)],
             "A-EQPM", True)
    # fuel island
    fu = JM.FUEL
    x0, y0, x1, y1 = fu["canopy"]
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "C-SITE-FUEL", True)
    x0, y0, x1, y1 = fu["island"]
    poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "C-SITE-CURB", True)
    for tag, (x, y) in fu["disp"].items():
        poly([(x - 1.25, y - 2), (x + 1.25, y - 2), (x + 1.25, y + 2), (x - 1.25, y + 2)], "A-EQPM", True)
    for tag, (a, b, c, d) in fu["ust"].items():
        poly([(a, b), (c, b), (c, d), (a, d)], "C-PVMT-EDGE", True)
        _text(sp, f"{tag} 4,000 GAL (BELOW GRADE)", (a + c) / 2, d + 1.6, 7)
    for tag, (x, y) in fu["stp"].items():
        sp.add_circle(F(x, y), 1.5 * FT, dxfattribs={"layer": "C-SITE-FUEL"})
    poly([(215, 5), (272, 5), (272, 55), (215, 55)], "C-SITE-PAD", True)
    _text(sp, "FUEL ISLAND (CANOPY ABOVE)", 235, 52.5, 9)


def draw_base(sp, stage):
    draw_building(sp, stage)
    draw_site(sp, stage)


def base_doc(stage):
    doc = ezdxf.new("R2018", setup=True)
    doc.header["$INSUNITS"] = 1
    doc.header["$LTSCALE"] = 0.5
    doc.header["$PSLTSCALE"] = 1
    doc.styles.add("E-TXT", font="arial.ttf", dxfattribs={"width": 0.85})
    doc.styles.add("E-TXT-B", font="arialbd.ttf", dxfattribs={"width": 0.85})
    for name, (col, lt, lw) in LAYERS.items():
        if name[0] in "AC":
            doc.layers.add(name, color=col, linetype=lt, lineweight=lw)
    msp = doc.modelspace()
    draw_base(msp, stage)
    doc.dimstyles.new("ARCH96", dxfattribs={"dimscale": 96, "dimtxt": 0.09375, "dimasz": 0.0625, "dimtsz": 0.04,
                                            "dimexo": 0.0625, "dimexe": 0.0625, "dimgap": 0.03, "dimlunit": 4,
                                            "dimtad": 1, "dimtih": 0, "dimtoh": 0, "dimtxsty": "E-TXT",
                                            "dimclrd": 8, "dimclre": 8})
    return doc
