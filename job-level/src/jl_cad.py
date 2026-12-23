"""CAD framework for the job-level set: reuses the seven-sheet framework (../../src/cad.py) and adds
the job-level title block, milestone stamp, revision clouds tied to the 60 % review comments, and
the extra symbols (fire alarm, fuel island, grounding, standby power)."""
from math import cos, sin, pi
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
import re
import cad                                    # noqa: E402
from cad import _attdef, _ctext, _rect, _solid_poly, SHEET_W, SHEET_H, REPO_URL   # noqa: E402
import jl_model as JM                          # noqa: E402

cad.LAYERS.update({
    "E-FIRE-N": (1, "CONTINUOUS", 35), "E-FIRE-CIRC-N": (1, "DASHED", 25),
    "E-POWR-TEMP": (30, "DASHED2", 35), "E-ANNO-PHAS": (8, "CONTINUOUS", 13),
    "E-POWR-HAZD-N": (6, "PHANTOM", 35), "E-POWR-SEAL-N": (6, "CONTINUOUS", 35),
    "E-COMM-N": (4, "DASHED", 25), "E-GRND-BOND-N": (3, "DASHED", 25),
    "C-SITE-FUEL": (8, "CONTINUOUS", 25), "C-SITE-PAD": (8, "CONTINUOUS", 25),
    "A-WALL-EXST": (8, "CONTINUOUS", 25), "E-ANNO-STMP": (1, "CONTINUOUS", 50),
})

REVS = {"30": ("A", JM.STAGE_DATE["30"], "30% SCHEMATIC DESIGN SUBMISSION"),
        "60": ("B", JM.STAGE_DATE["60"], "60% DESIGN DEVELOPMENT SUBMISSION"),
        "90": ("C", JM.STAGE_DATE["90"], "90% CD SUBMISSION; 60% COMMENTS CLOUDED"),
        "100": ("0", JM.STAGE_DATE["100"], "ISSUED FOR BID (100%)"),
        JM.ADDENDUM: ("1", JM.STAGE_DATE[JM.ADDENDUM], "ADDENDUM NO. 1; CHANGES CLOUDED")}
STAMP = {"30": "30% SCHEMATIC DESIGN", "60": "60% DESIGN DEVELOPMENT", "90": "90% CONSTRUCTION DOCUMENTS",
         "100": "100% BID SET", JM.ADDENDUM: "ADDENDUM NO. 1"}


def _ngon(b, n, r, rot=0.0):
    b.add_lwpolyline([(r * cos(2 * pi * k / n + rot), r * sin(2 * pi * k / n + rot)) for k in range(n)],
                     close=True, dxfattribs={"layer": "0"})


