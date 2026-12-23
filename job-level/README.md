# Electrical Rehabilitation and Fleet Charging: job-level design (fictional)

A self-directed portfolio project: the electrical design of a fictional state vehicle maintenance facility near Albany, New York, carried through 30, 60, 90 and 100% submissions the way an engineer trainee at a state agency would support it. It expands the [original rehabilitation study](../README.md#original-rehabilitation-study-7-sheets) (seven sheets) in this repository with standby and emergency power, a fuel island, fire alarm, studies, a separate electrical bid package and construction-phase work.

> **Fictional.** The facility, the owner, National Grid's answers, the contractor's submittals and all data are invented. The work is not for construction and has not been reviewed by a licensed engineer or an authority having jurisdiction.

The current design is the 100% bid set as changed by **[Addendum No. 1](milestones/A1/addendum-01.md)**, which corrects the errors found in the bid set after it was issued. The four milestone sets stay as issued.

## Results

| Item | Result |
| --- | --- |
| Service | 800 A, 208Y/120 V, from a load study of 209 kVA plus 25% spare (220.87, interval data) |
| Generator | 40 kW diesel, sized in five starting steps (worst dip 11.9%), 260 gal sub-base tank for 75 h (NFPA 110 Class 48 with the 133% margin) |
| Emergency system | Separate Article 700 and 702 transfer switches; fused emergency panel selectively coordinated on both sources (700.32) |
| Transfer-switch decision | 3-pole switches with a solid neutral, so the generator is not a separately derived system and the only neutral bond is at the service (250.30) |
| Fleet charging | 8 ports now, 8 on an alternate; EMS limit 125 A recharges the full fleet in 10 h overnight |
| Arc flash | MSB load side 6.1 cal/cm2 at 24 in. (225 kVA case), 1.1 cal/cm2 with ERMS on; panels under 1.2 cal/cm2 on utility or generator power (the generator case governs the standby and emergency buses; to confirm with the vendor's decrement curve) |
| Lighting | 5,423 W against 5,621 W allowed; 50 fc in the bays, 29 fc in the offices |
| Estimate (Addendum No. 1) | $981,146 base bid against the $1,500,000 budget ($969,424 at 100%) |
| Bid package | 34 specification sections, bid form with Alternates E-1 and E-2, two unit prices, a National Grid allowance |
| Review and construction | 12-comment mock review closed; 4 submittal reviews, 3 RFIs, change order CO-01 ($2,591), cutover procedure, closeout |

## Folders

| Folder | Contents |
| --- | --- |
| [milestones/](milestones/) | The 30, 60, 90 and 100% sets as PDFs, each with a transmittal; the 30% survey report and National Grid service request; [Addendum No. 1](milestones/A1/addendum-01.md) with its reissued sheets |
| [dwg/](dwg/README.md) | Drawing files for each milestone, DXF from the generator and DWG (AutoCAD 2018) from the AutoCAD build, with the base-plan xref, the title block template, the plot style and the build log |
| [acad/](acad/) | AutoCAD Core Console scripts that build the DXFs into DWG sheets and plot the PDF sets |
| [audit-against-brief.md](audit-against-brief.md) | Requirement-by-requirement check of both sets against the project description, with the two partial items |
| [calcs/](calcs/) | Study packages for each milestone and the addendum, time-current curves and the energy memo |
| [specs/](specs/) | The 60% outline and the 34 Contract E sections, numbered as in OGS MF24 |
| [bid/](bid/) | Bid form, alternates, unit prices and the estimate at each milestone and for the addendum |
| [reviews/](reviews/) | The mock 60% review log |
| [construction/](construction/) | Submittal reviews, RFI answers, change order, outage procedure, testing and punch list |
| [src/](src/) | The Python that generates the drawings, studies and documents from one model |

## Sheets

Nineteen 24 x 36 in. sheets numbered to the U.S. National CAD Standard: E-001, E-002, ES-101, ED-101, ED-601, E-101 to E-104, E-401, E-402, E-501, E-502, E-601 to E-605 and FA-101. Plans at 1/8 in. = 1 ft-0 in., the site plan at 1 in. = 20 ft, enlarged plans at 1/4 in. = 1 ft-0 in. Revisions A (30%), B (60%), C (90%, with clouds RC-1 to RC-11) and 0 (100%). Addendum No. 1 reissues nine sheets at revision 1, with clouds AD1-1 to AD1-9.

![E-601 one-line diagram, 100% bid set](docs/images/E-601_One-Line_100pct.png)

![E-104 phasing and temporary power plan, 100% bid set](docs/images/E-104_Phasing_100pct.png)

## Tools

- **Python** with ezdxf 1.4.5 writes every sheet as DXF from one design model (src/jl_model.py), so the drawings, studies, estimate and specifications use the same numbers. Matplotlib draws the previews and the time-current curves.
- **AutoCAD Electrical 2027** builds the published sheets: its Core Console audits each DXF, re-attaches the X-BASE xref, makes the plan notes annotative at the sheet scale, counts every block against the DXF, places a COUNT table beside each plan, saves the drawing as a 2018 DWG and plots it with the NYS-E-Monochrome.ctb plot style ([acad/](acad/)). The milestone PDFs are those plots, joined in sheet order; [dwg/autocad-build-log.md](dwg/autocad-build-log.md) lists the checks for every sheet. The nine sheets of Addendum No. 1 have not been through AutoCAD yet: they are DXFs, and src/pdfout.py rendered their PDF.
- **Checks not run.** The brief names Eaton's FC2 app (short circuit), manufacturers' coordination and generator sizing software, DIALux evo (lighting) and RSMeans (costs). None was available here. Each study package says which check is open and how to run it; the estimates use assumed unit costs with labor at the Albany County prevailing wage.

## Code basis

- 2025 Building, Existing Building, Fire and Energy Conservation Construction Codes of New York State (the 2025 Uniform Code and Energy Code).
- NFPA 70 (NEC) 2023, as the 2025 Uniform Code references it, including Articles 220, 230, 240, 250, 445, 511, 514, 625, 630, 700, 702, 750 and 760.
- NFPA 110 (generator), NFPA 72 (fire alarm), NFPA 70E (2024) with IEEE 1584-2018 (arc flash).
- National Grid ESB 750 (service), 6 NYCRR Part 613 (petroleum bulk storage).
- NYS OGS Master Specifications 2024 (MF24) section numbers; State Finance Law 135 (separate prime contracts); Labor Law Article 8 (prevailing wage).

## Rebuild

```bash
cd job-level/src
../../venv/bin/python jl_build.py --pdf --png     # DXF sheets, PDF sets and previews for all stages and the addendum
../../venv/bin/python jl_docs.py                  # study packages and time-current curves
../../venv/bin/python jl_estimate.py              # estimates, bid form, energy memo
../../venv/bin/python jl_specs.py                 # specifications
../../venv/bin/python jl_admin.py                 # survey, reviews, construction, transmittals, addendum
```

The design follows revision 5 of the brief (2026-12-09 19:34 UTC).
