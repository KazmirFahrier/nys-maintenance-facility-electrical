# Existing conditions survey report

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).  
30% schematic design submission, 2027-02-26.

Part of the 30% schematic submission: findings, the code-issue list and conflicts in the owner's requirements.

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

## Summary

The building is a single-story vehicle maintenance facility near Albany with a 4-bay repair garage (7,200 sq ft), an office and crew wing (2,400 sq ft), a two-dispenser fuel island 60 ft east of the garage and a 40-space lot. National Grid serves it from a utility-owned 225 kVA pad-mount transformer through a 1978, 400 A, 208Y/120 V fusible switchboard and five panels. The survey found thirteen conditions the new work must correct; they are tagged S-1 to S-13 on the existing one-line (ED-601) and the demolition plan (ED-101).

## Existing systems

| System | As found |
| --- | --- |
| Service | National Grid T-1, 225 kVA pad-mount (impedance to be confirmed); service lateral assumed 2 sets of 4 x 250 kcmil Cu |
| Switchboard | 1978, 400 A, 208Y/120 V, 3-phase 4-wire, fusible switches; no available fault current marking; storage crates in the working space |
| Panels | LP-1 garage lighting 100 A; LP-2 office lighting and receptacles 100 A (Federal Pacific Stab-Lok); PP-1 garage power 225 A (Federal Pacific Stab-Lok); PP-2 fuel island and lot lighting 100 A; MP-1 RTU-1 and water heater 100 A |
| Garage power | Receptacles at 18 in. above the floor; exhaust fans on manual switches |
| Lighting | See the table below; some magnetic ballasts unlabeled (possible PCBs) |
| Egress | Compact fluorescent exit signs; no emergency lighting on the garage egress path or in the electrical room |
| Fire alarm | 1990s conventional two-zone panel, horns only |
| Fuel island | Dispensers fed from PP-2; the only emergency shutoff is a pushbutton inside room 108, 97 ft from D-1 and 101 ft from D-2, out of reach when the building is locked |
| Grounding | No bonding jumper around the water meter; grounding electrode conductor corroded where it leaves the slab |
| Lot lighting | Six 25 ft poles with one 400 W metal-halide head each, photocell and time clock from PP-2 |

| Type | Existing luminaire | Input | Count | Rooms |
| --- | --- | ---: | ---: | --- |
| E1 | 400 W metal-halide high-bay (458 W input with ballast) | 458 W | 21 | 100 |
| E2 | 2x4 3-lamp T8 troffer, 32 W lamps | 86 W | 14 | 106-108 |
| E3 | 2x2 2-lamp T8 U-tube troffer | 60 W | 11 | 101,104,105 |
| E4 | 4 ft 2-lamp T8 strip | 59 W | 5 | 102,103 |
| E5 | Exit sign, compact fluorescent | 10 W | 3 | throughout |

The table groups the fluorescent units by size. Six of the fourteen E2 troffers and all five E4 strips are T12 units on magnetic ballasts without a 'No PCBs' label, 17 ballasts in all; ED-101 tags them E2M and E4M and lists them at 120 W and 86 W.

## Code-issue list

Each item the new work must correct, the code behind it and where the design corrects it.

| Tag | Condition | Code basis | Corrected on |
| --- | --- | --- | --- |
| S-1 | Switchboard (1978, 400 A) has no available-fault-current marking. | 110.24(A) | E-601 (new MSB marked) |
| S-2 | Storage crates block the working space in front of the switchboard. | 110.26(B) | ED-101; new room layout on E-401 |
| S-3 | LP-2 (E) and PP-1 (E) are Federal Pacific Stab-Lok panels at end of life. | 110.12(C) condition; owner | E-602 (all panels replaced) |
| S-4 | Several breakers carry two conductors (double taps). | 110.3(B), 110.14(A) | E-602 |
| S-5 | Panel directories no longer match the circuits. | 408.4(A) | E-602, typed directories |
| S-6 | Garage receptacles at 18 in. AFF, inside the zone Article 511 classifies without ventilation. | Table 511.3(C), 511.4 | E-102, E-402 (48 in., GFCI) |
| S-7 | Exhaust fans on manual switches; ventilation not assured. | 511.3 (classification basis) | E-402 (EFC-1 interlock) |
| S-8 | 400 W metal-halide and T8/T12 fluorescent lighting; unlabeled magnetic ballasts may hold PCBs. | 40 CFR 761; ECCCNYS | ED-101, E-101 |
| S-9 | Compact fluorescent exit signs; no emergency lighting on the garage egress path or in the electrical room. | BCNYS 1008.3, 1013; NEC 700 | E-101 (EP-1) |
| S-10 | 1990s conventional two-zone fire alarm, horns only. | NFPA 72 Ch. 18; ADA | FA-101 |
| S-11 | Only fuel shutoff is a pushbutton in room 108, 101 ft from D-2 (100 ft maximum). | 514.11(A); FCNYS 2303.2 | ES-101, E-502 |
| S-12 | No bonding jumper around the water meter. | 250.53(D)(1), 250.68(B) | E-103 |
| S-13 | Grounding electrode conductor corroded where it leaves the slab. | 250.62, 250.64(B) | E-103 |

