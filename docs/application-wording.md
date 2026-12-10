# Application wording, filled in from the finished set

> Self-directed portfolio project. The facility is fictional; this document is not for construction and has not been reviewed by a licensed engineer or an AHJ. Repository: https://github.com/KazmirFahrier/nys-maintenance-facility-electrical

These are the lines from the project brief with the bracketed values replaced by results from the published
set. Each value is followed by the drawing or document that supports it. No line was deleted: every claim is
supported by a file in the repository. The voltage-drop line names both limits the brief sets, so it holds
under either reading.

**How the set was made.** The sheets are generated as DXF by the Python scripts in `src/`, from one design
model that holds every load and sizing rule. AutoCAD Electrical 2027 then opens each sheet, sets the
1/8" = 1'-0" annotation scale, converts the notes to annotative text, counts the blocks, saves the DWG, runs
AUDIT and plots the PDF. Be ready to describe that workflow when you talk about the drafting.

## Resume entry (under Projects)

**Electrical Rehabilitation Design Package, State Vehicle Maintenance Facility (self-directed AutoCAD project)** ·
December 2026 · github.com/KazmirFahrier/nys-maintenance-facility-electrical

- Drafted a 7-sheet AutoCAD construction set (symbols and notes, demolition, lighting, power, details, one-line
  diagram, panel schedules) using xrefs, attribute blocks and NCS layer standards.
- Sized a 400 A, 208Y/120 V service, feeders and branch circuits to the 2023 NEC, including four Level 2 EV
  chargers; held voltage drop to 2.8% on branch circuits and 3.5% overall, and checked
  21.3 kA available fault current against
  equipment ratings.
- Designed LED lighting with occupancy and daylight controls to IES targets at 0.50 W/sq ft, within the
  2025 NYS Energy Code allowance.
- Wrote 10 Division 26 specification sections, a bid form and a $421,500 engineer's estimate built from COUNT
  take-offs.

| Value | Where it comes from |
| --- | --- |
| December 2026 | Issue date on every sheet, 2026-12-09 |
| 400 A | E-601 one-line; calculation report 2.1 (calculated 346 A) |
| 2.8% and 3.5% | Worst branch circuit (2.76 %, EV-6 in add alternate 1; 2.74 % in the base bid) and worst total path from the service (3.50 %), E-602 and calculation report 4. The brief's limits are 3 % and 5 % |
| 21.3 kA | Available fault current at MSB, E-601 and calculation report 7 (MSB rated 42 kA, panels 22 kA) |
| 0.50 W/sq ft | E-101 table and calculation report 9 (allowance 0.59 W/sq ft) |
| 10 sections | docs/specifications: 26 05 19, 26 05 26, 26 05 33, 26 05 53, 26 09 23, 26 24 13, 26 24 16, 26 27 26, 26 27 43, 26 51 19 |
| $421,500 | Base bid in docs/engineers-estimate.md. Quantities come from the block take-offs, which AutoCAD's own block count matches (docs/takeoff.csv) |

A note on "COUNT take-offs": the take-off tables on the sheets are counted from the drawing blocks, the build
has AutoCAD count every block in each DWG as a check, and each plan DWG carries a COUNT table that AutoCAD's
COUNTTABLE command placed beside the plan. If an interviewer asks, say the counts were generated from the blocks
and checked in AutoCAD, with AutoCAD's own COUNT table in each plan drawing.

## Cover letter sentence

"To prepare for this role, I completed an AutoCAD design package for rehabilitating a state maintenance
facility, designed to the 2023 NEC and the 2025 NYS Energy Code. It includes plans, a one-line diagram, panel
schedules, Division 26 specifications, a bid form and an estimate:
https://github.com/KazmirFahrier/nys-maintenance-facility-electrical."

## Interview talking point

**Upsizing the EV charger circuits.** Each charger draws 32 A continuously, so the breaker is 40 A (625.42)
and the minimum conductor is #8 Cu. The longest run is 183 ft. On #8 the drop would be 4.4 %, over the 3 %
branch limit, so every EV circuit went to #6 (2.1 % to 2.8 %). Because the phase conductors grew from 16,510
to 26,240 cmil, 250.122(B) required the #10 EGC to grow in the same ratio: 10,380 x 1.589 = 16,497 cmil, so
#8. The EV panel was sized for six chargers, and the trench carries two empty conduits. That makes the add
alternate a wire pull, not a second excavation.
