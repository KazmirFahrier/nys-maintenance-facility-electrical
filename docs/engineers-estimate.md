# Engineer's estimate

**Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional), near Albany, NY**
Issued for bid 2026-12-09, drawings E-001 through E-602.

> Self-directed portfolio project. The facility is fictional; this document is not for construction and has not been reviewed by a licensed engineer or an AHJ. Repository: https://github.com/KazmirFahrier/nys-maintenance-facility-electrical

## Basis

- Quantities are counted from the drawing blocks: the take-off tables on ED-101, E-101 and E-102, saved in
  [takeoff.csv](takeoff.csv). The script that builds the DWGs also has AutoCAD count every block, and the two
  counts are compared in that file. Branch-circuit footage is the routed homerun length of each circuit on
  E-602; feeder and service lengths are from the E-601 feeder schedule.
- Unit costs are installed costs (material plus labor at an assumed New York State prevailing wage for Albany
  County, 2026). They are planning assumptions made for this exercise, not quotes or published cost data.
  Before using them for a real budget, check them against RSMeans data or contractor pricing.
- Markups are compounded in this order: general conditions 8 %, overhead and profit 15 %, design contingency
  10 %, bonds 2 %.
- Excluded: fire alarm, telecom cabling and the standby generator (not in scope); utility charges for the
  service outage; hazardous-material abatement other than lamp and ballast recycling; and any NYSERDA or utility
  incentives.

## Summary

| Schedule | Direct cost | Total with markups | Rounded |
| --- | ---: | ---: | ---: |
| Base bid (lump sum) | $302,448 | $421,469 | **$421,500** |
| Add alternate 1: two more Level 2 chargers (EV-5, EV-6) | $22,655 | $31,570 | **$31,600** |
| Base bid plus add alternate 1 | $325,103 | $453,039 | **$453,100** |

Base-bid direct cost by division:

| Division | Direct cost | Share |
| --- | ---: | ---: |
| Demolition | $12,465 | 4.1 % |
| Distribution | $79,466 | 26.3 % |
| Lighting | $38,175 | 12.6 % |
| Lighting controls | $8,500 | 2.8 % |
| Receptacles | $14,760 | 4.9 % |
| Equipment | $17,270 | 5.7 % |
| Branch circuits | $69,540 | 23.0 % |
| EV charging | $55,272 | 18.3 % |
| General | $7,000 | 2.3 % |

## Base bid

