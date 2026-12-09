"""CAD framework: layers, text styles, attribute blocks, paper-space title block.

Model space is in inches at full size (1 ft = 12 units).  Plans are viewed in a
paper-space viewport at 1/8 in. = 1 ft-0 in. (1:96).  Block geometry is defined
in paper inches and inserted at scale 96 in model space (scale 1 in the legend).
Model-space TEXT on E-* layers is converted to annotative text by the AutoCAD
build script (acad/anno.lsp logic inside each .scr).
"""
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.math import Vec2

SHEET_W, SHEET_H = 36.0, 24.0
PLAN_SCALE = 96.0
FT = 12.0
REPO_URL = "github.com/KazmirFahrier/nys-maintenance-facility-electrical"
ISSUE_DATE = "2026-12-09"

# NCS-style layers: name -> (ACI colour, linetype, lineweight 1/100 mm)
LAYERS = {
    "A-WALL": (8, "CONTINUOUS", 25), "G-XREF": (7, "CONTINUOUS", 18), "A-WALL-PATT": (8, "CONTINUOUS", 13), "A-DOOR": (8, "CONTINUOUS", 18),
    "A-GLAZ": (8, "CONTINUOUS", 18), "A-AREA-IDEN": (8, "CONTINUOUS", 18), "A-EQPM": (8, "DASHED", 18),
    "A-FLOR-CASE": (8, "CONTINUOUS", 18), "A-ANNO-DIMS": (8, "CONTINUOUS", 13),
    "C-PKNG-STRP": (8, "CONTINUOUS", 18), "C-SITE-CURB": (8, "CONTINUOUS", 25), "C-PVMT-EDGE": (8, "DASHED", 18),
    "E-LITE-N": (5, "CONTINUOUS", 35), "E-LITE-E": (8, "CONTINUOUS", 25), "E-LITE-D": (1, "DASHED", 25),
    "E-LITE-EMER-N": (1, "CONTINUOUS", 35), "E-LITE-CTRL-N": (3, "CONTINUOUS", 25),
    "E-LITE-ZONE-N": (3, "DASHED2", 25), "E-LITE-CIRC-N": (5, "CONTINUOUS", 25),
    "E-POWR-N": (5, "CONTINUOUS", 35), "E-POWR-E": (8, "CONTINUOUS", 25), "E-POWR-D": (1, "DASHED", 25),
    "E-POWR-EQPM-N": (5, "CONTINUOUS", 35), "E-POWR-CIRC-N": (5, "CONTINUOUS", 25),
    "E-POWR-UNDR-N": (5, "DASHED", 35), "E-POWR-CLRN-N": (8, "DASHED2", 13), "E-POWR-CLAS-N": (6, "PHANTOM", 25),
    "E-GRND-N": (3, "CONTINUOUS", 35), "E-ANNO-TEXT": (7, "CONTINUOUS", 18), "E-ANNO-NOTE": (7, "CONTINUOUS", 18),
    "E-ANNO-SYMB": (7, "CONTINUOUS", 18), "E-ANNO-TABL": (7, "CONTINUOUS", 18), "E-ANNO-KEYN": (7, "CONTINUOUS", 18),
    "E-ANNO-REVS": (1, "CONTINUOUS", 35), "E-ANNO-DETL": (7, "CONTINUOUS", 25),
    "E-DIAG-N": (7, "CONTINUOUS", 35), "E-DIAG-FUTR": (8, "DASHED", 25),
    "G-ANNO-TTLB": (7, "CONTINUOUS", 35), "G-ANNO-TEXT": (7, "CONTINUOUS", 18), "G-ANNO-VPRT": (8, "CONTINUOUS", 13),
}

ALIGN = {"ML": TA.MIDDLE_LEFT, "MC": TA.MIDDLE_CENTER, "MR": TA.MIDDLE_RIGHT, "BL": TA.BOTTOM_LEFT,
         "BC": TA.BOTTOM_CENTER, "TL": TA.TOP_LEFT, "TC": TA.TOP_CENTER, "BR": TA.BOTTOM_RIGHT}
WARN = []


def text_width(s, h, wf=0.85, bold=False):
    """Conservative Arial width estimate (caps-heavy text)."""
    k = 0.0
    for ch in s:
        if ch in " .,:;'|!il1()[]/-":
            k += 0.36
        elif ch.isupper() or ch in "MW%&@#":
            k += 0.76
        elif ch.isdigit():
            k += 0.62
        else:
            k += 0.62
    return k * h * wf * (1.06 if bold else 1.0)


