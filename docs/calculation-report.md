# Calculation report

**Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional), near Albany, NY**
Issued for bid 2026-12-09. Matches drawings E-001 to E-602 and the record revision of E-102.

> Self-directed portfolio project. The facility is fictional; this document is not for construction and has not been reviewed by a licensed engineer or an AHJ. Repository: https://github.com/KazmirFahrier/nys-maintenance-facility-electrical

The calculations are made by [`src/design.py`](../src/design.py). The same model draws the sheets, so every
number in this report also appears on the drawings. The design follows the project brief, the Google Doc "AutoCAD Project Description: NYS Engineer Trainee (Electrical)", main tab, revision 5, last modified 2026-12-09 19:34 UTC.

## Contents

1. Design basis and inputs
2. Service and feeder loads (NEC Article 220), with the 220.87 cross-check
3. Conductors and breakers (Table 310.16 at 75 C, 125 % continuous, Articles 430, 440, 422, 625, 630)
4. Voltage drop (3 % branch, 5 % total; the EV runs govern)
5. Equipment grounding conductors (Table 250.122, increased per 250.122(B))
6. Grounding electrode system and bonding (250.66, 250.102)
7. Available fault current (point-to-point method), equipment ratings and the 110.24 label
8. Repair-bay area classification (Article 511)
9. Illuminance (lumen method) and lighting power (space-by-space method)
10. Raceway fill
11. Results and open items

## 1. Design basis and inputs

| Item | Input (from the brief) |
| --- | --- |
| Building | 9,600 ft2, single story: 4-bay repair garage 7,200 ft2 (20 ft to structure) and office/crew wing 2,400 ft2 (9 ft ceilings) |
| Existing service | 208Y/120 V, 3-phase, 4-wire, 400 A switchboard at end of life; utility pad-mount transformer 225 kVA, 2.5 % Z (assumed utility data) |
| Existing demand | 12-month peak 62 kW from utility bills (assumed) |
| Garage equipment | 2 lifts 3 hp, air compressor 10 hp, 2 exhaust fans 1 hp, 4 door operators 3/4 hp, all 208 V 3-phase; welding receptacle 208 V 1-phase 50 A; 6 gas unit heaters, 120 V blowers |
| Office/crew wing | RTU-1 208 V 3-phase MCA 38 A, MOCP 50 A; water heater 4.5 kW 208 V 1-phase; general and workstation receptacles |
| Fleet charging | 4 Level 2 chargers, 208 V 1-phase, 32 A each, about 150 ft from the electrical room; 2 more as add alternate 1 |
| Not in scope | Fire alarm, telecom cabling, standby generator (shown as future on E-601) |

**Codes:** NFPA 70 (NEC) 2023 as adopted by the 2025 Uniform Code of New York State, the 2025 Existing
Building Code of NYS (alteration), the 2025 ECCCNYS (lighting power and controls), and IES recommended
illuminance.

**Design assumptions**

- Copper THHN/THWN-2 conductors. Ampacity is taken from the 75 C column of Table 310.16, because the
  terminations are rated 75 C (110.14(C)).
- Ambient temperature is 30 C or less. Rooftop raceway to RTU-1 runs on supports at least 7/8 in. above the
  roof, so no rooftop temperature adder applies (310.15(B)(2)).
- Each branch circuit has its own raceway and its own neutral where it needs one, so no branch raceway carries
  more than three current-carrying conductors and no adjustment factor applies.
- Feeders: the LP-1 neutral counts as a current-carrying conductor, because a major part of its load is LED
  drivers and other nonlinear loads (310.15(E)(3)). That makes four, and the 80 % adjustment of Table
  310.15(C)(1) applies to the 90 C THHN ampacity: #4 gives 95 A x 0.80 = 76 A. This is at least the 61 A
  demand plus 20 % spare (73 A), and 240.4(B) permits the next standard breaker, 80 A. The PP-1 and EVP-1
  neutrals carry only unbalanced current (310.15(E)(1)); EVP-1 serves only 208 V line-to-line chargers.
- All equipment terminations are rated 75 C, so the 75 C column still limits every conductor (110.14(C)).
- Power factor is 1.0 for lighting, receptacles, resistance heat and EV chargers, and 0.85 for motors and
  feeders, in the voltage-drop calculation.
- Lengths are one-way routed lengths. Each is the Manhattan distance on the plan plus 20 ft of vertical runs
  and drops (25 ft for the roof unit). EV routes follow the path drawn on E-102.

## 2. Service and feeder loads (Article 220)

### 2.1 Service load, standard method

