"""Bring an AutoCAD build of the job-level sets into the repository.

usage: python jl_collect.py <run folder> [30 60 90 100 A1] [--check]

<run folder> is a copy of job-level\\runs\\<time>\\ from Windows, written by ../acad/build_jl.ps1, with
<stage>/{dwg,pdf,log} in it and, if it was copied too, the build.log of that run. For each stage found
(or each stage named) the build is checked first:
  - every sheet has a DWG and a one-page 36 x 24 in. PDF, and no drawing timed out;
  - AUDIT on the reopened DWG found no errors, and it opens on its sheet layout;
  - each plan sheet loaded X-BASE from its own folder, both when built and when reopened;
  - every sheet was plotted with NYS-E-Monochrome.ctb.
Unless --check is given, and only if every check passed, it then
  - copies the DWGs (the sheets and X-BASE) into dwg/<stage>/, next to the DXFs;
  - joins the sheet PDFs in sheet-index order into milestones/<stage>/<stage>pct_Electrical_Set.pdf (pdfunite),
    or milestones/A1/Addendum-01_Drawings.pdf for the sheets of Addendum No. 1;
  - keeps the logs in dwg/logs/<stage>/ with a summary.json, and rewrites dwg/autocad-build-log.md from them.
Exits 1 when a check fails.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import jl_cad  # noqa: F401  (puts ../../src on the path first)
import jl_diagrams
import jl_model as JM

ROOT = Path(__file__).resolve().parents[1]
STYLE = "NYS-E-Monochrome.ctb"
# Each plan sheet (one that attaches X-BASE) gets an AutoCAD COUNT table in model space, beside the plan and
# outside every viewport (jl_sheet.scr, COUNTTABLE). Sheets built before the tables were added have none.
REQUIRE_COUNT_TABLE = True


def tool(name):
    found = shutil.which(name) or (f"/opt/homebrew/bin/{name}" if Path(f"/opt/homebrew/bin/{name}").exists() else None)
    if not found:
        raise SystemExit(f"{name} not found (poppler)")
    return found


def text(path):
    """accoreconsole writes UTF-16 through a byte stream: drop the NULs and CRs."""
    if not path.exists():
        return ""
    return path.read_bytes().replace(b"\x00", b"").replace(b"\r", b"").decode("latin-1")


def pdf_info(path):
    out = subprocess.run([tool("pdfinfo"), str(path)], capture_output=True, text=True).stdout
    pages = re.search(r"^Pages:\s+(\d+)", out, re.M)
    size = re.search(r"^Page size:\s+([\d.]+) x ([\d.]+) pts", out, re.M)
    return (int(pages.group(1)) if pages else 0,
            (round(float(size.group(1)) / 72, 2), round(float(size.group(2)) / 72, 2)) if size else (0, 0))


def sheets(stage):
    """(sheet number, file stem, has the X-BASE xref) in sheet-index order, from the DXFs in dwg/<stage>/."""
    folder = ROOT / "dwg" / stage
    stems = [p.stem for p in folder.glob("*.dxf") if p.stem != "X-BASE"]
    out = []
    for num, _title in jl_diagrams.sheets_in(stage):
        match = [s for s in stems if s.startswith(num + "_")]
        if len(match) != 1:
            raise SystemExit(f"{stage}%: expected one DXF for {num}, found {match}")
        xref = b"X-BASE.dwg" in (folder / f"{match[0]}.dxf").read_bytes()
        out.append((num, match[0], xref))
    return out


def scale_text(m):
    """'1:96, 1/8" = 1'-0"' for a plan sheet, 'paper space only' for a sheet without a model viewport."""
    if not m:
        return "not reported"
    r = float(m.group(1))
    return "paper space only" if abs(r - 1) < 1e-6 else f"1:{r:g}, {m.group(2).strip()}"