def new_doc():
    doc = ezdxf.new("R2018", setup=True)
    doc.header["$INSUNITS"] = 1
    doc.header["$MEASUREMENT"] = 0
    doc.header["$LTSCALE"] = 0.5
    doc.header["$PSLTSCALE"] = 1
    doc.header["$LUNITS"] = 4
    doc.styles.add("E-TXT", font="arial.ttf", dxfattribs={"width": 0.85})
    doc.styles.add("E-TXT-B", font="arialbd.ttf", dxfattribs={"width": 0.85})
    known = {l.dxf.name.upper() for l in doc.linetypes}
    for name, (col, lt, lw) in LAYERS.items():
        assert lt.upper() in known, lt
        doc.layers.add(name, color=col, linetype=lt, lineweight=lw)
    define_blocks(doc)
    return doc


# --------------------------------------------------------------------------
# Blocks (paper-inch geometry)
# --------------------------------------------------------------------------
def _attdef(b, tag, pos, h=0.07, align="ML", invisible=False, default=""):
    a = b.add_attdef(tag, pos, dxfattribs={"height": h, "style": "E-TXT", "width": 0.85, "layer": "0"})
    a.set_placement(pos, align=ALIGN[align])
    a.dxf.text = default
    if invisible:
        a.dxf.flags = 1
    return a


def _ctext(b, s, pos, h=0.05, align="MC", bold=False):
    t = b.add_text(s, dxfattribs={"height": h, "style": "E-TXT-B" if bold else "E-TXT", "width": 0.85,
                                  "layer": "0"})
    t.set_placement(pos, align=ALIGN[align])


def _rect(b, x0, y0, x1, y1):
    b.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": "0"})


def _solid_poly(b, pts):
    h = b.add_hatch(color=256, dxfattribs={"layer": "0"})
    h.paths.add_polyline_path(pts, is_closed=True)