## Load data

National Grid supplied 12 months of 15-minute interval data. The peak was 62 kW in January; at an assumed 0.90 power factor that is 69 kVA, about 191 A at 208 V, or 48% of the existing 400 A switchboard. Under 220.87 the existing load counts at 125% of the peak in the new load study. Panel-by-panel readings were not taken; ask the owner for an outage-free afternoon to clamp each feeder before the 60% submission.

## Conflicts in the owner's requirements

The brief asks that conflicts between the owner's requirements be raised at 30%. Each needs an owner decision before the 60% submission.

| # | Requirement | Conflict | Recommendation | Decision needed |
| --- | --- | --- | --- | --- |
| C-1 | Outages only on Saturdays, 6 a.m. to 2 p.m., at most 4 hours | Replacing the switchboard and moving the service to a new lateral cannot be done in one 4-hour window, and National Grid has to de-energize T-1 for the service transfer. | Split the cutover into four Saturday outages (O-1 to O-4, E-104) with a temporary back-feed from the new MSB to the old switchboard and a rented 25 kW generator for the radio and IT room and the fuel island. Ask National Grid to schedule O-1 on a Saturday; the owner may have to pay the utility's premium time. | Accept the four-outage plan and the possible utility premium time. |
| C-2 | 25% spare in the switchboard, plus the 60 kW heat-pump reserve | The load study gives 580 A, 724 A with the spare, so the service is 800 A. An 800 A service needs about 290 kVA; the existing utility transformer is 225 kVA. | Send National Grid the service request (attached) and ask whether T-1 stays or is replaced, and what the upgrade costs. Rate equipment for a 300 kVA transformer meanwhile. | Accept that utility charges are unknown until National Grid answers; carry them as an allowance. |
| C-3 | Submeters readable by the building management system | Telecom and BMS cabling are out of scope, so Contract E cannot connect the meters to the BMS. | Contract E furnishes BACnet or Modbus meters and empty conduit to the BMS panel; the owner's BMS vendor provides the cable and the integration. | Confirm the BMS vendor and protocol. |
| C-4 | Standby power list versus the fleet charging goal | EV charging is not on the standby list. As the fleet moves to electric vehicles under Executive Order 22, a long outage would leave the vehicles without charge while the fuel island stays on standby. | Keep EV charging off standby for now: four ports alone add about 27 kW of continuous load, which would take a larger generator and tank. If the owner wants it later, a separate generator and transfer switch for EVP-1 can be added without touching the emergency system. | Confirm that EV charging stays off standby. |
| C-5 | PCB ballasts handled separately | With two prime contracts (State Finance Law 135) there is no separate abatement contract. | Handle PCB ballasts under Contract E with a licensed transporter and disposal facility, priced by a unit price per ballast, with the manifests going to the owner. | Confirm that PCB ballast disposal stays in Contract E. |

## Other findings for the design

- One generator may carry both the emergency (Article 700) and optional standby (Article 702) loads if it has the capacity or sheds load in priority order (700.4(B)). ATS-E transfers first; the sequencer brings the standby loads on after it.
- The fuel island needs emergency shutoffs outdoors, between 20 and 100 ft from the dispensers, interconnected and with a manual reset (514.11(A), FCNYS 2303.2). The design opens every conductor to the island, neutral included, through one 4-pole contactor.
- Garage ventilation is not interlocked, so the receptacles must be above the classified zone (18 in.) or suitable for it; moving them to 48 in. is simpler (Table 511.3(C)).
- Door 102 swings in, across the switchboard's working space. The new 800 A equipment needs an outward-swinging door with panic hardware (110.26(C)(3)); Contract G rehangs it.

## Attachments

- Existing one-line diagram, ED-601, and demolition plan, ED-101 (30% set, [milestones/30](./)).
- [National Grid service request](national-grid-service-request.md).
- [Preliminary load study](../../calcs/30pct-study-package.md).
- [30% estimate](../../bid/estimate-30pct.md).