| Load | Connected VA | Calculated VA |
| --- | ---: | ---: |
| General lighting, T220.12 automotive facility 1.5 VA/ft2 x 9,600 ft2 (connected LED 4,775 W is lower), continuous x 1.25 | 14,400 | 18,000 |
| Exterior wall packs (existing), continuous x 1.25 | 600 | 750 |
| Receptacles, 44 x 180 VA (220.14(I)), 220.44 first 10 kVA at 100 % | 7,920 | 7,920 |
| Dedicated outlets (microwave, refrigerator, copier, IT rack) at nameplate | 4,300 | 4,425 |
| LCP-1 and FACP (continuous x 1.25) | 400 | 500 |
| Motors: 2 lifts, compressor, 2 exhaust fans, 4 door operators, 6 heater blowers (T430.250 / T430.248) | 30,260 | 30,260 |
| 25 % of the largest motor, AC-1 10 hp (430.24) | 0 | 2,774 |
| RTU-1 at MCA x 208 V x 1.732 (conservative) | 13,690 | 13,690 |
| EWH-1 water heater 4.5 kW, continuous x 1.25 (422.13) | 4,500 | 5,625 |
| Welder on WR-1: 50 A x 0.45 (T630.11(A), 20 % duty) x 208 V | 4,680 | 4,680 |
| EV chargers, 4 x 7,200 VA (220.57), continuous x 1.25 (625.42) | 28,800 | 36,000 |
| **Total, base bid** |  | **124,624 VA = 345.9 A** |
| Add alternate 1: two more chargers, 2 x 7,200 VA x 1.25 |  | +18,000 |
| **Total with add alternate 1** |  | **142,624 VA = 395.9 A** |

Current is I = VA / (1.732 x 208 V). The general lighting load is the Table 220.12 unit load for an automotive
facility, 1.5 VA/ft2 x 9,600 ft2 = 14,400 VA. That governs over the connected LED load of
4,775 W, as 220.12 requires. Each EV charger counts at the larger of 7,200 VA and its nameplate
(220.57): 32 A x 208 V = 6,656 VA, so 7,200 VA governs. The chargers are continuous loads, so they count at
125 % (625.42). The welder counts at 50 A x 0.45, the Table 630.11(A) multiplier for a 20 % duty cycle.

**Service decision.** Keep the 400 A service size. The calculated load is 346 A for the base bid and
396 A with add alternate 1, both under 400 A. The new switchboard MSB replaces the end-of-life unit at
400 A. The service conductors are 2 sets of 4 #3/0 Cu: 2 x 200 A = 400 A at 75 C, which is at least the
calculated load (230.42(A)). They run in 2-1/2 in. PVC Schedule 80, 40 ft from the pad-mount transformer.

### 2.2 Cross-check from the 12-month peak demand (220.87)

| Step | Base bid | With add alternate 1 |
| --- | ---: | ---: |
| 12-month peak demand | 62 kW | 62 kW |
| At assumed PF 0.90 | 68.9 kVA | 68.9 kVA |
| x 1.25 (220.87) | 86.1 kVA | 86.1 kVA |
| New EV load, 7,200 VA x 1.25 each | 36.0 kVA | 54.0 kVA |
| **Total** | **122.1 kVA = 339 A** | **140.1 kVA = 389 A** |

Both methods land under 400 A. The cross-check is conservative, for two reasons. It takes no credit for the
lighting retrofit, which removes 7.0 kW of connected
load. And it carries the EV load at 125 %. Under 220.87 the peak must cover a full year of demand data; the
62 kW figure is an assumed value from the brief.

### 2.3 Panel loads and feeders

| Panel | Connected VA, phase A / B / C | Demand VA | Demand A (balanced) | Heaviest phase A | Design A | Breaker | Conductors | Raceway | Ft | VD % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LP-1 | 6,926 / 5,970 / 6,359 | 21,949 | 60.9 | 57.7 | 60.9 | 80 A | 4 #4 + #8 G | 1-1/4 in. EMT | 15 | 0.22 |
| PP-1 | 14,743 / 12,451 / 10,987 | 40,954 | 113.7 | 122.9 | 122.9 | 150 A | 4 #1/0 + #6 G | 1-1/2 in. EMT | 15 | 0.20 |
| EVP-1 | 14,400 / 14,400 / 14,400 | 54,000 | 149.9 | 120.0 | 150.0 | 150 A | 4 #1/0 + #6 G | 1-1/2 in. EMT | 12 | 0.20 |

Panel demand is calculated as 125 % of continuous loads, plus 100 % of the rest, plus 25 % of the largest motor
(215.2(A)(1), 430.24). For each feeder, the design current is the larger of the balanced demand and the
heaviest connected phase. LP-1 and PP-1 then get 20 % spare capacity before the breaker is picked. EVP-1 is
sized for all six chargers at 125 %, so add alternate 1 needs no feeder work. Every feeder conductor's 75 C
ampacity is at least its breaker rating (240.4). Every panel is main-lugs-only, protected by its MSB feeder
breaker, which is no larger than the panel bus rating (408.36).

RTU-1 has its own MSB breaker, as the brief's starting layout shows. That gives 50 A 3-pole (MOCP
50 A) and 3 #8 + #10 G Cu in 3/4 in. EMT, 56 ft,
with a voltage drop of 0.98 %. #8 is rated 50 A at 75 C, which covers the 38 A MCA (440.33).
The unit has a 60 A non-fused disconnect within sight (440.14).

## 3. Conductors and breakers

Rules applied, in order:

1. **Breaker.** Continuous loads (lighting, water heater, EV, the IT rack, LCP-1, the FACP) count at 125 %
   (210.19(A)(1), 210.20(A)). Motor breakers follow 430.52(C)(1): an inverse-time breaker up to 250 % of
   Table 430.250 FLA. The exception is a motor of 1 hp or less with FLA of 6 A or less, which may sit on a
   15 A circuit (20 A at 120 V) under 430.53(A). RTU-1 uses its nameplate MOCP (440.22). EWH-1 is sized at
   125 % (422.13). WR-1 gets 50 A to match its receptacle rating (630.12). Each EV charger gets 32 A x 1.25 =
   40 A (625.42).
2. **Conductor.** Use the smallest conductor whose 75 C ampacity covers the design current (Table 310.16).
   Motor conductors are sized at 125 % of FLA (430.22). Small conductors are limited by 240.4(D). The
   minimum is #12.
3. **Voltage drop.** Increase the conductor until the branch drop is 3 % or less (section 4).
4. **EGC.** Size from Table 250.122 by breaker rating, then increase it in proportion to any phase-conductor
   increase (section 5).

| Circuit | Load | VA | Design A | Breaker A/poles | Conductor | EGC | EMT in. | Ft | VD % | Basis |
| --- | --- | ---: | ---: | :---: | :---: | :---: | :---: | ---: | ---: | --- |
| MSB | RTU-1 rooftop unit (MCA 38 A, MOCP 50 A) | 13,690 | 30.4 | 50/3 | #8 | #10 | 3/4 | 56 | 0.98 | 440.33 MCA, 440.22 MOCP; disconnect within sight of the unit (440.14) |
| LP-1-1 | Lighting, garage bay 1 + exit | 963 | 8.0 | 20/1 | #12 -> #8 | #8 | 3/4 | 190 | 1.98 |  |
| LP-1-2 | Receptacles, crew room | 1,080 | 9.0 | 20/1 | #12 | #12 | 3/4 | 81 | 2.43 |  |
| LP-1-3 | Lighting, garage bay 2 | 960 | 8.0 | 20/1 | #12 -> #10 | #10 | 3/4 | 160 | 2.56 |  |
| LP-1-4 | Receptacles, crew counter (GFCI) | 360 | 3.0 | 20/1 | #12 | #12 | 3/4 | 54 | 0.54 |  |
| LP-1-5 | Lighting, garage bay 3 | 960 | 8.0 | 20/1 | #12 -> #10 | #10 | 3/4 | 130 | 2.08 |  |
| LP-1-6 | Microwave, crew room | 1,500 | 12.5 | 20/1 | #12 | #12 | 3/4 | 56 | 2.35 |  |
| LP-1-7 | Lighting, garage bay 4 + exit | 963 | 8.0 | 20/1 | #12 | #12 | 3/4 | 100 | 2.67 |  |
| LP-1-8 | Refrigerator, crew room | 800 | 6.7 | 20/1 | #12 | #12 | 3/4 | 61 | 1.36 |  |
| LP-1-9 | Lighting, crew, supervisor, records | 460 | 3.8 | 20/1 | #12 | #12 | 3/4 | 95 | 1.21 |  |
| LP-1-10 | Receptacles, supervisor (incl. workstation) | 720 | 6.0 | 20/1 | #12 | #12 | 3/4 | 88 | 1.76 |  |
| LP-1-11 | Lighting, corridor, toilets, elec, mech, exits, EM | 469 | 3.9 | 20/1 | #12 | #12 | 3/4 | 75 | 0.97 |  |
| LP-1-12 | Receptacles, records (incl. workstations) | 720 | 6.0 | 20/1 | #12 | #12 | 3/4 | 98 | 1.96 |  |
| LP-1-13 | Receptacles, corridor, men's (GFCI) | 720 | 6.0 | 20/1 | #12 | #12 | 3/4 | 65 | 1.30 |  |
| LP-1-14 | Copier, records | 1,500 | 12.5 | 20/1 | #12 -> #10 | #10 | 3/4 | 88 | 2.20 |  |
| LP-1-15 | Receptacles, women's (GFCI), elec, mech | 720 | 6.0 | 20/1 | #12 | #12 | 3/4 | 52 | 1.04 |  |
| LP-1-16 | IT rack (existing, reconnect) | 500 | 4.2 | 20/1 | #12 | #12 | 3/4 | 26 | 0.35 |  |
| LP-1-17 | Receptacles, exterior and roof (GFCI, WP) | 360 | 3.0 | 20/1 | #12 | #12 | 3/4 | 80 | 0.80 |  |
| LP-1-18 | Lighting control panel LCP-1 | 100 | 0.8 | 20/1 | #12 | #12 | 3/4 | 8 | 0.02 |  |
| LP-1-19 | Fire alarm control panel (existing, reconnect; red, lockable 760.41) | 300 | 2.5 | 20/1 | #12 | #12 | 3/4 | 25 | 0.21 |  |
| LP-1-20 | Exterior wall packs (existing to remain, reconnect) | 600 | 5.0 | 20/1 | #12 | #12 | 3/4 | 120 | 2.00 |  |
| LP-1-22 | EWH-1 water heater 4.5 kW (422.13, 125 %) | 4,500 | 21.6 | 30/2 | #10 | #10 | 3/4 | 50 | 1.25 |  |
| PP-1-1 | AC-1 Air compressor, 10 hp, tank-mounted | 11,096 | 30.8 | 60/3 | #8 | #10 | 3/4 | 151 | 2.70 | FLA 30.8 A; 60 A breaker = 195 % of FLA, within 250 % (430.52(C)(1)) |
| PP-1-2 | L-1 Vehicle lift, bay 1, 3 hp | 3,819 | 10.6 | 20/3 | #12 | #12 | 3/4 | 164 | 2.51 | FLA 10.6 A; 20 A breaker = 189 % of FLA, within 250 % (430.52(C)(1)) |
| PP-1-7 | WR-1 welding receptacle NEMA 6-50R (GFCI per 210.8(B)) | 4,680 | 22.5 | 50/2 | #6 | #10 | 3/4 | 50 | 0.48 | 630.11(A): I1 50 A x 0.45 = 22.5 A; conductors sized to the 50 A receptacle |
| PP-1-8 | L-2 Vehicle lift, bay 2, 3 hp | 3,819 | 10.6 | 20/3 | #12 | #12 | 3/4 | 134 | 2.05 | FLA 10.6 A; 20 A breaker = 189 % of FLA, within 250 % (430.52(C)(1)) |
| PP-1-13 | EF-1 Garage exhaust fan, 1 hp | 1,657 | 4.6 | 15/3 | #12 | #12 | 3/4 | 120 | 0.80 | FLA 4.6 A; motor of 1 hp or less with FLA of 6 A or less on a 15 A circuit (430.53(A)); overload protection per 430.32 |
| PP-1-14 | Receptacles, garage north and west (GFCI) | 900 | 7.5 | 20/1 | #12 -> #10 | #10 | 3/4 | 182 | 2.74 |  |
| PP-1-16 | Receptacles, garage north and east (GFCI) | 720 | 6.0 | 20/1 | #12 | #12 | 3/4 | 92 | 1.85 |  |
| PP-1-18 | Receptacles, garage south and east (GFCI) | 900 | 7.5 | 20/1 | #12 -> #10 | #10 | 3/4 | 172 | 2.59 |  |
| PP-1-19 | EF-2 Garage exhaust fan, 1 hp | 1,657 | 4.6 | 15/3 | #12 | #12 | 3/4 | 80 | 0.53 | FLA 4.6 A; motor of 1 hp or less with FLA of 6 A or less on a 15 A circuit (430.53(A)); overload protection per 430.32 |
| PP-1-20 | Cord reels, bays 1-2 (GFCI) | 360 | 3.0 | 20/1 | #12 | #12 | 3/4 | 166 | 1.66 |  |
| PP-1-22 | Cord reels, bays 3-4 (GFCI) | 360 | 3.0 | 20/1 | #12 | #12 | 3/4 | 106 | 1.06 |  |
| PP-1-24 | Unit heater blowers UH-1, UH-2 | 1,056 | 8.8 | 20/1 | #12 -> #10 | #10 | 3/4 | 140 | 2.16 | 430.53(A): two 1/6 hp blowers, 4.4 A each (T430.248), on a 120 V circuit at 20 A |
| PP-1-25 | OHD-1 Overhead door operator, bay 1, 3/4 hp | 1,261 | 3.5 | 15/3 | #12 | #12 | 3/4 | 185 | 0.94 | FLA 3.5 A; motor of 1 hp or less with FLA of 6 A or less on a 15 A circuit (430.53(A)); overload protection per 430.32 |
| PP-1-26 | OHD-3 Overhead door operator, bay 3, 3/4 hp | 1,261 | 3.5 | 15/3 | #12 | #12 | 3/4 | 125 | 0.63 | FLA 3.5 A; motor of 1 hp or less with FLA of 6 A or less on a 15 A circuit (430.53(A)); overload protection per 430.32 |
| PP-1-31 | OHD-2 Overhead door operator, bay 2, 3/4 hp | 1,261 | 3.5 | 15/3 | #12 | #12 | 3/4 | 155 | 0.78 | FLA 3.5 A; motor of 1 hp or less with FLA of 6 A or less on a 15 A circuit (430.53(A)); overload protection per 430.32 |
| PP-1-32 | OHD-4 Overhead door operator, bay 4, 3/4 hp | 1,261 | 3.5 | 15/3 | #12 | #12 | 3/4 | 95 | 0.48 | FLA 3.5 A; motor of 1 hp or less with FLA of 6 A or less on a 15 A circuit (430.53(A)); overload protection per 430.32 |
| PP-1-37 | Unit heater blowers UH-3, UH-4 | 1,056 | 8.8 | 20/1 | #12 | #12 | 3/4 | 80 | 2.04 | 430.53(A): two 1/6 hp blowers, 4.4 A each (T430.248), on a 120 V circuit at 20 A |
| PP-1-38 | Unit heater blowers UH-5, UH-6 | 1,056 | 8.8 | 20/1 | #12 -> #10 | #10 | 3/4 | 161 | 2.49 | 430.53(A): two 1/6 hp blowers, 4.4 A each (T430.248), on a 120 V circuit at 20 A |
| EVP-1-1 | EV-1 Level 2 EV charger, 32 A | 7,200 | 32.0 | 40/2 | #8 -> #6 | #8 | 3/4 | 138 | 2.08 | 220.57: max(7,200 VA, 6,656 VA nameplate) |
| EVP-1-2 | EV-4 Level 2 EV charger, 32 A | 7,200 | 32.0 | 40/2 | #8 -> #6 | #8 | 3/4 | 165 | 2.49 | 220.57: max(7,200 VA, 6,656 VA nameplate) |
| EVP-1-5 | EV-2 Level 2 EV charger, 32 A | 7,200 | 32.0 | 40/2 | #8 -> #6 | #8 | 3/4 | 147 | 2.22 | 220.57: max(7,200 VA, 6,656 VA nameplate) |
| EVP-1-6 | EV-5 Level 2 EV charger, 32 A (ADD ALT 1) | 7,200 | 32.0 | 40/2 | #8 -> #6 | #8 | 3/4 | 174 | 2.62 | 220.57: max(7,200 VA, 6,656 VA nameplate) |
| EVP-1-9 | EV-3 Level 2 EV charger, 32 A | 7,200 | 32.0 | 40/2 | #8 -> #6 | #8 | 3/4 | 156 | 2.35 | 220.57: max(7,200 VA, 6,656 VA nameplate) |
| EVP-1-10 | EV-6 Level 2 EV charger, 32 A (ADD ALT 1) | 7,200 | 32.0 | 40/2 | #8 -> #6 | #8 | 3/4 | 183 | 2.76 | 220.57: max(7,200 VA, 6,656 VA nameplate) |