def check(run, stage, build_log):
    """Check one stage of a run. Returns (summary dict, list of failures)."""
    sd = run / stage
    fails, rows = [], []
    if not sd.is_dir():
        return None, [f"{stage}%: {sd} not found"]
    xb = text(sd / "log" / "X-BASE.log")
    if not (sd / "dwg" / "X-BASE.dwg").exists():
        fails.append(f"{stage}% X-BASE: no DWG")
    if not re.search(r"^Total errors found \d+ fixed \d+", xb, re.M):
        fails.append(f"{stage}% X-BASE: no AUDIT result in the log")
    xa = re.search(r"^Total errors found (\d+)", text(sd / "log" / "X-BASE.audit.log"), re.M)
    if not xa or xa.group(1) != "0":
        fails.append(f"{stage}% X-BASE: AUDIT on the reopened DWG: " + (f"{xa.group(1)} errors" if xa else "no result"))
    timeouts, cur = set(), None
    for line in build_log.splitlines():
        m = re.match(r"=== (\w+)% ", line)
        if m:
            cur = m.group(1)
        m = re.search(r"TIMEOUT after \d+ s, stopped: (\S+)", line)
        if m:
            timeouts.add((cur, Path(m.group(1)).stem))
    version = None
    for num, stem, xref in sheets(stage):
        t = text(sd / "log" / f"{stem}.log")
        a = text(sd / "log" / f"{stem}.audit.log")
        dwg, pdf = sd / "dwg" / f"{stem}.dwg", sd / "pdf" / f"{stem}.pdf"
        bad = []
        if (stage, stem) in timeouts:
            bad.append("timed out")
        if not dwg.exists():
            bad.append("no DWG")
        pages, size = pdf_info(pdf) if pdf.exists() else (0, (0, 0))
        if pages != 1 or size != (36.0, 24.0):
            bad.append(f"PDF {pages} page(s) {size[0]} x {size[1]} in.")
        fix = re.search(r"^Total errors found (\d+) fixed (\d+)", t, re.M)
        aud = re.search(r"^Total errors found (\d+) fixed (\d+)", a, re.M)
        if not aud or aud.group(1) != "0":
            bad.append("AUDIT on the reopened DWG: " + (f"{aud.group(1)} errors" if aud else "no result"))
        style = re.search(r'^PLOT STYLE ([^"\s]+)', t, re.M)
        if not style or style.group(1) != STYLE:
            bad.append("plot style " + (style.group(1) if style else "not reported"))
        # each princ line is followed on the same line by its echoed return value, "\n...": stop there
        scale = re.search(r'^SHEET \S+  VIEWPORT SCALE 1:([\d.]+)  ANNOTATION SCALE (.*?)"\\nSHEET', t, re.M)
        opened = re.search(r'^OPENED (\S+)  LAYOUT (\S+)  VERSION (.*?)"\\nOPENED', a, re.M)
        if not opened or opened.group(2) != num:
            bad.append("opens on layout " + (opened.group(2) if opened else "unknown"))
        if opened:
            exe = re.search(r"\\(AutoCAD [^\\]+)\\accoreconsole\.exe", a)
            version = (exe.group(1) if exe else "AutoCAD") + f" Core Console, ACADVER {opened.group(3).strip()}"
        if xref:
            built = re.search(r'^"X-BASE" loaded: (.*)$', t, re.M)
            reopened = re.search(r'^"X-BASE" loaded: (.*)$', a, re.M)
            if not built or not built.group(1).lower().endswith("\\dxf\\x-base.dwg"):
                bad.append("X-BASE not loaded when built")
            if not reopened or not reopened.group(1).lower().endswith("\\dwg\\x-base.dwg"):
                bad.append("X-BASE not loaded when reopened")
        ann = re.search(r"^ANNOTATIVE TEXT CONVERTED: (\d+)", t, re.M)
        ann_re = re.search(r"^ANNOTATIVE TEXT IN MODEL: (\d+)", a, re.M)
        acad_n = {m.group(1): int(m.group(2)) for m in re.finditer(r"^COUNT (\S+) (\d+)", t, re.M)}
        dxf_n = dxf_counts(ROOT / "dwg" / stage / f"{stem}.dxf")
        miss = sorted(k for k in set(acad_n) | set(dxf_n) if acad_n.get(k, 0) != dxf_n.get(k, 0))
        if not acad_n and dxf_n:
            bad.append("no AutoCAD block count")
        elif miss:
            bad.append("block counts differ from the DXF: " + ", ".join(miss[:5]))
        if ann and (not ann_re or ann_re.group(1) != ann.group(1)):
            bad.append(f"annotative text: {ann.group(1)} converted, "
                       f"{ann_re.group(1) if ann_re else 'none'} found in the reopened DWG")
        placed = re.search(r"^COUNT TABLE PLACED (\S+) SCALE (\d+)", t, re.M)
        tables = re.search(r"^COUNT TABLES IN MODEL: (\d+)", a, re.M)
        cells = re.findall(r"^TABLE TEXT \d+ (.*?)(?:\"\\n.*)?$", a, re.M)
        named = sorted(k for k in dxf_n if any(k == c.strip() for c in cells))
        if REQUIRE_COUNT_TABLE and "X-BASE" in dxf_n:
            if not placed:
                bad.append("no COUNT table placed")
            elif not tables or tables.group(1) != "1":
                bad.append(f"COUNT tables in the reopened DWG: {tables.group(1) if tables else 'none'}")
        fails += [f"{stage}% {num}: {b}" for b in bad]
        rows.append({
            "sheet": num, "file": stem,
            "dwg_kb": round(dwg.stat().st_size / 1024) if dwg.exists() else 0,
            "pdf": f"{pages} p., {size[0]:g} x {size[1]:g} in.",
            "audit_built": f"{fix.group(1)} found, {fix.group(2)} fixed" if fix else "no result",
            "audit_reopened": f"{aud.group(1)} errors" if aud else "no result",
            "xref": "-" if not xref else ("NOT loaded" if any("X-BASE" in b for b in bad) else "loaded"),
            "scale": scale_text(scale),
            "style": style.group(1) if style else "?",
            "annotative": int(ann.group(1)) if ann else None,
            "counted": f"{sum(acad_n.values())} in {len(acad_n)} blocks, {len(miss)} differ" if acad_n else "-",
            "annotative_reopened": int(ann_re.group(1)) if ann_re else None,
            "count_table": (f"yes, {len(named)} block names listed" if placed and tables and tables.group(1) == "1"
                            else "-"),
            "ok": not bad,
        })
    stamp = run.name
    return {"stage": stage, "run": stamp, "version": version, "sheets": rows}, fails


