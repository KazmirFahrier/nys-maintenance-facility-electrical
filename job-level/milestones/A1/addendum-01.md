# Addendum No. 1 to the Contract E bid documents

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).

Dated 2027-09-03. Changes the 100% bid set of 2027-08-27.

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

**To all bidders.** This addendum is part of the contract documents. Acknowledge it in the space for addenda on the [bid form](../../bid/bid-form.md).

A review of the bid set after it was issued found four errors that change the design (items 1 to 4), one room below its light level target (item 5) and places where the drawings, the specifications and the bid form disagreed (items 6 to 9). The 30, 60, 90 and 100% sets stay as they were issued.

## Changes

| Item | Change | Why | Where |
| --- | --- | --- | --- |
| AD1-1 | **Fuel tank: 260 gal in place of 175 gal** | NFPA 110 5.5.3 asks for a main tank of at least 133% of the fuel for the class: 3.3 gal/h x 48 h x 1.33 = 211 gal. The tank is 8 in. taller, so the breaker handles are at 66 in. (79 in. maximum, 240.24(A)). The owner's notice to DEC gives the new size. | E-001, E-501, E-601, E-604; 26 32 13.13 |
| AD1-2 | **Conduits EV-C3 and EV-C4: 1-1/2 in. in place of 1-1/4 in.** | The longer circuits of Alternate E-1 use #4 conductors, which would fill the 1-1/4 in. conduits to 42% and 51% (40% maximum, Chapter 9 Table 1). In 1-1/2 in. they fill 31% and 37%. The base bid buries these conduits, so the size has to be right now. The 2 in. future spare in the same trench, already priced, is now drawn as EV-S1. | ES-101, E-501; 26 05 43 |
| AD1-3 | **Permanent connection for a temporary generator: TGC-1 with manual transfer switch MTS-1** | The emergency system has one alternate source. 700.3(F) asks for a permanent means to connect a temporary one while GEN-1 is out for maintenance or repair. A second start contact on ATS-E starts the temporary generator, so that it picks up the emergency loads within 10 s. | E-001, ES-101, E-601, E-604, E-605; 26 36 00 |
| AD1-4 | **CB-GS short-time pickup: 3 x (300 A) in place of 6 x (600 A)** | GEN-1 sustains about 416 A into a bolted fault, below the old pickup, so the breaker would have waited about 53 s on its long-time curve. At 3 x it clears in about 0.35 s. | E-601, E-604; 26 05 73.16 |
| AD1-5 | **Mechanical room 103: a second 32 W strip (type C, LP-1-11)** | One strip gave 16 fc against the 20 fc target; two give 29 fc. The building uses 5,423 W of the 5,621 W allowed. | E-001, E-101, E-602, E-603 |
| AD1-6 | **PCB ballasts in the base bid: 17 in place of 12** | The specification and the bid form now carry the count presumed on ED-101. Differences are still adjusted at unit price 2. | 01 21 00, bid form |
| AD1-7 | **Concrete-encased electrode removed** | E-103 shows none (the footing steel of the existing building is not accessible, 250.50 Exception); the specification asked for a #4 connection. | 26 05 26 |
| AD1-8 | **Transfer sequence: ATS-S transfers 15 s after the loss of power, 5 s after ATS-E** | The specification said 10 s after ATS-E. E-605 stands. | 26 36 00 |
| AD1-9 | **Drawing index, wording and code references** | See the two lists below. | E-001, E-501, E-601 to E-604 |

**Code references corrected (AD1-9).** The equipment stays; only the claim that a rule requires it changes.

- The Type 1 SPD on the MSB is by choice: 230.67 covers dwellings and similar occupancies (E-601, E-602).
- The disconnect in each EV pedestal is by choice: 625.43 asks for one above 60 A or 150 V to ground (E-501, E-604).
- The maintenance switch on the MSB main is by choice: 240.87 starts at 1,200 A (26 24 13, 26 05 73.16).
- The receptacle demand factor is 220.47 in the 2023 NEC, not 220.44 (every panel on E-602, not clouded one by one).
- Spare spaces are counted as 25% of the poles in use, not 25% of the panel (E-602, 26 24 16).
- The light levels on E-603 are the direct component only; reflected light is left out.

**Locations and wording corrected in the specifications.** The drawings were right.

