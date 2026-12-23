# 30% schematic design study package

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).  
30% schematic design submission, 2027-02-26.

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

## 3. Transfer-switch concepts (owner decision at 30%)

Two concepts are drawn on E-601. Both use separate emergency (ATS-E, Article 700) and optional standby (ATS-S, Article 702) transfer switches on one generator, with ATS-E given priority (700.4(B)).

| Criterion | Concept A: 3-pole, solid neutral | Concept B: 4-pole, switched neutral |
| --- | --- | --- |
| Neutral-to-ground bond | One, at the service (250.24(A)(5)) | At the service and at GEN-1 (250.30(A)(1)) |
| Generator is a separately derived system | No; EGC sized by 250.35(B) | Yes: grounding electrode conductor and electrode at GEN-1 (250.30(C)) |
| Ground-fault protection of equipment | Not required: 800 A at 208Y/120 V (230.95 does not apply) | Not required |
| Equipment cost (two transfer switches) | Base | About $6,000 more |
| Risk | None identified | Neutral contacts to maintain; parallel neutral paths if a bond is left in place |
| Recommendation | **Use Concept A** |  |

With 3-pole switches the neutral runs solid from the service to the generator, so the generator is not a separately derived system and must **not** have a neutral-to-ground bond. A bond at both ends would put neutral current on the grounding conductors and raceways (250.24(A)(5), 250.142). Concept A is simpler and has no need for ground-fault protection at 208 V. The recommendation is Concept A.

**Shown on:** E-601 (30% concepts), E-103 and E-501 detail 1 from 60% on.

## 4. Studies that start at 60%

Short circuit, generator sizing, voltage drop, raceway fill, grounding, lighting and a first energy estimate start in the 60% package, once the 30% concepts are decided. Coordination and arc flash follow in the 90% package, after the devices are chosen, with the full energy and cost memo.