def dxf_counts(path):
    """Model-space block references by name in the DXF the sheet was built from (the AutoCAD log must match)."""
    import collections
    import ezdxf
    if not path.exists():
        return {}
    return dict(collections.Counter(e.dxf.name for e in ezdxf.readfile(path).modelspace().query("INSERT")))


def collect(run, stage, summary):
    sd = run / stage
    dst = ROOT / "dwg" / stage
    for f in sorted((sd / "dwg").glob("*.dwg")):
        shutil.copyfile(f, dst / f.name)
    order = [sd / "pdf" / f"{r['file']}.pdf" for r in summary["sheets"]]
    ms = ROOT / "milestones" / stage
    ms.mkdir(parents=True, exist_ok=True)
    out = ms / JM.set_pdf(stage)
    subprocess.run([tool("pdfunite"), *map(str, order), str(out)], check=True)
    pages, _ = pdf_info(out)
    logs = ROOT / "dwg" / "logs" / stage
    if logs.exists():
        shutil.rmtree(logs)
    logs.mkdir(parents=True)
    for f in sorted((sd / "log").glob("*.log")):
        (logs / f.name).write_text(text(f), encoding="utf-8")
    summary["set_pdf"] = {"file": out.name, "pages": pages, "mb": round(out.stat().st_size / 1e6, 2)}
    (logs / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(f"  {stage}%: {len(summary['sheets'])} DWGs and X-BASE -> dwg/{stage}/, {out.name} ({pages} pages, "
          f"{summary['set_pdf']['mb']} MB)")


def build_log_md():
    """dwg/autocad-build-log.md from every dwg/logs/<stage>/summary.json."""
    sums = []
    for st in JM.ISSUES:
        p = ROOT / "dwg" / "logs" / st / "summary.json"
        if p.exists():
            sums.append(json.loads(p.read_text()))
    if not sums:
        return
    lines = ["# AutoCAD build log", "",
             "> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are "
             "fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.",
             "",
             "Each DXF in this folder was opened in the AutoCAD Core Console (accoreconsole.exe, installed with "
             "AutoCAD Electrical 2027) by "
             "[build_jl.ps1](../acad/build_jl.ps1), audited and fixed, given its annotation scale, plotted with "
             f"{STYLE} and saved as an AutoCAD 2018 DWG. On each single-scale sheet the model-space notes and room "
             "names became annotative text at the sheet scale, and the viewport took the same annotation scale. "
             "AutoCAD counted every block in model space, and the count had to match the DXF the sheet was built "
             "from. Each plan sheet got a COUNT table (COUNTTABLE) in model space, left of the plan and outside the "
             "viewport, so it is in the DWG but not on the plot. Each DWG was then opened again read-only, audited, "
             "its xrefs listed and its annotative text and COUNT table counted. The table is read from the console "
             "logs in [logs/](logs/).", ""]
    for s in sums:
        n_ok = sum(r["ok"] for r in s["sheets"])
        lines += ["## Addendum No. 1" if s["stage"] == JM.ADDENDUM else f"## {s['stage']}% set", "",
                  f"Run {s['run']}, {s['version'] or 'AutoCAD version not reported'}. {n_ok} of {len(s['sheets'])} "
                  f"sheets passed every check. Set PDF: [{s['set_pdf']['file']}](../milestones/{s['stage']}/"
                  f"{s['set_pdf']['file']}), {s['set_pdf']['pages']} pages, {s['set_pdf']['mb']} MB.", "",
                  "| Sheet | DWG | PDF | AUDIT when built | AUDIT reopened | X-BASE xref | Viewport, annotation scale | Annotative text | Blocks counted by AutoCAD | COUNT table | Plot style |",
                  "| --- | ---: | --- | --- | --- | --- | --- | ---: | --- | --- | --- |"]
        for r in s["sheets"]:
            lines.append(f"| [{r['sheet']}]({s['stage']}/{r['file']}.dwg) | {r['dwg_kb']} KB | {r['pdf']} | "
                         f"{r['audit_built']} | {r['audit_reopened']} | {r['xref']} | {r['scale']} | "
                         f"{'-' if r.get('annotative') is None else r['annotative']} | {r.get('counted', '-')} | "
                         f"{r.get('count_table', '-')} | {r['style']} |")
        lines.append("")
    (ROOT / "dwg" / "autocad-build-log.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote dwg/autocad-build-log.md")


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    run = Path(args[0]).resolve()
    stages = [a for a in args[1:] if a in JM.ISSUES] or [s for s in JM.ISSUES if (run / s).is_dir()]
    build_log = text(run / "build.log")
    results, fails = [], []
    for st in stages:
        summary, f = check(run, st, build_log)
        fails += f
        if summary:
            results.append(summary)
            ok = sum(r["ok"] for r in summary["sheets"])
            print(f"{st}%: {ok} of {len(summary['sheets'])} sheets pass")
    for f in fails:
        print("FAIL", f)
    if fails:
        return 1
    if "--check" not in argv:
        for summary in results:
            collect(run, summary["stage"], summary)
        build_log_md()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