- FACP-1 and the remote annunciator RA-1 are in corridor 101, not room 102 (28 31 01.0, 26 32 13.13).
- Mechanical room 103 has a toggle switch, not an occupancy sensor (26 09 23).
- Cover over buried raceways is 24 in. under paving and the lot and 30 in. under drives, as noted on ES-101 (26 05 43). Unit price 1 is still for a trench with 30 in. cover.
- ATS-E is a 40 A switch; a 100 A frame is acceptable (26 36 00).

## Drawings reissued

[Addendum-01_Drawings.pdf](Addendum-01_Drawings.pdf): 9 sheets at revision 1, with each change clouded and tagged with its item. **This PDF is not an AutoCAD plot.** The repository's Python code drew it from the DXFs in [dwg/A1](../../dwg/A1/). To replace it with DWGs and AutoCAD plots, run `build_jl.bat A1` and then `jl_collect.py <run folder> A1` ([acad/](../../acad/)).

| Sheet | Title | Revision | Items |
| --- | --- | :---: | --- |
| E-001 | Symbols, Notes and Drawing Index | 1 | AD1-1, AD1-3, AD1-5, AD1-9 |
| ES-101 | Electrical Site Plan | 1 | AD1-2, AD1-3 |
| E-101 | Lighting Plan | 1 | AD1-5 |
| E-501 | Electrical Details | 1 | AD1-1, AD1-2, AD1-9 |
| E-601 | One-Line Diagram | 1 | AD1-1, AD1-3, AD1-4, AD1-9 |
| E-602 | Panel Schedules | 1 | AD1-5, AD1-9 |
| E-603 | Lighting Fixture and Control Schedules | 1 | AD1-5, AD1-9 |
| E-604 | Feeder and Equipment Schedules | 1 | AD1-1, AD1-3, AD1-4, AD1-9 |
| E-605 | Standby Power and Controls Riser | 1 | AD1-3 |

The other ten sheets stand as issued, with one correction made here: on ED-601 (condition S-9) and ED-101 (keynote 5), read 'compact fluorescent' for 'incandescent' exit signs.

## Specification sections changed

The [sections](../../specs/README.md) are shown as changed.

| Section | Change |
| --- | --- |
| [01 21 00](../../specs/01-21-00.md) | Unit price 2: the base bid includes 17 PCB ballasts, the count presumed on ED-101 (was 12) |
| [26 05 26](../../specs/26-05-26.md) | Concrete-encased electrode removed: E-103 shows none (existing slab, 250.50 Exception) |
| [26 05 43](../../specs/26-05-43.md) | EV-C3 and EV-C4 are 1-1/2 in.; cover as noted on ES-101 (24 in., 30 in. under drives) |
| [26 05 73.16](../../specs/26-05-73.16.md) | CB-GS short-time pickup 3 x (300 A), below the generator's sustained fault current (was 6 x) |
| [26 09 23](../../specs/26-09-23.md) | Sensor locations as on E-101 and E-603: mechanical room 103 has a toggle switch, not a sensor |
| [26 24 13](../../specs/26-24-13.md) | The maintenance switch on the main is by choice: 240.87 starts at 1,200 A |
| [26 24 16](../../specs/26-24-16.md) | Spare spaces stated as they are counted on E-602: 25% of the poles in use |
| [26 32 13.13](../../specs/26-32-13.13.md) | 260 gal tank (was 175 gal) for NFPA 110 5.5.3; remote annunciator in corridor 101 |
| [26 36 00](../../specs/26-36-00.md) | TGC-1 and MTS-1 added (700.3(F)); ATS-S delay matched to E-605; ATS-E frame size stated |
| [28 31 01.0](../../specs/28-31-01.0.md) | FACP-1 is in corridor 101, as on FA-101 |

## For information, not part of the addendum

- The engineer's estimate goes from $969,424 to $981,146 ([estimate](../../bid/estimate-addendum-01.md)). The prices of the larger tank and of TGC-1 are assumptions.
- The [study package](../../calcs/addendum-01-study-package.md) replaces the 100% package.
- The rules in items 1 and 3 were read in published commentary, not in NFPA 110 or the NEC. Check them there before relying on them.
- Items 1 and 4 rest on typical generator and breaker data. Confirm both with the manufacturer's tank data, decrement curve and breaker curves (26 32 13.13, 26 05 73.16).
