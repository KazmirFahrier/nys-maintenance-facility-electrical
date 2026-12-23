# Submittal reviews

**Electrical Rehabilitation and Fleet Charging, State Vehicle Maintenance Facility (fictional), near Albany, New York.** Project EM-2027-014, Contract E (Electrical).

Construction phase, Contract E, from September 2027 (practice). Four practice submittal reviews against the drawings and specifications, with an action for each. The submittals themselves are fictional.

> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.

## S-01: Switchboard MSB and panelboards LP-1, PP-1, SP-1, EVP-1, EP-1, FIP-1

**Specification:** 26 24 13, 26 24 16  
**Action:** Revise and resubmit

| Requirement | Specified | Submitted | Finding |
| --- | --- | --- | --- |
| MSB rating and interrupting | 800 A, 42 kA fully rated | 800 A, 42 kA fully rated | Complies |
| MSB main | LSI with ERMS, local indication | LSI with ERMS switch and blue light | Complies |
| ATS-E feeder | 60 A fused switch, 40 A Class J time-delay | 60 A fused switch, Class J | Complies |
| EP-1 | Fusible panelboard, Class CF, no main | Breaker panelboard, 20 A thermal-magnetic | **Does not comply**: breaks selective coordination (700.32) |
| EVP-1 interrupting rating | 42 kA | 22 kA | **Does not comply**: available 21.6 kA leaves less than the 10% margin |
| Free spaces, at least 25% of the poles in use | Every panel | Every panel | Complies |
| SPD at the MSB and EP-1 | Type 1, 100 kA per phase at the MSB; Type 2 at EP-1 (700.8) | As specified | Complies |

**Comments.** Resubmit EP-1 as specified and EVP-1 at 42 kA. The rest may be released for manufacture once the contractor's coordination study (26 05 73.16) confirms the settings.

## S-02: Generator GEN-1, transfer switches ATS-E and ATS-S

**Specification:** 26 32 13.13, 26 36 00  
**Action:** Approved as noted

| Requirement | Specified | Submitted | Finding |
| --- | --- | --- | --- |
| Rating | 40 kW / 50 kVA, 208Y/120 V | 40 kW / 50 kVA | Complies |
| Manufacturer's sizing run | Dip at most 15% at each step on E-604 | Worst step 13.4% (step 2), with the manufacturer's X'd of 0.21 | Complies |
| Sub-base tank | 260 gal, 133% of the 48 h fuel, UL 142 double wall, leak detection | 260 gal UL 142, 26 in. tall, leak switch | Complies; tank 2 in. taller than E-501 assumed |
| Breaker handle height | 79 in. or less (240.24(A)) | 68 in. | Complies |
| Neutral bonding | No neutral-to-ground bond at GEN-1 (not separately derived) | Factory bonding jumper installed | **Remove the jumper**; tag the terminal |
| CB-GE | 40 A LSI, instantaneous off, short-time 0.3 s | As specified | Complies |
| CB-GS | 100 A LSI, short-time pickup 3 x, instantaneous off | Adjustable 2 x to 10 x, shipped at 6 x | Complies; **set to 3 x** at start-up (26 05 73.16) |
| ATS-E | 3-pole, UL 1008, emergency use, withstand at least 8.2 kA with the 40 A Class J fuses | 3-pole, 40 A, 200 kA with Class J fuses | Complies |
| ATS-S withstand | At least 17.2 kA with the MSB feeder breaker | 14 kA any-breaker rating | **Provide** the specific-breaker rating for the MSB's breaker |
| TGC-1 and MTS-1 | 60 A, 3-pole double-throw, UL 1008, cam-type inlets, start terminals, contact to RA-1 (700.3(F)) | As specified | Complies |
| Annunciator and FA contacts | Remote annunciator; dry contacts for running, trouble and transfer | Included | Complies |

**Comments.** Remove the factory neutral bond before start-up and show it on the as-built wiring diagram. Submit the ATS-S specific-breaker withstand rating. Update E-501's tank height on the record drawings.

## S-03: LED luminaires and networked lighting controls

**Specification:** 26 51 19, 26 09 43.16  
**Action:** Revise and resubmit

| Requirement | Specified | Submitted | Finding |
| --- | --- | --- | --- |
| Type A lumens and watts | 26,000 lm, 185 W | 22,000 lm, 165 W | **Does not comply**: garage average drops to about 46 fc against 50 fc |
| Type B | 5,000 lm, 38 W, 0-10 V, networked | 5,100 lm, 38 W | Complies |
| Listings and data | DLC listed; LM-79 and LM-80 reports | Provided | Complies |
| UL 924 relays for AE, CE, DE | Listed relay per zone | Provided | Complies |
| Controls | Occupancy, daylight, scheduling, demand response ready | Provided, with daylight zones in the offices and at the overhead doors | Complies |

**Comments.** Resubmit type A at 26,000 lm or more, or with a point-by-point calculation showing 50 fc maintained at the 0.81 light loss factor without adding fixtures (the lighting power must stay within the allowance).

## S-04: EV pedestals and energy management system EMS-1

**Specification:** 26 27 43  
**Action:** Approved as noted

| Requirement | Specified | Submitted | Finding |
| --- | --- | --- | --- |
| Pedestal | Dual-port Level 2, 2 x 32 A, UL 2594, networked (OCPP) | As specified; networked by built-in cellular modem | Complies |
| Personnel protection | Listed CCID protection (625.22) | Integral | Complies |
| Load management | Listed EMS limiting EVP-1 to 125 A (625.42(A), 750.30) | Cloud software; listing for the power-management function not shown | **Provide** the listing that covers the load-management function |
| Base and conduit window | E-501 detail 2 | 4 x 6 in. window, room for two conduits | See RFI-02 |
| Reach range | Connector and controls at 48 in. or less | 46 in. | Complies |

**Comments.** Release the pedestals. The feeder and EVP-1 are sized on the EMS limit, so the EMS listing must be accepted before the chargers are energized; without it, the feeder and panel would have to carry all sixteen ports.

Actions follow 01 33 00: Approved, Approved as noted (proceed and correct), Revise and resubmit, or Rejected. Review does not relieve the contractor of meeting the contract documents.
