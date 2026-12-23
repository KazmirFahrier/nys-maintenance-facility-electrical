# AutoCAD build scripts

These scripts turn the generated DXFs in [../dwg/](../dwg/README.md) into the published sheets: an AutoCAD 2018 DWG and a PDF for every sheet of every milestone, and for the sheets of Addendum No. 1. They run headless in the AutoCAD Core Console (accoreconsole.exe) that comes with AutoCAD Electrical 2027.

| File | What it does |
| --- | --- |
| [build_jl.bat](build_jl.bat) | Starts a build: `build_jl.bat` for all four milestones, `build_jl.bat 30` for one, or `build_jl.bat A1` for the sheets Addendum No. 1 reissues |
| [build_jl.ps1](build_jl.ps1) | Copies the project plot style into the user's AutoCAD plot style folder, then runs each milestone: X-BASE first, then every sheet, then a read-only audit of every DWG. Each run goes to a new `runs\<time>\` folder; a drawing that waits at a prompt is stopped after 5 minutes and the run moves on |
| [jl_xref.scr](jl_xref.scr) | X-BASE: audit and fix, then save as 2018 DWG next to the sheets, so their relative xref path resolves |
| [jl_sheet.scr](jl_sheet.scr) | A sheet: audit and fix; set the model-space annotation scale to the viewport's scale (1/8 in., 1/4 in. or 1 in. = 20 ft); plot the layout to PDF on ARCH full bleed D with NYS-E-Monochrome.ctb and keep that page setup in the drawing; save as 2018 DWG |
| [jl_audit.scr](jl_audit.scr) | The saved DWG, reopened read-only: audit without fixing, list the xrefs, report the layout it opens on and the AutoCAD release |

Run the build as the Windows user who uses AutoCAD; accoreconsole does not work as SYSTEM. [../../acad/runas_user.ps1](../../acad/runas_user.ps1) starts a .bat in that user's session through a one-off scheduled task. Then copy the run folder back and check it with [../src/jl_collect.py](../src/jl_collect.py), which copies the DWGs into dwg/, joins the PDFs into the milestone sets and writes the build log, `dwg/autocad-build-log.md`.

The sheets of Addendum No. 1 have not been through this build yet: [../milestones/A1/](../milestones/A1/addendum-01.md) holds a PDF drawn by the Python code. Run `build_jl.bat A1`, then `jl_collect.py <run folder> A1`, to replace it with AutoCAD's plot and add the DWGs.
