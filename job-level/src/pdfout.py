"""Small vector PDF writer for the sheet previews.

ezdxf's drawing frontend resolves viewports, blocks, xrefs, hatch patterns and linetypes; this backend writes the
resulting lines and fills as PDF paths. Text is written as real PDF text in Helvetica, which has the same advance
widths as the Arial used in the drawings, instead of thousands of glyph outlines. The files stay small and the
text can be searched and selected.

The AutoCAD build (acad/) plots the record PDFs; these are the stand-ins until it runs.
"""
import zlib
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing import pipeline as _pl
from ezdxf.addons.drawing.backend import BackendInterface
from ezdxf.addons.drawing.config import (Configuration, ColorPolicy, BackgroundPolicy, LineweightPolicy,
                                         TextPolicy)
from ezdxf.math import Matrix44, Vec2
from ezdxf.path import Command

CAP = 0.716  # cap height of Arial / Helvetica as a fraction of the em
PT = 72.0    # paper space is in inches

_orig_draw_text = _pl.RenderPipeline2d.draw_text


def _draw_text(self, text, transform, properties, cap_height, dxftype="TEXT"):
    be = self.backend
    if not hasattr(be, "draw_native_text"):
        return _orig_draw_text(self, text, transform, properties, cap_height, dxftype)
    if not text.strip() or self.config.text_policy == TextPolicy.IGNORE:
        return
    text = _pl.prepare_string_for_rendering(text, dxftype)
    m = Matrix44(transform)
    portal = self.clipping_portal
    if portal.is_active:
        # text outside a viewport is left out whole; text whose start point is inside is kept whole
        if portal.clip_point(Vec2(m.transform((0, 0, 0)))) is None:
            return
        m = portal.transform_matrix(m)
    font = properties.font or getattr(self, "default_font_face", None)
    be.draw_native_text(text, m, self.get_backend_properties(properties), cap_height, font)


_pl.RenderPipeline2d.draw_text = _draw_text

SUBST = {"≥": ">=", "≤": "<=", "Ω": "ohm", "φ": "PH", "√": "sqrt ", "Δ": "delta ", "▯": "?"}


def pdf_string(text):
    for a, b in SUBST.items():
        text = text.replace(a, b)
    raw = text.encode("cp1252", errors="replace")
    out = []
    for ch in raw:
        if ch in (0x28, 0x29, 0x5C):
            out.append("\\" + chr(ch))
        elif 32 <= ch < 127:
            out.append(chr(ch))
        else:
            out.append("\\%03o" % ch)
    return "(" + "".join(out) + ")"


def _rgb(color):
    c = color.lstrip("#")[:6]
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return f"{r:.3g} {g:.3g} {b:.3g}"


