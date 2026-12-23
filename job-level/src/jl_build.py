"""Build the job-level sheets for each milestone and for Addendum No. 1.

usage: python jl_build.py [30 60 90 100 A1] [--pdf] [--png] [--only E-601,E-602]

With no stage named it builds all five.  A1 is the addendum: only the sheets it reissues (jl_diagrams.REISSUED).
For each stage:
  job-level/dwg/<stage>/X-BASE.dxf and one DXF per sheet (plans attach X-BASE as an xref), for the AutoCAD build;
  --pdf  a vector PDF of the set rendered from the DXFs (xref embedded): job-level/milestones/<stage>/
         <stage>pct_Electrical_Set.pdf (Addendum-01_Drawings.pdf for A1) until the AutoCAD build has put DWGs in
         dwg/<stage>/ (the published set is then AutoCAD's, joined by jl_collect.py), job-level/build/pdf/ after that;
  --png  job-level/milestones/<stage>/previews/*.png at 60 dpi.
"""
import sys
from pathlib import Path
import jl_cad  # noqa: F401  (puts ../../src on the path first)
import cad
import jl_floor
import jl_model as JM
import jl_plans
import jl_diagrams
import jl_schedules
import jl_details

ROOT = Path(__file__).resolve().parents[1]
BUILDERS = {}
for name, f in jl_plans.PLAN_BUILDERS.items():
    BUILDERS[name] = (lambda f: lambda out, st, embed: f(out, st, embed))(f)
for mod in (jl_diagrams.DIAG_BUILDERS, jl_schedules.SCHED_BUILDERS, jl_details.DETAIL_BUILDERS):
    for name, f in mod.items():
        BUILDERS[name] = (lambda f: lambda out, st, embed: f(out, st))(f)


def build(stage, embed, out, only=None):
    out.mkdir(parents=True, exist_ok=True)
    if not embed:
        jl_floor.base_doc(stage).saveas(out / "X-BASE.dxf")
    made = []
    for num, title in jl_diagrams.sheets_in(stage):
        if only and num not in only:
            continue
        s = BUILDERS[num](out, stage, embed)
        made.append((num, s.fname))
    return made


def plot_style(path):
    """NYS-E-Monochrome.ctb: every color plots black at the object's lineweight, except existing work
    (layers ending -E, color 8), which plots black screened to 50 %."""
    from ezdxf.addons import acadctb
    ctb = acadctb.new_ctb()
    ctb.description = "Job-level electrical set: monochrome, existing work screened 50 %"
    for aci in range(1, 256):
        st = ctb[aci]
        st.color = (0, 0, 0)
        st.screen = 50 if aci in (8, 9, 250, 251, 252, 253, 254) else 100
    # ezdxf's own save() packs the header with native longs, 8 bytes each on macOS, which AutoCAD cannot read;
    # write the 4-byte little-endian header the format needs.
    import zlib
    from io import StringIO
    from struct import pack
    mem = StringIO()
    ctb.write_content(mem)
    # ezdxf writes black as color=0xC2000000 with color_policy=1, which AutoCAD reads as "use object color"
    # (the first test plots came out in color). Write it the way AutoCAD's own monochrome.ctb does:
    # color=-16777216 (0xFF000000, black) with color_policy=5 (dithering + explicit color), no mode_color.
    import re
    body = mem.getvalue()
    body = re.sub(r"^  color=-?\d+$", "  color=-16777216", body, flags=re.M)
    body = re.sub(r"^  mode_color=-?\d+\n", "", body, flags=re.M)
    body = re.sub(r"^  color_policy=\d+$", "  color_policy=5", body, flags=re.M)
    comp = zlib.compress(body.encode())
    with open(path, "wb") as f:
        f.write(b"PIAFILEVERSION_2.0,CTBVER1,compress\r\npmzlibcodec")
        f.write(pack("<LLL", zlib.adler32(comp), len(body), len(comp)))
        f.write(comp)
    return path


def title_block_template(path):
    """The ARCH D (24 x 36 in.) title block as drawn on every sheet, with blank sheet fields."""
    s = jl_cad.JLSheet("E-000", "SHEET TITLE", "AS NOTED", path.stem, "100")
    s.revs = [("", "", "")]
    s.title_block(desc_lines=["Sheet description"])
    s.save(path)
    return path


STAGE_NAME = {"30": "30% schematic design submission", "60": "60% design development submission",
              "90": "90% construction documents submission", "100": "100% bid set",
              JM.ADDENDUM: "Addendum No. 1, reissued sheets"}


def _paper(doc):
    return [l for l in doc.layouts if l.name != "Model"][0]


def render(stage, made, src, pdf=None, png=None):
    import ezdxf
    if pdf:
        import pdfout
        pd = pdfout.PdfDoc(title=f"{JM.PROJECT['name']}, {JM.PROJECT['facility']}: {STAGE_NAME[stage]}",
                           author="K. Fahrier", subject=f"Project {JM.PROJECT['number']}, Contract E (Electrical)")
        for num, fname in made:
            doc = ezdxf.readfile(src / f"{fname}.dxf")
            pd.add_layout(doc, _paper(doc), 36, 24)
        size = pd.save(pdf)
        print(f"  {pdf.name}: {len(made)} sheets, {size / 1e6:.2f} MB")
    if png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from ezdxf.addons.drawing import RenderContext, Frontend
        from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
        from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, LineweightPolicy
        cfg = Configuration(color_policy=ColorPolicy.BLACK, background_policy=BackgroundPolicy.WHITE,
                            lineweight_policy=LineweightPolicy.ABSOLUTE, lineweight_scaling=0.6)
        png.mkdir(parents=True, exist_ok=True)
        for num, fname in made:
            doc = ezdxf.readfile(src / f"{fname}.dxf")
            fig = plt.figure(figsize=(36, 24))
            ax = fig.add_axes([0, 0, 1, 1])
            Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(_paper(doc))
            ax.set_xlim(0, 36)
            ax.set_ylim(0, 24)
            fig.set_size_inches(36, 24)
            fig.savefig(png / f"{fname}.png", dpi=60)
            plt.close(fig)
        print(f"  {len(made)} previews -> {png}")


if __name__ == "__main__":
    args = sys.argv[1:]
    stages = [a for a in args if a in JM.ISSUES] or list(JM.ISSUES)
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    plot_style(ROOT / "dwg" / "NYS-E-Monochrome.ctb")
    title_block_template(ROOT / "dwg" / "TB-ARCH-D_24x36.dxf")
    for st in stages:
        dwg = ROOT / "dwg" / st
        made = build(st, False, dwg, only)
        print(f"{JM.label(st)}: {len(made)} sheets -> {dwg}")
        if any(dwg.glob("*.dwg")):
            print(f"  the DWGs in dwg/{st}/ are from the last AutoCAD build: rebuild them if the drawings changed")
        if "--pdf" in args or "--png" in args:
            tmp = ROOT / "build" / "_embed" / st
            made_e = build(st, True, tmp, only)
            ms = ROOT / "milestones" / st
            ms.mkdir(parents=True, exist_ok=True)
            pdf_dir = ROOT / "build" / "pdf" if any(dwg.glob("*.dwg")) else ms
            pdf_dir.mkdir(parents=True, exist_ok=True)
            render(st, made_e, tmp, pdf=(pdf_dir / JM.set_pdf(st)) if "--pdf" in args else None,
                   png=(ms / "previews") if "--png" in args else None)
    if cad.WARN:
        print("\n".join(sorted(set(cad.WARN))))
