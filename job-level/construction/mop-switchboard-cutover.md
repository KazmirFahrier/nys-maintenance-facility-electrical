# Method of procedure: switchboard cutover

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).  
90% construction documents submission, 2027-06-25.

Sample procedure issued with the bid documents for the weekend outages O-1 to O-4 that move the building from the 1978 switchboard to the new MSB while the facility stays in use (E-104). The contractor submits its own procedure on this basis.

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

## Outages

| Outage | Work | What is switched | Off | Temporary power | Hours |
| --- | --- | --- | --- | --- | ---: |
| O-1 | Service transfer | National Grid de-energizes T-1, moves the secondary to the new lateral; new MSB energized; temporary 400 A feeder from the MSB back-feeds SWBD (E) | Whole building | Radio/IT (UPS-1 on SB-1); fuel island (PP-2 (E) via TS-1) | 3.5 |
| O-2 | Lighting and office panels | LP-1 (E) and LP-2 (E) circuits move to new LP-1; UPS-1 inputs move to SP-1 one at a time | Office wing, garage lighting | Not needed (UPS-1 rides on one input) | 4.0 |
| O-3 | Garage power panel | PP-1 (E) circuits move to PP-1 and SP-1 (doors, heater blowers, exhaust fans) | Garage power | Not needed | 4.0 |
| O-4 | Fuel island and site | PP-2 (E) and MP-1 (E): fuel island to FIP-1, lot lighting to LP-1, RTU-1 to the MSB, EWH-1 to LP-1; open and lock the temporary feeder; SWBD (E) removed on weekdays | Fuel island, lot, RTU-1 | Fuel island off about 2 h (fleet fuels Friday) | 3.5 |

Each outage happens on a Saturday between 6 a.m. and 2 p.m., lasts no more than 4 hours, and gets 10 business days' written notice to the owner. The 4-hour limit sets the go/no-go points below.

## Notices

1. Owner's facility manager: written notice 10 business days ahead, with this procedure, the outage times and what will be off.
2. National Grid (O-1 only): service transfer scheduled at least four weeks ahead; confirm two days before.
3. Fleet manager: fuel island off about 2 hours during O-4; fuel vehicles on Friday.
4. Radio and IT room: the owner's radio and IT staff on site for O-1 to watch UPS-1.
5. Fire alarm: the panels ride through each outage on their batteries. Tell the central station before and after. If a panel goes into trouble or its batteries cannot last the outage, notify the fire department and keep a fire watch until it is restored (FCNYS 901.7).

## Prerequisites (complete before O-1)

- New MSB set, anchored and tested to ANSI/NETA ATS: insulation resistance of the bus and every feeder, torque checks, breaker trip tests at the settings in 26 05 73.16, ERMS function.
- New service lateral pulled, insulation-resistance tested at 1,000 V dc and phase-identified to match the existing rotation; temporary 400 A back-feed feeder installed and tested.
- TG-1 delivered the day before, load-tested and fueled; TS-1 installed during an earlier short fuel island outage; SB-1 in room 109.
- No energized work is planned: conductors are landed only after lockout and a test for absence of voltage. Operating the old switchboard's main switch counts as normal operation only if its maintenance can be shown (NFPA 70E 130.2(A)(4)); otherwise operators wear the PPE on its arc-flash label. The contractor's arc-flash study (26 05 73.19) covers SWBD (E) as found, and it is labeled before O-1.

## Lockout points

| Point | Who locks | Purpose |
| --- | --- | --- |
| T-1 primary | National Grid, under its own switching order | De-energize the service for O-1 |
| SWBD (E) 400 A main switch | Contractor | Isolate the old switchboard |
| New MSB main breaker | Contractor | Hold the new board dead until tests pass |
| Temporary back-feed breaker in the MSB | Contractor | Opened and locked at O-4 |
| TS-1 (temporary double-throw) | Contractor | Fuel island on TG-1 during O-1 |

## Sequence for O-1 (service transfer, 6:30 to 10:00)

| Time | Step | Go/no-go and back-out |
| --- | --- | --- |
| 6:00 | Briefing; confirm notices, TG-1 running, UPS-1 on SB-1, fuel island on TS-1 to TG-1 | If TG-1 fails its test, cancel: nothing has been switched |
| 6:30 | Open the SWBD (E) main. National Grid opens T-1's primary and tests for absence of voltage; the contractor tests before touching |  |
| 6:45 | National Grid disconnects the old lateral at T-1 and lands the three new sets, which the contractor has trained into the transformer |  |
| 8:00 | National Grid energizes T-1. Check voltage and rotation on the MSB line side | Wrong rotation: National Grid opens T-1 and swaps two phases at T-1 |
| 8:15 | Close the MSB main; check voltage and rotation at the MSB load side and at the back-feed |  |
| 8:45 | Close the back-feed breaker; SWBD (E) is now fed from the new MSB; close its switches one at a time | Go/no-go at 9:00: if SWBD (E) is not back by then, back out (below) |
| 9:15 | Return the fuel island from TG-1 to PP-2 (E) through TS-1; UPS-1 back to its normal inputs |  |
| 9:30 | Walk-through with the owner: fire alarm panel, RTU-1, the doors and the radio room |  |
| 10:00 | Release the outage. The old lateral stays in place, tagged and isolated, until a weekday |  |

## Back-out plan

If the building is not back on by 9:00, National Grid opens T-1 and relands the old lateral (kept intact and tagged), and the building returns to the old switchboard by 10:30, inside the 4-hour window. TG-1 keeps the radio room and the fuel island running throughout. The outage is rescheduled with new notices.

## Tests after each outage

- Voltage and rotation at every re-fed panel; motor rotation checked on the doors, fans and lift.
- Fire alarm panels normal and the central station signal restored.
- ATS-E and ATS-S transfer tests once they are connected (from O-2), with GEN-1 starting and carrying its loads in steps.
- Record the as-left settings and readings in the outage log and send it to the owner.

## O-2 to O-4

Each later outage follows the same pattern: notices, lockout of the panel being moved, circuits moved and labeled one at a time against the panel schedule (E-602), tests, then restoration and a walk-through. At O-4 the back-feed breaker is opened and locked and the old switchboard is removed on the following weekdays.
