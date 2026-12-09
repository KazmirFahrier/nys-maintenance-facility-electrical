"""Build every DXF sheet, the xref, and preview PNGs (preview embeds the xref).

usage: python build.py <dxf_dir> [<preview_dir>]
"""
import sys
from pathlib import Path
import floor
import plans
import diagrams
import cad

out = Path(sys.argv[1] if len(sys.argv) > 1 else "../dxf")
prev = Path(sys.argv[2]) if len(sys.argv) > 2 else None
out.mkdir(parents=True, exist_ok=True)

floor.floor_doc().saveas(out / "X-FLOOR.dxf")
builders = [
    lambda o, e: diagrams.e001(o),
    lambda o, e: plans.ed101(o, e),
    lambda o, e: plans.e101(o, e),
    lambda o, e: plans.e102(o, e),
    lambda o, e: diagrams.e501(o),
    lambda o, e: diagrams.e601(o),
    lambda o, e: diagrams.e602(o),
    lambda o, e: plans.e102(o, e, record=True),
]
for b in builders:
    b(out, False)
if cad.WARN:
    print("\n".join(sorted(set(cad.WARN))))

if prev:
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy
    tmp = prev / "_embed"
    tmp.mkdir(parents=True, exist_ok=True)
    for b in builders:
        b(tmp, True)
    cfg = Configuration(color_policy=ColorPolicy.BLACK, background_policy=BackgroundPolicy.WHITE)
    DPI = 60
    only = sys.argv[3:] if len(sys.argv) > 3 else None
    for f in sorted(tmp.glob("*.dxf")):
        if only and not any(o in f.stem for o in only):
            continue
        doc = ezdxf.readfile(f)
        lay = [l for l in doc.layouts if l.name != "Model"][0]
        fig = plt.figure(figsize=(36, 24))
        ax = fig.add_axes([0, 0, 1, 1])
        Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(lay)
        fig.set_size_inches(36, 24)
        fig.savefig(prev / (f.stem + ".png"), dpi=DPI)
        plt.close(fig)
        print("preview", f.stem)
