# Audit log

> Self-directed portfolio project. The facility is fictional; this document is not for construction and has not been reviewed by a licensed engineer or an AHJ. Repository: https://github.com/KazmirFahrier/nys-maintenance-facility-electrical

This log records what was checked in the set, how it was checked, and what is still open. `src/reports.py`
writes it from the design model and the AutoCAD build logs, so it is regenerated with every build.

## 1. Brief version

The set matches the Google Doc "AutoCAD Project Description: NYS Engineer Trainee (Electrical)", main tab, revision 5, last modified 2026-12-09 19:34 UTC. The brief is a living document, and it was last re-checked
2026-12-09 at 19:48 UTC. The set was first built to revision 1 (18:16 UTC). Revision 4 (19:14 UTC) kept the main
tab's text and its starting-layout diagram unchanged and added a "Job-level brief" tab, a separate 19-sheet
assignment with standby and emergency power, milestone submissions and construction-phase work. That version
is in [job-level/](../job-level/) and is not part of this set.

Revision 5 (19:34 UTC) changed the main tab in four places, and the set follows each one:

- The deliverables line now names the symbols-and-notes sheet (E-001 was already in the set).
- The Division 26 list is numbered as in the OGS Master Specifications 2024 (MF24), which numbers the AC Level 2
  charger section 26 27 43. The set had used 26 27 46, which MF24 uses for DC chargers, so the section, the
  estimate and the bid form now say 26 27 43.
- Article 110 joins the NEC article list in the code basis on E-001.
- The resume wording names the symbols-and-notes sheet; the application wording follows it.

The starting-layout diagram is unchanged (the image is byte-for-byte the same in revisions 1, 4 and 5).

If the brief changes, update the model in `src/`, rebuild the sheets and run `reports.py` again.

## 2. AutoCAD file checks

Each DWG was opened in AutoCAD 2027 (accoreconsole) after it was saved, and the build ran AUDIT, listed the
xrefs, and counted the annotative text and COUNT tables in model space. The results below are read from `build/log/`.

| Drawing | AUDIT | Xrefs (type, path) | Annotative text in model space | COUNT tables |
| --- | --- | --- | ---: | ---: |
| E-001_Symbols_Notes_Index | 0 errors, 0 fixed | none | 0 | 0 |
| E-101_Lighting_Plan | 0 errors, 0 fixed | X-FLOOR (attach, X-FLOOR.dwg) | 7 | 1 |
| E-102_Power_Plan | 0 errors, 0 fixed | X-FLOOR (attach, X-FLOOR.dwg) | 13 | 1 |
| E-102_Power_Plan_R1_Record | 0 errors, 0 fixed | X-FLOOR (attach, X-FLOOR.dwg) | 14 | 1 |
| E-501_Details | 0 errors, 0 fixed | none | 0 | 0 |
| E-601_One_Line | 0 errors, 0 fixed | none | 0 | 0 |
| E-602_Schedules | 0 errors, 0 fixed | none | 0 | 0 |
| ED-101_Demolition_Plan | 0 errors, 0 fixed | X-FLOOR (attach, X-FLOOR.dwg) | 4 | 1 |
| X-FLOOR | 0 errors, 0 fixed | none | 0 | 0 |

All files audit clean. The plan sheets attach the floor plan as
a relative xref, so the set opens from any folder. Sheets with no model-space text keep their
notes in paper space, so 0 is expected there. Each plan sheet carries one COUNT table, made by AutoCAD's
COUNTTABLE command during the build and placed in model space left of the plan, outside the viewport, so it is in
the DWG but not on the plotted sheet.

## 3. Take-off cross-check

The take-off has 31 rows. For every block, the count read from the DXF files matches the count AutoCAD
reported while building the DWGs (0 mismatches). Both columns are in [takeoff.csv](takeoff.csv).

## 4. Design checks

These checks are recomputed from the finished design each time `reports.py` runs. The script stops with an
error if any check fails.

| Check | Criterion | Governing case | Result |
| --- | --- | --- | :---: |
| Branch conductor ampacity | 75 C ampacity (Table 310.16) at least the load, x 1.25 for continuous loads and motors (210.19(A), 430.22, 440.33, 422.13, 625.42) | EVP-1-1: #8 = 50 A for 40.0 A | Pass |
| Breaker protects its conductors | 240.4(D): #12 at 20 A, #10 at 30 A; 240.4(B) next standard size above the ampacity | 33 non-motor circuits; EV: 40 A on #8 (50 A) base size | Pass |
| Motor and HVAC breakers | 430.52(C)(1) at most 250 % of FLA, or 430.53(A); RTU-1 at or below its nameplate MOCP (440.22) | 15 motors; RTU-1 50 A against MOCP 50 A | Pass |
| Branch voltage drop | 3 % or less (brief; informational note to 210.19(A)) | EVP-1-10 (EV-6 Level 2 EV charger): 2.76 % | Pass |
| Total voltage drop | 5 % or less, service to the farthest outlet (brief; informational note to 215.2(A)) | EVP-1-10: 3.50 % | Pass |
| Equipment grounding conductors | Table 250.122, increased in proportion where phase conductors are upsized (250.122(B)) | 14 upsized circuits; EV: 10,380 x 1.589 = 16,497 cmil, #8 = 16,510 | Pass |
| Feeder ampacity and breaker | 215.2(A), 240.4(B); demand plus 20 % spare; LP-1 neutral counted (310.15(E)(3)) with the 80 % adjustment | EVP-1: 150 A for 150 A, 150 A breaker | Pass |
| Service size | Calculated load (Article 220) and the 220.87 check within the 400 A service | 396 A with add alternate 1; 220.87: 389 A | Pass |
| Interrupting and short-circuit ratings | Available fault current at or below the equipment rating (110.9, 110.10), fully rated | EVP-1: 17.3 kA against 22 kA | Pass |
| Panelboard spaces | Poles used within the spaces scheduled on E-602 | LP-1 22/42, PP-1 37/42, EVP-1 12/24 | Pass |
| Raceway fill | 40 % or less for three or more conductors (Chapter 9, Table 1) | feeder PP-1: 39 % | Pass |
| Interior lighting power | Connected watts within the space-by-space allowance (C405.3.2) | 4,775 W against 5,621 W | Pass |
| Maintained illuminance | At least the IES target in every space (lumen method) | Room 107: 34 fc against 30 fc | Pass |
| Egress lighting, garage | 1 fc average on battery (BCNYS 1008.3) | 1.80 fc | Pass |
| Repair garage ventilation | At least 1 cfm/ft2 for an unclassified floor area (511.3(C)(1)(a)) | 8,000 cfm / 7,200 ft2 = 1.11 cfm/ft2 | Pass |
| Phase balance (for information) | Largest phase difference from the average, connected load | LP-1 8 %, PP-1 16 %, EVP-1 0 % | Info |

