# Electrical Design Portfolio: State Vehicle Maintenance Facility (AutoCAD)

> **Self-directed portfolio project.** The facility is fictional. The sets are not for construction and have not
> been reviewed by a licensed engineer or an authority having jurisdiction.

This repository holds two designs for the same fictional facility near Albany, NY. Start with the first.

## Start here: the 19-sheet job-level design

**[job-level/milestones/100/100pct_Electrical_Set.pdf](job-level/milestones/100/100pct_Electrical_Set.pdf)** (19 sheets, 100% bid set). The design is carried through 30, 60, 90 and 100% submissions:
studies, a Contract E bid package, a mock 60% review whose comments are clouded on the 90% set, and
construction-phase work. A decision can be followed from its calculation to the drawing, the specification and
the estimate. Everything is in **[job-level/](job-level/README.md)**.

**[Addendum No. 1](job-level/milestones/A1/addendum-01.md)** corrects errors found in the bid set after it was issued: the
fuel tank, two EV conduits, a generator breaker setting, a missing connection for a temporary generator, and places where
the documents disagreed. The results below include it.

| Item | Result |
| --- | --- |
| Service | 800 A, 208Y/120 V, from a load study of 209 kVA plus 25% spare (220.87, interval data) |
| Generator | 40 kW diesel, sized in five starting steps (worst dip 11.9%), 260 gal sub-base tank for 75 h (NFPA 110 Class 48 with the 133% margin) |
| Emergency system | Separate Article 700 and 702 transfer switches; fused emergency panel selectively coordinated on both sources (700.32) |
| Fleet charging | 8 ports now, 8 on an alternate; EMS limit 125 A recharges the full fleet in 10 h overnight |
| Arc flash | MSB load side 6.1 cal/cm2 at 24 in. (225 kVA case), 1.1 cal/cm2 with ERMS on; panels under 1.2 cal/cm2 on utility or generator power (the generator case governs the standby and emergency buses; to confirm with the vendor's decrement curve) |
| Estimate (Addendum No. 1) | $981,146 base bid against the $1,500,000 budget ($969,424 at 100%) |
| Review and construction | 12-comment mock review closed; 4 submittal reviews, 3 RFIs, change order CO-01 ($2,591), cutover procedure, closeout |

![E-601 one-line diagram, 100% bid set](job-level/docs/images/E-601_One-Line_100pct.png)

## Original rehabilitation study (7 sheets)

The first, smaller design: a lighting and distribution rehabilitation with four EV chargers, a 400 A service and
no standby power. The job-level design above expands it. It is kept as a complete set of its own.

**Summary:** A complete electrical design package for rehabilitating a fictional 9,600 sq ft state vehicle
maintenance facility near Albany, NY. The design replaces end-of-life distribution equipment and HID and
fluorescent lighting, and adds four Level 2 EV chargers for the agency fleet. It is drawn in AutoCAD and
designed to the 2023 NEC (adopted through the 2025 NYS Uniform Code) and the 2025 NYS Energy Code.

**Deliverables:** A 7-sheet drawing set (symbols and notes, demolition, lighting, power, details, one-line diagram,
schedules), a calculation report, Division 26 specifications, a bid form and an engineer's estimate.

**One-line version:** AutoCAD electrical design package (plans, one-line diagram, panel schedules,
specifications, estimate) for a state maintenance facility rehabilitation, to the 2023 NEC and NYS codes.

Repository: https://github.com/KazmirFahrier/nys-maintenance-facility-electrical

This set matches the project brief as of 2026-12-09 19:34 UTC (revision 5 of the brief's main tab).

### The drawings

Start with the combined set: **[pdf/SVMF-Electrical-Set.pdf](pdf/SVMF-Electrical-Set.pdf)** (7 sheets,
24 x 36 in., 1/8" = 1'-0").

| Sheet | Title | PDF | DWG |
| --- | --- | --- | --- |
| E-001 | Symbols, notes and drawing index | [PDF](pdf/E-001_Symbols_Notes_Index.pdf) | [DWG](dwg/E-001_Symbols_Notes_Index.dwg) |
| ED-101 | Electrical demolition plan | [PDF](pdf/ED-101_Demolition_Plan.pdf) | [DWG](dwg/ED-101_Demolition_Plan.dwg) |
| E-101 | Lighting plan | [PDF](pdf/E-101_Lighting_Plan.pdf) | [DWG](dwg/E-101_Lighting_Plan.dwg) |
| E-102 | Power plan | [PDF](pdf/E-102_Power_Plan.pdf) | [DWG](dwg/E-102_Power_Plan.dwg) |
| E-501 | Electrical details | [PDF](pdf/E-501_Details.pdf) | [DWG](dwg/E-501_Details.dwg) |
| E-601 | One-line diagram | [PDF](pdf/E-601_One_Line.pdf) | [DWG](dwg/E-601_One_Line.dwg) |
| E-602 | Schedules | [PDF](pdf/E-602_Schedules.pdf) | [DWG](dwg/E-602_Schedules.dwg) |
| E-102 R1 | Power plan, record drawing (revision 1, not part of the bid set) | [PDF](pdf/E-102_Power_Plan_R1_Record.pdf) | [DWG](dwg/E-102_Power_Plan_R1_Record.dwg) |

The plan sheets attach the floor plan [dwg/X-FLOOR.dwg](dwg/X-FLOOR.dwg) as a relative xref, so keep it in the
same folder. The DWGs are saved in AutoCAD 2018 format.

![E-102 power plan](docs/images/E-102_Power_Plan.png)

![E-601 one-line diagram](docs/images/E-601_One_Line.png)

### Results

| Item | Result |
| --- | --- |
| Service | 400 A, 208Y/120 V, 3-phase, 4-wire, replacing the existing switchboard. Calculated load 346 A (396 A with add alternate 1); the 220.87 check gives 339 A (389 A) |
| Feeders | LP-1 80 A, 4 #4, PP-1 150 A, 4 #1/0, EVP-1 150 A, 4 #1/0; RTU-1 on its own 50 A switchboard breaker |
| EV charging | Four Level 2 chargers at 32 A on 40 A circuits, with two more as add alternate 1. Conductors upsized from #8 to #6 for voltage drop and EGCs from #10 to #8 (250.122(B)) |
| Voltage drop | Worst branch 2.76 %, worst total 3.50 % (EV-6), against 3 % and 5 % |
| Fault current | 21.3 kA at the switchboard (rated 42 kA) and 12.8 kA to 17.3 kA at the panels (rated 22 kA), marked per 110.24 |
| Repair garage | Floor area unclassified by ventilation (Article 511); no receptacle or equipment within 18 in. of the floor |
| Lighting | 4,775 W, 0.50 W/ft2, against a 5,621 W allowance; garage 59 fc maintained |
| Energy | 35,884 to 10,552 kWh a year, about $5,066 a year saved; simple payback 17.9 years (15.4 counting avoided relamping) |
| Estimate | Base bid $421,500; add alternate 1 $31,600 |

### Documents

| Document | What it covers |
| --- | --- |
| [Calculation report](docs/calculation-report.md) | Article 220 load with 220.57 and 220.87; conductors at 75 C with 125 % and Article 430; voltage drop; EGCs per 250.122(B); grounding; point-to-point fault current and 110.24; Article 511; lumen method and lighting power; raceway fill |
| [Specifications](docs/specifications/) | Ten Division 26 sections in three-part CSI format, listed below |
| [Bid form](docs/bid-form.md) | Lump-sum base bid, add alternate 1 and unit prices |
| [Engineer's estimate](docs/engineers-estimate.md) | Priced from the take-off ([CSV](docs/engineers-estimate.csv)) |
| [Take-off](docs/takeoff.csv) | Block counts by sheet, with AutoCAD's own count beside each |
| [Energy memo](docs/energy-memo.md) | Existing and new lighting energy, savings and payback |
| [Submittal review log](docs/submittal-review-log.md) | A sample panelboard submittal checked against 26 24 16 and E-602 ([sample data sheet](docs/submittals/panelboard-product-data-SAMPLE.md)) |
| [Audit log](docs/audit-log.md) | AutoCAD AUDIT results, automated design checks, problems found and fixed, open items |
| [Application wording](docs/application-wording.md) | The brief's resume and cover-letter lines, filled in from the set |

Division 26 sections:

- [26 05 19](docs/specifications/26-05-19-conductors-and-cables.md) Low-voltage electrical power conductors and cables
- [26 05 26](docs/specifications/26-05-26-grounding-and-bonding.md) Grounding and bonding for electrical systems
- [26 05 33](docs/specifications/26-05-33-raceways-and-boxes.md) Raceways and boxes for electrical systems
- [26 05 53](docs/specifications/26-05-53-identification.md) Identification for electrical systems
- [26 09 23](docs/specifications/26-09-23-lighting-control-devices.md) Lighting control devices
- [26 24 13](docs/specifications/26-24-13-switchboards.md) Switchboards
- [26 24 16](docs/specifications/26-24-16-panelboards.md) Panelboards
- [26 27 26](docs/specifications/26-27-26-wiring-devices.md) Wiring devices
- [26 27 43](docs/specifications/26-27-43-ev-service-equipment.md) Electric-vehicle service equipment, AC Level 1 and Level 2
- [26 51 19](docs/specifications/26-51-19-led-interior-lighting.md) LED interior lighting

### AutoCAD practices

| Practice | Where it shows |
| --- | --- |
| Xref floor plan | X-FLOOR.dwg is attached with a relative path to ED-101, E-101, E-102 and the record sheet |
| NCS layers | Layer names follow the U.S. National CAD Standard, with status fields -N (new), -E (existing) and -D (demolition), for example E-LITE-D on ED-101 and E-POWR-N on E-102 |
| Attribute blocks | Luminaires, devices and equipment carry TYPE and CKT attributes; the circuit labels and the take-off read them |
| Annotative text | Plan notes are annotative at 1/8" = 1'-0" (counts per sheet in the audit log) |
| Paper-space layouts | Each sheet is a 24 x 36 in. (ARCH D) layout with the title block and a 1/8" = 1'-0" viewport |
| Monochrome plot style | Every PDF is plotted with monochrome.ctb |
| COUNT take-offs | Each plan DWG (ED-101, E-101, E-102 and the record sheet) carries an AutoCAD COUNT table in model space beside the plan; the take-off tables on the sheets count the same blocks, and AutoCAD's count during the build matches every row |
| Record drawing | E-102 R1 shows the as-built changes with a revision cloud, delta and revision block |

### How the set is built

`src/design.py` is the design model: loads, circuits, panels and every sizing rule. `src/floor.py`,
`src/plans.py` and `src/diagrams.py` write each sheet as DXF with ezdxf, using the sheet template in
`src/cad.py` (title block, layers, text styles). AutoCAD Electrical 2027 then runs `acad/sheet.scr` on each
sheet through accoreconsole: it sets the annotation scale, makes the notes annotative, counts the blocks, places
a COUNT table beside each plan, saves
the DWG and plots the PDF. `acad/audit.scr` runs AUDIT on every DWG. `src/reports.py` writes every document in
`docs/` and this README from the same model, so a design change flows through the drawings, the calculations
and the estimate together, and it stops if any design check fails.

To rebuild:

```bash
python3 -m venv venv && venv/bin/pip install -r requirements.txt
cd src && ../venv/bin/python build.py ../dxf
```

Then, on Windows with AutoCAD 2027, copy `dxf/` and `acad/` into one folder and run `acad\build_set.bat`. It
writes `runs\<time>\dwg`, `pdf` and `log`. Copy the logs to `build/log/` and run
`cd src && ../venv/bin/python reports.py ..`.
