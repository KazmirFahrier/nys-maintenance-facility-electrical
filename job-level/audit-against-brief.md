# Audit against the project description

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional.
> Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

This is a requirement-by-requirement check of both sets in this repository against the Google Doc "AutoCAD
Project Description: NYS Engineer Trainee (Electrical)", both tabs, as last modified 2026-12-09 19:34 UTC
(revision 5). It was re-checked on 2026-12-10, before Addendum No. 1 (last section). The seven-sheet set has its own design and file audit in
[docs/audit-log.md](../docs/audit-log.md), and the AutoCAD checks for every job-level sheet are in
[dwg/autocad-build-log.md](dwg/autocad-build-log.md).

Status: **Pass** means the deliverable is in the repository and shows what the brief asks. **Partial** means
it is there but a method the brief names was replaced. **Gap** means it is missing.

## Tab 1: seven-sheet set

| Requirement | Where | Status |
| --- | --- | :---: |
| Seven 24 x 36 in. sheets E-001, ED-101, E-101, E-102, E-501, E-601, E-602, plans at 1/8 in. = 1 ft-0 in., NCS numbering | [pdf/](../pdf/), [dwg/](../dwg/) | Pass |
| Each sheet shows what the deliverables table lists (symbols, abbreviations, code basis and notes; demolition; fixtures, circuits, zones, exit and emergency units; receptacles, equipment, EV chargers, homeruns, Article 511 area; pedestal, grounding and mounting details; one-line with sizes and fault current; panel, fixture and equipment schedules and load summary) | the sheets | Pass |
| Code basis on E-001: 2025 BCNYS and EBCNYS (alteration), NEC 2023 Articles 110 to 700 as listed, 2025 ECCCNYS, IES illuminance | E-001 | Pass |
| Calculation report: Article 220 with 220.57 and the 220.87 cross-check, Table 310.16 at 75 C, Article 430, voltage drop, Table 250.122 increases, point-to-point fault current with 110.24, Article 511 ventilation, lumen method and lighting power | [docs/calculation-report.md](../docs/calculation-report.md) | Pass |
| Ten Division 26 sections numbered as in MF24, including 26 27 43 | [docs/specifications/](../docs/specifications/) | Pass |
| Bid form, lump-sum base bid and one add alternate (two more chargers), estimate priced from drawing counts | [docs/bid-form.md](../docs/bid-form.md), [docs/engineers-estimate.md](../docs/engineers-estimate.md), [docs/takeoff.csv](../docs/takeoff.csv) | Pass |
| Energy memo, submittal review log, record-drawing revision of one sheet (E-102 R1 with clouds and revision block) | [docs/](../docs/), E-102_Power_Plan_R1_Record | Pass |
| AutoCAD practice: floor plan as an xref, NCS layers with -D/-E/-N, attribute blocks, annotative text, paper-space layouts, monochrome plot style | [dwg/](../dwg/), [docs/audit-log.md](../docs/audit-log.md) | Pass |
| COUNT tables for take-offs | A COUNT table (COUNTTABLE) in model space beside the plan in ED-101, E-101, E-102 and E-102 R1; blocks counted in AutoCAD and matched to the take-off (0 mismatches) | Pass |
| README opens with the project description, labelled self-directed, links the repository; DWG, PDF and calculations published | [README.md](../README.md) | Pass |
| IES illuminance by lumen method or DIALux evo | Lumen method | Pass |

## Job-level brief