The design current is the load current. Motors use Table 430.250 or 430.248 FLA, RTU-1 uses MCA / 1.25, and
each EV charger uses 32 A. "Breaker A/poles" gives the rating and the number of poles.

### 3.1 Motor circuits (Article 430)

| Motor | hp | FLA (T430.250, 208 V) | 125 % FLA | Conductor | Breaker A | % of FLA | Rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L-1 | 3 | 10.6 | 13.2 | #12 (25 A) | 20 | 189 % | 430.52(C)(1) |
| L-2 | 3 | 10.6 | 13.2 | #12 (25 A) | 20 | 189 % | 430.52(C)(1) |
| AC-1 | 10 | 30.8 | 38.5 | #8 (50 A) | 60 | 195 % | 430.52(C)(1) |
| EF-1 | 1 | 4.6 | 5.8 | #12 (25 A) | 15 | 326 % | 430.53(A) |
| EF-2 | 1 | 4.6 | 5.8 | #12 (25 A) | 15 | 326 % | 430.53(A) |
| OHD-1 | 0.75 | 3.5 | 4.4 | #12 (25 A) | 15 | 429 % | 430.53(A) |
| OHD-2 | 0.75 | 3.5 | 4.4 | #12 (25 A) | 15 | 429 % | 430.53(A) |
| OHD-3 | 0.75 | 3.5 | 4.4 | #12 (25 A) | 15 | 429 % | 430.53(A) |
| OHD-4 | 0.75 | 3.5 | 4.4 | #12 (25 A) | 15 | 429 % | 430.53(A) |