| Division | Item | Take-off source | Qty | Unit | Unit cost | Extended |
| --- | --- | --- | ---: | :---: | ---: | ---: |
| Demolition | Remove metal-halide high-bay E1 incl. ballast and whip | ED-101 LUM-E-HID | 21 | ea | $95.00 | $1,995 |
|  | Remove fluorescent troffers and strips E2, E3, E4 | ED-101 LUM-E-2X4/2X2/STRIP | 30 | ea | $55.00 | $1,650 |
|  | Remove fluorescent exit signs E5 | ED-101 EXIT-E | 3 | ea | $40.00 | $120 |
|  | Remove garage receptacles and wiring to source | ED-101 REC-DUP (E-POWR-D) | 10 | ea | $60.00 | $600 |
|  | Remove existing 400 A switchboard MDP | ED-101 keynote 1 | 1 | ls | $4,500 | $4,500 |
|  | Remove existing panels LP-A and PP-A with feeders | ED-101 keynote 2 | 2 | ea | $900 | $1,800 |
|  | Remove existing service lateral conductors | ED-101 keynote 11 | 1 | ls | $1,800 | $1,800 |
| Distribution | Switchboard MSB, 400 A, 208Y/120 V, 42 kA, with SPD | E-601 | 1 | ea | $38,000 | $38,000 |
|  | Panelboard LP-1, 225 A MLO, 42 spaces, 22 kA, with breakers | E-601, E-602 | 1 | ea | $6,800 | $6,800 |
|  | Panelboard PP-1, 225 A MLO, 42 spaces, 22 kA, with breakers | E-601, E-602 | 1 | ea | $6,800 | $6,800 |
|  | Panelboard EVP-1, 225 A MLO, 24 spaces, 22 kA, lockable EV breakers | E-601, E-602 | 1 | ea | $5,600 | $5,600 |
|  | Service lateral, 2 sets 4 #3/0 Cu in 2-1/2 in. PVC (per set-ft) | E-601 | 80 | set-ft | $110 | $8,800 |
|  | Feeder MSB to LP-1: 4 #4 + #8 G Cu, 1-1/4 in. EMT | E-601 feeder schedule | 15 | ft | $40.00 | $600 |
|  | Feeder MSB to PP-1: 4 #1/0 + #6 G Cu, 1-1/2 in. EMT | E-601 feeder schedule | 15 | ft | $58.00 | $870 |
|  | Feeder MSB to EVP-1: 4 #1/0 + #6 G Cu, 1-1/2 in. EMT | E-601 feeder schedule | 12 | ft | $58.00 | $696 |
|  | Service outage, utility coordination, temporary power for FACP | E-601 notes | 1 | ls | $6,000 | $6,000 |
|  | Grounding electrode system: rods, Ufer connection, GEC, bonding | E-501 detail 2 | 1 | ls | $3,800 | $3,800 |
|  | Fault-current marking (110.24), arc-flash labels (110.16), panel directories | E-501 detail 6 | 1 | ls | $1,500 | $1,500 |
| Lighting | Type A LED high-bay | E-101 LUM-A | 18 | ea | $620 | $11,160 |
|  | Type AE LED high-bay, emergency driver | E-101 LUM-AE | 6 | ea | $980 | $5,880 |
|  | Type B LED 2x4 troffer | E-101 LUM-B | 12 | ea | $310 | $3,720 |
|  | Type C LED 4 ft strip | E-101 LUM-C | 5 | ea | $210 | $1,050 |
|  | Type D LED 2x2 panel | E-101 LUM-D | 11 | ea | $260 | $2,860 |
|  | Type X LED exit sign | E-101 EXIT | 3 | ea | $260 | $780 |
|  | Type EM emergency unit | E-101 EMU | 6 | ea | $240 | $1,440 |
|  | Luminaire connection: box, whip, local wiring between luminaires | E-101 all luminaires | 61 | ea | $185 | $11,285 |
| Lighting controls | Occupancy sensor | E-101 SENS-OS | 8 | ea | $260 | $2,080 |
|  | Vacancy sensor | E-101 SENS-VS | 2 | ea | $180 | $360 |
|  | Daylight sensor | E-101 SENS-DS | 2 | ea | $290 | $580 |
|  | Low-voltage switch station | E-101 SW-LV | 2 | ea | $220 | $440 |
|  | Toggle switch | E-101 SW-1P | 2 | ea | $120 | $240 |
|  | Lighting control panel LCP-1 with time switch and 0-10 V wiring | E-101 EQ-CONN (LCP-1) | 1 | ea | $4,800 | $4,800 |
| Receptacles | Duplex receptacle, office wing (reuse box, new device, plate, wiring) | E-102 REC-DUP | 18 | ea | $95.00 | $1,710 |
|  | GFCI receptacle, garage, new box at 48 in. AFF with EMT drop | E-102 REC-GFI (PP-1) | 14 | ea | $420 | $5,880 |
|  | GFCI receptacle, office wing | E-102 REC-GFI (LP-1) | 6 | ea | $150 | $900 |
|  | GFCI receptacle, weatherproof in-use cover | E-102 REC-WP | 2 | ea | $380 | $760 |
|  | Dedicated receptacle | E-102 REC-DED | 4 | ea | $260 | $1,040 |
|  | Cord reel, 120 V, ceiling-mounted | E-102 REC-CR | 4 | ea | $780 | $3,120 |
|  | Welding receptacle NEMA 6-50R with 50 A 2-pole GFCI breaker | E-102 REC-650 | 1 | ea | $1,350 | $1,350 |
| Equipment | Reconnect existing motor (lift, compressor, fan, door operator, heater) | E-102 EQ-MOTOR | 15 | ea | $650 | $9,750 |
|  | Reconnect RTU-1 and EWH-1 | E-102 EQ-CONN | 2 | ea | $900 | $1,800 |
|  | Disconnect switch, non-fused, NEMA 1 or 3R | E-102 DISC | 11 | ea | $520 | $5,720 |
| Branch circuits | Branch circuit #12 Cu, 1-phase, in EMT (homerun length per circuit) | E-602 panel schedules | 1,528 | ft | $14.00 | $21,392 |
|  | Branch circuit #12 Cu, 3-phase, in EMT (homerun length per circuit) | E-602 panel schedules | 1,057 | ft | $17.50 | $18,498 |
|  | Branch circuit #10 Cu, 1-phase, in EMT (homerun length per circuit) | E-602 panel schedules | 1,084 | ft | $17.00 | $18,428 |
|  | Branch circuit #8 Cu, 1-phase, in EMT (homerun length per circuit) | E-602 panel schedules | 190 | ft | $22.00 | $4,180 |
|  | Branch circuit #8 Cu, 3-phase, in EMT (homerun length per circuit) | E-602 panel schedules | 207 | ft | $27.50 | $5,692 |
|  | Branch circuit #6 Cu, 1-phase, in EMT (homerun length per circuit) | E-602 panel schedules | 50 | ft | $27.00 | $1,350 |
| EV charging | Level 2 EV charger, 32 A, on pedestal (owner-selected, networked) | E-102 EVSE | 4 | ea | $5,200 | $20,800 |
|  | Concrete pedestal base and two steel bollards | E-501 detail 1 | 4 | ea | $2,400 | $9,600 |
|  | EV branch circuits 2 #6 + #8 G Cu (upsized for voltage drop) | E-602, E-601 | 606 | ft | $27.00 | $16,362 |
|  | Trench, six 1 in. PVC, warning tape, saw-cut and patch pavement | E-102, E-501 detail 5 | 94 | ft | $65.00 | $6,110 |
|  | Commissioning, network activation and load test per charger | 26 27 46 | 4 | ea | $600 | $2,400 |
| General | Firestopping, patching, cleanup | General notes | 1 | ls | $2,500 | $2,500 |
|  | Testing, record drawings, O&M manuals, training | Div 26 Part 3 | 1 | ls | $4,500 | $4,500 |

