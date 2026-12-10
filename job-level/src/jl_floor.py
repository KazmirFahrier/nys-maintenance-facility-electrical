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
    # Room names are not part of the background: each plan sheet writes them (room_names below), at its own
    # scale and clear of its own devices, the way an electrical sheet annotates an architectural xref.


ROOM_SPOTS = {"100": (40, 40.5), "101": (147, 29.0), "102": (126.2, 56.4), "103": (128.6, 37.6),
              "104": (139, 49.3), "105": (153, 49.3), "106": (130, 17.3), "107": (150, 15.8),
              "108": (150, 10.3), "109": (127.6, 42.3)}      # preferred spots (ft); a sheet moves a name only if it must
BAYS = [("BAY 1", 15, 57), ("BAY 2", 45, 57), ("BAY 3", 75, 57), ("BAY 4", 105, 57)]
SHORT = {"ELECTRICAL": "ELEC", "MECHANICAL": "MECH", "RADIO / IT": "RADIO/IT"}   # when the full name can't clear (E-001)
# Arial advance widths, 1/1000 em, for the characters room names use
_ADV = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", (667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722,
                                               778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611)))
_ADV.update({c: 556 for c in "0123456789"}, **{" ": 278, "/": 278, "(": 333, ")": 333, "-": 333, ".": 278, "'": 191})


def rooms():
    """(number, name, x0, y0, x1, y1) in feet, with the survey's room 109 split out of mechanical 103."""
    return [r[:6] for r in D.ROOMS if r[0] != "103"] + [("103", "MECHANICAL", 120, 32, 132, 40), JM.ROOM_109[:6]]


def _width(s, h, bold=False):
    """Width (model in.) of a TEXT line at height h with width factor 0.8; AutoCAD's height is about Arial's cap height."""
    return sum(_ADV.get(c, 667) for c in s) / 1000 * (h / 0.716) * 0.8 * (1.04 if bold else 1.0)


def _obstacles(entities, skip=("X-BASE",)):
    """Boxes of text and symbols, and points sampled every 3 in. along linework, in model inches."""
    import numpy as np
    import ezdxf.bbox
    import ezdxf.path
    boxes, pts = [], []
    for e in entities:
        t = e.dxftype()
        if t in ("HATCH", "VIEWPORT", "POINT") or e.dxf.get("layer", "") == "A-AREA-IDEN":
            continue
        if t == "INSERT" and e.dxf.name in skip:
            continue
        if t in ("TEXT", "MTEXT", "INSERT", "DIMENSION"):
            for x in [e] + (list(e.attribs) if t == "INSERT" else []):
                if x.dxftype() in ("TEXT", "ATTRIB") and not x.dxf.text.strip():
                    continue
                bb = ezdxf.bbox.extents([x], fast=True)
                if bb.has_data:
                    boxes.append((bb.extmin.x, bb.extmin.y, bb.extmax.x, bb.extmax.y))
            continue
        try:
            v = list(ezdxf.path.make_path(e).flattening(1.0))
        except Exception:
            continue
        for a, b in zip(v, v[1:]):
            n = max(1, int(a.distance(b) / 3.0))
            pts.extend((a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n) for i in range(n + 1))
    return np.array(boxes).reshape(-1, 4), np.array(pts).reshape(-1, 2)