Overload protection is in each motor's controller or is integral to the motor (430.32). Each motor has a
disconnect within sight (430.102(B)), as E-102 shows. The unit heater blowers are 1/6 hp, 115 V, 4.4 A each
(Table 430.248), two per 20 A circuit, under 430.53(A).

## 4. Voltage drop

Voltage drop uses the effective-impedance method with Chapter 9, Table 9 values for copper in a steel
raceway:

VD% = k x I x L x (R cos(theta) + X sin(theta)) / 1000 / V x 100

Here k = 2 for single-phase and 1.732 for three-phase. L is the one-way length in feet, and R and X are in ohms
per 1,000 ft. The limits are 3 % on branch circuits and 5 % in total from the service to the farthest outlet
(informational notes to 210.19(A) and 215.2(A)). The NEC does not make these limits mandatory, but the brief
does.

**The governing case is the EV runs.** Take the longest one, EVP-1 circuit 10
(EV-6): I = 32 A, L = 183 ft, PF 1.0.

- At the 40 A size, #8 Cu (R = 0.78 ohm/kft): VD = 2 x 32 x 183 x 0.78 / 1000 = 9.14 V
  = **4.39 %**. That is over 3 %, so the conductor is increased.
- At #6 Cu (R = 0.49): VD = 2 x 32 x 183 x 0.49 / 1000 = 5.74 V =
  **2.76 %**, which meets the 3 % limit.

All six EV circuits use #6. Their drops run from 2.08 % to
2.76 % over 138 to
183 ft. The worst base-bid charger is EV-4 at
2.49 %.

**Total voltage drop, the six worst paths** (service at the calculated base-bid load, feeder at design current):

