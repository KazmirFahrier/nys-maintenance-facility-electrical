# 60% design development study package

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).  
60% design development submission, 2027-04-30.

Inputs, method, results and the sheets each result appears on. Each study is updated at every milestone.

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

## 1. Load study (Article 220)

**Inputs.** Twelve months of 15-minute interval data from National Grid (peak 62 kW in January, power factor 0.90 assumed); the new loads on E-602; the EV charging limit set by the energy management system (EMS-1, 125 A per phase, section 2); a 60 kW reserve for the future heat-pump conversion; and the owner's 25% spare capacity.

**Method.** 220.87: the existing load is the 12-month peak demand at 125%. New continuous loads are added at 125% (210.19, 215.2, 625.42). The heat-pump reserve is added at full rating. The 25% spare is applied to the total. LED lighting savings are not subtracted from the measured peak, which keeps the result on the safe side (the retrofit removes about 4.8 kW).

| Item | kVA |
| --- | ---: |
| Existing load, 12-month interval peak 62 kW at 125% (220.87), PF 0.90 | 86.1 |
| EV charging at the EMS setpoint, 125 A = 45 kVA, continuous x 1.25 (220.70, 625.42(A)) | 56.3 |
| Generator auxiliaries (block heater 1.5 kW, charger) x 1.25 | 2.4 |
| New emergency lighting, exits, EUH-1 (3 kW) x 1.25 | 4.0 |
| Future heat-pump conversion of garage heat, 60 kW reserve (PF 1.0) | 60.0 |
| **Total calculated load** | **208.8** |
| Amperes at 208 V, 3-phase | 580 A |
| With 25% spare capacity (owner's requirement) | 724 A |
| **Service and switchboard rating** | **800 A** |

**Cross-check by the standard method** (Article 220 Part III, every new panel at its calculated demand, EV at the EMS limit, RTU-1 at its MCA, plus the heat-pump reserve):

| Load | kVA |
| --- | ---: |
| LP-1 | 26.1 |
| PP-1 | 29.4 |
| SP-1 | 27.7 |
| EP-1 | 2.3 |
| EVP-1 | 56.5 |
| RTU-1 at MCA | 13.7 |
| Future heat pump 60 kW | 60.0 |
| **Total** | **215.7 kVA = 599 A** |

Both methods give about 600 A; with the 25% spare the service is **800 A, 208Y/120 V, 3-phase, 4-wire**. An 800 A service needs about 290 kVA, more than the existing 225 kVA transformer can carry continuously, so the service request asks National Grid to confirm or replace T-1 (the short-circuit study carries a 300 kVA case for that reason).

**Panels.** Calculated demand and space use; the owner wants 25% of each panel's spaces left spare.

| Panel | Connected kVA | Demand kVA | Demand A | Bus | Spaces used / total | 25% spare |
| --- | ---: | ---: | ---: | ---: | :---: | :---: |
| LP-1 | 22.6 | 26.1 | 72 | 225 A | 27 / 42 | Yes |
| PP-1 | 26.7 | 29.4 | 82 | 225 A | 16 / 42 | Yes |
| EVP-1 | 115.3 | 56.5 | 157 | 225 A | 33 / 42 | Yes |
| SP-1 | 25.9 | 27.7 | 77 | 225 A | 32 / 42 | Yes |
| EP-1 | 1.8 | 2.3 | 6 | 100 A | 6 / 18 | Yes |
| FIP-1 | 5.1 | 5.9 | 16 | 125 A | 10 / 18 | Yes |

**Shown on:** E-601 (service and switchboard rating), E-602 (panel totals), E-604 (feeders), E-001 design summary.

## 2. EV charging limit (625.42, 750.30)

**Inputs.** 16 ports at full build-out (8 in the base bid, 8 on Alternate E-1), each 32 A continuous at 208 V, single-phase. Fleet use assumed: about 25 kWh per vehicle per night (a light-duty vehicle driving 70 to 80 miles), a 12-hour overnight dwell, and 90% charger and battery efficiency.

**Method.** Size the limit to recharge the whole fleet within the dwell time, then set EMS-1 to that limit. With an EMS listed for the purpose, the EV load is the EMS setpoint (625.42(A), 750.30), so the feeder, panel and service are sized for the setpoint rather than the sum of the ports.

| Item | Value |
| --- | ---: |
| Unmanaged load, 16 ports x 7.2 kVA (220.57: 7,200 VA or the nameplate, whichever is larger) | 115.2 kVA |
| Energy needed each night, 16 x 25 kWh / 0.90 | 444 kWh |
| EMS setpoint, 125 A per phase at 208 V | 45.0 kVA |
| Hours to deliver the nightly energy at the setpoint | 10.0 h (dwell 12 h) |
| Average current per port with all 16 charging, 45.0 kVA / 16 / 208 V | 13.5 A |

The 125 A setpoint recharges the full fleet in about 10 hours, inside the overnight dwell, at about 40% of the unmanaged load. EMS-1 also lets the owner shift charging away from the daytime peak, which keeps the monthly demand charge down (energy memo). The EMS label at EVP-1 states the maximum current (750.30(C)).

**Shown on:** E-601, E-602 (EVP-1), E-605 (EMS-1), E-604.

## 3. Short-circuit study (point-to-point)

**Inputs.** National Grid transformer T-1: 225 kVA, 2.5% impedance, taken at 90% of nameplate impedance for the manufacturing tolerance, with an infinite primary. Because the 800 A service may lead National Grid to install a larger unit, a 300 kVA, 2.5% case is run as well and equipment is rated for the higher of the two. Motor contribution: 4 x the full-load current of the running motors (422 A). Conductor constants (C values) for copper in nonmagnetic (PVC) or steel (EMT) raceway from the Eaton/Bussmann point-to-point tables.

**Method.** I(sc) at the transformer = FLA x 100 / (Z x 0.9). At each bus, f = 1.732 x L x I / (C x n x V) and M = 1 / (1 + f); the bus current is M times the upstream value, plus the motor contribution.

| Item | 225 kVA | 300 kVA |
| --- | ---: | ---: |
| Transformer full-load current | 625 A | 833 A |
| Bolted fault at the secondary terminals | 27.8 kA | 37.0 kA |
| Motor contribution | 422 A | 422 A |

| Bus | Fed from | f (225 kVA) | M (225 kVA) | Available, 225 kVA | Available, 300 kVA | Equipment rating |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| MSB | XFMR | 0.129 | 0.886 | 25.0 kA | 32.0 kA | 42 kA |
| LP-1 | MSB | 0.858 | 0.538 | 13.7 kA | 15.4 kA | 22 kA |
| PP-1 | MSB | 0.762 | 0.567 | 14.4 kA | 16.4 kA | 22 kA |
| EVP-1 | MSB | 0.382 | 0.723 | 18.2 kA | 21.6 kA | 42 kA |
| ATS-S | MSB | 0.686 | 0.593 | 15.0 kA | 17.2 kA | 22 kA withstand |
| SP-1 | ATS-S | 0.153 | 0.868 | 13.1 kA | 14.7 kA | 22 kA |
| ATS-E | MSB | 1.519 | 0.397 | 10.2 kA | 11.1 kA | 22 kA withstand |
| EP-1 | ATS-E | 0.201 | 0.833 | 8.5 kA | 9.2 kA | 14 kA |
| RTU-1 | MSB | 5.916 | 0.145 | 4.0 kA | 4.1 kA | 5 kA SCCR (unit nameplate) |
| FIP-1 | SP-1 | 12.229 | 0.076 | 1.4 kA | 1.4 kA | 10 kA |

Every rating exceeds the higher case by at least 10%. The generator alone delivers about 2.9 kA subtransient at its terminals (100 kW, X"d = 0.12 per unit assumed), far below the utility case, so the utility case sets the ratings.

**Service marking (110.24(A)).** The MSB is field-marked with the maximum available fault current, 32.0 kA, and the date of the calculation (2027-04-30). The marking is updated whenever National Grid changes the transformer.

**Cross-check.** Eaton's FC2 app uses the same point-to-point method; enter the transformer and feeder data above into FC2 and compare before the 100% set is sealed (open item for the reviewer, not run here).

**Shown on:** the equipment ratings on E-602. The 60% one-line does not yet show these values (review comment 1).

## 4. Generator sizing (NFPA 110)

**Inputs.** The standby and emergency load lists (E-604): radio and IT UPS and cooling unit, fuel island pumps and electronics, overhead doors, unit heater blowers, exhaust fans, egress lighting, exit signs and the fire alarm panel. Motor starting kVA from NEC Table 430.251(B) locked-rotor currents. Alternator transient reactance X'd = 0.25 per unit (typical; confirm with the manufacturer). Dip limit 15%.

**Method (60%).** Every load was assumed to start at once, and the generator was sized so its kVA covered the total starting kVA (review comment 3 asks for starting steps instead).

| Step | Loads | Starting kVA | Voltage dip |
| :---: | --- | ---: | ---: |
| 1 | All standby and emergency loads start together | 117.5 | 19.0% |

| Result | Value |
| --- | --- |
| Running load | 25.5 kVA, 22.9 kW |
| Generator | **100 kW / 125 kVA**, 208Y/120 V, diesel |
| Running load as a share of rating | 23% |
| Largest step | Step 1: 117.5 kVA, dip 19.0% |
| NFPA 110 classification | Level 1, Type 10, Class 24 |
| Fuel use at full load | 7.2 gal/h |
| Fuel required | 24 h x 7.2 gal/h (nominal tank volume) |
| Sub-base tank | **175 gal** nominal, 23.1 h at full load |
| Enclosure footprint (typical) | 10.5 x 3.7 ft |
| Tank height / pad / breaker centerline / top | 12 in. / 6 in. / 54 in. / 76 in. |
| Subtransient fault current at the terminals | 2.9 kA |

**Shown on:** E-501 detail 1 (pad, tank, heights), E-604 (steps and sizing), E-605 (sequencer), E-601.

## 5. Voltage drop

**Inputs.** Calculated load on each feeder and branch circuit (E-602), routed lengths measured on the plans (E-102, ES-101), copper at 75 C, power factor 0.90, Chapter 9 Table 9 resistance and reactance.

**Method.** VD = 1.732 (or 2 for single-phase) x I x L x Z(eff) / V, with Z(eff) = R cos(theta) + X sin(theta). Targets: 2% on feeders, 3% on branch circuits, 5% overall. Where a conductor is upsized for voltage drop, its equipment grounding conductor is increased in proportion to the circular-mil increase (250.122(B)).

**Feeders:**

| Feeder | Load (A) | OCPD (A) | Conductors and raceway | Length (ft) | VD |
| --- | ---: | ---: | --- | ---: | ---: |
| SERVICE | 580 | 800 | 3 sets of 4 300 kcmil Cu, 4 in. PVC | 35 | 0.32% |
| LP-1 | 72 | 100 | 4 #3 + #8 G Cu, 1-1/4 in. EMT | 20 | 0.30% |
| PP-1 | 82 | 110 | 4 #2 + #6 G Cu, 1-1/4 in. EMT | 22 | 0.31% |
| EVP-1 | 157 | 200 | 4 #3/0 + #6 G Cu, 2 in. EMT | 24 | 0.29% |
| ATS-S | 77 | 100 | 4 #3 + #8 G Cu, 1-1/4 in. EMT | 16 | 0.26% |
| SP-1 | 77 | 100 | 4 #3 + #8 G Cu, 1-1/4 in. EMT | 6 | 0.10% |
| ATS-E | 6 | 60 | 4 #6 + #10 G Cu, 1 in. EMT | 18 | 0.04% |
| EP-1 | 6 | 60 | 4 #6 + #10 G Cu, 1 in. EMT | 6 | 0.01% |
| RTU-1 | 30 | 50 | 3 #8 + #10 G Cu, 3/4 in. EMT | 45 | 0.83% |
| FIP-1 | 15 | 30 | 4 #8 + #10 G Cu, 3/4 in. PVC (EGC not increased: review comment 6) | 181 | 1.59% |
| GEN-ATS-E | 6 | 100 | 4 #3 + #8 G Cu, 1-1/4 in. PVC | 40 | 0.05% |
| GEN-ATS-S | 77 | 250 | 4 250 kcmil + #4 G Cu, 2-1/2 in. PVC | 52 | 0.22% |

**Branch circuits with the highest drop:**

| Circuit | Load | Length (ft) | Conductors | Branch VD | Total from the MSB |
| --- | --- | ---: | --- | ---: | ---: |
| EVP-1-2 | EVC-5A Level 2 port, 32 A (ALT E-1) | 196 | #6 (from #8), #8 G | 2.96% | 3.25% |
| EVP-1-6 | EVC-5B Level 2 port, 32 A (ALT E-1) | 196 | #6 (from #8), #8 G | 2.96% | 3.25% |
| SP-1-22 | Unit heater blowers UH-1, UH-2 (1/4 hp, 5.8 A each) | 141 | #10 (from #12), #10 G | 2.86% | 3.22% |
| PP-1-1 | Receptacles, garage north and west (GFCI, 48 in.) | 110 | #12, #12 G | 2.75% | 3.06% |
| SP-1-24 | Unit heater blowers UH-3, UH-4 (1/4 hp, 5.8 A each) | 81 | #12, #12 G | 2.71% | 3.06% |
| EVP-1-25 | EVC-4A Level 2 port, 32 A | 178 | #6 (from #8), #8 G | 2.68% | 2.98% |
| EVP-1-29 | EVC-4B Level 2 port, 32 A | 178 | #6 (from #8), #8 G | 2.68% | 2.98% |
| PP-1-2 | L-1 vehicle lift, 3 hp | 168 | #12, #12 G | 2.58% | 2.89% |
| LP-1-6 | Microwave, crew room (GFCI) | 60 | #12, #12 G | 2.50% | 2.80% |
| LP-1-14 | Copier, records | 60 | #12, #12 G | 2.50% | 2.80% |
| LP-1-3 | Lighting, garage bay 2 (type A) | 158 | #10 (from #12), #10 G | 2.44% | 2.74% |
| EVP-1-17 | EVC-3A Level 2 port, 32 A | 160 | #6 (from #8), #8 G | 2.41% | 2.71% |

Worst total from the MSB to any outlet: **3.25%** (limit 5%).

**Shown on:** E-604 (feeder schedule and VD summary), E-602 (wire sizes).

## 6. Raceway, box and pull-box fill

**Method.** Conduit fill by Chapter 9 Table 1 (40% for three or more conductors) with THHN/THWN-2 areas from Table 5 and raceway areas from Table 4; device boxes by 314.16(B); pull boxes and handholes by 314.28(A).

| Feeder | Conductors | Conductor area (in2) | Raceway | Fill |
| --- | --- | ---: | --- | ---: |
| LP-1 | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. EMT | 28% |
| PP-1 | 4 #2 + 1 #6 | 0.514 | 1-1/4 in. EMT | 34% |
| EVP-1 | 4 #3/0 + 1 #6 | 1.122 | 2 in. EMT | 33% |
| ATS-S | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. EMT | 28% |
| SP-1 | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. EMT | 28% |
| ATS-E | 4 #6 + 1 #10 | 0.224 | 1 in. EMT | 26% |
| EP-1 | 4 #6 + 1 #10 | 0.224 | 1 in. EMT | 26% |
| RTU-1 | 3 #8 + 1 #10 | 0.131 | 3/4 in. EMT | 25% |
| FIP-1 | 4 #8 + 1 #10 | 0.168 | 3/4 in. PVC | 33% |
| GEN-ATS-E | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. PVC | 29% |
| GEN-ATS-S | 4 250 kcmil + 1 #4 | 1.670 | 2-1/2 in. PVC | 36% |

**Service lateral.** 3 sets of 4 x 300 kcmil in 4 in. PVC Schedule 40 plus one spare, concrete-encased under the slab: 1.84 in2 in a 12.55 in2 raceway, 15% fill.

**EV branch circuits.** Two pedestals share each 1-1/4 in. PVC conduit (EV-C1 to EV-C4): four 2-pole circuits, 8 current-carrying #6 conductors plus #8 EGCs. Eight conductors take the 70% adjustment (310.15(C)(1)): #6 THWN-2 at 75 A (90 C column) x 0.70 = 52.5 A, above the 40 A breaker, and the 75 C terminations still allow 65 A. Circuits EVC-6 to EVC-8 on Alternate E-1 are #4 for voltage drop.

| Pull point | Rule | Minimum size |
| --- | --- | --- |
| Straight pull, 4 in. service conduits | 8 x 4 in. (314.28(A)(1)) | 32 in. long |
| Angle pull at EV handholes, 2 in. future conduit with two 1-1/4 in. | 6 x 2 in. + 1.25 + 1.25 in. (314.28(A)(2)) | 14.5 in. |
| Angle pull at FIP-1 junction, two 3/4 in. with one 1 in. | 6 x 1 in. + 0.75 + 0.75 in. | 7.5 in. |
| Device box with a duplex receptacle, four #12 and EGC | 314.16(B) | 15.75 in3 (use a 4 in. square, 1-1/2 in. deep box, 21 in3) |

Handholes HH-1 to HH-4 on ES-101 are 17 x 30 in. (Tier 15), above the angle-pull minimum.

**Shown on:** E-604 (conduit sizes), ES-101 (EV conduit schedule, handholes), E-501 (duct bank).

## 7. Grounding and bonding

**Method.** Grounding electrode conductor from Table 250.66 on the total service conductor area; main and supply-side bonding jumpers from Table 250.102(C)(1); equipment grounding conductors from Table 250.122, increased in proportion where the phase conductors were upsized (250.122(B)).

| Item | Basis | Size |
| --- | --- | --- |
| Grounding electrode conductor to water pipe and building steel | 900 kcmil service conductors, Table 250.66 | #2/0 Cu |
| Main bonding jumper | 250.28(D), Table 250.102(C)(1) | #2/0 Cu |
| Water-meter bonding jumper (survey item S-12) | 250.53(D)(1), 250.68(B) | #2/0 Cu |
| Bond to building steel | 250.104(C) | #2/0 Cu |
| Ground rods (two, 8 ft apart; 6 ft is the minimum) | 250.53(A)(2), 250.66(A) | #6 Cu |
| Concrete-encased electrode at the MSB pad | 250.52(A)(3), 250.66(B) | #4 Cu |
| EGC, GEN-1 to ATS-E | Table 250.122, 40 A | #8 Cu |
| EGC, GEN-1 to ATS-S | Table 250.122, 100 A | #4 Cu |
| EGC, SP-1 to FIP-1 (upsized feeder) | Table 250.122 (not increased at 60%) | #10 Cu |
| Intersystem bonding termination | 250.94 | At the MSB |

**Generator (60%).** E-501 detail 1 bonds neutral to ground at GEN-1 while E-601 shows 3-pole transfer switches with a solid neutral. That combination puts neutral current on the grounding conductors (review comment 7).

**Fuel island.** Dispenser and pump enclosures, the canopy steel, the e-stop stations and the metal conduits are bonded with #8 Cu through bonding-type locknuts or jumpers around the sealing fittings (514.16, 501.30(A)). The dispenser sump bond ties to the island grid (E-502 detail 7).

**Shown on:** E-103, E-501 detail 7, E-502 detail 7, E-601.

## 8. Lighting

**Inputs.** Luminaire photometry from the fixture schedule (E-603): lumens, input watts and a cosine-power intensity distribution for each type. Light loss factors: 0.81 in the garage (lamp lumen depreciation 0.90 x dirt 0.90 for vehicle repair) and 0.85 elsewhere. Work plane 2.5 ft. Targets: 50 fc maintained in the repair bays and 30 fc in the offices (owner).

**Method.** Point-by-point direct illuminance on a 2 ft grid in each room (inverse-square and cosine laws), times the light loss factor. Inter-reflections are left out, which understates the result a little. Lighting power is checked by the space-by-space method of the 2025 Energy Conservation Construction Code of New York State (ASHRAE 90.1-2022 Table 9.6.1 allowances).

| Room | Name | Area (ft2) | Luminaires | Avg fc | Min fc | Target fc | LLF | Watts | W/ft2 | Allowed W/ft2 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | Repair Garage (4 Bays) | 7,200 | 18 A, 6 AE | 54 | 21 | 50 | 0.81 | 4,446 | 0.62 | 0.60 |
| 101 | Corridor | 240 | 2 D, 1 DE | 13 | 6 | 10 | 0.85 | 81 | 0.34 | 0.41 |
| 102 | Electrical | 168 | 2 CE, 1 C | 34 | 13 | 30 | 0.85 | 100 | 0.60 | 0.43 |
| 104 | Men's Locker / Toilet | 392 | 1 DE, 3 D | 16 | 7 | 15 | 0.85 | 104 | 0.27 | 0.52 |
| 105 | Women's Locker / Toilet | 392 | 1 DE, 3 D | 16 | 7 | 15 | 0.85 | 104 | 0.27 | 0.52 |
| 106 | Crew Room | 520 | 8 B | 52 | 25 | 30 | 0.85 | 400 | 0.77 | 0.59 |
| 107 | Supervisor | 260 | 4 B | 44 | 24 | 30 | 0.85 | 200 | 0.77 | 0.66 |
| 108 | Records / Office | 260 | 4 B | 44 | 24 | 30 | 0.85 | 200 | 0.77 | 0.66 |
| 103 | Mechanical | 96 | 1 CE | 16 | 9 | 20 | 0.85 | 32 | 0.33 | 0.43 |
| 109 | Radio / IT | 72 | 1 CE, 1 C | 32 | 19 | 30 | 0.85 | 68 | 0.94 | 0.43 |

**Light levels.** Below target: room 103, 16 fc of 20. Reflected light, left out here, makes up a gap of about 1 fc in a light-colored office; confirm it in DIALux.

**Lighting power:** 5,735 W installed against 5,621 W allowed: **does not comply** (review comment 8). The garage alone is slightly above its own allowance; the space-by-space method compares the building totals.

**Egress illumination on emergency power** (BCNYS 1008.3.5, NEC 700.16): average 22.2 fc, minimum 6.9 fc, maximum-to-minimum 4.6:1, against 1 fc average, 0.1 fc minimum and 40:1.

**Cross-check.** The brief calls for DIALux evo. Model the garage and the office wing in DIALux with the selected products' IES files before the 100% set; the direct-only method here should come out a little low.

**Shown on:** E-101, E-603 (fixture schedule, compliance table, egress notes).

## 9. Coordination and arc flash

Part of the 90% package, once the devices are final. The device choices in this package are the ones review comment 2 found cannot coordinate.

## 10. Energy and cost (preliminary)

**Inputs:** the existing fixtures from the survey and this package's lighting layout; 3,120 h a year in the garage and 2,600 h in the office wing, with the sensors cutting those hours to 70% and 80%; exits and emergency units on 8,760 h; $0.16/kWh and $15.58/kW-month (assumed, as in the 90% memo).  
**Method:** connected kW times hours, before and after, the method of the energy memo.  
**Result:** interior lighting falls from 11.8 kW to 5.8 kW and from 35,884 to 13,030 kWh a year, about $4,781 a year in energy and demand charges. The office layout here is the one review comment 8 found over the lighting power allowance, so the office figure falls further at 90%. Lot lighting, EV charging energy, demand charges and the simple payback follow in the 90% [energy and cost memo](energy-memo.md).  
**Shown on:** no sheet at 60%; the 90% memo carries the final figures.

| Area | Existing kW | Existing kWh/yr | New kW | New kWh/yr |
| --- | ---: | ---: | ---: | ---: |
| Repair garage (100) | 9.62 | 30,008 | 4.44 | 9,697 |
| Office and crew wing | 2.16 | 5,613 | 1.28 | 2,658 |
| Exits, emergency units, exterior egress | 0.030 | 263 | 0.077 | 675 |
| **Total** | **11.81** | **35,884** | **5.79** | **13,030** |
