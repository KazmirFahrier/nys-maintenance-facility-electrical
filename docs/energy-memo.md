# Energy memo: lighting replacement

**To:** Facility manager, State Vehicle Maintenance Facility (fictional)
**From:** K. Fahrier, design engineer (self-directed portfolio project)
**Date:** 2026-12-09
**Subject:** Existing versus new lighting energy and simple payback

> Self-directed portfolio project. The facility is fictional; this document is not for construction and has not been reviewed by a licensed engineer or an AHJ. Repository: https://github.com/KazmirFahrier/nys-maintenance-facility-electrical

## Summary

Replacing the metal-halide high-bays and fluorescent troffers with the LED luminaires and controls on E-101
cuts connected lighting load from **11.8 kW to 4.8 kW** (60 % less) and annual
lighting energy from **35,884 kWh to 10,552 kWh** (71 % less). At the assumed utility
rates this saves about **$5,066 a year**. With an installed lighting cost of **$90,581**, simple payback is
**17.9 years**. The new design uses 0.50 W/ft2, under the 2025 ECCCNYS space-by-space
allowance of 0.59 W/ft2 (calculation report, section 9).

## Existing lighting (ED-101)

| Type | Description | Input W | Qty | kW |
| --- | --- | ---: | ---: | ---: |
| E1 | 400 W metal-halide high-bay (458 W input with ballast) | 458 | 21 | 9.62 |
| E2 | 2x4 3-lamp T8 troffer, 32 W lamps | 86 | 14 | 1.20 |
| E3 | 2x2 2-lamp T8 U-tube troffer | 60 | 11 | 0.66 |
| E4 | 4 ft 2-lamp T8 strip | 59 | 5 | 0.29 |
| E5 | Exit sign, compact fluorescent | 10 | 3 | 0.03 |

## New lighting (E-101)

| Type | Description | Input W | Qty | kW |
| --- | --- | ---: | ---: | ---: |
| A | LED high-bay | 160 | 18 | 2.88 |
| AE | LED high-bay with emergency driver | 160 | 6 | 0.96 |
| B | LED 2x4 recessed troffer | 38 | 12 | 0.46 |
| C | LED 4 ft enclosed and gasketed strip | 32 | 5 | 0.16 |
| D | LED 2x2 recessed flat panel | 26 | 11 | 0.29 |
| EM | LED emergency unit | 4 | 6 | 0.02 |
| X | LED exit sign | 3 | 3 | 0.01 |

## Annual energy

The operating hours are assumed: the garage runs 12 h a day and the office wing 10 h a day, 260 days a year.
Exit signs and emergency units burn all year. For the new design, the hours are reduced by an assumed control
factor for occupancy and daylight control (0.70 in the garage and 0.80 in the office wing). Measure the
real hours with loggers before relying on these numbers.

| Area | Existing kW | Hours | Existing kWh | New kW | Hours x control factor | New kWh |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Repair garage (100) | 9.62 | 3,120 | 30,008 | 3.84 | 3,120 x 0.70 | 8,387 |
| Office and crew wing | 2.16 | 2,600 | 5,613 | 0.90 | 2,600 x 0.80 | 1,876 |
| Exit signs and emergency units | 0.030 | 8,760 | 263 | 0.033 | 8,760 | 289 |
| **Total** | **11.81** |  | **35,884** | **4.78** |  | **10,552** |

## Savings and simple payback

| Item | Value |
| --- | --- |
| Energy saved | 25,333 kWh/yr x $0.16/kWh = $4,053/yr |
| Demand reduced | 7.03 kW x $12/kW-month x 12 = $1,013/yr |
| Total annual savings | **$5,066/yr** |
| Installed lighting cost | $65,001 direct ($14,561 of it lighting branch circuits), x 1.394 markups = **$90,581** |
| Simple payback | **17.9 years** |
| Avoided relamping (assumed, see below) | $801/yr |
| Simple payback counting avoided relamping | 15.4 years |

The installed cost covers removing the old luminaires, the new luminaires and controls, and the lighting branch
circuits, priced the same way as the [engineer's estimate](engineers-estimate.md). Rates are assumed: $0.16/kWh
blended energy and $12/kW-month demand for an NYS commercial account. The demand saving assumes the lighting is
on during the monthly peak.

## Beyond the simple payback

- **Incentives.** NYSERDA and National Grid offer prescriptive and custom lighting incentives, and these would
  shorten the payback. Apply before ordering, because some programs need pre-approval.
- **Maintenance.** Metal-halide lamps need relamping from a lift every few years. LED luminaires rated L70 at
  60,000 h or more avoid most of that work. The second payback line above counts this, using assumed costs:
  metal-halide lamps last 15,000 h and cost $150 each to replace with a lift ($655/yr); fluorescent
  lamps last 24,000 h and cost $45 per fixture to replace ($146/yr).
- **Heating and cooling.** Lower lighting load reduces cooling in the office wing and adds a little heating
  load in the garage. Both effects are small and are not counted.
- **Light quality.** The garage goes from aging metal-halide lamps, which lose much of their output over their
  life, to 59 fc maintained on the floor against an IES target of 50 fc.

## Recommendation

Proceed with the LED replacement and controls as drawn. Apply for the utility incentive before bid award, and
add a measurement-and-verification step: log lighting hours for two weeks before and after the work.