| Circuit | Load | Service % | Feeder % | Branch % | Total % |
| --- | ---: | ---: | ---: | ---: | ---: |
| EVP-1-10 | EV-6 Level 2 EV charger, 32 A (ADD ALT 1) | 0.54 | 0.20 | 2.76 | **3.50** |
| PP-1-14 | Receptacles, garage north and west (GFCI) | 0.54 | 0.20 | 2.74 | **3.48** |
| PP-1-1 | AC-1 Air compressor, 10 hp, tank-mounted | 0.54 | 0.20 | 2.70 | **3.45** |
| LP-1-7 | Lighting, garage bay 4 + exit | 0.54 | 0.22 | 2.67 | **3.44** |
| EVP-1-6 | EV-5 Level 2 EV charger, 32 A (ADD ALT 1) | 0.54 | 0.20 | 2.62 | **3.36** |
| PP-1-18 | Receptacles, garage south and east (GFCI) | 0.54 | 0.20 | 2.59 | **3.33** |

Every path is within 5 %. The service lateral drop uses the calculated load of 346 A on 2 sets of #3/0.
The circuits upsized for voltage drop are listed in section 5.

## 5. Equipment grounding conductors

Every circuit has its own insulated copper EGC, sized from Table 250.122 by the breaker rating. Where the
phase conductors are increased for voltage drop, 250.122(B) requires the EGC to increase in proportion to the
circular-mil area of the phase conductors:

required EGC cmil = Table 250.122 EGC cmil x (new phase cmil / minimum phase cmil)

| Circuit | Breaker | Minimum phase (cmil) | Installed phase (cmil) | Ratio | T250.122 EGC (cmil) | Required cmil | EGC installed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LP-1-1 | 20 A | #12 (6,530) | #8 (16,510) | 2.528 | #12 (6,530) | 16,510 | **#8** (16,510) |
| LP-1-3 | 20 A | #12 (6,530) | #10 (10,380) | 1.590 | #12 (6,530) | 10,380 | **#10** (10,380) |
| LP-1-5 | 20 A | #12 (6,530) | #10 (10,380) | 1.590 | #12 (6,530) | 10,380 | **#10** (10,380) |
| LP-1-14 | 20 A | #12 (6,530) | #10 (10,380) | 1.590 | #12 (6,530) | 10,380 | **#10** (10,380) |
| PP-1-14 | 20 A | #12 (6,530) | #10 (10,380) | 1.590 | #12 (6,530) | 10,380 | **#10** (10,380) |
| PP-1-18 | 20 A | #12 (6,530) | #10 (10,380) | 1.590 | #12 (6,530) | 10,380 | **#10** (10,380) |
| PP-1-24 | 20 A | #12 (6,530) | #10 (10,380) | 1.590 | #12 (6,530) | 10,380 | **#10** (10,380) |
| PP-1-38 | 20 A | #12 (6,530) | #10 (10,380) | 1.590 | #12 (6,530) | 10,380 | **#10** (10,380) |
| EVP-1-1 | 40 A | #8 (16,510) | #6 (26,240) | 1.589 | #10 (10,380) | 16,497 | **#8** (16,510) |
| EVP-1-5 | 40 A | #8 (16,510) | #6 (26,240) | 1.589 | #10 (10,380) | 16,497 | **#8** (16,510) |
| EVP-1-9 | 40 A | #8 (16,510) | #6 (26,240) | 1.589 | #10 (10,380) | 16,497 | **#8** (16,510) |
| EVP-1-2 | 40 A | #8 (16,510) | #6 (26,240) | 1.589 | #10 (10,380) | 16,497 | **#8** (16,510) |
| EVP-1-6 | 40 A | #8 (16,510) | #6 (26,240) | 1.589 | #10 (10,380) | 16,497 | **#8** (16,510) |
| EVP-1-10 | 40 A | #8 (16,510) | #6 (26,240) | 1.589 | #10 (10,380) | 16,497 | **#8** (16,510) |

Example, EV circuits: #8 to #6 is 26,240 / 16,510 = 1.589. The Table 250.122 EGC for a 40 A breaker is #10
(10,380 cmil). 10,380 x 1.589 = 16,497 cmil, so the EGC is #8 (16,510 cmil). The feeders were not upsized for
voltage drop, so their EGCs come straight from Table 250.122.

## 6. Grounding electrode system and bonding

| Item | Basis | Size |
| --- | --- | :---: |
| Grounding electrode conductor to the building steel, water pipe and concrete-encased electrode | Table 250.66: service 2 x 3/0 = 335,600 cmil (over 3/0 through 350 kcmil) | #2 Cu |
| GEC to ground rods (sole connection) | 250.66(A) | #6 Cu |
| GEC to concrete-encased electrode (sole connection) | 250.66(B) | #4 Cu |
| Main bonding jumper in MSB | 250.28(D), Table 250.102(C)(1) | #2 Cu |
| Supply-side bonding jumper | 250.102(C)(1) | #2 Cu |
| Ground rods | 250.52(A)(5); 250.53(A)(2) and (A)(3): two rods at least 6 ft apart, so no 25-ohm test is needed | 2 x 5/8 in. x 10 ft |
| EV pedestal | The charger has a listed personnel protection system (625.22). The pedestal is bonded by the circuit EGC; no auxiliary electrode is required | #8 Cu EGC |