def define_jl_blocks(doc):
    B = doc.blocks

    def blk(name):
        return B.new(name=name)

    def tagged(name, label, shape="circle", r=0.075, tag=True, fill=False):
        b = blk(name)
        if shape == "circle":
            b.add_circle((0, 0), r, dxfattribs={"layer": "0"})
        elif shape == "square":
            _rect(b, -r, -r, r, r)
        elif shape == "hex":
            _ngon(b, 6, r)
        elif shape == "tri":
            b.add_lwpolyline([(-r, -r * 0.7), (r, -r * 0.7), (0, r)], close=True, dxfattribs={"layer": "0"})
        if fill:
            _solid_poly(b, [(r * cos(a * pi / 8), r * sin(a * pi / 8)) for a in range(16)])
        if label:
            _ctext(b, label, (0, 0 if shape != "tri" else -0.02), 0.05 if len(label) < 3 else 0.04, bold=True)
        if tag:
            _attdef(b, "TAG", (r + 0.03, 0.05), 0.06)
            _attdef(b, "CKT", (r + 0.03, -0.06), 0.055)
        return b

    # fire alarm (NFPA 170 style shapes, simplified)
    tagged("FA-SD", "SD")
    tagged("FA-HD", "HD")
    tagged("FA-DD", "DD", "square")
    tagged("FA-PS", "F", "square")
    tagged("FA-MM", "M", "square", 0.06)
    tagged("FA-CM", "C", "square", 0.06)
    b = blk("FA-HS")
    _rect(b, -0.08, -0.06, 0.08, 0.06)
    b.add_lwpolyline([(-0.08, -0.06), (0.0, 0.06), (0.08, -0.06)], dxfattribs={"layer": "0"})
    _ctext(b, "HS", (0, -0.025), 0.04, bold=True)
    _attdef(b, "TAG", (0.11, 0.05), 0.06)
    _attdef(b, "CKT", (0.11, -0.06), 0.055)
    b = blk("FA-ST")
    _rect(b, -0.08, -0.06, 0.08, 0.06)
    _ctext(b, "S", (0, 0), 0.05, bold=True)
    _attdef(b, "TAG", (0.11, 0.05), 0.06)
    _attdef(b, "CKT", (0.11, -0.06), 0.055)
    b = blk("FA-FACP")
    _rect(b, -0.18, -0.1, 0.18, 0.1)
    _ctext(b, "FACP", (0, 0), 0.06, bold=True)
    _attdef(b, "TAG", (0, 0.17), 0.07, align="MC")
    # fuel island, grounding, standby power
    tagged("ESS", "ES", "circle", 0.08, fill=False)
    b = blk("SEAL")
    _rect(b, -0.045, -0.06, 0.045, 0.06)
    _solid_poly(b, [(-0.045, -0.06), (0.045, -0.06), (0.045, 0.06), (-0.045, 0.06)])
    _attdef(b, "TAG", (0.07, 0.0), 0.055)
    b = blk("GROD")
    b.add_circle((0, 0), 0.06, dxfattribs={"layer": "0"})
    b.add_line((-0.06, 0), (0.06, 0), dxfattribs={"layer": "0"})
    b.add_line((0, -0.06), (0, 0.06), dxfattribs={"layer": "0"})
    _attdef(b, "TAG", (0.09, 0.05), 0.06)
    b = blk("TESTWELL")
    b.add_circle((0, 0), 0.08, dxfattribs={"layer": "0"})
    b.add_circle((0, 0), 0.05, dxfattribs={"layer": "0"})
    _attdef(b, "TAG", (0.11, 0.05), 0.06)
    b = blk("GNDBAR")
    _rect(b, -0.12, -0.03, 0.12, 0.03)
    for k in range(-2, 3):
        b.add_circle((k * 0.045, 0), 0.012, dxfattribs={"layer": "0"})
    _attdef(b, "TAG", (0, 0.09), 0.06, align="MC")
    tagged("SENS-CO", "CO", "hex", 0.07)
    tagged("METER", "kWh", "circle", 0.08)
    tagged("CAMLOK", "CL", "square", 0.07)
    tagged("GEN", "G", "circle", 0.12)
    tagged("CTRL", "C", "hex", 0.07)
    b = blk("POLE")
    b.add_circle((0, 0), 0.05, dxfattribs={"layer": "0"})
    b.add_line((0.05, 0), (0.16, 0), dxfattribs={"layer": "0"})
    _rect(b, 0.16, -0.035, 0.28, 0.035)
    _attdef(b, "TAG", (0.0, 0.11), 0.06, align="MC")
    _attdef(b, "CKT", (0.0, -0.11), 0.055, align="MC")
    b = blk("ATS")
    _rect(b, -0.12, -0.08, 0.12, 0.08)
    _ctext(b, "ATS", (0, 0), 0.05, bold=True)
    _attdef(b, "TAG", (0, 0.14), 0.07, align="MC")


_orig_new_doc = cad.new_doc


def new_doc():
    doc = _orig_new_doc()
    for name, (col, lt, lw) in cad.LAYERS.items():
        if name not in doc.layers:
            doc.layers.add(name, color=col, linetype=lt, lineweight=lw)
    define_jl_blocks(doc)
    return doc


cad.new_doc = new_doc


