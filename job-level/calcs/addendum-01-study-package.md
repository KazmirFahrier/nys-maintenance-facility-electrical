# Addendum No. 1 study package

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).  
Addendum No. 1, 2027-09-03.

Inputs, method, results and the sheets each result appears on. Each study is updated at every milestone.

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

This package replaces the 100% package. What changed: the fuel tank (section 6), CB-GS's setting (section 4), the temporary generator connection (section 7), EV conduit sizes (section 9), the electrode list (section 10) and room 103's lighting (section 11). The other results are the same as in the bid set, except LP-1's load, which rises by 32 W. The change list is in [Addendum No. 1](../milestones/A1/addendum-01.md).

## 1. Load study (Article 220)

**Inputs.** Twelve months of 15-minute interval data from National Grid (peak 62 kW in January, power factor 0.90 assumed); the new loads on E-602; the EV charging limit set by the energy management system (EMS-1, 125 A per phase, section 2); a 60 kW reserve for the future heat-pump conversion; and the owner's 25% spare capacity.

**Method.** 220.87: the existing load is the 12-month peak demand at 125%. New continuous loads are added at 125% (210.19, 215.2, 625.42). The heat-pump reserve is added at full rating. The 25% spare is applied to the total. LED lighting savings are not subtracted from the measured peak, which keeps the result on the safe side (the retrofit removes about 5.1 kW).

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
| LP-1 | 25.7 |
| PP-1 | 29.4 |
| SP-1 | 27.7 |
| EP-1 | 2.3 |
| EVP-1 | 56.5 |
| RTU-1 at MCA | 13.7 |
| Future heat pump 60 kW | 60.0 |
| **Total** | **215.3 kVA = 598 A** |

Both methods give about 600 A; with the 25% spare the service is **800 A, 208Y/120 V, 3-phase, 4-wire**. An 800 A service needs about 290 kVA, more than the existing 225 kVA transformer can carry continuously, so the service request asks National Grid to confirm or replace T-1 (the short-circuit study carries a 300 kVA case for that reason).

**Panels.** Calculated demand and space use; the owner wants 25% of each panel's spaces left spare.

| Panel | Connected kVA | Demand kVA | Demand A | Bus | Spaces used / total | 25% spare |
| --- | ---: | ---: | ---: | ---: | :---: | :---: |
| LP-1 | 22.3 | 25.7 | 71 | 225 A | 27 / 42 | Yes |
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

**Inputs.** National Grid transformer T-1: 225 kVA, 2.5% impedance, taken at 90% of nameplate impedance for the manufacturing tolerance, with an infinite primary. Because the 800 A service may lead National Grid to install a larger unit, a 300 kVA, 2.5% case is run as well and equipment is rated for the higher of the two. National Grid's answer after the 60% review (fictional) keeps T-1 and reserves a change to 300 kVA on the same pad if demand grows, so both cases stand. Motor contribution: 4 x the full-load current of the running motors (422 A). Conductor constants (C values) for copper in nonmagnetic (PVC) or steel (EMT) raceway from the Eaton/Bussmann point-to-point tables.

**Method.** I(sc) at the transformer = FLA x 100 / (Z x 0.9). At each bus, f = 1.732 x L x I / (C x n x V) and M = 1 / (1 + f); the bus current is M times the upstream value, plus the motor contribution.

| Item | 225 kVA | 300 kVA |
| --- | ---: | ---: |
| Transformer full-load current | 625 A | 833 A |
| Bolted fault at the secondary terminals | 27.8 kA | 37.0 kA |
| Motor contribution | 422 A | 422 A |

| Bus | Fed from | f (225 kVA) | M (225 kVA) | Available, 225 kVA | Available, 300 kVA | Equipment rating |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| MSB | XFMR | 0.129 | 0.886 | 25.0 kA | 32.0 kA | 42 kA fully rated |
| LP-1 | MSB | 0.858 | 0.538 | 13.7 kA | 15.4 kA | 22 kA |
| PP-1 | MSB | 0.762 | 0.567 | 14.4 kA | 16.4 kA | 22 kA |
| EVP-1 | MSB | 0.382 | 0.723 | 18.2 kA | 21.6 kA | 42 kA |
| ATS-S | MSB | 0.686 | 0.593 | 15.0 kA | 17.2 kA | 22 kA withstand |
| SP-1 | ATS-S | 0.153 | 0.868 | 13.1 kA | 14.7 kA | 22 kA |
| ATS-E | MSB | 2.366 | 0.297 | 7.7 kA | 8.2 kA | 22 kA withstand |
| EP-1 | ATS-E | 0.234 | 0.810 | 6.3 kA | 6.7 kA | 200 kA (Class CF fuses) |
| RTU-1 | MSB | 5.916 | 0.145 | 4.0 kA | 4.1 kA | 5 kA SCCR (unit nameplate) |
| FIP-1 | SP-1 | 12.229 | 0.076 | 1.4 kA | 1.4 kA | 10 kA |

