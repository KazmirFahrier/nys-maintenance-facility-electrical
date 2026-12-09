# SECTION 26 09 23: LIGHTING CONTROL DEVICES

> Self-directed portfolio project. Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional).
> Not for construction.

## PART 1 - GENERAL

### 1.1 SUMMARY

A. This section covers occupancy and vacancy sensors, daylight sensors, low-voltage switch stations, the
   lighting control panel LCP-1 with its astronomical time switch, 0-10 V dimming wiring, and the functional
   testing the energy code requires.

B. Control intent is shown on E-101 (zones, keynotes 1 to 6) and must meet 2025 ECCCNYS C405.2.

### 1.2 REFERENCES

A. 2025 Energy Conservation Construction Code of New York State (ECCCNYS), commercial provisions, C405.2
   and C408.3.

B. NFPA 70 (NEC) 2023, Article 725 (Class 2 circuits). UL 916, UL 917, UL 508.

C. NEMA WD 7, Occupancy Motion Sensors Standard.

### 1.3 SUBMITTALS

A. Product data for each device, a riser diagram of LCP-1 with zone and device wiring, sensor layouts with
   coverage patterns, and the sequence of operations.

B. Functional test report (3.3) and the certificate of completion required by C408.

## PART 2 - PRODUCTS

### 2.1 SENSORS

A. High-bay occupancy sensor (garage, OS on E-101): passive infrared with a high-bay lens for 18 ft
   mounting, line-voltage or low-voltage with power pack, adjustable time delay set to 15 minutes.

B. Ceiling occupancy sensor (corridor, toilets, crew room): dual technology (PIR and ultrasonic or
   microphonic), 360 degree coverage.

C. Vacancy sensor (supervisor, records): wall-switch type, manual on, automatic off, 0-10 V dimming,
   first press to 50 %.

D. Daylight sensor (DS): closed-loop photosensor with 0-10 V output, adjustable setpoint and dead band,
   continuous dimming to off.

### 2.2 SWITCHES AND PANEL

A. Low-voltage switch stations (LV): multi-button, engraved, one button per garage bay plus "ALL OFF".

B. Toggle switches (electrical and mechanical rooms): 20 A, 120/277 V, specification grade (26 27 26).

C. Lighting control panel LCP-1: UL 916 listed enclosure with relays for every zone, a 365-day astronomical
   time switch with battery backup, holiday schedules, and a photocell input for the exterior wall packs.
   Normally closed relays so the lighting comes on if the panel fails.

### 2.3 EMERGENCY LIGHTING INTERFACE

A. Emergency drivers in type AE and the exit signs are fed from the unswitched leg of the area circuit. On
   loss of normal power they come on regardless of the control state (700.12(I)(2)). Where a zone relay
   could turn off a luminaire that carries an emergency driver, provide a UL 924 listed control device.

## PART 3 - EXECUTION

### 3.1 SEQUENCE OF OPERATIONS

A. Garage bays G1 to G4: occupancy on to 100 %; off 15 minutes after vacancy; the LV stations switch off
   manually. The south row of each bay (G-DL) dims continuously from the daylight sensor, to off when
   daylight is enough (C405.2.4).

B. Offices 107 and 108: manual on to 50 %, raise as needed; automatically off 15 minutes after vacancy
   (C405.2.1).

C. Crew room 106: occupancy on; daylight dimming of the sidelit row Z6-DL.

D. Corridor 101 and toilets 104, 105: occupancy on and off.

E. Building: LCP-1 time switch turns off all interior zones outside the occupied schedule, with a 2-hour
   override from any LV station (C405.2.2). Exterior wall packs: photocell on, scheduled off at 11:00 pm,
   on again before dawn if occupied (C405.2.7).

F. Electrical and mechanical rooms: manual switches only, for safety while staff work on equipment.

### 3.2 INSTALLATION

A. Mount sensors per the manufacturer's coverage diagrams. Adjust positions to avoid false triggering from
   the overhead doors and HVAC outlets.

B. Run 0-10 V dimming conductors as Class 2 in their own raceway, or in the branch-circuit raceway only where
   the luminaire and driver are listed for it (725.136).

### 3.3 FUNCTIONAL TESTING (C408.3)

A. Test every sensor, zone, schedule and daylight setpoint with the owner's representative present. Calibrate
   the daylight sensors with daylight and record the setpoints.

B. Train the facility staff for 2 hours and leave the programming documentation in LCP-1.

END OF SECTION 26 09 23