class JLSheet(cad.Sheet):
    """A sheet of the job-level set at one milestone."""

    def __init__(self, number, title, scale_label, fname, stage, first="30", ms=96.0):
        super().__init__(number, title, scale_label, fname)
        self.stage = stage
        self.ms = ms                       # model units (in.) per paper inch for model text and symbols
        order = list(JM.ISSUES)
        self.revs = [REVS[s] for s in order[order.index(first):order.index(stage) + 1]]
        self.clouds = []
        self.doc.header["$TILEMODE"] = 0   # open on the sheet layout, not the Model tab

    def viewport(self, x0, y0, x1, y1, center_ft, scale=cad.PLAN_SCALE):
        """Plan viewport with its display locked, so zooming inside it can't change the sheet scale."""
        vp = super().viewport(x0, y0, x1, y1, center_ft, scale)
        vp.dxf.flags = vp.dxf.get("flags", 0) | 0x8000 | 0x4000   # always-on bit + VSF_LOCK_ZOOM
        return vp

    def mtext(self, s, x, y, h=0.08, layer="E-ANNO-TEXT", align="ML", rot=0, bold=False):
        t = self.msp.add_text(s, dxfattribs={"layer": layer, "height": h * self.ms, "rotation": rot,
                                             "style": "E-TXT-B" if bold else "E-TXT", "width": 0.85})
        t.set_placement(self.F(x, y), align=cad.ALIGN[align])
        return t

    def insert(self, block, x, y, layer, attribs=None, rot=0, paper=False, scale=None):
        if scale is None and not paper:
            scale = self.ms
        return super().insert(block, x, y, layer, attribs, rot, paper, scale)

    def mdim(self, p, q, offset, text=None, layer="E-ANNO-DETL", h=0.075):
        """Model-space dimension drawn with lines (feet), text above the dimension line."""
        from math import atan2, degrees, hypot
        (x0, y0), (x1, y1) = p, q
        L = hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy * offset, ux * offset
        a, b = (x0 + nx, y0 + ny), (x1 + nx, y1 + ny)
        self.mline(p, a, layer)
        self.mline(q, b, layer)
        self.mline(a, b, layer)
        k = 0.06 * self.ms / 12
        for (cx, cy) in (a, b):
            self.mline((cx - k * (ux + uy), cy - k * (uy - ux)), (cx + k * (ux + uy), cy + k * (uy - ux)), layer)
        ang = degrees(atan2(uy, ux))
        if ang > 90.1 or ang < -89.9:
            ang += 180
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        off = 0.07 * self.ms / 12
        sgn = 1 if offset >= 0 else -1
        self.mtext(text or ft_in(L), mx + nx / abs(offset or 1) * off * 0 - uy * off * sgn,
                   my + ux * off * sgn, h, layer, "MC", rot=ang)

    # --- revision clouds: 60 % review responses (90 % set only) and addendum changes (A1 only) ----
    def rc_cloud(self, x0, y0, x1, y1, comment, paper=True, label_at=None, arc=None):
        """Cloud a change made for review comment `comment` (shown only in the 90 % set)."""
        if self.stage == "90":
            self.cloud(x0, y0, x1, y1, "C", f"RC-{comment}", paper, label_at, arc)
            self.clouds.append(comment)

    def ad_cloud(self, x0, y0, x1, y1, item, paper=True, label_at=None, arc=None):
        """Cloud a change made by item `item` of Addendum No. 1 (shown only on the addendum's sheets)."""
        if self.stage == JM.ADDENDUM:
            self.cloud(x0, y0, x1, y1, REVS[JM.ADDENDUM][0], f"AD1-{item}", paper, label_at, arc)
            self.clouds.append(item)

    def cloud(self, x0, y0, x1, y1, rev, tag, paper=True, label_at=None, arc=None):
        if paper:
            pts = cloud_pts(x0, y0, x1, y1, arc or 0.35)
            self.ps.add_lwpolyline([(p[0], p[1], 0, 0, p[2]) for p in pts], format="xyseb", close=True,
                                   dxfattribs={"layer": "E-ANNO-REVS"})
            lx, ly = label_at or (x1 + 0.12, y1 - 0.05)
            self.insert("REVDELTA", lx + 0.1, ly, "E-ANNO-REVS", {"REV": rev}, paper=True, scale=1.3)
            self.T(tag, lx + 0.27, ly, 0.08, "ML", True, layer="E-ANNO-REVS")
        else:
            pts = cloud_pts(x0, y0, x1, y1, arc or 2.5)
            self.msp.add_lwpolyline([(p[0] * 12, p[1] * 12, 0, 0, p[2]) for p in pts], format="xyseb", close=True,
                                    dxfattribs={"layer": "E-ANNO-REVS"})
            lx, ly = label_at or (x1 + 1.0, y1 - 0.5)
            self.insert("REVDELTA", lx, ly, "E-ANNO-REVS", {"REV": rev})
            self.mtext(tag, lx + 1.4, ly, 0.08, "E-ANNO-REVS", "ML", bold=True)

    # --- title block --------------------------------------------------------------------------------
    def title_block(self, desc_lines=()):
        R, T, L = self.R, self.T, self.L
        lay = "G-ANNO-TTLB"
        R(0.25, 0.25, SHEET_W - 0.25, SHEET_H - 0.25, lay, lw=70)
        x0, x1 = SHEET_W - 0.25 - 4.75, SHEET_W - 0.25
        R(x0, 0.25, x1, SHEET_H - 0.25, lay, lw=50)
        cx, w = x0 + 0.15, 4.45
        y = SHEET_H - 0.55
        T("SELF-DIRECTED PORTFOLIO PROJECT", cx, y, 0.13, bold=True, layer="G-ANNO-TEXT")
        T("Fictional facility, owner and data. Not for construction.", cx, y - 0.24, 0.09, layer="G-ANNO-TEXT",
          maxw=w)
        L(x0, y - 0.42, x1, y - 0.42, lay)
        y -= 0.72
        for s, h, b in [("ELECTRICAL REHABILITATION", 0.17, True), ("AND FLEET CHARGING", 0.17, True),
                        ("STATE VEHICLE MAINTENANCE FACILITY", 0.12, True),
                        ("Near Albany, New York.  Project EM-2027-014", 0.095, False),
                        ("Owner: a New York State agency (fictional)", 0.09, False)]:
            T(s, cx, y, h, bold=b, layer="G-ANNO-TEXT", maxw=w)
            y -= 0.3 if h > 0.15 else 0.21
        L(x0, y + 0.03, x1, y + 0.03, lay)
        y -= 0.3
        T("CONTRACT E - ELECTRICAL", cx, y, 0.16, bold=True, layer="G-ANNO-TEXT")
        y -= 0.2
        T("Separate prime contract (State Finance Law 135)", cx, y, 0.085, layer="G-ANNO-TEXT", maxw=w)
        y -= 0.16
        L(x0, y, x1, y, lay)
        y -= 0.24
        T("CODE BASIS", cx, y, 0.1, bold=True, layer="G-ANNO-TEXT")
        for s in ["2025 Building, Existing Building, Fire and Energy",
                  "  Conservation Construction Codes of NYS",
                  "NFPA 70 (NEC) 2023; NFPA 70E 2024; IEEE 1584-2018",
                  "NFPA 72 (fire alarm); NFPA 110 (generator)",
                  "National Grid ESB 750 (service)"]:
            y -= 0.17
            T(s, cx, y, 0.082, layer="G-ANNO-TEXT", maxw=w)
        y -= 0.2
        L(x0, y + 0.06, x1, y + 0.06, lay)
        y -= 0.14
        T("DESIGNED AND DRAWN", cx, y, 0.1, bold=True, layer="G-ANNO-TEXT")
        y -= 0.19
        T("K. Fahrier, AutoCAD Electrical 2027", cx, y, 0.088, layer="G-ANNO-TEXT")
        y -= 0.17
        T(REPO_URL, cx, y, 0.08, layer="G-ANNO-TEXT", maxw=w)
        y -= 0.2
        L(x0, y + 0.06, x1, y + 0.06, lay)
        y -= 0.12
        T("REVISIONS", cx, y, 0.1, bold=True, layer="G-ANNO-TEXT")
        rows = [("REV", "DATE", "DESCRIPTION")] + list(self.revs)
        while len(rows) < 5:
            rows.append(("", "", ""))
        self.table(x0 + 0.1, y - 0.1, [0.4, 0.95, 3.1], rows, rh=0.2, h=0.075, layer="G-ANNO-TTLB")
        # milestone stamp
        sy = 5.3
        R(x0 + 0.15, sy, x1 - 0.15, sy + 0.62, "E-ANNO-STMP", lw=50)
        stamp = STAMP[self.stage] + ("" if self.stage == JM.ADDENDUM else " SUBMISSION")
        T(stamp, (x0 + x1) / 2, sy + 0.42, 0.12, "MC", True, layer="E-ANNO-STMP", maxw=w - 0.1)
        T(f"{JM.STAGE_DATE[self.stage]}  -  NOT FOR CONSTRUCTION" if JM.stage_n(self.stage) < 100 else
          f"{JM.STAGE_DATE[self.stage]}  -  FOR BIDDING, NOT FOR CONSTRUCTION", (x0 + x1) / 2, sy + 0.18, 0.085, "MC",
          layer="E-ANNO-STMP", maxw=w - 0.1)
        L(x0, 4.9, x1, 4.9, lay)
        for i, s in enumerate(desc_lines):
            T(s, cx, 4.65 - i * 0.18, 0.085, layer="G-ANNO-TEXT", maxw=w)
        L(x0, 3.45, x1, 3.45, lay)
        T("SHEET TITLE", cx, 3.25, 0.09, bold=True, layer="G-ANNO-TEXT")
        for i, s in enumerate(self.title.split("\n")):
            T(s, cx, 2.95 - i * 0.3, 0.2, bold=True, layer="G-ANNO-TEXT", maxw=w)
        T("SCALE: " + self.scale_label, cx, 2.1, 0.09, layer="G-ANNO-TEXT", maxw=w)
        T(f"ISSUE: {self.revs[-1][0]}  {self.revs[-1][1]}", cx, 1.9, 0.09, layer="G-ANNO-TEXT", maxw=w)
        L(x0, 1.75, x1, 1.75, lay)
        T("SHEET", cx, 1.55, 0.09, bold=True, layer="G-ANNO-TEXT")
        T(self.number, x0 + 2.375, 0.9, 0.6, "MC", True, layer="G-ANNO-TEXT")