E-501 detail 2 shows the system. The neutral is bonded to ground only in MSB (250.24(A)(5)).

## 7. Available fault current (point-to-point method)

Method: Eaton Bussmann point-to-point, with an infinite primary.

- Transformer full-load current: 225,000 / (1.732 x 208) = 624.5 A.
- Secondary short-circuit current, with the nameplate %Z reduced by 10 % for the UL 1561 tolerance (worst
  case): I = FLA x 100 / (2.5 x 0.9) = 27,757 A.
- At each point: f = 1.732 x L x I / (C x n x E) and M = 1 / (1 + f), so I(point) = I(upstream) x M. C is from
  the Bussmann table for copper, 600 V. Nonmagnetic (PVC) values apply to the service and steel values to the
  feeders.
- Motor contribution: 4 x the total FLA of the motors and RTU-1 that can run together, 4 x 105.6 A =
  422 A, added at every point as a conservative step.

| Point | L ft | Conductors | C | f | M | Isc A | With motors A | Equipment rating | Check |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Transformer secondary | -- | -- | -- | 0.000 | 1.000 | 27,757 | **28,180** | -- |  |
| MSB | 40 | 2 x 3/0 Cu, PVC | 13,923 | 0.332 | 0.751 | 20,838 | **21,261** | 42 kA | OK, 2.0x |
| LP-1 | 15 | 4 Cu, EMT | 3,806 | 0.684 | 0.594 | 12,375 | **12,798** | 22 kA | OK, 1.7x |
| PP-1 | 15 | 1/0 Cu, EMT | 8,925 | 0.292 | 0.774 | 16,133 | **16,556** | 22 kA | OK, 1.3x |
| EVP-1 | 12 | 1/0 Cu, EMT | 8,925 | 0.233 | 0.811 | 16,896 | **17,319** | 22 kA | OK, 1.3x |

Every piece of equipment is fully rated above the available fault current (110.9, 110.10). The switchboard
is rated 42 kA against 21.3 kA available, and each panelboard 22 kA against
17.3 kA at most. Series ratings are not used. If the
utility later installs a larger transformer, or one with lower impedance, the available fault current rises,
and these ratings leave margin for that.

**110.24 marking.** Field-mark MSB with the maximum available fault current, 21,261 A, and
the date of the calculation, 2026-12-09 (E-501 detail 6). Update the label if the utility changes the
transformer.

## 8. Repair-bay area classification (Article 511)

The garage is a **major repair garage** (511.2): the agency does engine and drivetrain work on fleet
vehicles. The vehicles run on gasoline and diesel. No lighter-than-air fuel (CNG, hydrogen) is serviced, so the
ceiling-area rule in 511.3(C)(2) does not apply. The lifts are above the floor, so there are no pits.

**Ventilation** (by the mechanical design, keynote 7 on E-102): exhaust fans EF-1 and EF-2 at 4,000 cfm
each, 8,000 cfm in total, with pickups within 12 in. of the floor and makeup air across the bays.

| Criterion (511.3(C)(1)(a)) | Required | Provided | Result |
| --- | --- | --- | --- |
| Exchanged air per ft2 of floor area | 1.0 cfm/ft2 x 7,200 ft2 = 7,200 cfm | 8,000 cfm = 1.11 cfm/ft2 | Met |
| or four air changes per hour | 4 x 144,000 ft3 / 60 = 9,600 cfm | 3.33 ACH | Not needed; either criterion is enough |

**Result.** With this ventilation, the floor area is **unclassified** (511.3(C)(1)(a)). Without it, the floor
area up to 18 in. would be Class I, Division 2 (511.3(C)(1)(b)). Even so, the design keeps every receptacle and
every piece of electrical equipment out of that zone. That way, the classification does not hinge on the
fans running:

- Garage receptacles are at 48 in. AFF. Disconnects are above 18 in. The lift power units sit on the posts.
- The high-bay luminaires are at 18 ft, more than 12 ft above the floor (511.7(B)(1)(b)).
- 125 V, 15 A and 20 A receptacles where diagnostic equipment and hand tools are used are GFCI-protected
  (511.12, 210.8(B)).
- Recommendation to the mechanical designer: run EF-1 and EF-2 whenever the garage is occupied, and give
  them a failure alarm, because the unclassified status depends on the ventilation.

E-501 detail 4 shows the section, and E-102 shows the boundary.

## 9. Illuminance and lighting power

**Lumen method:** E = sum(lumens x CU) x LLF / area, where RCR = 5 x h_rc x (L + W) / (L x W). The
work plane is at 2.5 ft and LLF = 0.85 (lamp lumen depreciation 0.90 x dirt depreciation 0.95). The
CU values are typical catalogue values for 80/50/20 reflectances. They are assumed for this exercise, so check
them against the selected products' IES files, or run DIALux evo.

**Lighting power:** the space-by-space method (2025 ECCCNYS C405.3.2), with the allowances listed below.