def room_names(msp, base_entities, ms=96.0, report=None):
    """Write room names and bay labels in a plan sheet's model space at the sheet's scale (ms model in. per paper
    in.), each at its preferred spot or, if that spot is taken by the sheet's devices, tags or linework or by the
    background's doors and equipment, at the nearest clear spot inside the room."""
    import numpy as np
    k = ms / 96.0
    boxes, pts = _obstacles(list(msp) + list(base_entities))
    pad = 3.0 * k                                                   # 3 in. at 1/8 in. scale, about 1/32 in. on paper
    labels = []
    for num, name, x0, y0, x1, y1 in rooms():
        words = name.split(" / ") if len(name) > 16 and num != "100" else [name]
        labels.append((words, num, (12 if num == "100" else 9) * k, ROOM_SPOTS[num], (x0, y0, x1, y1)))
    for b, x, y in BAYS:
        labels.append(([b], None, 9 * k, (x, y), (x - 14, 53, x + 14, 59.6)))
    placed = []
    X = lambda v: v * 12

    def search(words, num, h, px, py, x0, y0, x1, y1):
        rows = [(w, ((len(words) - 1 - i) * 1.25 + (0.6 if num else 0.0)) * k * 12) for i, w in enumerate(words)]
        if num:
            rows.append((num, (-0.9 if words else -0.15) * k * 12))
        w = max(_width(r, h, r == num) for r, _ in rows)
        top, bot = max(dy for _, dy in rows) + h / 2, min(dy for _, dy in rows) - h / 2
        X0, Y0, X1, Y1 = X(x0), X(y0), X(x1), X(y1)
        m = 6.0 * k                                                  # stay 6 in. off the room's walls
        sel_b = boxes[(boxes[:, 2] > X0) & (boxes[:, 0] < X1) & (boxes[:, 3] > Y0) & (boxes[:, 1] < Y1)] if len(boxes) else boxes
        sel_p = pts[(pts[:, 0] > X0) & (pts[:, 0] < X1) & (pts[:, 1] > Y0) & (pts[:, 1] < Y1)] if len(pts) else pts
        step = 3.0 * k if (x1 - x0) * (y1 - y0) < 400 else 12.0 * k
        xs = np.arange(X0 + m + w / 2, X1 - m - w / 2 + 1e-6, step)
        ys = np.arange(Y0 + m - bot, Y1 - m - top + 1e-6, step)
        cands = [(X(px), X(py))] + sorted(((cx, cy) for cx in xs for cy in ys),
                                          key=lambda c: (c[0] - X(px)) ** 2 + (c[1] - X(py)) ** 2)

        def hits(cx, cy):
            a, b, c, d = cx - w / 2 - pad, cy + bot - pad, cx + w / 2 + pad, cy + top + pad
            n = 0
            if len(sel_b):
                n += int(np.count_nonzero((sel_b[:, 2] > a) & (sel_b[:, 0] < c) & (sel_b[:, 3] > b) & (sel_b[:, 1] < d)))
            if len(sel_p):
                n += int(np.count_nonzero((sel_p[:, 0] > a) & (sel_p[:, 0] < c) & (sel_p[:, 1] > b) & (sel_p[:, 1] < d)))
            n += sum(1 for (e, f, g, i) in placed if g > a and e < c and i > b and f < d)
            return n

        best = None
        for cx, cy in cands:
            n = hits(cx, cy)
            if best is None or n < best[0]:
                best = (n, cx, cy)
            if n == 0:
                break
        return best + (rows, w, top, bot)

    for words, num, h, (px, py), (x0, y0, x1, y1) in labels:
        n, cx, cy, rows, w, top, bot = search(words, num, h, px, py, x0, y0, x1, y1)
        # a small room with no clear spot: the short name, else the number alone (the name is on E-401)
        for alt_words in ([[SHORT[" ".join(words)]]] if " ".join(words) in SHORT else []) + ([[]] if num else []):
            if n:
                alt = search(alt_words, num, h, px, py, x0, y0, x1, y1)
                if alt[0] < n:
                    n, cx, cy, rows, w, top, bot = alt
        if report is not None:
            report.append((num or words[0], round(cx / 12 - px, 2), round(cy / 12 - py, 2), n, rows[0][0]))
        for r, dy in rows:
            t = msp.add_text(r, dxfattribs={"layer": "A-AREA-IDEN", "height": h, "width": 0.8,
                                            "style": "E-TXT-B" if r == num else "E-TXT"})
            t.set_placement((cx, cy + dy), align=TA.MIDDLE_CENTER)
        placed.append((cx - w / 2, cy + bot, cx + w / 2, cy + top))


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