def ft_in(feet):
    """Feet as an architectural string, to the nearest inch."""
    tot = int(round(feet * 12))
    return f"{tot // 12}'-{tot % 12}\""


def cloud_pts(x0, y0, x1, y1, arc):
    """Closed revision cloud as (x, y, bulge) vertices."""
    pts = []
    for (ax, ay), (bx, by) in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)),
                               ((x0, y1), (x0, y0))]:
        length = abs(bx - ax) + abs(by - ay)
        n = max(2, int(round(length / arc)))
        for k in range(n):
            t = k / n
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, -0.6))
    return pts


def frame(s, x0, y0, x1, y1, num, title, scale="NOT TO SCALE"):
    """Detail or view frame with its bubble and title along the bottom."""
    s.R(x0, y0, x1, y1, "E-ANNO-DETL", lw=25)
    s.C(x0 + 0.35, y0 + 0.35, 0.2, "E-ANNO-SYMB", lw=35)
    s.T(str(num), x0 + 0.35, y0 + 0.35, 0.15, "MC", True)
    s.T(title, x0 + 0.65, y0 + 0.42, 0.12, "ML", True, maxw=x1 - x0 - 0.8)
    s.T("SCALE: " + scale, x0 + 0.65, y0 + 0.22, 0.08, "ML")
    s.L(x0 + 0.6, y0 + 0.33, x1 - 0.15, y0 + 0.33, "E-ANNO-SYMB", lw=35)