class PdfPageBackend(BackendInterface):
    def __init__(self, lw_scale=1.0, min_lw_pt=0.3):
        self.ops = []
        self.lw_scale = lw_scale
        self.min_lw = min_lw_pt
        self._stroke = self._fill = self._lw = None

    # ---- state -------------------------------------------------------------------------------------------------
    def configure(self, config):
        self.config = config

    def enter_entity(self, entity, properties):
        pass

    def exit_entity(self, entity):
        pass

    def set_background(self, color):
        pass

    def clear(self):
        self.ops = []

    def finalize(self):
        pass

    def _set_stroke(self, p):
        if p.color != self._stroke:
            self.ops.append(_rgb(p.color) + " RG")
            self._stroke = p.color
        lw = max(self.min_lw, p.lineweight * PT / 25.4 * self.lw_scale)
        if lw != self._lw:
            self.ops.append(f"{lw:.2f} w")
            self._lw = lw

    def _set_fill(self, p):
        if p.color != self._fill:
            self.ops.append(_rgb(p.color) + " rg")
            self._fill = p.color

    @staticmethod
    def _p(v):
        return f"{v.x * PT:.2f} {v.y * PT:.2f}"

    # ---- drawing -----------------------------------------------------------------------------------------------
    def draw_point(self, pos, properties):
        self._set_stroke(properties)
        self.ops.append(f"{self._p(pos)} m {self._p(pos)} l S")

    def draw_line(self, start, end, properties):
        self._set_stroke(properties)
        self.ops.append(f"{self._p(start)} m {self._p(end)} l S")

    def draw_solid_lines(self, lines, properties):
        self._set_stroke(properties)
        self.ops.append(" ".join(f"{self._p(s)} m {self._p(e)} l" for s, e in lines) + " S")

    def draw_path(self, path, properties):
        d = self._path_fixed(path)
        if d:
            self._set_stroke(properties)
            self.ops.append(d + " S")

    def draw_filled_paths(self, paths, properties):
        d = [self._path_fixed(p, close=True) for p in paths if len(p)]
        d = [x for x in d if x]
        if d:
            self._set_fill(properties)
            self.ops.append(" ".join(d) + " f*")

    def draw_filled_polygon(self, points, properties):
        v = points.vertices()
        if len(v) < 3:
            return
        self._set_fill(properties)
        self.ops.append(" ".join([self._p(v[0]) + " m"] + [self._p(p) + " l" for p in v[1:]]) + " h f*")

    def draw_image(self, image_data, properties):
        pass

    def _path_fixed(self, path, close=False):
        if len(path) == 0:
            return ""
        d = [self._p(path.start) + " m"]
        cur = path.start
        for cmd in path.commands():
            t = cmd.type
            if t == Command.MOVE_TO:
                if close:
                    d.append("h")
                d.append(self._p(cmd.end) + " m")
            elif t == Command.LINE_TO:
                d.append(self._p(cmd.end) + " l")
            elif t == Command.CURVE3_TO:
                c1 = cur + (cmd.ctrl - cur) * (2 / 3)
                c2 = cmd.end + (cmd.ctrl - cmd.end) * (2 / 3)
                d.append(f"{self._p(c1)} {self._p(c2)} {self._p(cmd.end)} c")
            elif t == Command.CURVE4_TO:
                d.append(f"{self._p(cmd.ctrl1)} {self._p(cmd.ctrl2)} {self._p(cmd.end)} c")
            cur = cmd.end
        if close:
            d.append("h")
        return " ".join(d)

    def draw_native_text(self, text, m, properties, cap_height, font):
        bold = bool(font is not None and (font.is_bold or "bd" in (font.filename or "").lower()))
        f = cap_height / CAP
        ux = m.transform_direction((1, 0, 0))
        uy = m.transform_direction((0, 1, 0))
        o = m.transform((0, 0, 0))
        a, b, c, d = (ux.x * f * PT, ux.y * f * PT, uy.x * f * PT, uy.y * f * PT)
        self._set_fill(properties)
        self.ops.append(f"BT /{'F2' if bold else 'F1'} 1 Tf {a:.4f} {b:.4f} {c:.4f} {d:.4f} "
                        f"{o.x * PT:.2f} {o.y * PT:.2f} Tm {pdf_string(text)} Tj ET")

    def content(self):
        return ("1 J 1 j\n" + "\n".join(self.ops)).encode("latin-1")


class PdfDoc:
    """Collects pages and writes a PDF 1.4 file with the two base-14 fonts it uses."""

    def __init__(self, title="", author="", subject=""):
        self.pages = []  # (w_pt, h_pt, content bytes)
        self.info = dict(Title=title, Author=author, Subject=subject, Producer="pdfout.py (ezdxf frontend)")

    def add_layout(self, doc, layout, width_in, height_in, cfg=None, lw_scale=1.0):
        be = PdfPageBackend(lw_scale=lw_scale)
        cfg = cfg or Configuration(color_policy=ColorPolicy.BLACK, background_policy=BackgroundPolicy.WHITE,
                                   lineweight_policy=LineweightPolicy.ABSOLUTE)
        Frontend(RenderContext(doc), be, config=cfg).draw_layout(layout, finalize=True)
        self.pages.append((width_in * PT, height_in * PT, be.content()))

    def save(self, path):
        objs = []

        def add(body):
            objs.append(body)
            return len(objs)

        cat = add(None)
        pages = add(None)
        f1 = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        f2 = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
        kids = []
        for w, h, content in self.pages:
            z = zlib.compress(content, 9)
            c = add(b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(z) + z + b"\nendstream")
            kids.append(add((f"<< /Type /Page /Parent {pages} 0 R /MediaBox [0 0 {w:.0f} {h:.0f}] "
                             f"/Resources << /Font << /F1 {f1} 0 R /F2 {f2} 0 R >> >> /Contents {c} 0 R >>"
                             ).encode()))
        objs[cat - 1] = f"<< /Type /Catalog /Pages {pages} 0 R >>".encode()
        objs[pages - 1] = (f"<< /Type /Pages /Count {len(kids)} /Kids [" + " ".join(f"{k} 0 R" for k in kids)
                           + "] >>").encode()
        info = add(("<< " + " ".join(f"/{k} {pdf_string(v)}" for k, v in self.info.items() if v) + " >>").encode())
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offs = []
        for i, body in enumerate(objs, 1):
            offs.append(len(out))
            out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
        xref = len(out)
        out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
        for o in offs:
            out += b"%010d 00000 n \n" % o
        out += (b"trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n"
                % (len(objs) + 1, cat, info, xref))
        with open(path, "wb") as fh:
            fh.write(out)
        return len(out)
