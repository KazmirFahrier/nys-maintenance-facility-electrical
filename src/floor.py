"""Architectural background (floor plan and site), drawn once and attached to
every plan sheet as the external reference X-FLOOR.dwg."""
from math import radians
import ezdxf
from cad import LAYERS, FT
import design as D

EXT_T, INT_T = 8 / 12, 5 / 12     # wall thickness, ft

WALLS = [  # (x0, y0, x1, y1, thickness, openings along the wall axis)
    (0, 0, 160, 0, EXT_T, D.OH_DOORS),
    (0, 60, 160, 60, EXT_T, []),
    (0, 0, 0, 60, EXT_T, [(50, 53)]),
    (160, 0, 160, 60, EXT_T, [(27.5, 30.5)]),
    (120, 0, 120, 60, INT_T, [(27.5, 30.5), (47.5, 50.5)]),
    (120, 26, 160, 26, INT_T, [(128, 131), (148, 151)]),
    (120, 32, 160, 32, INT_T, [(123, 126), (136, 139), (150, 153)]),
    (132, 32, 132, 60, INT_T, []),
    (120, 46, 132, 46, INT_T, []),
    (146, 32, 146, 60, INT_T, []),
    (140, 0, 140, 26, INT_T, []),
    (140, 13, 160, 13, INT_T, [(150, 153)]),
]
WIN = [("h", 0, 124, 136), ("h", 0, 144, 156), ("v", 160, 16, 23)]


def F(x, y):
    return (x * FT, y * FT)