|  | Rate | Amount |
| --- | ---: | ---: |
| **Direct cost subtotal** |  | $302,448 |
| General conditions | 8 % | $24,196 |
| Overhead and profit | 15 % | $48,997 |
| Design contingency | 10 % | $37,564 |
| Performance and payment bonds | 2 % | $8,264 |
| **Total** |  | **$421,469** |

## Add alternate 1: two more Level 2 EV chargers

The base bid installs EVP-1 for six chargers (feeder, bus and spaces) and lays the two extra 1 in. conduits,
with pull strings, in the same trench. So the alternate is only the equipment, the wire and the commissioning.

| Division | Item | Take-off source | Qty | Unit | Unit cost | Extended |
| --- | --- | --- | ---: | :---: | ---: | ---: |
| EV charging | Level 2 EV charger, 32 A, on pedestal (EV-5, EV-6) | E-102 EVSE (dashed) | 2 | ea | $5,200 | $10,400 |
|  | Concrete pedestal base and two steel bollards | E-501 detail 1 | 2 | ea | $2,400 | $4,800 |
|  | Pull 2 #6 + #8 G Cu in the empty base-bid conduits | E-602 EVP-1-6, -10 | 357 | ft | $15.00 | $5,355 |
|  | 40 A 2-pole lockable breaker in EVP-1 spaces 6 and 10 | E-602 | 2 | ea | $450 | $900 |
|  | Commissioning, network activation and load test per charger | 26 27 46 | 2 | ea | $600 | $1,200 |

|  | Rate | Amount |
| --- | ---: | ---: |
| **Direct cost subtotal** |  | $22,655 |
| General conditions | 8 % | $1,812 |
| Overhead and profit | 15 % | $3,670 |
| Design contingency | 10 % | $2,814 |
| Performance and payment bonds | 2 % | $619 |
| **Total** |  | **$31,570** |