def notes(s, title, lines, x, y, w, h=0.085, dy=0.155, wrap=None):
    """Notes list; with `wrap` (characters) each item wraps with a hanging indent."""
    import textwrap
    s.T(title, x, y, 0.11, "BL", True)
    y -= 0.22
    for ln in lines:
        parts = textwrap.wrap(ln, wrap) if wrap else [ln]
        for i, p in enumerate(parts):
            s.T(("   " if i else "") + p, x, y, h, "ML", maxw=w)
            y -= dy
        if wrap:
            y -= dy * 0.25
    return y


def wrap_text(text, width, h, bold=False):
    """Greedy word wrap using the framework's text-width estimate."""
    words = str(text).split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cad.text_width(t, h, 0.85, bold) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def wtable(s, x, y, cols, rows, h=0.075, title=None, aligns=None, header_rows=1, pad=0.05, layer="E-ANNO-TABL",
           th=0.11, bold_rows=(), min_rh=0.17, title_gap=0.12):
    """Table whose cells wrap to their column width; rows grow to fit. Top-left at (x, y); returns bottom y."""
    lh = h * 1.55
    W = sum(cols)
    if title:
        s.T(title, x, y + title_gap, th, "BL", True)
    wrapped, heights = [], []
    for i, row in enumerate(rows):
        bold = i < header_rows or i in bold_rows
        cells = [wrap_text(v, w - 2 * pad, h, bold) for v, w in zip(row, cols)]
        wrapped.append(cells)
        heights.append(max(min_rh, max(len(c) for c in cells) * lh + 2 * pad - (lh - h) * 0.6))
    total = sum(heights)
    s.R(x, y - total, x + W, y, layer, lw=35)
    tops = [y - sum(heights[:i]) for i in range(len(heights) + 1)]
    s.wt = dict(x=x, y=y, w=W, rows=[(tops[i], tops[i + 1]) for i in range(len(heights))],
                top=y + (title_gap + th + 0.06 if title else 0.0), bottom=y - total)
    cy = y
    for i, (cells, rh) in enumerate(zip(wrapped, heights)):
        if i:
            s.L(x, cy, x + W, cy, layer, lw=35 if i == header_rows else 13)
        cx = x
        for j, (lines, w) in enumerate(zip(cells, cols)):
            al = (aligns[j] if aligns else "ML") if i >= header_rows else "MC"
            px = cx + pad if al == "ML" else (cx + w / 2 if al == "MC" else cx + w - pad)
            n = len(lines)
            top = cy - rh / 2 + (n - 1) * lh / 2
            for k, ln in enumerate(lines):
                if ln:
                    s.T(ln, px, top - k * lh, h, al, i < header_rows or i in bold_rows, layer="E-ANNO-TEXT",
                        maxw=w - 2 * pad + 0.02)
            cx += w
        cy -= rh
    cx = x
    for w in cols[:-1]:
        cx += w
        s.L(cx, y, cx, y - total, layer, lw=13)
    return y - total