def draw_floor(sp, doc):
    """Draw into an entity space (modelspace or block) in model inches."""
    def poly(pts, layer, closed=False):
        sp.add_lwpolyline([F(*p) for p in pts], close=closed, dxfattribs={"layer": layer})

    def line(p, q, layer):
        sp.add_line(F(*p), F(*q), dxfattribs={"layer": layer})

    for x0, y0, x1, y1, t, ops in WALLS:
        h = t / 2
        if y0 == y1:   # horizontal wall
            a, b = min(x0, x1) - (h if t == EXT_T else 0), max(x0, x1) + (h if t == EXT_T else 0)
            cuts = sorted(ops)
            segs, s = [], a
            for o0, o1 in cuts:
                segs.append((s, o0))
                s = o1
            segs.append((s, b))
            for s0, s1 in segs:
                if s1 - s0 > 1e-6:
                    poly([(s0, y0 - h), (s1, y0 - h), (s1, y0 + h), (s0, y0 + h)], "A-WALL", True)
        else:
            a, b = min(y0, y1), max(y0, y1)
            cuts = sorted(ops)
            segs, s = [], a
            for o0, o1 in cuts:
                segs.append((s, o0))
                s = o1
            segs.append((s, b))
            for s0, s1 in segs:
                if s1 - s0 > 1e-6:
                    poly([(x0 - h, s0), (x0 + h, s0), (x0 + h, s1), (x0 - h, s1)], "A-WALL", True)
    # windows: three lines inside the wall
    for o, c, a, b in WIN:
        for k in (-0.2, 0, 0.2):
            if o == "h":
                line((a, c + k), (b, c + k), "A-GLAZ")
            else:
                line((c + k, a), (c + k, b), "A-GLAZ")
    # man doors: leaf and swing
    for x, y, w, o, side, _ in D.DOORS:
        if o == "v":
            hinge, leaf = (x, y), (x + side * w, y)
            sp.add_line(F(*hinge), F(*leaf), dxfattribs={"layer": "A-DOOR"})
            sa, ea = (0, 90) if side > 0 else (90, 180)
            sp.add_arc(F(*hinge), w * FT, sa, ea, dxfattribs={"layer": "A-DOOR"})
        else:
            hinge, leaf = (x, y), (x, y + side * w)
            sp.add_line(F(*hinge), F(*leaf), dxfattribs={"layer": "A-DOOR"})
            sa, ea = (0, 90) if side > 0 else (270, 360)
            sp.add_arc(F(*hinge), w * FT, sa, ea, dxfattribs={"layer": "A-DOOR"})
    # overhead doors: head line and track lines
    for a, b in D.OH_DOORS:
        line((a, 0.6), (b, 0.6), "A-DOOR")
        line((a, 0.6), (a, 14), "A-EQPM")
        line((b, 0.6), (b, 14), "A-EQPM")
    # equipment and casework
    for cx in (15, 45):
        for px in (cx - 6, cx + 6):
            poly([(px - 0.75, 29.25), (px + 0.75, 29.25), (px + 0.75, 30.75), (px - 0.75, 30.75)], "A-EQPM", True)
        poly([(cx - 3.5, 22), (cx + 3.5, 22), (cx + 3.5, 38), (cx - 3.5, 38)], "A-EQPM", True)
    poly([(1, 53), (7, 53), (7, 57.5), (1, 57.5)], "A-EQPM", True)          # air compressor
    poly([(129, 23.8), (139.6, 23.8), (139.6, 25.8), (129, 25.8)], "A-FLOR-CASE", True)
    poly([(121, 33), (124, 33), (124, 36), (121, 36)], "A-EQPM", True)    # water heater
    # site: curb island, EV stalls, pavement edge
    poly([(128, -39), (187, -39), (187, -41), (128, -41)], "C-SITE-CURB", True)
    for k in range(7):
        x = 130.5 + 9 * k
        line((x, -41), (x, -59), "C-PKNG-STRP")
    poly([(-6, -64), (196, -64), (196, 86), (-6, 86)], "C-PVMT-EDGE", True)
    line((0, -30), (120, -30), "C-PVMT-EDGE")
    # room names
    for num, name, x0, y0, x1, y1, *_ in D.ROOMS:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        # label spots chosen clear of luminaires, sensors and panels on every plan sheet
        cx, cy = {"100": (60, 40.5), "101": (147, cy), "102": (128.3, 53.6), "103": (129.0, 39.0),
                  "104": (139, 49.3), "105": (153, 49.3), "106": (130, 17.3), "107": (150, 15.8),
                  "108": (150, 10.3)}.get(num, (cx, cy))
        h = 9 if num != "100" else 12
        words = name.split(" / ") if len(name) > 16 and num != "100" else [name]
        for i, w in enumerate(words):
            t = sp.add_text(w, dxfattribs={"layer": "A-AREA-IDEN", "height": h, "style": "E-TXT", "width": 0.8})
            t.set_placement(F(cx, cy + (len(words) - 1 - i) * 1.25 + 0.6), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
        t = sp.add_text(num, dxfattribs={"layer": "A-AREA-IDEN", "height": h, "style": "E-TXT-B", "width": 0.8})
        t.set_placement(F(cx, cy - 0.9), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    for s, x, y, h in [("FLEET EV PARKING", 157, -50, 9), ("GARAGE APRON", 60, -15, 9),
                       ("BAY 1", 15, 57, 9), ("BAY 2", 45, 57, 9), ("BAY 3", 75, 57, 9), ("BAY 4", 105, 57, 9)]:
        t = sp.add_text(s, dxfattribs={"layer": "A-AREA-IDEN", "height": h, "style": "E-TXT", "width": 0.8})
        t.set_placement(F(x, y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)


def floor_doc():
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
    draw_floor(msp, doc)
    ds = doc.dimstyles.new("ARCH96", dxfattribs={"dimscale": 96, "dimtxt": 0.09375, "dimasz": 0.0625,
                                                 "dimtsz": 0.04, "dimexo": 0.0625, "dimexe": 0.0625,
                                                 "dimgap": 0.03, "dimlunit": 4, "dimtad": 1, "dimtih": 0,
                                                 "dimtoh": 0, "dimtxsty": "E-TXT", "dimclrd": 8, "dimclre": 8})
    for p1, p2, base in [((0, 0), (160, 0), (0, -6)), ((0, 0), (0, 60), (-4, 0))]:
        angle = 0 if p1[1] == p2[1] else 90
        ft = abs(p2[0] - p1[0]) + abs(p2[1] - p1[1])
        d = msp.add_linear_dim(base=F(*base), p1=F(*p1), p2=F(*p2), angle=angle, dimstyle="ARCH96",
                               text=f"{ft:.0f}'-0\"", dxfattribs={"layer": "A-ANNO-DIMS"})
        d.render()
    return doc


if __name__ == "__main__":
    import sys
    floor_doc().saveas(sys.argv[1] if len(sys.argv) > 1 else "X-FLOOR.dxf")