| Room | Space | ft2 | RCR | Luminaires | fc | IES target fc | W | W/ft2 | LPA W/ft2 | Allowance W |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | Repair Garage (4 Bays) | 7,200 | 1.94 | 18 A, 6 AE | 59 | 50 | 3846 | 0.53 | 0.60 | 4,320 |
| 101 | Corridor | 240 | 6.23 | 3 D | 20 | 10 | 85 | 0.35 | 0.41 | 98 |
| 102 | Electrical | 168 | 5.03 | 3 C | 37 | 30 | 100 | 0.60 | 0.43 | 72 |
| 103 | Mechanical | 168 | 5.03 | 2 C | 25 | 20 | 68 | 0.40 | 0.43 | 72 |
| 104 | Men's Locker / Toilet | 392 | 3.48 | 4 D | 20 | 15 | 108 | 0.28 | 0.52 | 204 |
| 105 | Women's Locker / Toilet | 392 | 3.48 | 4 D | 20 | 15 | 108 | 0.28 | 0.52 | 204 |
| 106 | Crew Room | 520 | 2.88 | 6 B | 38 | 30 | 232 | 0.45 | 0.59 | 307 |
| 107 | Supervisor | 260 | 4.12 | 3 B | 34 | 30 | 114 | 0.44 | 0.66 | 172 |
| 108 | Records / Office | 260 | 4.12 | 3 B | 34 | 30 | 114 | 0.44 | 0.66 | 172 |
|  | **Building** | 9,600 |  |  |  |  | **4,775** | **0.50** | 0.59 | **5,621** |

Every space meets or exceeds its IES target. The building's connected interior lighting is
4,775 W against an allowance of 5,621 W, so the design **complies**
(85 % of the allowance). Under the space-by-space method the allowances add
up across the building. Electrical room 102 is above its own allowance because it needs 30 fc for equipment
work, and the total still complies. Exit signs and emergency units count toward their rooms.

**Controls** (C405.2, keynotes on E-101):

- Garage bays: one zone per bay, high-bay occupancy sensors (on at 100 %, off 15 min after vacancy), and
  manual-off LV stations.
- South rows: continuous daylight dimming from the glazed overhead doors.
- Offices: vacancy sensors (manual on to 50 %).
- Crew room: occupancy sensor plus daylight dimming of the sidelit row.
- Toilets and corridor: occupancy sensors.
- LCP-1: building time switch and exterior photocell plus schedule.
- Electrical and mechanical rooms: manual switches only. Lighting there must stay on while people work on
  equipment.

**Emergency egress lighting** (BCNYS 1008.3, 700.12(I)(2)): the six type AE high-bays have
2,500 lm emergency drivers, giving 1.80 fc average on the garage floor against the 1 fc average
required. The office wing uses type EM units and exit signs with 90-minute batteries. Check the 0.1 fc minimum
point and the 40:1 uniformity with a point-by-point calculation in DIALux evo.

## 10. Raceway fill

| Run | Conductors (THHN) | Wire area in2 | EMT | 40 % area in2 | Fill |
| --- | ---: | ---: | ---: | ---: | ---: |
| EV branch, EMT | 2 #6 + #8 | 0.1380 | 3/4 in. | 0.213 | 26 % |
| RTU-1, EMT | 3 #8 + #10 | 0.1309 | 3/4 in. | 0.213 | 25 % |
| Feeder LP-1, EMT | 4 #4 + #8 | 0.3662 | 1-1/4 in. | 0.598 | 24 % |
| Feeder PP-1, EMT | 4 #1/0 + #6 | 0.7927 | 1-1/2 in. | 0.814 | 39 % |
| Feeder EVP-1, EMT | 4 #1/0 + #6 | 0.7927 | 1-1/2 in. | 0.814 | 39 % |

Wire areas are from Chapter 9 Table 5, and the 40 % raceway areas from Table 4 (EMT). The EV underground runs
are one circuit per 1 in. PVC Schedule 40 conduit at 24 in. cover (Table 300.5), six conduits in all; two are
empty with pull strings for add alternate 1.

## 11. Results and open items

| Result | Value |
| --- | --- |
| Service | 400 A, 208Y/120 V, 3-phase, 4-wire (existing size kept); calculated 346 A, 396 A with add alternate 1 |
| 220.87 cross-check | 339 A (389 A with add alternate 1) |
| Feeders | LP-1 80 A, 4 #4, PP-1 150 A, 4 #1/0, EVP-1 150 A, 4 #1/0; RTU-1 50 A, 3 #8 |
| Worst voltage drop | branch 2.76 %, total 3.50 % (EV-6) |
| Available fault current | MSB 21.3 kA; panels 12.8 kA to 17.3 kA |
| Article 511 | Floor area unclassified by ventilation (1.11 cfm/ft2); no devices below 18 in. |
| Lighting | 4,775 W = 0.50 W/ft2 against 0.59 W/ft2 allowed; garage 59 fc maintained |

**Open items for a real project:** see [audit-log.md](audit-log.md). In short:

- Confirm the utility transformer data and the 12-month demand.
- Confirm the lighting power allowances against the adopted 2025 ECCCNYS text.
- Confirm the Article 511 wording in the 2023 NEC itself.
- Run DIALux evo with the selected products' photometric files.
- Confirm the mechanical ventilation rates with the mechanical engineer.