Every rating exceeds the higher case by at least 10%. The generator alone delivers about 1.2 kA subtransient at its terminals (40 kW, X"d = 0.12 per unit assumed), far below the utility case, so the utility case sets the ratings.

**Service marking (110.24(A)).** The MSB is field-marked with the maximum available fault current, 32.0 kA, and the date of the calculation (2027-09-03). The marking is updated whenever National Grid changes the transformer.

**Cross-check.** Eaton's FC2 app uses the same point-to-point method; enter the transformer and feeder data above into FC2 and compare before the 100% set is sealed (open item for the reviewer, not run here).

**Shown on:** E-601 (available fault current at each bus and the 110.24 marking), E-602 (panel ratings), the specifications (26 24 13, 26 24 16, 26 36 00 withstand ratings).

## 4. Selective coordination of the emergency system (700.32)

**Inputs.** The overcurrent devices on both sources of EP-1, the available fault current at each device (section 3) and the generator's subtransient and sustained short-circuit current (section 6).

**Method.** For each pair of devices in series, the downstream device must clear before the upstream device starts to open, at every current up to the fault current available at the downstream device (700.32). Breaker bands use representative long-time, short-time and instantaneous characteristics with manufacturing tolerances; fuse pairs use the manufacturer's published selectivity ratio (2:1 for time-delay Class J upstream of Class CF). The contractor's coordination study (26 05 73.16) repeats this with the manufacturer's software and the actual devices before the equipment is released for manufacture.

| Source | Downstream device | Upstream device | Fault current | Result |
| --- | --- | --- | --- | --- |
| Normal | 20 A Class CF time-delay fuses | 40 A Class J time-delay fuses in fused switch | 6.7 kA | Selective (manufacturer's 2:1 fuse ratio) |
| Normal | 40 A Class J time-delay fuses in fused switch | 800 A LSI with ERMS | 32.0 kA | Selective up to 32.0 kA |
| Generator | 20 A Class CF time-delay fuses | 40 A electronic LSI, STPU 8x, STD 0.3 s, inst. OFF | 1.2 kA | Selective up to 1.2 kA |

![Time-current curves, normal source](figures/tcc-90-normal.png)

![Time-current curves, generator source](figures/tcc-90-generator.png)

**Why it works.** Thermal-magnetic breakers cannot coordinate here: at the generator's limited fault current, the instantaneous trips of a 60 A main and a 100 A generator breaker overlap the 20 A branch breaker's (the 60% design, review comment 2). Fuses on the emergency side current-limit, so a 2:1 ratio is enough, and the generator breaker has no instantaneous trip and a 0.3 s short-time delay, which is longer than any Class CF fuse takes to clear the 1.2 kA the generator can deliver. On the utility side the MSB main's instantaneous pickup (12 x 800 A = 9.6 kA) is above the fault current at ATS-E, so a fault on the emergency system cannot trip it instantaneously.

**CB-GS's short-time pickup (Addendum No. 1).** The bid set had CB-GS at 6 x, 600 A. GEN-1 starts a bolted fault at 1.2 kA, but its current falls below 600 A in about 32 ms and settles at 416 A, so the breaker would wait on its long-time band, about 53 s. At 3 x, 300 A, the sustained current is above the pickup with tolerance and the breaker clears in about 0.35 s. The largest load it carries, every standby load running plus the largest starting step, is about 141 A, under half the new pickup.

The lower setting has one cost. Between about 270 and 360 A a fault on the 30 A feeder to FIP-1 can open CB-GS before the feeder breaker. SP-1 is optional standby (Article 702), which has no selective coordination rule, and a generator breaker that clears a fault matters more here. Confirm both settings with the generator's decrement curve and the breaker's curves (26 05 73.16).

![CB-GS at 6 x and 3 x short-time pickup](figures/tcc-A1-cb-gs.png)

**Maintenance mode.** ERMS is provided by choice: 240.87 asks for a method to reduce clearing time only where the breaker can be set at 1,200 A or more. While it is switched on, the MSB main trips instantaneously above about 1.6 kA and is no longer selective with the 40 A fuses. ERMS is used only while a qualified person works on the energized switchboard; if the main opens, ATS-E transfers EP-1 to GEN-1 within 10 seconds.

**Device settings for the specifications:**

| Device | Type | Settings |
| --- | --- | --- |
| MSB main | 800 A LSI with ERMS | LT 1.0 x In; STPU 6 x; STD 0.3 s (I2t off); INST 12 x; ERMS INST 2 x when switched on |
| ATS-E feeder (MSB) | 40 A Class J time-delay fuses in fused switch | 60 A fused switch, Class J time-delay 40 A |
| CB-GE (on GEN-1) | 40 A electronic LSI, STPU 8x, STD 0.3 s, inst. OFF | LT 1.0 x In; STPU 8 x; STD 0.3 s (I2t off); INST off |
| CB-GS (on GEN-1) | 100 A electronic LSI, STPU 3x, STD 0.3 s, inst. OFF | LT 1.0 x In; STPU 3 x; STD 0.3 s; INST off |
| EP-1 branches | 20 A Class CF time-delay fuses | Fusible panelboard, Class CF time-delay, 20 A |

**Shown on:** E-601 (devices), E-602 (EP-1 fusible schedule), 26 24 13, 26 24 16, 26 28 16 and 26 36 00 (settings), 26 05 73.16 (study requirements).

## 5. Arc-flash hazard analysis (IEEE 1584-2018, NFPA 70E)

**Inputs.** Bolted fault currents from section 3 (both transformer cases on utility power; the generator case is computed separately below), the clearing times of the protective devices in section 4, and IEEE 1584-2018 equipment classes: switchboard VCB, 32 mm gap, 508 mm enclosure, 610 mm (24 in.) working distance; panelboards VCB, 25 mm gap, 355 x 305 x 250 mm (FIP-1 is a shallow enclosure), 457 mm (18 in.) working distance.

**Method.** The IEEE 1584-2018 model at 208 V: intermediate arcing currents at 600 V, interpolated to 208 V, with the arcing-current variation factor for the reduced current. The clearing time is read from the device curve at both the full and the reduced arcing current, incident energy is computed for both and the larger is kept, for each transformer case. Times are capped at 2 s (IEEE 1584-2018, B.1.2). The model used here reproduces the standard's low-voltage worked example (Annex D.2). The motor contribution (about 0.4 kA) is left out of the arcing current because it decays within a few cycles; leaving it out lowers the arcing current and lengthens the breaker clearing times, the conservative direction here. At the MSB it changes the result by less than 2%.

| Bus | Bolted kA | Arcing kA | Clearing device | Time | Working distance (in.) | Incident energy (cal/cm2) | Arc-flash boundary (in.) | Governing case | PPE |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | --- |
| MSB | 24.6 | 10.44 | 800 A LSI with ERMS | 350 ms | 24 | 6.09 | 66 | 225 kVA | Arc-rated clothing and face shield at least 8 cal/cm2 |
| MSB, ERMS on | 31.6 | 12.59 | 800 A LSI, ERMS INST 2 x | 50 ms | 24 | 1.07 | 22 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| LP-1 | 15.0 | 6.98 | 90 A TM | 25 ms | 18 | 0.41 | 9 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| PP-1 | 16.0 | 7.41 | 110 A TM | 25 ms | 18 | 0.44 | 10 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| EVP-1 | 21.2 | 9.66 | 200 A TM | 25 ms | 18 | 0.58 | 11 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| ATS-S | 16.8 | 7.78 | 100 A TM | 25 ms | 18 | 0.46 | 10 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| SP-1 | 14.3 | 6.63 | 100 A TM | 25 ms | 18 | 0.39 | 9 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| ATS-E | 7.8 | 3.50 | 40 A Class J time-delay fuses | 4 ms | 18 | 0.03 | 2 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| EP-1 | 6.2 | 2.75 | 40 A Class J time-delay fuses | 4 ms | 18 | 0.02 | 2 | 300 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| FIP-1 | 1.0 | 0.36 | 30 A TM | 1419 ms | 18 | 0.80 | 14 | 225 kVA | Below 1.2 cal/cm2: arc-rated PPE not required by the incident energy; follow 130.5 |
| MSB line side | 31.6 | 12.59 | Utility primary fuse (curve not available): 2 s | 2 s (cap) | 24 | 42.73 | 224 | 300 kVA | Above 40 cal/cm2: no energized work |

**Notes.**

1. The MSB is worse with the smaller transformer: at 225 kVA the reduced arcing current (9.0 kA) falls below the main's instantaneous pickup with tolerance, so the arc lasts the full 0.35 s short-time band. ERMS brings the MSB to about 1.1 cal/cm2 while it is on.
2. The line side of the MSB main is cleared only by the utility's primary fuse, whose curve National Grid has not supplied; with the 2 s cap it is above 40 cal/cm2. The label says no energized work there.
3. FIP-1's bolted fault current is about 1 kA. IEEE 1584-2018 notes that sustained arcs are possible but less likely below 2 kA at 240 V or less; the value is reported, not discounted.
4. The buses that can be fed from GEN-1 are checked on generator power below. Lower fault current does not mean lower incident energy: it can push the arcing current below a device's short-time or instantaneous pickup, and the arc then lasts much longer.

**On generator power.** GEN-1 is 40 kW (139 A rated). Its fault current decays from the subtransient value (X''d = 0.12) through the transient value (X'd = 0.25) to a sustained 3 x rated, held by the permanent-magnet excitation, with time constants T''d = 15 ms and T'd = 150 ms (typical values, assumed). The study steps through the fault one millisecond at a time: the bolted current at the bus is recomputed from the decrement curve, then the IEEE 1584-2018 arcing current, the incident-energy rate, and the device's progress toward clearing (the sum of dt over its clearing time at that current). This is done for Iarc and Iarc,min, and the larger energy is kept. The 2 s cap applies.

| Bus | Bolted kA at fault start | Bolted kA at clearing | Arcing kA at clearing | Clearing device | Time | Incident energy (cal/cm2) | Arc-flash boundary (in.) | Utility case (cal/cm2) | Governing source |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| ATS-E | 0.93 | 0.38 | 0.13 | 40 A electronic LSI, STPU 8x, STD 0.3 s, inst. OFF | 2 s (cap) | 0.53 | 11 | 0.03 | Generator |
| EP-1 | 0.90 | 0.38 | 0.13 | 40 A electronic LSI, STPU 8x, STD 0.3 s, inst. OFF | 2 s (cap) | 0.53 | 11 | 0.02 | Generator |
| ATS-S | 1.05 | 0.40 | 0.14 | 100 A electronic LSI, STPU 3x, STD 0.3 s, inst. OFF | 2 s (cap) | 0.57 | 11 | 0.46 | Generator |
| SP-1 | 1.04 | 0.40 | 0.14 | 100 A electronic LSI, STPU 3x, STD 0.3 s, inst. OFF | 2 s (cap) | 0.56 | 11 | 0.39 | Generator |
| FIP-1 | 0.52 | 0.29 | 0.10 | 30 A TM | 2 s (cap) | 0.26 | 7 | 0.80 | Utility |

On generator power the arcing current at ATS-E, EP-1, ATS-S and SP-1 is too low to reach the instantaneous or short-time pickup of the clearing device, and its long-time band needs more than 2 s, so the arc runs to the 2 s cap. The incident energy there is higher than on utility power, so **the generator case governs those buses** and their labels carry the generator value. The highest is 0.57 cal/cm2 at ATS-S, still below 1.2 cal/cm2. The utility case still governs FIP-1. **Limits:** at ATS-E, EP-1, ATS-S, SP-1 and FIP-1 the bolted current falls below 0.5 kA, the bottom of the IEEE 1584-2018 range, before the 2 s cap; those values are extrapolated. The decrement constants are typical, not GEN-1's. Both stay open until the generator vendor's decrement curve and the breaker's trip curve are entered in the 26 05 73.19 study; the labels for these buses are to be issued from that study.

**Labels (NFPA 70E 130.5(H)).** NEC 110.16(B) asks for a detailed label only on equipment rated 1,000 A or more, so at 800 A these are provided by choice. Each label carries the larger result of the utility and generator cases. It gives the nominal voltage (208Y/120 V), the available fault current, the clearing time of the protective device, the date of the study, the incident energy and its working distance, the arc-flash boundary, the limited approach boundary (3 ft 6 in. for exposed fixed parts) and the restricted approach boundary (1 ft 0 in.). Example for the MSB load side:

```
WARNING - ARC FLASH AND SHOCK HAZARD
Equipment: MSB (load side)     Nominal voltage: 208Y/120 V
Available fault current: 32.0 kA   Clearing time: 0.35 s (800 A LSI, ERMS off)
Incident energy: 6.1 cal/cm2 at 24 in.   Arc-flash boundary: 66 in.
With ERMS on: 1.1 cal/cm2 at 24 in., boundary 22 in.
Limited approach 3 ft 6 in.   Restricted approach 1 ft 0 in.
Study date: 2027-09-03   Review the study every 5 years or after any change (130.5(G))
```

**Shown on:** label content in 26 05 53 and 26 05 73.19; E-401 (label locations).

## 6. Generator sizing (NFPA 110)

**Inputs.** The standby and emergency load lists (E-604): radio and IT UPS and cooling unit, fuel island pumps and electronics, overhead doors, unit heater blowers, exhaust fans, egress lighting, exit signs and the fire alarm panel. Motor starting kVA from NEC Table 430.251(B) locked-rotor currents. Alternator transient reactance X'd = 0.25 per unit (typical; confirm with the manufacturer). Dip limit 15%.

**Method.** The loads start in steps: ATS-E first (NFPA 110 Type 10, within 10 s), then ATS-S, then a load sequencer brings on the exhaust fans and the unit heater blowers; door operators run one at a time. Voltage dip at each step: dip = X'd S / (1 + X'd S), with S the step kVA over the alternator kVA. The generator is the smallest standard size whose dip stays under the limit at every step and whose running load stays under 80% of rating.

| Step | Loads | Starting kVA | Voltage dip |
| :---: | --- | ---: | ---: |
| 1 | ATS-E: egress lighting, exits, FACP (Type 10) | 1.8 | 0.9% |
| 2 | ATS-S: UPS-1, CU-1, dispensers, FMS, canopy, charger + STP-1, STP-2 | 27.0 | 11.9% |
| 3 | Sequencer: EF-1 and EF-2 | 23.8 | 10.6% |
| 4 | Sequencer: unit heater blowers UH-1 to UH-6 | 25.1 | 11.1% |
| 5 | One overhead door operator starts (doors run one at a time) | 9.9 | 4.7% |

| Result | Value |
| --- | --- |
| Running load | 25.5 kVA, 22.9 kW |
| Generator | **40 kW / 50 kVA**, 208Y/120 V, diesel |
| Running load as a share of rating | 57% |
| Largest step | Step 2: 27.0 kVA, dip 11.9% |
| NFPA 110 classification | Level 1, Type 10, Class 48 |
| Fuel use at full load | 3.3 gal/h |
| Fuel required | 48 h x 3.3 gal/h x 1.33 (NFPA 110 5.5.3) = 211 gal |
| Sub-base tank | **260 gal** nominal, 74.8 h at full load |
| Enclosure footprint (typical) | 7.5 x 3.2 ft |
| Tank height / pad / breaker centerline / top | 24 in. / 6 in. / 66 in. / 78 in. |
| Subtransient fault current at the terminals | 1.2 kA |

The worst step stays under the 15% limit with a 40 kW set, and the running load is about 57% of rating, which avoids light-load wet stacking during the monthly exercise. NFPA 110 5.5.3 asks for a main tank that holds at least 133% of the fuel for the class, 211 gal for 48 hours, so Addendum No. 1 raises the tank from 175 to 260 gal, the next standard size. The tank is 8 in. taller; the output breaker's handle, 66 in. above grade, stays under the 79 in. limit (240.24(A)). The rule was read in secondary sources, not in the standard itself; confirm it there before the tank is released.

**Petroleum bulk storage (6 NYCRR Part 613).** The facility is already a registered petroleum bulk storage facility (its fuel island tanks exceed 110 gallons, 613-1.3). The new 260 gallon sub-base tank is also over 110 gallons, so the owner must notify DEC at least 30 days before it is installed (613-1.9(h)) and obtain a revised registration certificate before the tank first receives fuel (613-1.9(a)). The added capacity may move the facility into a higher fee tier at renewal. These steps are listed in 01 10 00.01 and on E-501.

**Cross-check.** The brief calls for the manufacturer's sizing software. The submittal for 26 32 13.13 must include the manufacturer's run with these steps; if its dip at any step exceeds 15%, the next size up (50 kW) fits the same pad.

**Shown on:** E-501 detail 1 (pad, tank, heights), E-604 (steps and sizing), E-605 (sequencer), E-601.

## 7. Temporary generator connection (700.3(F))

**Why.** The emergency system has one alternate source, GEN-1. 700.3(F) asks for a permanent means to connect a portable or temporary source while that generator is out of service for maintenance or repair. The bid set had none; Addendum No. 1 adds it.

**Design.** TGC-1, a NEMA 3R cabinet outside room 102, holds a 60 A, 3-pole, double-throw manual transfer switch (MTS-1) with a solid neutral in the 40 A feeder from CB-GE to ATS-E, and five color-coded cam-type inlets (three phases, neutral, ground) with 40 A Class J time-delay fuses in the temporary source's phases.

| What 700.3(F) asks for | How it is met |
| --- | --- |
| Connecting the temporary source needs no change to the permanent wiring | Cam-type inlets on the cabinet |
| The emergency loads transfer to it as 700.12 asks, within 10 s | A second engine-start contact on ATS-E goes to TGC-1, so a loss of power starts the temporary generator (E-605) |
| Phase rotation and system bonding are marked at the connection | Sign: A-B-C rotation; neutral bonded at the service, so the portable unit's neutral-to-ground bond is removed |
| The two sources cannot feed each other | One double-throw switch: only one position can be closed |
| A contact signals away from the switch that the permanent source is disconnected | MTS-1's auxiliary contact lights 'GEN-1 disconnected' on RA-1 in corridor 101 (E-605) |

**Start signal.** ATS-E calls for a generator by closing an engine-start contact, which is wired to GEN-1. A second contact is wired to two terminals beside the inlets, for the start input of the temporary generator. GEN-1's own start circuit is not touched. The temporary generator needs an automatic start, a battery charger and an engine heater. One without an automatic start has to run the whole time GEN-1 is out of service.

**Coordination.** On the temporary source EP-1's 20 A Class CF fuses sit behind the same 40 A Class J fuses as on the normal source, so the 2:1 ratio holds (700.32). MTS-1 stays in the GEN-1 position in normal use, and moving it does not affect ATS-E's transfer. The emergency load is 1.8 kVA, small enough for a towable set of 10 kW or more.

The wording of 700.3(F) was read in published code commentary, not in the code book itself.

**Shown on:** ES-101 (keynote 11), E-601, E-604, E-605, 26 36 00.

## 8. Voltage drop

**Inputs.** Calculated load on each feeder and branch circuit (E-602), routed lengths measured on the plans (E-102, ES-101), copper at 75 C, power factor 0.90, Chapter 9 Table 9 resistance and reactance.

**Method.** VD = 1.732 (or 2 for single-phase) x I x L x Z(eff) / V, with Z(eff) = R cos(theta) + X sin(theta). Targets: 2% on feeders, 3% on branch circuits, 5% overall. Where a conductor is upsized for voltage drop, its equipment grounding conductor is increased in proportion to the circular-mil increase (250.122(B)).

**Feeders:**

| Feeder | Load (A) | OCPD (A) | Conductors and raceway | Length (ft) | VD |
| --- | ---: | ---: | --- | ---: | ---: |
| SERVICE | 580 | 800 | 3 sets of 4 300 kcmil Cu, 4 in. PVC | 35 | 0.32% |
| LP-1 | 71 | 90 | 4 #3 + #8 G Cu, 1-1/4 in. EMT | 20 | 0.30% |
| PP-1 | 82 | 110 | 4 #2 + #6 G Cu, 1-1/4 in. EMT | 22 | 0.31% |
| EVP-1 | 157 | 200 | 4 #3/0 + #6 G Cu, 2 in. EMT | 24 | 0.29% |
| ATS-S | 77 | 100 | 4 #3 + #8 G Cu, 1-1/4 in. EMT | 16 | 0.26% |
| SP-1 | 77 | 100 | 4 #3 + #8 G Cu, 1-1/4 in. EMT | 6 | 0.10% |
| ATS-E | 6 | 40 | 4 #8 + #10 G Cu, 3/4 in. EMT | 18 | 0.07% |
| EP-1 | 6 | 40 | 4 #8 + #10 G Cu, 3/4 in. EMT | 6 | 0.02% |
| RTU-1 | 30 | 50 | 3 #8 + #10 G Cu, 3/4 in. EMT | 45 | 0.83% |
| FIP-1 | 15 | 30 | 4 #8 + #8 G Cu, 3/4 in. PVC (EGC up from #10, 250.122(B)) | 181 | 1.59% |
| GEN-ATS-E | 6 | 40 | 4 #8 + #10 G Cu, 3/4 in. PVC | 40 | 0.15% |
| GEN-ATS-S | 77 | 100 | 4 #3 + #8 G Cu, 1-1/4 in. PVC | 52 | 0.82% |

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

## 9. Raceway, box and pull-box fill

**Method.** Conduit fill by Chapter 9 Table 1 (40% for three or more conductors) with THHN/THWN-2 areas from Table 5 and raceway areas from Table 4; device boxes by 314.16(B); pull boxes and handholes by 314.28(A).

| Feeder | Conductors | Conductor area (in2) | Raceway | Fill |
| --- | --- | ---: | --- | ---: |
| LP-1 | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. EMT | 28% |
| PP-1 | 4 #2 + 1 #6 | 0.514 | 1-1/4 in. EMT | 34% |
| EVP-1 | 4 #3/0 + 1 #6 | 1.122 | 2 in. EMT | 33% |
| ATS-S | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. EMT | 28% |
| SP-1 | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. EMT | 28% |
| ATS-E | 4 #8 + 1 #10 | 0.168 | 3/4 in. EMT | 31% |
| EP-1 | 4 #8 + 1 #10 | 0.168 | 3/4 in. EMT | 31% |
| RTU-1 | 3 #8 + 1 #10 | 0.131 | 3/4 in. EMT | 25% |
| FIP-1 | 5 #8 | 0.183 | 3/4 in. PVC | 36% |
| GEN-ATS-E | 4 #8 + 1 #10 | 0.168 | 3/4 in. PVC | 33% |
| GEN-ATS-S | 4 #3 + 1 #8 | 0.426 | 1-1/4 in. PVC | 29% |
| EV-C1 (EVC-1, EVC-2) | 8 #6 + 1 #8 G | 0.442 | 1-1/4 in. PVC | 30% |
| EV-C2 (EVC-3, EVC-4) | 8 #6 + 1 #8 G | 0.442 | 1-1/4 in. PVC | 30% |
| EV-C3 (EVC-5, EVC-6) | 4 #6 + 4 #4 + 1 #4 G | 0.615 | 1-1/2 in. PVC | 31% |
| EV-C4 (EVC-7, EVC-8) | 8 #4 + 1 #4 G | 0.742 | 1-1/2 in. PVC | 37% |

**Service lateral.** 3 sets of 4 x 300 kcmil in 4 in. PVC Schedule 40 plus one spare, concrete-encased under the slab: 1.84 in2 in a 12.55 in2 raceway, 15% fill.

**EV branch circuits.** Each PVC conduit EV-C1 to EV-C4 carries the four 2-pole circuits of two pedestals and one shared EGC sized for the largest of them (250.122(C)). The circuits to EVC-6, EVC-7 and EVC-8 are #4 for voltage drop, with #4 EGCs (250.122(B)), so the bid set's 1-1/4 in. would have been 42% full in EV-C3 and 51% in EV-C4, over the 40% limit. Addendum No. 1 makes those two 1-1/2 in.; the EMT inside the building follows the same sizes. Eight current-carrying conductors take the 70% adjustment (310.15(C)(1)): #6 THWN-2 at 75 A (90 C column) x 0.70 = 52.5 A, above the 40 A breaker.

| Pull point | Rule | Minimum size |
| --- | --- | --- |
| Straight pull, 4 in. service conduits | 8 x 4 in. (314.28(A)(1)) | 32 in. long |
| Angle pull at EV handholes, 2 in. future conduit with two 1-1/2 in. | 6 x 2 in. + 1.5 + 1.5 in. (314.28(A)(2)) | 15.0 in. |
| Angle pull at FIP-1 junction, two 3/4 in. with one 1 in. | 6 x 1 in. + 0.75 + 0.75 in. | 7.5 in. |
| Device box with a duplex receptacle, four #12 and EGC | 314.16(B) | 15.75 in3 (use a 4 in. square, 1-1/2 in. deep box, 21 in3) |

Handholes HH-1 to HH-4 on ES-101 are 17 x 30 in. (Tier 15), above the angle-pull minimum.

**Shown on:** E-604 (conduit sizes), ES-101 (EV conduit schedule, handholes), E-501 (duct bank).

## 10. Grounding and bonding

**Method.** Grounding electrode conductor from Table 250.66 on the total service conductor area; main and supply-side bonding jumpers from Table 250.102(C)(1); equipment grounding conductors from Table 250.122, increased in proportion where the phase conductors were upsized (250.122(B)).

| Item | Basis | Size |
| --- | --- | --- |
| Grounding electrode conductor to water pipe and building steel | 900 kcmil service conductors, Table 250.66 | #2/0 Cu |
| Main bonding jumper | 250.28(D), Table 250.102(C)(1) | #2/0 Cu |
| Water-meter bonding jumper (survey item S-12) | 250.53(D)(1), 250.68(B) | #2/0 Cu |
| Bond to building steel | 250.104(C) | #2/0 Cu |
| Ground rods (two, 8 ft apart; 6 ft is the minimum) | 250.53(A)(2), 250.66(A) | #6 Cu |
| Concrete-encased electrode | Not accessible in the existing footings (250.50 Exception, E-103) | Not used |
| EGC, GEN-1 to ATS-E | Table 250.122, 40 A | #10 Cu |
| EGC, GEN-1 to ATS-S | Table 250.122, 100 A | #8 Cu |
| EGC, SP-1 to FIP-1 (upsized feeder) | 250.122(B) | #8 Cu |
| Intersystem bonding termination | 250.94 | At the MSB |

**Generator.** With 3-pole transfer switches (Concept A) the neutral is solidly connected from the service to GEN-1, so GEN-1 is not a separately derived system: there is no neutral-to-ground bond and no grounding electrode conductor at the generator. Its frame is bonded through the feeder EGCs sized by 250.35(B) and Table 250.122, and the sign at the service lists both sources (700.7(B), 702.7). A ground rod at the pad bonds the enclosure for lightning only (250.54).

**Fuel island.** Dispenser and pump enclosures, the canopy steel, the e-stop stations and the metal conduits are bonded with #8 Cu through bonding-type locknuts or jumpers around the sealing fittings (514.16, 501.30(A)). The dispenser sump bond ties to the island grid (E-502 detail 7).

**Shown on:** E-103, E-501 detail 7, E-502 detail 7, E-601.

## 11. Lighting

**Inputs.** Luminaire photometry from the fixture schedule (E-603): lumens, input watts and a cosine-power intensity distribution for each type. Light loss factors: 0.81 in the garage (lamp lumen depreciation 0.90 x dirt 0.90 for vehicle repair) and 0.85 elsewhere. Work plane 2.5 ft. Targets: 50 fc maintained in the repair bays and 30 fc in the offices (owner).

**Method.** Point-by-point direct illuminance on a 2 ft grid in each room (inverse-square and cosine laws), times the light loss factor. Inter-reflections are left out, which understates the result a little. Lighting power is checked by the space-by-space method of the 2025 Energy Conservation Construction Code of New York State (ASHRAE 90.1-2022 Table 9.6.1 allowances).

| Room | Name | Area (ft2) | Luminaires | Avg fc | Min fc | Target fc | LLF | Watts | W/ft2 | Allowed W/ft2 |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | Repair Garage (4 Bays) | 7,200 | 18 A, 6 AE | 54 | 21 | 50 | 0.81 | 4,446 | 0.62 | 0.60 |
| 101 | Corridor | 240 | 2 D, 1 DE | 13 | 6 | 10 | 0.85 | 81 | 0.34 | 0.41 |
| 102 | Electrical | 168 | 2 CE, 1 C | 34 | 13 | 30 | 0.85 | 100 | 0.60 | 0.43 |
| 104 | Men's Locker / Toilet | 392 | 1 DE, 3 D | 16 | 7 | 15 | 0.85 | 104 | 0.27 | 0.52 |
| 105 | Women's Locker / Toilet | 392 | 1 DE, 3 D | 16 | 7 | 15 | 0.85 | 104 | 0.27 | 0.52 |
| 106 | Crew Room | 520 | 6 B | 32 | 15 | 30 | 0.85 | 228 | 0.44 | 0.59 |
| 107 | Supervisor | 260 | 3 B | 29 | 12 | 30 | 0.85 | 114 | 0.44 | 0.66 |
| 108 | Records / Office | 260 | 3 B | 29 | 12 | 30 | 0.85 | 114 | 0.44 | 0.66 |
| 103 | Mechanical | 96 | 1 CE, 1 C | 29 | 20 | 20 | 0.85 | 64 | 0.67 | 0.43 |
| 109 | Radio / IT | 72 | 1 CE, 1 C | 32 | 19 | 30 | 0.85 | 68 | 0.94 | 0.43 |

**Light levels.** Below target: room 107, 29 fc of 30; room 108, 29 fc of 30. Reflected light, left out here, makes up a gap of about 1 fc in a light-colored office; confirm it in DIALux. The second strip in room 103 (Addendum No. 1) brings it from 16 fc to 29 fc.

**Lighting power:** 5,423 W installed against 5,621 W allowed: complies. The garage alone is slightly above its own allowance; the space-by-space method compares the building totals.

**Egress illumination on emergency power** (BCNYS 1008.3.5, NEC 700.16): average 22.2 fc, minimum 6.9 fc, maximum-to-minimum 4.6:1, against 1 fc average, 0.1 fc minimum and 40:1.

**Cross-check.** The brief calls for DIALux evo. Model the garage and the office wing in DIALux with the selected products' IES files before the 100% set; the direct-only method here should come out a little low.

**Shown on:** E-101, E-603 (fixture schedule, compliance table, egress notes).

## 12. Energy and cost

See the [energy memo](energy-memo.md). It is not reissued: the second strip in room 103 adds about 70 kWh a year.
