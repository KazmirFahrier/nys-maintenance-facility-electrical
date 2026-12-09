# Submittal review log: panelboards (Section 26 24 16)

> Self-directed portfolio project. The facility is fictional; this document is not for construction and has not been reviewed by a licensed engineer or an AHJ. Repository: https://github.com/KazmirFahrier/nys-maintenance-facility-electrical
> The product data sheet reviewed here is a fictional sample written for this exercise. It is reproduced in
> [submittals/panelboard-product-data-SAMPLE.md](submittals/panelboard-product-data-SAMPLE.md). No real
> manufacturer is named or implied.

| Field | Entry |
| --- | --- |
| Project | Electrical Rehabilitation, State Vehicle Maintenance Facility (fictional) |
| Submittal no. | 26 24 16-001, revision 0 |
| Item | Panelboards LP-1, PP-1, EVP-1 |
| From | Electrical contractor (fictional) |
| Received | 2026-12-09 |
| Reviewed by | K. Fahrier, design engineer (portfolio project) |
| **Action** | **REVISE AND RESUBMIT** |

## Review against Section 26 24 16 and the drawings

| # | Item | Specified (section paragraph or sheet) | Submitted | Review |
| :---: | --- | --- | --- | --- |
| 1 | Standard | UL 67 listed panelboard (2.1.A) | UL 67 listed | Complies |
| 2 | System | 208Y/120 V, 3-phase, 4-wire (2.2.A) | 240 V max, 3-phase 4-wire, 208Y/120 V | Complies |
| 3 | Bus rating | 225 A main lugs (E-602) | 225 A MLO | Complies |
| 4 | Bus material | Copper, tin-plated (2.2.B) | Aluminum standard; copper listed as an option, not selected | **Does not comply.** Select the copper bus option |
| 5 | Short-circuit rating | Fully rated 22 kA symmetrical minimum (2.2.C); available 17,319 A at the worst panel | 10 kA standard; 22 kA with series-rated main breaker only | **Does not comply.** Series ratings are not accepted (2.2.C); provide fully rated 22 kA breakers |
| 6 | Neutral | 100 % rated, full-size (2.2.D) | 100 % neutral | Complies |
| 7 | Ground bar | Equipment ground bar, copper, bonded (2.2.E) | Ground bar kit, field-installed | Complies; confirm factory-installed |
| 8 | Breakers | Bolt-on, thermal-magnetic, fully rated 22 kA with the panelboard; HACR where serving HVAC (2.3.A) | Plug-on breakers | **Does not comply.** Bolt-on required |
| 9 | Lockable breakers | Lock-on devices for EV-1 to EV-6 and the FACP circuit (625.43, 760.41; 2.3.D) | Not listed | **Clarify.** Add padlock attachments to the bill of materials |
| 10 | GFCI breakers | 2-pole 50 A GFCI for WR-1 (2.3.C) | Offered to 50 A 2-pole | Complies |
| 11 | Spaces | 42 spaces LP-1 and PP-1, 24 spaces EVP-1 (E-602) | 42 and 24 circuit interiors | Complies |
| 12 | Enclosure | NEMA 1, surface, door-in-door trim, keyed alike (2.4.A) | NEMA 1, surface, standard hinged door | **Does not comply.** Door-in-door trim required |
| 13 | Mounting height | Top breaker handle not above 6 ft 7 in. (240.24(A); 3.1.B) | Box 50 in. tall for 42 circuits | Complies when mounted with the top at 78 in. |
| 14 | Labels | Field-marked for arc-flash hazard (110.16) and fault current where required (3.3.A) | Not addressed (contractor's work) | Note: by installer under 26 05 53 |
| 15 | Documents | Product data, one-line, breaker schedule, dimensions (1.4.A) | Product data only | **Resubmit** with breaker schedules for LP-1, PP-1 and EVP-1 |

## Comments to the contractor

1. **Short-circuit rating (item 5).** The available fault current at the panels is up to 17,319 A,
   and 21,261 A at MSB (E-601). The submitted 10 kA standard rating is not acceptable. A series rating
   that depends on an upstream breaker is not acceptable either: Section 26 24 16 requires fully rated
   equipment, and series combinations would need 110.22(C) labels and documented motor-contribution limits
   (240.86(C)). Resubmit with fully rated 22 kA breakers and bus bracing.
2. **Copper bus, bolt-on breakers and door-in-door trim (items 4, 8, 12).** Select the copper bus option,
   bolt-on breakers and door-in-door trim, as 2.2.B, 2.3.A and 2.4.A specify.
3. **Lockable EV breakers (item 9).** List the lock-on hardware for the six EV circuits (625.43) and the fire
   alarm circuit (760.41(B)).
4. **Documents (item 15).** Include breaker schedules matching E-602 and the dimensions of the 42-circuit
   interiors.

The engineer's review is only for general conformance with the design concept and the contract documents.
The contractor remains responsible for quantities, dimensions, fabrication and coordination with other
trades.