def cloud_table(s, comment, rows=None, pad=0.1, label="R", addendum=False):
    """Cloud a whole table drawn by wtable (title included) or the given row indexes of it, for a 60 % review
    comment or, with `addendum`, for an item of Addendum No. 1."""
    t = s.wt
    if rows:
        top = t["rows"][min(rows)][0]
        bot = t["rows"][max(rows)][1]
    else:
        top, bot = t["top"], t["bottom"]
    x0, x1 = t["x"] - pad, t["x"] + t["w"] + pad
    (s.ad_cloud if addendum else s.rc_cloud)(x0, bot - pad, x1, top + pad, comment, arc=0.2 if addendum else None,
                                             label_at=(x1 + 0.12, top) if label == "R" else (x0 - 0.75, top))


def wnotes(s, title, lines, x, y, w, h=0.09, dy=None, gap=0.06, th=0.11):
    """Notes wrapped to a width in paper inches, hanging indent; returns the y below the last line."""
    dy = dy or h * 1.75
    if title:
        s.T(title, x, y, th, "BL", True)
        y -= th + 0.14
    for ln in lines:
        m = re.match(r"^(\d+\.|[A-Z]-\d+\.?|-)\s+", ln)
        ind = 0.0
        if m:
            ind = cad.text_width(m.group(0), h) + 0.02
        parts = wrap_text(ln, w - ind, h)
        first = parts[0]
        s.T(first, x, y, h, "ML", maxw=w)
        rest = wrap_text(ln[len(first):].strip(), w - ind, h) if len(parts) > 1 else []
        for p_ in rest:
            y -= dy
            s.T(p_, x + ind, y, h, "ML", maxw=w - ind)
        y -= dy + gap
    return y


# Text widths from the Arial metrics (the seven-sheet estimate runs about 15 % short on mixed-case text).
from ezdxf.fonts import fonts as _fonts                                   # noqa: E402
# macOS names the bold face "Arial Bold.ttf"; without this ezdxf falls back to a regular-weight font for the
# drawings' arialbd.ttf style, which understates bold text widths. Windows has arialbd.ttf and skips this.
_fonts.font_manager.add_synonyms({"Arial Bold.ttf": "arialbd.ttf"}, reverse=False)
_FONT = {False: _fonts.make_font("arial.ttf", 1.0), True: _fonts.make_font("arialbd.ttf", 1.0)}


def real_text_width(s, h, wf=0.85, bold=False):
    return _FONT[bool(bold)].text_width(str(s)) * h * wf


cad.text_width = real_text_width