def define_blocks(doc):
    B = doc.blocks

    def blk(name):
        return B.new(name=name)

    def lum_tags(b, dx):
        _attdef(b, "TYPE", (dx, 0.045), 0.07)
        _attdef(b, "CKT", (dx, -0.06), 0.06)
        _attdef(b, "ZONE", (dx, -0.15), 0.05, invisible=True)

    b = blk("LUM-A")
    b.add_circle((0, 0), 0.085, dxfattribs={"layer": "0"})
    for s in (1, -1):
        b.add_line((-0.06, -0.06 * s), (0.06, 0.06 * s), dxfattribs={"layer": "0"})
    lum_tags(b, 0.11)
    b = blk("LUM-AE")
    b.add_circle((0, 0), 0.085, dxfattribs={"layer": "0"})
    _solid_poly(b, [(0.085 * __import__("math").cos(a / 10 * 3.14159), 0.085 * __import__("math").sin(a / 10 * 3.14159))
                    for a in range(0, 11)])
    for s in (1, -1):
        b.add_line((-0.06, -0.06 * s), (0.06, 0.06 * s), dxfattribs={"layer": "0"})
    lum_tags(b, 0.11)
    b = blk("LUM-B")
    _rect(b, -0.25, -0.125, 0.25, 0.125)
    b.add_line((-0.25, -0.125), (0.25, 0.125), dxfattribs={"layer": "0"})
    lum_tags(b, 0.28)
    b = blk("LUM-C")
    _rect(b, -0.25, -0.04, 0.25, 0.04)
    b.add_line((-0.25, 0), (0.25, 0), dxfattribs={"layer": "0"})
    lum_tags(b, 0.28)
    b = blk("LUM-D")
    _rect(b, -0.125, -0.125, 0.125, 0.125)
    b.add_line((-0.125, -0.125), (0.125, 0.125), dxfattribs={"layer": "0"})
    lum_tags(b, 0.15)
    b = blk("EXIT")
    _rect(b, -0.09, -0.06, 0.09, 0.06)
    _solid_poly(b, [(-0.09, -0.06), (0.09, -0.06), (0, 0.06)])
    _attdef(b, "TYPE", (0.12, 0.04), 0.06, default="X")
    _attdef(b, "CKT", (0.12, -0.05), 0.06)
    b = blk("EMU")
    _rect(b, -0.09, -0.04, 0.09, 0.04)
    b.add_circle((-0.05, 0.075), 0.035, dxfattribs={"layer": "0"})
    b.add_circle((0.05, 0.075), 0.035, dxfattribs={"layer": "0"})
    _attdef(b, "TYPE", (0.12, 0.04), 0.06, default="EM")
    _attdef(b, "CKT", (0.12, -0.05), 0.06)
    # existing fixtures (shown on the demolition plan)
    b = blk("LUM-E-HID")
    b.add_circle((0, 0), 0.085, dxfattribs={"layer": "0"})
    _ctext(b, "MH", (0, 0), 0.05)
    _attdef(b, "TYPE", (0.11, 0.03), 0.06)
    b = blk("LUM-E-2X4")
    _rect(b, -0.25, -0.125, 0.25, 0.125)
    _ctext(b, "F", (0, 0), 0.07)
    _attdef(b, "TYPE", (0.28, 0.03), 0.06)
    b = blk("LUM-E-2X2")
    _rect(b, -0.125, -0.125, 0.125, 0.125)
    _ctext(b, "F", (0, 0), 0.07)
    _attdef(b, "TYPE", (0.15, 0.03), 0.06)
    b = blk("LUM-E-STRIP")
    _rect(b, -0.25, -0.04, 0.25, 0.04)
    _attdef(b, "TYPE", (0.28, 0.03), 0.06)
    b = blk("EXIT-E")
    _rect(b, -0.09, -0.06, 0.09, 0.06)
    _ctext(b, "X", (0, 0), 0.07)
    _attdef(b, "TYPE", (0.12, 0.03), 0.06)

    # receptacles: duplex symbol = circle with two parallel lines
    def rec(name, label=None, filled=False):
        b = blk(name)
        b.add_circle((0, 0), 0.055, dxfattribs={"layer": "0"})
        if filled:
            _solid_poly(b, [(0.055 * __import__("math").cos(a * 3.14159 / 8), 0.055 * __import__("math").sin(a * 3.14159 / 8))
                            for a in range(16)])
        for dy in (0.022, -0.022):
            b.add_line((-0.1, dy), (0.1, dy), dxfattribs={"layer": "0"})
        if label:
            _ctext(b, label, (0, 0.11), 0.05, bold=True)
        _attdef(b, "CKT", (0.12, -0.06), 0.06)
        return b
    rec("REC-DUP")
    rec("REC-GFI", "GFI")
    rec("REC-WP", "WP")
    rec("REC-DED", "D", filled=True)
    b = blk("REC-CR")
    b.add_circle((0, 0), 0.07, dxfattribs={"layer": "0"})
    _ctext(b, "CR", (0, 0), 0.06, bold=True)
    _attdef(b, "CKT", (0.1, -0.08), 0.06)
    b = blk("REC-650")
    b.add_circle((0, 0), 0.07, dxfattribs={"layer": "0"})
    for dy in (0.03, -0.03):
        b.add_line((-0.12, dy), (0.12, dy), dxfattribs={"layer": "0"})
    b.add_line((-0.04, -0.08), (0.04, 0.08), dxfattribs={"layer": "0"})
    _attdef(b, "CKT", (0.14, -0.07), 0.06)
    # equipment connection, motor, disconnect
    b = blk("EQ-CONN")
    b.add_lwpolyline([(0.075 * __import__("math").cos(a * 3.14159 / 3), 0.075 * __import__("math").sin(a * 3.14159 / 3))
                      for a in range(6)], close=True, dxfattribs={"layer": "0"})
    _ctext(b, "J", (0, 0), 0.06, bold=True)
    _attdef(b, "TAG", (0.1, 0.05), 0.07)
    _attdef(b, "CKT", (0.1, -0.06), 0.06)
    b = blk("EQ-MOTOR")
    b.add_circle((0, 0), 0.075, dxfattribs={"layer": "0"})
    _ctext(b, "M", (0, 0), 0.07, bold=True)
    _attdef(b, "TAG", (0.1, 0.05), 0.07)
    _attdef(b, "CKT", (0.1, -0.06), 0.06)
    b = blk("DISC")
    _rect(b, -0.06, -0.04, 0.06, 0.04)
    b.add_line((-0.06, -0.04), (0.06, 0.04), dxfattribs={"layer": "0"})
    b = blk("PANEL")
    _rect(b, -0.5, -0.5, 0.5, 0.5)
    _solid_poly(b, [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5)])
    _attdef(b, "TAG", (0, 0.75), 0.08, align="MC")
    b = blk("EVSE")
    _rect(b, -0.08, -0.08, 0.08, 0.08)
    _ctext(b, "EV", (0, 0), 0.06, bold=True)
    _attdef(b, "TAG", (0.11, 0.05), 0.07)
    _attdef(b, "CKT", (0.11, -0.06), 0.06)
    for nm, lab in (("SENS-OS", "OS"), ("SENS-DS", "DS"), ("SENS-VS", "VS"), ("SW-LV", "LV"), ("SW-1P", "S")):
        b = blk(nm)
        b.add_circle((0, 0), 0.06, dxfattribs={"layer": "0"})
        _ctext(b, lab, (0, 0), 0.05, bold=True)
        _attdef(b, "ZONE", (0.08, -0.07), 0.055)
    b = blk("HOMERUN")
    b.add_line((0, 0), (0.22, 0), dxfattribs={"layer": "0"})
    _solid_poly(b, [(0.22, 0.03), (0.3, 0), (0.22, -0.03)])
    _attdef(b, "CKT", (0.05, 0.06), 0.06)
    b = blk("KEYNOTE")
    b.add_lwpolyline([(0.075 * __import__("math").cos(a * 3.14159 / 3 + 0.5236),
                       0.075 * __import__("math").sin(a * 3.14159 / 3 + 0.5236)) for a in range(6)],
                     close=True, dxfattribs={"layer": "0"})
    _attdef(b, "NUM", (0, 0), 0.065, align="MC")
    b = blk("REVDELTA")
    b.add_lwpolyline([(-0.09, -0.06), (0.09, -0.06), (0, 0.1)], close=True, dxfattribs={"layer": "0"})
    _attdef(b, "REV", (0, -0.015), 0.06, align="MC")
    b = blk("XFMR")
    _rect(b, -0.4, -0.4, 0.4, 0.4)
    b.add_circle((-0.12, 0), 0.15, dxfattribs={"layer": "0"})
    b.add_circle((0.12, 0), 0.15, dxfattribs={"layer": "0"})
    _attdef(b, "TAG", (0, 0.55), 0.08, align="MC")
    b = blk("HANDHOLE")
    _rect(b, -0.12, -0.08, 0.12, 0.08)
    _ctext(b, "HH", (0, 0), 0.06, bold=True)


