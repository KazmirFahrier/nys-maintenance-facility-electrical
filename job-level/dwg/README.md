# Drawing files

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

| File | What it is |
| --- | --- |
| [30/](30/), [60/](60/), [90/](90/), [100/](100/) | One DXF and one DWG per sheet at each milestone, named by sheet number: the DXF from the generator (AutoCAD 2018 DXF, model space in inches at full size) and the DWG (AutoCAD 2018) that AutoCAD built from it |
| [A1/](A1/) | The nine sheets Addendum No. 1 reissues, with their X-BASE: DXF only, until AutoCAD builds them (`build_jl.bat A1`) |
| X-BASE in each folder | The base floor and site plan for that milestone. The plan sheets attach X-BASE.dwg as an xref at 0,0 by relative path, so it resolves wherever the folder is copied, and a change to the base shows on every plan. Room names are not in the base: each plan sheet writes them at its own scale, clear of its own devices (abbreviated, or the number alone, in a small room with no clear spot) |
| [TB-ARCH-D_24x36.dxf](TB-ARCH-D_24x36.dxf) | The title block drawn on every sheet: ARCH D (36 x 24 in.) in paper space at 1:1, with the sheet fields blank |
| [NYS-E-Monochrome.ctb](NYS-E-Monochrome.ctb) | Color-dependent plot style: every color plots black at the object's lineweight, and existing work (color 8) is screened to 50% |
| [autocad-build-log.md](autocad-build-log.md) | What the AutoCAD build checked for every sheet, read from the console logs in [logs/](logs/) |

## Conventions

- Layers follow the U.S. National CAD Standard format, discipline-major-minor-status: E-LITE-N, E-POWR-E, E-POWR-D and so on. Status N is new work (color 5), E is existing to remain (color 8, plotted screened) and D is demolition (color 1, dashed). Title block and sheet text are on G-ANNO layers; revision clouds and their tags on E-ANNO-REVS.
- Plans are scaled through paper-space viewports, locked at their scale: 1/8 in. = 1 ft-0 in. for floor plans, 1/4 in. = 1 ft-0 in. for the enlarged plans, 1 in. = 20 ft for the site plan. Each drawing opens on its sheet layout.
- Page setup: ARCH D, 36 x 24 in., landscape, paper space at 1:1, plot style NYS-E-Monochrome.ctb, lineweights on.

## AutoCAD build

The DXFs are written by the Python in [src/](../src/) from one design model, and [acad/build_jl.ps1](../acad/build_jl.ps1) runs them through the AutoCAD Core Console of AutoCAD Electrical 2027. X-BASE is saved as DWG first. Each sheet is audited and fixed and its model-space annotation scale is set to the plan scale. On single-scale sheets the notes and room names become annotative text and the viewport takes the same annotation scale. AutoCAD counts every block, and each plan sheet gets a COUNT table in model space, left of the plan and outside the viewport. The sheet is plotted with NYS-E-Monochrome.ctb (the page setup is saved in the drawing) and saved as a 2018 DWG. Each DWG is then opened again read-only, audited, its xrefs listed and its annotative text and COUNT table counted. [src/jl_collect.py](../src/jl_collect.py) checks the logs, fails a sheet whose AutoCAD block count differs from its DXF, copies the DWGs here and joins the sheet PDFs into the milestone sets. The results are in [autocad-build-log.md](autocad-build-log.md).
