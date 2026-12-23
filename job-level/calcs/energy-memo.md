# Energy and cost memo

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).  
90% construction documents submission, 2027-06-25.

Lighting, lot lighting, EV charging energy and demand charges. Reissued unchanged with the 100% set.

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

**To:** Facility manager (fictional)  
**From:** K. Fahrier, design engineer (self-directed portfolio project)  

## Summary

- Interior lighting falls from **11.8 kW to 5.5 kW** and from **35,884 to 12,314 kWh a year**, saving about **$4,960 a year**.
- LED heads on the six lot poles save about **$1,212 a year** (7,577 kWh).
- The eight base-bid EV ports will use about **57,778 kWh a year** ($9,244); all sixteen about 115,556 kWh ($18,489).
- Without the energy management system, sixteen ports charging at once at shift end could add about 106 kW of demand, about **$19,910 a year** in demand charges. With EMS-1 capped at 45 kW and scheduled for overnight charging, the monthly peak stays near today's daytime peak.

## Interior lighting

Operating hours are assumed: garage 12 h a day and office wing 10 h a day, 260 days a year; exits and emergency lighting all year. The new hours include an assumed control factor for occupancy and daylight control (0.70 garage, 0.80 office). Measure real hours with loggers before relying on these numbers.

| Area | Existing kW | Hours | Existing kWh | New kW | New hours | New kWh |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Repair garage (100) | 9.62 | 3,120 | 30,008 | 4.44 | 3,120 x 0.7 | 9,697 |
| Office and crew wing | 2.16 | 2,600 | 5,613 | 0.93 | 2,600 x 0.8 | 1,943 |
| Exits, emergency units, exterior egress | 0.030 | 8,760 | 263 | 0.077 | 8,760 | 675 |
| **Total** | **11.81** |  | **35,884** | **5.45** |  | **12,314** |

| Savings | Value |
| --- | ---: |
| Energy | 23,570 kWh x $0.16 = $3,771/yr |
| Demand | 6.4 kW x $15.58/kW-month x 12 = $1,188/yr |
| **Total** | **$4,960/yr** |

Installed cost of the interior lighting work (estimate lines for removal, luminaires, controls and lighting circuits, with markups): **$104,008**. Simple payback: **21 years**, before incentives and avoided relamping. The payback is long because much of the cost is work the building needs anyway: removing the PCB ballasts, adding egress lighting on the emergency system and meeting the energy code's control requirements. Avoided relamping of the metal-halide high-bays is not counted.

## EV charging energy and demand

Each port is assumed to deliver 25 kWh a night, 260 nights a year, at 90% efficiency.

| Case | Energy (kWh/yr) | Energy cost | Added demand | Demand cost |
| --- | ---: | ---: | --- | ---: |
| 8 ports (base bid), EMS scheduled overnight | 57,778 | $9,244 | about 0 kW (overnight, below the daytime peak) | $0 |
| 16 ports (with Alternate E-1), EMS scheduled overnight | 115,556 | $18,489 | up to 45 kW if it overlaps the day peak | up to $8,335 |
| 16 ports, no EMS, all start at shift end | 115,556 | $18,489 | 106 kW | $19,910 |

Overnight, the building's own load is far below its 62 kW daytime peak, so EV charging held to the EMS setpoint and scheduled after 7 p.m. should not set a new monthly peak. The EMS therefore pays for itself in avoided demand charges once the fleet grows past a few vehicles.

## Rates and assumptions

- Energy: $0.16/kWh blended (assumed, same as the seven-sheet memo).
- Demand: $15.58/kW-month, the distribution delivery demand charge on National Grid's Upstate service rates page. Confirm the service classification (SC-3 applies above 100 kW) and the column with National Grid before using this figure.
- Lot lighting: dusk to dawn, about 4,100 h a year, photocell and time clock.
- Addendum No. 1 adds a second 32 W strip in mechanical room 103. It is not in the totals above. It uses about 67 kWh and $17 a year, too little to change a conclusion here.
- The 2x4 troffers and the 4 ft strips are taken at their T8 wattages, 86 W and 59 W. On ED-101 six of the fourteen troffers and all five strips are T12 units, which draw about 120 W and 86 W, so the existing load, and the savings, are about 0.3 kW low.
- Incentives from NYSERDA and National Grid are not counted; they would shorten the payback.