# --------------------------------------------------------------------------
class Sheet:
    def __init__(self, number, title, scale_label, fname, rev=None):
        self.doc = new_doc()
        self.msp = self.doc.modelspace()
        self.number, self.title, self.scale_label, self.fname = number, title, scale_label, fname
        self.revs = rev or [("0", ISSUE_DATE, "ISSUED FOR BID")]
        self.ps = self.doc.layouts.new(number)
        self.ps.page_setup(size=(SHEET_W, SHEET_H), margins=(0, 0, 0, 0), units="inch",
                           name="ARCH full bleed D (36.00 x 24.00 Inches)", device="DWG To PDF.pc3")
        self.doc.layouts.delete("Layout1")

    # ---------------- model space helpers (feet in, inches out) -------------
    @staticmethod
    def F(x, y):
        return (x * FT, y * FT)

    def mline(self, p, q, layer, lw=None):
        a = {"layer": layer}
        if lw:
            a["lineweight"] = lw
        self.msp.add_line(self.F(*p), self.F(*q), dxfattribs=a)

    def mpoly(self, pts, layer, closed=False, lw=None):
        a = {"layer": layer}
        if lw:
            a["lineweight"] = lw
        self.msp.add_lwpolyline([self.F(*p) for p in pts], close=closed, dxfattribs=a)

    def mtext(self, s, x, y, h=0.08, layer="E-ANNO-TEXT", align="ML", rot=0, bold=False):
        """Model text, height in PAPER inches; converted to annotative in AutoCAD."""
        t = self.msp.add_text(s, dxfattribs={"layer": layer, "height": h * PLAN_SCALE, "rotation": rot,
                                             "style": "E-TXT-B" if bold else "E-TXT", "width": 0.85})
        t.set_placement(self.F(x, y), align=ALIGN[align])
        return t

    def insert(self, block, x, y, layer, attribs=None, rot=0, paper=False, scale=None):
        sp = self.ps if paper else self.msp
        k = scale if scale is not None else (1.0 if paper else PLAN_SCALE)
        pt = (x, y) if paper else self.F(x, y)
        r = sp.add_blockref(block, pt, dxfattribs={"layer": layer, "xscale": k, "yscale": k, "rotation": rot})
        if attribs is not None or list(self.doc.blocks.get(block).attdefs()):
            r.add_auto_attribs(attribs or {})
            for a in r.attribs:
                a.dxf.layer = layer
        return r

    # ---------------- paper space helpers -------------------------------
    def T(self, s, x, y, h=0.1, align="ML", bold=False, layer="E-ANNO-TEXT", maxw=None, rot=0):
        h = max(h, 0.08)
        wf = 0.85
        if maxw:
            w = text_width(s, h, wf, bold)
            if w > maxw:
                wf = 0.85 * maxw / w
                if wf < 0.55:
                    WARN.append(f"{self.number}: text too long ({w:.2f}>{maxw:.2f}): {s[:60]}")
                    wf = 0.55
        t = self.ps.add_text(s, dxfattribs={"layer": layer, "height": h, "style": "E-TXT-B" if bold else "E-TXT",
                                            "width": wf, "rotation": rot})
        t.set_placement((x, y), align=ALIGN[align])
        return t

    def L(self, x0, y0, x1, y1, layer="E-ANNO-DETL", lw=None, lt=None):
        a = {"layer": layer}
        if lw:
            a["lineweight"] = lw
        if lt:
            a["linetype"] = lt
        self.ps.add_line((x0, y0), (x1, y1), dxfattribs=a)

    def P(self, pts, layer="E-ANNO-DETL", closed=False, lw=None, lt=None):
        a = {"layer": layer}
        if lw:
            a["lineweight"] = lw
        if lt:
            a["linetype"] = lt
        self.ps.add_lwpolyline(pts, close=closed, dxfattribs=a)

    def R(self, x0, y0, x1, y1, layer="E-ANNO-DETL", lw=None, lt=None, fill=None):
        self.P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, True, lw, lt)
        if fill is not None:
            h = self.ps.add_hatch(color=fill, dxfattribs={"layer": layer})
            h.paths.add_polyline_path([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], is_closed=True)

    def C(self, x, y, r, layer="E-ANNO-DETL", lw=None):
        a = {"layer": layer}
        if lw:
            a["lineweight"] = lw
        self.ps.add_circle((x, y), r, dxfattribs=a)

    def hatch(self, pts, layer="E-ANNO-DETL", pattern=None, scale=0.05, color=None):
        h = self.ps.add_hatch(color=color if color is not None else 256, dxfattribs={"layer": layer})
        if pattern:
            h.set_pattern_fill(pattern, scale=scale)
        h.paths.add_polyline_path(pts, is_closed=True)

    def table(self, x, y, cols, rows, rh=0.16, h=0.075, header_rows=1, layer="E-ANNO-TABL", aligns=None,
              title=None, th=0.11, bold_rows=()):
        """Grid table, top-left at (x, y). cols: widths. rows: list of lists of strings."""
        W = sum(cols)
        if title:
            self.T(title, x, y + 0.12, th, "BL", True)
        n = len(rows)
        self.R(x, y - n * rh, x + W, y, layer, lw=35)
        for i in range(1, n):
            self.L(x, y - i * rh, x + W, y - i * rh, layer, lw=35 if i == header_rows else 13)
        cx = x
        for w in cols[:-1]:
            cx += w
            self.L(cx, y, cx, y - n * rh, layer, lw=13)
        for i, row in enumerate(rows):
            cx = x
            for j, (w, v) in enumerate(zip(cols, row)):
                al = (aligns[j] if aligns else "ML") if i >= header_rows else "MC"
                px = cx + 0.05 if al == "ML" else (cx + w / 2 if al == "MC" else cx + w - 0.05)
                if v:
                    self.T(str(v), px, y - (i + 0.5) * rh, h, al, i < header_rows or i in bold_rows,
                           maxw=w - 0.08)
                cx += w
        return y - n * rh

    def viewport(self, x0, y0, x1, y1, center_ft, scale=PLAN_SCALE):
        w, h = x1 - x0, y1 - y0
        vp = self.ps.add_viewport(center=((x0 + x1) / 2, (y0 + y1) / 2), size=(w, h),
                                  view_center_point=self.F(*center_ft), view_height=h * scale)
        vp.dxf.layer = "G-ANNO-VPRT"
        vp.dxf.status = 2
        return vp

    # ---------------- title block ----------------------------------------
    def title_block(self, desc_lines=()):
        R, T, L = self.R, self.T, self.L
        lay = "G-ANNO-TTLB"
        R(0.25, 0.25, SHEET_W - 0.25, SHEET_H - 0.25, lay, lw=70)
        x0 = SHEET_W - 0.25 - 4.75
        x1 = SHEET_W - 0.25
        R(x0, 0.25, x1, SHEET_H - 0.25, lay, lw=50)
        cx = x0 + 0.15
        w = 4.45
        y = SHEET_H - 0.55
        T("SELF-DIRECTED PORTFOLIO PROJECT", cx, y, 0.13, bold=True, layer="G-ANNO-TEXT")
        T("Fictional facility. Not for construction.", cx, y - 0.24, 0.09, layer="G-ANNO-TEXT")
        L(x0, y - 0.42, x1, y - 0.42, lay)
        y -= 0.7
        for s, h, b in [("ELECTRICAL REHABILITATION", 0.17, True), ("STATE VEHICLE MAINTENANCE", 0.17, True),
                        ("FACILITY", 0.17, True), ("9,600 sq ft, near Albany, New York", 0.1, False),
                        ("Owner: New York State agency (fictional)", 0.09, False)]:
            T(s, cx, y, h, bold=b, layer="G-ANNO-TEXT", maxw=w)
            y -= 0.3 if h > 0.12 else 0.2
        L(x0, y + 0.02, x1, y + 0.02, lay)
        y -= 0.22
        T("CODE BASIS", cx, y, 0.1, bold=True, layer="G-ANNO-TEXT")
        for s in ["2025 Building Code and Existing Building Code of NYS",
                  "NFPA 70 National Electrical Code, 2023 edition",
                  "2025 Energy Conservation Construction Code of NYS", "IES recommended illuminance"]:
            y -= 0.18
            T(s, cx, y, 0.085, layer="G-ANNO-TEXT", maxw=w)
        y -= 0.22
        L(x0, y + 0.08, x1, y + 0.08, lay)
        y -= 0.12
        T("DESIGNED AND DRAWN", cx, y, 0.1, bold=True, layer="G-ANNO-TEXT")
        y -= 0.2
        T("K. Fahrier, AutoCAD Electrical 2027", cx, y, 0.09, layer="G-ANNO-TEXT")
        y -= 0.18
        T(REPO_URL, cx, y, 0.085, layer="G-ANNO-TEXT", maxw=w)
        y -= 0.22
        L(x0, y + 0.08, x1, y + 0.08, lay)
        # revision block
        y -= 0.12
        T("REVISIONS", cx, y, 0.1, bold=True, layer="G-ANNO-TEXT")
        y -= 0.1
        top = y
        rows = [("REV", "DATE", "DESCRIPTION")] + list(self.revs)
        while len(rows) < 5:
            rows.append(("", "", ""))
        self.table(x0 + 0.1, top, [0.4, 0.95, 3.1], rows, rh=0.2, h=0.08, layer="G-ANNO-TTLB")
        # lower block
        L(x0, 4.9, x1, 4.9, lay)
        for i, s in enumerate(desc_lines):
            T(s, cx, 4.65 - i * 0.18, 0.085, layer="G-ANNO-TEXT", maxw=w)
        L(x0, 3.45, x1, 3.45, lay)
        T("SHEET TITLE", cx, 3.25, 0.09, bold=True, layer="G-ANNO-TEXT")
        for i, s in enumerate(self.title.split("\n")):
            T(s, cx, 2.95 - i * 0.3, 0.2, bold=True, layer="G-ANNO-TEXT", maxw=w)
        T("SCALE: " + self.scale_label, cx, 2.1, 0.09, layer="G-ANNO-TEXT", maxw=w)
        T(f"ISSUE: {self.revs[-1][2]}  {self.revs[-1][1]}", cx, 1.9, 0.09, layer="G-ANNO-TEXT", maxw=w)
        L(x0, 1.75, x1, 1.75, lay)
        T("SHEET", cx, 1.55, 0.09, bold=True, layer="G-ANNO-TEXT")
        T(self.number, x0 + 2.375, 0.9, 0.6, "MC", True, layer="G-ANNO-TEXT")

    def save(self, path, embed_xref=None):
        for vp in self.ps.query("VIEWPORT"):
            if vp.dxf.id == 1:          # the layout's own paper-space viewport must stay on layer 0
                vp.dxf.layer = "0"
        self.doc.saveas(path)
        return path