| Requirement | Where | Status |
| --- | --- | :---: |
| Charter, design inputs, existing-conditions survey and owner's requirements carried into the design | [milestones/30/survey-report.md](milestones/30/survey-report.md), the sheets and studies | Pass |
| Nineteen sheets, numbers and titles as in the drawing list, plans 1/8 in., site plan 1 in. = 20 ft, enlarged plans 1/4 in. | [milestones/100/](milestones/100/) | Pass |
| Every sheet shows what the drawing list asks (spot-checked in the 100% plot: outage rules, 514.11 shutoff, sealing fittings, 110.26 dimensions, generator and ATS supervision, annunciator, submeters, water meter jumper, PCB notes, trench sections, Class 48 tank, fault current at each bus, SPDs, temporary generator, EMS, 25% spare) | the sheets | Pass |
| Four milestone sets, each a complete package with a transmittal; 30% survey, existing one-line, two transfer-switch concepts, site plan, utility request | [milestones/](milestones/) | Pass |
| Estimate at every milestone with 20, 15, 10 and 5% contingency, compared with the $1.5M budget; escalation, allowance, value-engineering options | [bid/](bid/) | Pass |
| Estimate priced with RSMeans and the Albany city cost index | Assumed unit costs; labor checked at the Albany County prevailing wage | **Partial** |
| Studies at every milestone: load, short circuit, coordination, arc flash, generator sizing, voltage drop, raceway and box fill, grounding, lighting, energy and cost | [calcs/](calcs/); the energy estimate starts at 60% and the full memo follows at 90% | Pass |
| Study tools the brief names: Eaton FC2, manufacturers' coordination and generator-sizing software, DIALux evo | Hand methods in Python (point-to-point, published curves, step loading, point-by-point); each package lists the open check | **Partial** |
| 34 specification sections numbered and titled as in MF24, plus the 60% outline | [specs/](specs/) | Pass |
| Contract E bid form: base bid, Alternates E-1 and E-2, unit prices (trench, PCB ballast), National Grid allowance, prevailing wage, participation goals | [bid/bid-form.md](bid/bid-form.md) | Pass |
| 12-comment 60% review log, changes clouded RC-1 to RC-11 on the 90% set (RC-12 is the estimate) | [reviews/](reviews/), 90% set | Pass |
| Construction phase: 4 submittal reviews, 3 RFIs, change order for 80 ft of trench, method of procedure, testing and closeout | [construction/](construction/) | Pass |
| Portfolio folders milestones/, dwg/, calcs/, specs/, bid/, reviews/, construction/ and a README that says the data are fictional and lists tools and code basis | this folder | Pass |
| AutoCAD build of every sheet: audit, xref, plot style, 2018 DWG | [dwg/autocad-build-log.md](dwg/autocad-build-log.md) (62 sheets and 4 base plans pass) | Pass |
| Annotative text on the plan sheets (Tab 1 AutoCAD practice) | Notes and room names on every single-scale plan are annotative text at the sheet scale, and still annotative when the DWG is reopened ([dwg/autocad-build-log.md](dwg/autocad-build-log.md)) | Pass |
| COUNT take-off in AutoCAD | AutoCAD counted every block in all 62 DWGs and matched each DXF; each plan DWG carries a COUNT table (29 in all) | Pass |

## How the gaps were closed

The first audit found three AutoCAD gaps. All three were closed by rebuilding both sets in AutoCAD Electrical 2027:

1. [acad/jl_sheet.scr](acad/jl_sheet.scr) converts the model-space notes and room names on single-scale sheets to
   annotative text at the sheet scale and gives the viewport the same annotation scale. The reopened DWGs keep it.
2. AutoCAD counts every block on every sheet, and [src/jl_collect.py](src/jl_collect.py) fails a sheet whose count
   differs from its DXF. None did.
3. Each plan DWG gets a COUNT table (COUNTTABLE) in model space, left of the plan and outside the viewport: 29 in the
   job-level sets and 4 in the seven-sheet set.

Every plotted sheet of both sets was compared with the build before these changes, and none changed by a pixel.
The second pass also found that the 60% study package had no energy and cost study; it now has a preliminary one.

The two partial items need licensed data or software that is not available here (RSMeans, Eaton FC2,
manufacturers' tools, DIALux evo). They are disclosed in each estimate and study package.

## After this audit: Addendum No. 1

This audit checked that every deliverable the brief asks for is there. A later review checked the design itself and
found errors that it had missed: the fuel tank, two EV conduits, the setting of one generator breaker, the missing
connection for a temporary generator, and places where the documents disagreed.
[Addendum No. 1](milestones/A1/addendum-01.md) lists and corrects them. Two rows above change with it: the tank is
now 260 gal, and the bid form carries 17 PCB ballasts. The nine sheets it reissues come from the Python code and have
not been through the AutoCAD build.