## 5. Problems found in review and fixed

- **Brief's starting layout.** The EV panel was named EVP, and RTU-1 was fed from LP-1. The brief's diagram
  shows EVP-1 and RTU-1 on its own switchboard breaker, so both were changed (RTU-1: 50 A, 3 #8 + #10).
- **Motor breaker basis.** The 15 A breakers on the 1 hp exhaust fans and 3/4 hp door operators are 326 % and
  429 % of FLA, beyond the 250 % of 430.52(C)(1). The schedule first cited 430.52 for them. It now cites
  430.53(A), which these motors meet (1 hp or less, 6 A or less, 15 A circuit).
- **RTU-1 disconnect.** The text said "non-fused" and also listed fuses. It now reads 60 A 3P NF, NEMA 3R.
- **EGC on motor circuits.** The 15 A motor circuits had #14 EGCs beside #12 phase conductors. They are now #12,
  to match the #12 minimum.
- **LP-1 feeder neutral.** With LED drivers on LP-1, the neutral counts as current-carrying (310.15(E)(3)). Four
  conductors need the 80 % adjustment: #4 still carries 76 A against 73 A needed, and 80 A is the next standard
  breaker (240.4(B)). This is now in the calculation report.
- **AUDIT errors.** AutoCAD found errors on the paper-space viewport's layer. The DXF writer was fixed, and all
  files now audit clean.
- **Clashes on the sheets.** Room names over luminaires, the EV route note over a room name, pedestal-detail
  labels across the bollards, and dimensions printed in inches ("1920") instead of 160'-0".
- **EV pedestal base.** It was 24 in. deep, shallower than the frost depth around Albany. The detail now calls
  for a base whose bottom is below frost depth, in air-entrained concrete.
- **Specifications against drawings.** The riser material (PVC Schedule 80 on E-501, rigid metal in 26 05 33),
  the panel locations and the handhole note did not match. The sections now follow the drawings.

## 6. Open items and assumptions

| Item | What was done | What would close it |
| --- | --- | --- |
| Lighting power allowances | LPA values in calculation report section 9 are from secondary sources | Check each against Table C405.3.2(2) of the adopted 2025 ECCCNYS |
| Energy-code controls | Subsection numbers in 26 09 23 and the 20-minute occupant-sensor limit follow the 2021 IECC; sensors are set to 15 minutes to stay inside it | Check against the 2025 ECCCNYS text |
| Article 511 | The ventilation criteria of 511.3(C)(1)(a) and the 12 in. pickup were taken from secondary sources; the fan rates (2 x 4,000 cfm) are assumed | Read the 2023 NEC text; confirm the rates with the mechanical engineer |
| Photometrics | Lumen method with typical CU values | Run DIALux evo with the chosen products' IES files; check the 0.1 fc minimum and 40:1 egress uniformity |
| Utility data | 225 kVA, 2.5 % Z transformer, infinite primary; 62 kW 12-month peak for 220.87 | Utility fault-current letter and 12 months of demand data |
| Published tables | Point-to-point C values, Chapter 9 Table 9 R and X, and Table 5 wire areas were entered by hand | Re-check against the current Eaton Bussmann handbook and NEC Chapter 9 |
| Service calculation | Continuous loads (lighting, EV, water heater) carry the 125 % factor inside the calculated load | A conservative way to present it; no change needed |
| Costs | Unit costs are planning assumptions | RSMeans data or contractor pricing |
| Existing conditions | The facility is fictional | A field survey: panel schedules, luminaire counts, meter data |
| Pedestal base | Bottom below frost depth, size per manufacturer | Local frost depth and the selected charger's base drawing |
| Receptacle demand factor on E-602 | The plotted sheet cites 220.44, the number before the 2023 NEC; it is 220.47 now. The calculation report and the source are corrected; the 10 kVA rule and the result are the same | Rebuild and plot E-602 in AutoCAD |
| Section number 26 27 43 | The OGS Master Specifications 2024 (MF24) number AC Level 1 and Level 2 EV service equipment 26 27 43 (file 262743.0 on the OGS MF24 site); 26 27 46 is the DC section, which the set used before revision 5 | Closed: confirmed on the OGS MF24 site |
