"""Contract E specification sections (specs/), numbered and titled as in OGS Master Specifications 2024 (MF24), and the
60 % outline specification.

The sections are written for this project in three-part format; values that come from the studies (ratings, settings,
sizes) are read from the design model so they match the drawings.  They are conformed to Addendum No. 1: the sections
it changes (REVISED) say so in their heading.

usage: python jl_specs.py
"""
import jl_cad  # noqa: F401
import jl_model as JM
import jl_plans
from jl_docs import NOTICE, BRIEF_REV, table, write, kA, money

P = JM.PROJECT
M = JM.model(JM.ADDENDUM)
F, D, G = M["feeders"], M["devices"], M["gen"]
FC = M["fault300"]["points"]
SPEC = JM.panel_spec(JM.ADDENDUM, M)
EV_COND = JM.ev_conduits(JM.ADDENDUM, M["circuits"])
NG = 40000


def a(fc):
    return kA(fc["total"])


# sections changed by Addendum No. 1: number -> what changed (listed in milestones/A1/addendum-01.md)
REVISED = {
    "01 21 00": f"Unit price 2: the base bid includes {JM.PCB_BASE} PCB ballasts, the count presumed on ED-101 (was 12)",
    "26 05 26": "Concrete-encased electrode removed: E-103 shows none (existing slab, 250.50 Exception)",
    "26 05 43": "EV-C3 and EV-C4 are 1-1/2 in.; cover as noted on ES-101 (24 in., 30 in. under drives)",
    "26 05 73.16": "CB-GS short-time pickup 3 x (300 A), below the generator's sustained fault current (was 6 x)",
    "26 09 23": "Sensor locations as on E-101 and E-603: mechanical room 103 has a toggle switch, not a sensor",
    "26 24 13": "The maintenance switch on the main is by choice: 240.87 starts at 1,200 A",
    "26 24 16": "Spare spaces stated as they are counted on E-602: 25 % of the poles in use",
    "26 32 13.13": f"{G['tank']} gal tank (was 175 gal) for NFPA 110 5.5.3; remote annunciator in corridor 101",
    "26 36 00": "TGC-1 and MTS-1 added (700.3(F)); ATS-S delay matched to E-605; ATS-E frame size stated",
    "28 31 01.0": "FACP-1 is in corridor 101, as on FA-101",
}

# section: (number, title, {article: [paragraphs or bullet strings starting with "- "]}) grouped by part
SECTIONS = []


def S(num, title, part1, part2, part3):
    SECTIONS.append((num, title, part1, part2, part3))


REF_NEC = "NFPA 70, National Electrical Code, 2023 edition, as referenced by the 2025 Uniform Code"

# ---------------------------------------------------------------------------------------------------------------
# Division 01
# ---------------------------------------------------------------------------------------------------------------
phases = [("1", "October to December 2027", "Site work, trenches, generator, new MSB and panels set in room 102; "
                                             "outage O-1 (service transfer)"),
          ("2", "January to March 2028", "Bays 1 and 2 closed for lighting and power work; outages O-2 and O-3"),
          ("3", "March to May 2028", "Bays 3 and 4 closed; new fire alarm accepted"),
          ("4", "May to July 2028", "Office wing room by room after hours; outage O-4; old switchboard removed; "
                                    "closeout")]
S("01 10 00.01", "Summary of the Work, Multi Contract", {
    "1.1 Project": [f"{P['name']}, {P['facility']} (fictional), {P['place']}, Project {P['number']}. "
                    "Single-story building: 4-bay repair garage (7,200 sq ft), office and crew wing (2,400 sq ft), "
                    "two-dispenser fuel island and a 40-space lot."],
    "1.2 Contracts": ["Separate prime contracts under State Finance Law 135: Contract G (general construction) and "
                      "Contract E (electrical). Each contract has its own drawings and project manual. Sheet E-002 "
                      "shows where Contract E stops and Contract G starts.",
                      "- Contract E: everything on the E, ES, ED and FA sheets, including EV pedestal bases, pole "
                      "bases (Alternate E-2), all electrical trenching and backfill to subgrade, temporary power and "
                      "PCB ballast disposal.",
                      "- Contract G: housekeeping and generator pads (Contract E furnishes anchors, sleeves, conduit "
                      "stubs and grounding), paving and curb repair over trenches, cutting and patching, door 102 "
                      "rehung to swing out with panic hardware.",
                      "- Owner: fuel dispensers and pumps (owner's fuel vendor), BMS and telecom cabling, the "
                      "central station contract, DEC petroleum bulk storage notification and registration."],
    "1.3 Occupancy": ["The facility stays in use throughout. Two repair bays and the office wing stay open in every "
                      "phase. Keep egress paths, the fuel island and the radio and IT room working except during "
                      "the outages below."],
    "1.4 Work sequence": [table(["Phase", "Dates", "Work"], phases)],
    "1.5 Outage windows": ["- Planned outages only on Saturdays between 6 a.m. and 2 p.m., each no longer than 4 hours.",
                           "- Written request to the owner at least 10 business days before each outage, with the "
                           "contractor's method of procedure, based on the sample issued with the bid documents "
                           "and E-104.",
                           "- Four outages, O-1 to O-4, as shown on E-104. National Grid schedules O-1; allow at "
                           "least four weeks.",
                           "- Temporary power during outages per 01 51 16."],
    "1.6 Utility": ["National Grid keeps transformer T-1 (225 kVA) for now and may change it to 300 kVA later; it installs "
                    "the CT metering (charges under the allowance in 01 21 00). Contract E installs the service duct bank, the "
                    "lateral and the metering cabinet provisions to National Grid ESB 750 and coordinates the "
                    "schedule."],
    "1.7 Petroleum bulk storage": ["The generator's sub-base tank exceeds 110 gallons. Give the owner the tank data "
                                   "at least 45 days before delivery so the owner can notify DEC 30 days before "
                                   "installation (6 NYCRR 613-1.9). Do not fill the tank until the owner confirms "
                                   "the revised registration."],
}, {"2.1 Products": ["Not used."]}, {
    "3.1 Coordination": ["Attend coordination meetings with Contract G. Mark out pad sleeves and conduit stubs before "
                         "Contract G places concrete."],
})

S("01 21 00", "Allowances", {
    "1.1 Summary": ["Allowances included in the Contract E sum, and the unit prices used to adjust quantities. The "
                    "project manual has no separate unit price section; unit prices are administered here."],
    "1.2 National Grid allowance": [f"Include {money(NG)} for National Grid's service upgrade charges (CT metering, "
                                    "secondary terminations at T-1, the work order and a contingency for a transformer change). Pay National Grid's invoices from the allowance at "
                                    "cost, without overhead or profit. Contract E's own work for the service (duct "
                                    "bank, lateral, terminations, coordination) is in the base bid, not the "
                                    "allowance. The unused balance is credited to the owner by change order."],
    "1.3 Unit prices": ["- Unit price 1, trench with conduit: per linear foot of trench with one 1-1/4 in. PVC "
                        "conduit at 30 in. cover, with sand bedding, warning tape and backfill to subgrade. Applies "
                        "to lengths that differ from the drawings, added or deducted, measured along the trench "
                        "centerline.",
                        "- Unit price 2, PCB ballast: each ballast containing PCBs removed, packaged, transported "
                        f"and disposed of, with the manifest to the owner. The base bid includes {JM.PCB_BASE} ballasts; the "
                        "count is adjusted by this price.",
                        "- Unit prices include all overhead and profit. No markup is added when they are applied."],
}, {"2.1 Products": ["Not used."]}, {
    "3.1 Records": ["Keep a log of allowance invoices and unit price quantities, signed by the owner's "
                    "representative each week the work occurs."],
})

S("01 23 00", "Alternates", {
    "1.1 Summary": ["The bid form lists two add alternates. The owner may accept either or both within 60 days of the "
                    "bid opening."],
    "1.2 Alternate E-1": ["Four more dual-port Level 2 pedestals, EVC-5 to EVC-8, with bases, conductors in the conduit "
                          "installed under the base bid, eight 2-pole 40 A breakers in EVP-1 and their EMS-1 "
                          "configuration. The base bid includes the conduit, handholes and pull strings to these "
                          "pedestals."],
    "1.3 Alternate E-2": ["Six new 25 ft aluminum lot poles on new drilled concrete bases, with LED heads, in place of "
                          "the LED retrofit heads on the existing poles; remove the existing poles and bases. "
                          "Sections 26 56 13 and 26 56 19."],
}, {"2.1 Products": ["As specified in the sections named above."]}, {
    "3.1 Execution": ["If an alternate is accepted, include its work in the schedule and submittals as part of the "
                      "contract."],
})

S("01 33 00", "Submittals", {
    "1.1 Summary": ["Procedures for shop drawings, product data, samples, test reports and closeout submittals for "
                    "Contract E."],
    "1.2 Procedures": ["- Submit electronically as searchable PDF, one file per specification section, with a cover "
                       "sheet naming the section, the items and any deviations.",
                       "- Review time: 15 working days. Allow two reviews for each submittal in the schedule.",
                       "- Long-lead items first: generator, transfer switches, switchboard and panelboards within "
                       "30 days of the notice to proceed.",
                       "- The contractor's short-circuit, coordination and arc-flash studies (26 05 73.13, .16, .19) "
                       "accompany the switchboard, panelboard and generator submittals. Equipment is not released "
                       "for manufacture until the studies are accepted."],
    "1.3 Actions": ["- Approved: proceed.",
                    "- Approved as noted: proceed and include the corrections; resubmit only if asked.",
                    "- Revise and resubmit: do not proceed with the items marked.",
                    "- Rejected: submit a product that complies."],
    "1.4 Substitutions": ["A product other than one named or described must meet every requirement of its section. "
                          "Submit a comparison of each requirement with the substitution request. Substitutions "
                          "that change the studies (ratings, devices, settings) include the revised study pages."],
}, {"2.1 Products": ["Not used."]}, {
    "3.1 Review": ["Review does not relieve the contractor of meeting the contract documents or of checking "
                   "dimensions, quantities and coordination with Contract G."],
})

S("01 51 16", "Temporary Fire Pump and Generator", {
    "1.1 Summary": ["Temporary generator TG-1 and temporary connections that keep the radio and IT room and the fuel "
                    "island running during outage O-1 (E-104). No temporary fire pump is needed on this project."],
    "1.2 Submittals": ["Rental generator data, cord and connector ratings, and the temporary connection diagram."],
}, {
    "2.1 Temporary generator TG-1": ["Rented towable diesel generator, 25 kW minimum, 208Y/120 V, 3-phase, with "
                                     "cam-lok outputs, output breaker, and fuel for 8 hours. Grounded and bonded per "
                                     "250.34 and 590.4."],
    "2.2 Temporary equipment": ["- TS-1: 100 A double-throw switch with a cam-lok inlet, ahead of PP-2 (E), "
                                "installed during an earlier short fuel island outage.",
                                "- SB-1: temporary distribution box in room 109 with two NEMA L5-20R receptacles and "
                                "GFCI protection (590.6).",
                                "- Temporary 400 A back-feed feeder from the new MSB to SWBD (E) until O-4."],
}, {
    "3.1 Installation": ["Park TG-1 on the north drive clear of egress and fire lanes. Route cords where vehicles "
                         "cannot cross them, or protect them with cord ramps."],
    "3.2 Testing and removal": ["Load-test TG-1 the day before O-1. Remove all temporary equipment within one week of "
                                "the outage it serves (the back-feed after O-4)."],
})

S("01 73 29.01", "Removals, Cutting and Patching", {
    "1.1 Summary": ["Removal of the existing electrical systems, and the split of cutting and patching between the "
                    "contracts."],
    "1.2 Hazardous materials": ["- Lamps: package and recycle fluorescent and metal-halide lamps as universal waste "
                                "(6 NYCRR Part 374-3).",
                                "- Ballasts: inspect each; ballasts not labeled 'No PCBs' are treated as containing "
                                "PCBs, drummed, transported and disposed of under 40 CFR 761 by a licensed facility, "
                                "with manifests and certificates of disposal to the owner (unit price 2)."],
}, {"2.1 Products": ["Not used."]}, {
    "3.1 Removals": ["- Remove the 1978 switchboard, the five panels (two Federal Pacific Stab-Lok), the existing "
                     "luminaires, exit signs, fire alarm system and abandoned wiring back to the source, as shown on "
                     "ED-101.",
                     "- Keep circuits live in areas in use; remove nothing that serves an occupied area until its "
                     "replacement is working.",
                     "- Equipment removed becomes the contractor's property, except items the owner asks to keep."],
    "3.2 Cutting and patching": ["Contract E lays out openings and furnishes sleeves; Contract G cuts, patches and "
                                 "firestops rated walls (E-002). Contract E firestops its own penetrations of "
                                 "non-rated assemblies."],
})

S("01 77 16", "Contract Closeout", {
    "1.1 Summary": ["Closeout requirements for Contract E."],
    "1.2 Closeout submittals": ["- Record drawings showing every change, buried conduit depths and the actual routes.",
                                "- Operation and maintenance manuals with as-left settings.",
                                "- Test reports: NETA acceptance, NFPA 110 acceptance, NFPA 72 record of "
                                "completion, lighting control functional tests, grounding resistance.",
                                "- The final short-circuit, coordination and arc-flash study, with labels installed.",
                                "- Warranties, spare fuses (one set of each Class J and Class CF rating used), and "
                                "the PCB manifests.",
                                "- Training records."],
}, {"2.1 Products": ["Spare parts: 10 % of each fuse type and rating, minimum three; two of each lighting control "
                     "wall station."]}, {
    "3.1 Final inspection": ["Request the punch list inspection when the work is complete. Correct the punch list "
                             "and request the final inspection in writing."],
    "3.2 Training": ["Train the owner's staff on the generator and transfer switches (4 h), switchboard and ERMS "
                     "(2 h), lighting controls (2 h), EV charging and EMS-1 (2 h) and fire alarm (2 h). Record the "
                     "sessions on video."],
})

S("01 91 13", "General Commissioning Requirements", {
    "1.1 Summary": ["Commissioning of the generator and transfer switches, lighting controls, EV charging and EMS-1, "
                    "and the fire alarm interfaces, led by the owner's commissioning authority."],
    "1.2 Responsibilities": ["Contract E prepares the systems, completes the pre-functional checklists, runs the "
                             "functional tests with the commissioning authority and corrects the issues logged."],
}, {"2.1 Products": ["Test instruments calibrated within 12 months."]}, {
    "3.1 Functional tests": ["- Loss of normal power: ATS-E transfers within 10 s; ATS-S and the sequencer bring "
                             "the standby loads on in the steps on E-604; retransfer and cool-down.",
                             "- Generator supervisory signals at the fire alarm panel (MM-1 to MM-4).",
                             "- Lighting controls: occupancy, daylight, schedules, UL 924 emergency relays.",
                             f"- EMS-1 holds EVP-1 at or below {JM.EMS_AMPS:.0f} A with all ports charging.",
                             "- Fuel island emergency shutoffs ESS-1 and ESS-2."],
    "3.2 Documentation": ["Issues log, completed test forms and a final commissioning report."],
})

# ---------------------------------------------------------------------------------------------------------------
# basic electrical
# ---------------------------------------------------------------------------------------------------------------
S("26 05 19", "Low-Voltage Electrical Power Conductors and Cables", {
    "1.1 Summary": ["Building wire and cable rated 600 V for feeders and branch circuits."],
    "1.2 References": [f"- {REF_NEC}.", "- UL 83, UL 44, UL 486A-486B."],
    "1.3 Submittals": ["Product data for each conductor type and connector."],
}, {
    "2.1 Conductors": ["- Copper, Class B stranded for #8 and larger; solid or stranded for #10 and smaller.",
                       "- THHN/THWN-2 in raceways above grade; XHHW-2 or THWN-2 in underground raceways.",
                       "- #12 minimum for power and lighting circuits.",
                       "- Service lateral: 3 sets of 4 x 300 kcmil, as on E-601."],
    "2.2 Connectors": ["Compression lugs for #4 and larger; pre-insulated spring connectors for #10 and smaller."],
}, {
    "3.1 Installation": ["- Conductor sizes as on E-602 and E-604; conductors upsized for voltage drop carry an "
                         "equipment grounding conductor increased in proportion (250.122(B)).",
                         "- Color code: phases A black, B red, C blue; neutral white; grounding green.",
                         "- Emergency (EP-1, ATS-E) and standby (SP-1, ATS-S) circuits in their own raceways and "
                         "boxes (700.10(B))."],
    "3.2 Field quality control": ["Insulation-resistance test of every feeder at 1,000 V dc for one minute "
                                  "(ANSI/NETA ATS); minimum 100 megohms. Record the results."],
})

S("26 05 23", "Control-Voltage Electrical Power Cables", {
    "1.1 Summary": ["Class 1, 2 and 3 control cables: generator and transfer switch controls, the load sequencer, "
                    "the fuel island emergency shutoff loop, 0-10 V dimming, the exhaust fan interlocks and the EMS-1 "
                    "local connections. Data cabling to the BMS and the network is by the owner; Contract E provides "
                    "empty conduit with pull strings."],
    "1.2 References": [f"- {REF_NEC}: Article 725.", "- NFPA 110 for generator control wiring."],
}, {
    "2.1 Cables": ["- Class 1: #14 THHN copper in raceway.",
                   "- Class 2 and 3: copper, shielded twisted pair where the manufacturer requires, listed CL2 or "
                   "CL3, plenum-rated where exposed in return-air spaces."],
}, {
    "3.1 Installation": ["- In raceway throughout. Generator and transfer switch control wiring in its own raceway, "
                         "kept apart from power conductors.",
                         "- The emergency shutoff loop (ESS-1, ESS-2 and contactor C-FI) fails safe: an open circuit "
                         "drops the contactor."],
    "3.2 Field quality control": ["Continuity and function test of each control circuit; document on the "
                                  "commissioning forms."],
})

gec = JM.grounding(M)
S("26 05 26", "Grounding and Bonding for Electrical Systems", {
    "1.1 Summary": ["Grounding electrode system, bonding and equipment grounding."],
    "1.2 References": [f"- {REF_NEC}: Article 250.", "- IEEE 81 (ground resistance testing)."],
    "1.3 Submittals": ["Product data; ground resistance test report."],
}, {
    "2.1 Materials": ["- Ground rods: copper-clad steel, 5/8 in. x 10 ft.",
                      "- Connections below grade and to steel: exothermic.",
                      f"- Grounding electrode conductor #{gec['gec']} Cu; main bonding jumper #{gec['mbj']} Cu; "
                      f"water-meter jumper #{gec['water_jumper']} Cu."],
}, {
    "3.1 Installation": ["- Bond the water pipe (with a jumper around the meter), building steel and the ground rods to "
                         "the MSB's grounding bus (E-103). A concrete-encased electrode is not part of the system: the slab "
                         "is existing (250.50 Exception).",
                         "- One neutral-to-ground bond, at the service. The generator is not a separately derived "
                         "system: no bond and no grounding electrode conductor at GEN-1 (250.30, 3-pole transfer "
                         "switches). A ground rod at the pad bonds the enclosure only.",
                         "- Intersystem bonding termination at the MSB (250.94).",
                         "- Fuel island: bond dispensers, pump enclosures, canopy steel and metal raceways with #8 "
                         "Cu; bonding jumpers around sealing fittings (514.16, 501.30(A))."],
    "3.2 Field quality control": ["Fall-of-potential test of the electrode system; 25 ohms maximum for the rods. "
                                  "Verify no neutral-to-ground connection downstream of the service."],
})

S("26 05 29", "Hangers and Supports for Electrical Systems", {
    "1.1 Summary": ["Supports for raceways, boxes and equipment."],
    "1.2 References": [f"- {REF_NEC}.", "- 2025 Building Code of New York State, Chapter 16."],
}, {
    "2.1 Materials": ["Galvanized steel strut and hardware indoors; stainless steel at the fuel island and outdoors; "
                      "beam clamps; concrete anchors rated for the load."],
}, {
    "3.1 Installation": ["- Support raceways within 3 ft of each box and at the intervals of the raceway article.",
                         "- Do not hang from ducts, piping or the roof deck; no support wire from the ceiling grid.",
                         "- Support the generator conduits and the FIP-1 rack independently of the equipment."],
})

S("26 05 33", "Raceways and Boxes for Electrical Systems", {
    "1.1 Summary": ["Conduit, fittings and boxes above grade."],
    "1.2 References": [f"- {REF_NEC}: Chapter 3 and Article 514.", "- UL 797 (EMT), UL 6 (RMC), UL 514A."],
}, {
    "2.1 Raceways": ["- EMT with steel compression fittings indoors where not exposed to damage.",
                     "- RMC or IMC in the repair bays below 10 ft, outdoors above grade and at the fuel island.",
                     "- Liquidtight flexible metal conduit, 6 ft maximum, at motors and vibrating equipment.",
                     "- Minimum size 3/4 in.; sizes as on E-604 and by Chapter 9 fill."],
    "2.2 Boxes": ["- Steel boxes sized by 314.16; pull boxes by 314.28.",
                  "- Explosionproof boxes and sealing fittings listed for Class I, Division 1 at the dispensers "
                  "(514.9)."],
}, {
    "3.1 Installation": ["- Conceal raceways in finished areas; run exposed raceways parallel to the building lines.",
                         "- Sealing fittings at each dispenser and at the boundary of the classified area, poured "
                         "after the conductors are tested (514.9, E-502).",
                         "- Pull strings in every empty raceway, including the BMS and EMS conduits.",
                         "- Receptacles in the repair bays at 48 in. above the floor, above the classified zone."],
})

S("26 05 43", "Underground Ducts and Raceways for Electrical Systems", {
    "1.1 Summary": ["Service duct bank, EV, generator, fuel island and lot conduits below grade, handholes and "
                    "trenching."],
    "1.2 References": [f"- {REF_NEC}: 300.5, underground installations.", "- National Grid ESB 750 (service duct bank).",
                       "- ANSI/SCTE 77 (handholes)."],
    "1.3 Unit price": ["Trench quantities that differ from the drawings are adjusted by unit price 1 (01 21 00)."],
}, {
    "2.1 Materials": ["- PVC Schedule 40 conduit; PVC-coated RMC elbows and risers.",
                      "- EV raceways as on ES-101: " + ", ".join(f"{r['tag']} {r['size']} in." for r in EV_COND)
                      + ", EV-D1 (data) 1 in. and EV-S1 (future spare) 2 in.",
                      "- Handholes HH-1 to HH-4: polymer concrete, 17 x 30 in., Tier 15 (Tier 22 where vehicles "
                      "cross), bolted covers marked ELECTRIC.",
                      "- Warning tape: red, detectable, 'CAUTION ELECTRIC LINE BURIED BELOW'."],
}, {
    "3.1 Installation": ["- Cover to the top of the conduit as on ES-101: 24 in. minimum under paving and the lot, "
                         "30 in. under drives. Sand bedding and 6 in. sand cover; warning tape 12 in. above the "
                         "conduits.",
                         "- Service lateral: 4 x 4 in. conduits (one spare) concrete-encased, to ESB 750.",
                         "- At the fuel island, the last 2 ft before emerging from grade in threaded RMC or IMC, with "
                         "a sealing fitting at the first fitting above grade (514.8, 514.9).",
                         "- Call Dig Safely New York (811) before digging; expose crossings by hand.",
                         "- Mandrel each conduit; leave pull strings."],
    "3.2 Field quality control": ["Record conduit depths and routes on the record drawings at each 50 ft and at "
                                  "every change of direction."],
})

S("26 05 53", "Identification for Electrical Systems", {
    "1.1 Summary": ["Nameplates, labels, warning signs, directories and wire markers."],
    "1.2 References": [f"- {REF_NEC}: 110.16, 110.21, 110.24, 408.4, 700.7, 702.7, 750.30(C).",
                       "- NFPA 70E (2024), ANSI Z535.4."],
}, {
    "2.1 Materials": ["Engraved laminated nameplates (black on white for normal power, white on red for emergency, "
                      "white on blue for standby); self-laminating wire markers; printed arc-flash labels."],
}, {
    "3.1 Installation": [f"- Available fault current at the MSB, {a(FC['MSB'])}, with the date of the calculation "
                         "(110.24).",
                         "- Arc-flash labels on the MSB, transfer switches and every panel, with the content in "
                         "26 05 73.19.",
                         "- A sign at the service listing both sources and their locations (700.7(A), 702.7).",
                         f"- EVP-1: label stating EMS-1 limits the load to {JM.EMS_AMPS:.0f} A (750.30(C)).",
                         "- Typed panel directories matching E-602; FIP-1 lockable main labeled.",
                         "- GEN-1 neutral terminal tagged 'Neutral not bonded: bond at the service'."],
})

# ---------------------------------------------------------------------------------------------------------------
# studies
# ---------------------------------------------------------------------------------------------------------------
S("26 05 73.13", "Short-Circuit Studies", {
    "1.1 Summary": ["The contractor's short-circuit study for the equipment furnished, to confirm ratings before "
                    "manufacture."],
    "1.2 References": ["- IEEE 551 (short-circuit calculations).", f"- {REF_NEC}: 110.9, 110.10 and 110.24."],
    "1.3 Submittals": ["Study report with the input data, method, results at each bus and the comparison with "
                       "each device's rating; submit with the switchboard and panelboard submittals."],
}, {
    "2.1 Software": ["Commercial power-system software (for example EasyPower, SKM or ETAP); a point-to-point check "
                     "of the MSB and EP-1 by hand or with Eaton's FC2 app."],
}, {
    "3.1 Study": [f"- Utility: T-1, 225 kVA, 2.5 % impedance, and the 300 kVA unit National Grid may install later; "
                  "report both and rate for the larger. Use National Grid's confirmed data.",
                  "- Include motor contribution and the generator source.",
                  "- Use the actual conductor lengths and the equipment furnished.",
                  f"- The design study found {a(FC['MSB'])} at the MSB and {a(FC['EP-1'])} at EP-1 (300 kVA case). "
                  "Report any bus where the result exceeds 90 % of a device's rating."],
})

S("26 05 73.16", "Coordination Studies", {
    "1.1 Summary": ["Time-current coordination study proving selective coordination of the emergency system with "
                    "all supply-side devices (700.32), and the device settings."],
    "1.2 References": ["- IEEE 242.", f"- {REF_NEC}: 700.32."],
    "1.3 Submittals": ["Time-current curves on both the normal and the generator source, a settings table and the "
                       "manufacturer's selectivity tables for the fuses; submitted before equipment release."],
}, {
    "2.1 Software": ["The manufacturer's coordination software or commercial power-system software with the "
                     "manufacturer's device libraries."],
}, {
    "3.1 Requirements": ["- Selective coordination of EP-1's branch fuses, the 40 A ATS-E fuses, the MSB main and "
                         "CB-GE for all fault currents up to the available fault current at each device.",
                         "- Fuse pairs selective by the manufacturer's published ratio (2:1 or better).",
                         "- Optional standby (ATS-S, SP-1): coordinate where practical; report exceptions."],
    "3.2 Settings": [table(["Device", "Setting"], [
        ("MSB main, 800 A LSI", "LT 1.0 x In; STPU 6 x; STD 0.3 s, I2t off; INST 12 x; ERMS INST 2 x when on"),
        ("ATS-E feeder", "60 A fused switch with 40 A Class J time-delay fuses"),
        ("EP-1 branches", "20 A Class CF time-delay fuses"),
        ("CB-GE, 40 A LSI", "LT 1.0 x In; STPU 8 x; STD 0.3 s, I2t off; INST off"),
        ("CB-GS, 100 A LSI", f"LT 1.0 x In; STPU {D['cb_gs']['Isd']} x; STD 0.3 s; INST off"),
    ]),
                     "CB-GS's pickup must stay below the generator's sustained fault current "
                     f"({G['i_sustained']:.0f} A in the design study); confirm it with the manufacturer's decrement "
                     "curve."],
    "3.3 Field quality control": ["Set every adjustable device to the accepted settings and record the as-left "
                                  "values; verify by primary injection (ANSI/NETA ATS)."],
})

af = M["arcflash"]
S("26 05 73.19", "Arc-Flash Hazard Analysis", {
    "1.1 Summary": ["Incident energy analysis and labels for the equipment furnished."],
    "1.2 References": ["- IEEE 1584-2018.", "- NFPA 70E (2024).", f"- {REF_NEC}: 110.16."],
    "1.3 Submittals": ["Study report with the input data, each bus's incident energy and arc-flash boundary for "
                       "both transformer cases, on generator power and with ERMS on and off, and sample labels."],
}, {
    "2.1 Labels": ["Durable, UV-resistant, 4 x 6 in. minimum, with: nominal voltage, available fault current, "
                   "clearing time of the protective device, incident energy and working distance, arc-flash "
                   "boundary, limited and restricted approach boundaries, and the study date."],
}, {
    "3.1 Study": ["- IEEE 1584-2018 model with the equipment classes and dimensions of the equipment furnished.",
                  "- Both transformer cases on utility power, and generator power at every bus GEN-1 can feed, using the "
                  "generator vendor's decrement curve; report the larger incident energy at each bus.",
                  f"- The design study found {af['MSB']['e_cal']:.1f} cal/cm2 at the MSB load side (ERMS off) and "
                  f"{M['arcflash_erms']['MSB']['e_cal']:.1f} cal/cm2 with ERMS on; panels under 1.2 cal/cm2 on either "
                  "source, with the generator case governing the standby and emergency buses. The MSB "
                  "line side is labeled for no energized work.",
                  "- Update the study and labels when the utility data or the settings change, and at least every "
                  "5 years (NFPA 70E 130.5(G))."],
    "3.2 Installation": ["Install labels on the front of each piece of equipment before energizing."],
})

# ---------------------------------------------------------------------------------------------------------------
# distribution
# ---------------------------------------------------------------------------------------------------------------
fd = [(k, f"{F[k]['ocpd']} A") for k in ("LP-1", "PP-1", "EVP-1", "ATS-S", "RTU-1")]
S("26 24 13", "Switchboards", {
    "1.1 Summary": ["Main switchboard MSB."],
    "1.2 References": ["- UL 891.", "- NEMA PB 2.", f"- {REF_NEC}: Articles 230 and 408."],
    "1.3 Submittals": ["Shop drawings with one-line, elevations, bus ratings, device data and settings, and the "
                       "studies in 26 05 73."],
}, {
    "2.1 Switchboard MSB": ["- 800 A, 208Y/120 V, 3-phase, 4-wire, copper bus, 42 kA fully rated (not series "
                            f"rated). Available fault current {a(FC['MSB'])}.",
                            "- Utility metering compartment to National Grid ESB 750.",
                            "- Main: 800 A electronic LSI breaker with an energy-reducing maintenance switch and local "
                            "status indication (by choice; 240.87 requires arc energy reduction from 1,200 A).",
                            "- Feeders: " + "; ".join(f"{k} {v}" for k, v in fd) + "; ATS-E: 60 A fused switch with "
                            "40 A Class J time-delay fuses.",
                            "- 25 % spare: spaces for at least two 100 A feeder breakers.",
                            "- Integral Type 1 SPD per 26 43 13."],
}, {
    "3.1 Installation": ["- Set on the Contract G housekeeping pad, anchored; working space per E-401 kept clear.",
                         "- Handles of the highest device at or below 6 ft 7 in. (240.24(A))."],
    "3.2 Field quality control": ["ANSI/NETA ATS acceptance tests: insulation resistance, bus connection resistance, "
                                  "primary injection of the main at its settings and with ERMS on."],
})

pan = []
for p in ("LP-1", "PP-1", "SP-1", "EVP-1", "EP-1", "FIP-1"):
    sp = SPEC[p]
    pan.append((p, f"{sp['bus']} A", sp["main"], sp["spaces"], f"{sp['aic'] // 1000} kA", kA(sp["afc"])))
S("26 24 16", "Panelboards", {
    "1.1 Summary": ["Lighting and appliance and power panelboards, including the fusible emergency panelboard EP-1."],
    "1.2 References": ["- UL 67, UL 50.", f"- {REF_NEC}: Article 408 and 700.32."],
    "1.3 Submittals": ["Shop drawings with ratings, layouts and typed directories."],
}, {
    "2.1 Panelboards": [table(["Panel", "Bus", "Main", "Spaces", "Rating", "Available fault current"], pan),
                        "- Copper bus; bolt-on breakers; door-in-door trim.",
                        "- EP-1: fusible panelboard with Class CF time-delay fuses, 20 A branches, no main (fed "
                        "from the 40 A Class J fuses in the MSB through ATS-E); Type 2 SPD per 700.8.",
                        "- FIP-1: NEMA 4X stainless, lockable main breaker (514.13), at the fuel island rack.",
                        "- Free spaces for growth: at least 25 % of the poles in use in each panel, as counted on "
                        "E-602."],
}, {
    "3.1 Installation": ["- Tops at 6 ft 6 in.; handles at or below 6 ft 7 in.",
                         "- Typed directories matching E-602, updated after each outage."],
    "3.2 Field quality control": ["Torque checks; insulation resistance of the bus; verify fuse classes and ratings "
                                  "in EP-1 against the coordination study."],
})

S("26 27 13", "Electricity Metering", {
    "1.1 Summary": ["Submeters on the EV charging panel EVP-1 and on the generator output, readable by the building "
                    "management system."],
    "1.2 References": ["- ANSI C12.20, accuracy class 0.5."],
}, {
    "2.1 Meters": ["- Three-phase kWh and kW demand meters with CTs, BACnet IP or Modbus TCP, local display.",
                   "- EVP-1 meter: 15-minute demand logging, to verify the EMS-1 limit."],
}, {
    "3.1 Installation": ["Mount near the metered equipment; empty conduit with pull string to the BMS panel. The "
                         "owner's BMS vendor provides the cable and the integration."],
    "3.2 Field quality control": ["Compare each meter with a calibrated clamp meter under load; record the result."],
})

S("26 28 16", "Enclosed Switches and Circuit Breakers", {
    "1.1 Summary": ["Safety switches, enclosed breakers, the generator output breakers and fuses."],
    "1.2 References": ["- UL 98, UL 489, UL 248-8 (Class J), UL 248-17 (Class CF)."],
}, {
    "2.1 Products": ["- Heavy-duty safety switches: NEMA 1 indoors, 3R outdoors, 4X stainless at the fuel island.",
                     "- Generator breakers: CB-GE 40 A and CB-GS 100 A electronic LSI, instantaneous off, settings "
                     "in 26 05 73.16.",
                     "- Fuses: Class J time-delay 40 A (ATS-E feeder); Class CF time-delay 20 A (EP-1).",
                     "- Contactor C-FI: 4-pole, electrically held, with the e-stop loop, in NEMA 4X."],
}, {
    "3.1 Installation": ["Disconnects within sight of each motor and appliance as on E-102 and E-604."],
})

S("26 43 13", "Surge Protection for Low-Voltage Electrical Power Circuits", {
    "1.1 Summary": ["Surge protective devices at the MSB and at the emergency panelboard (700.8)."],
    "1.2 References": ["- UL 1449.", f"- {REF_NEC}: Article 242 and 700.8."],
}, {
    "2.1 Products": ["- MSB: Type 1, 100 kA per phase, nominal discharge current 20 kA, integral to the switchboard.",
                     "- EP-1: Type 2, 50 kA per phase, nominal discharge current 20 kA.",
                     "- Short-circuit current rating at least the available fault current; status indication and "
                     "dry contact."],
}, {
    "3.1 Installation": ["Shortest possible leads, no sharp bends; connect the alarm contact to the BMS input "
                         "provided by the owner."],
})

# ---------------------------------------------------------------------------------------------------------------
# standby power
# ---------------------------------------------------------------------------------------------------------------
steps = [(n, d, f"{k:.1f}", f"{dp * 100:.1f} %") for n, d, k, dp in G["steps"]]
S("26 32 13.13", "Diesel-Engine-Driven Generator Sets", {
    "1.1 Summary": ["Generator GEN-1 with sub-base fuel tank for the emergency and optional standby loads."],
    "1.2 References": ["- NFPA 110: Level 1, Type 10, Class 48.", "- UL 2200, UL 142.",
                       f"- {REF_NEC}: Articles 445, 700 and 702.", "- 2025 Fire Code of New York State; 6 NYCRR Part 613."],
    "1.3 Submittals": ["Product data, the manufacturer's sizing run with the steps below, alternator reactances, "
                       "tank data, wiring diagrams, and the owner's DEC notification data (01 10 00.01)."],
}, {
    "2.1 Generator": [f"- {G['kw']} kW / {G['kva']:.0f} kVA standby at 0.8 power factor, 208Y/120 V, 3-phase, "
                      "4-wire, diesel.",
                      "- Voltage dip at most 15 % at each starting step:",
                      table(["Step", "Loads", "Starting kVA", "Design dip"], steps),
                      "- Sound-attenuated weather enclosure; battery charger; block heater; NFPA 110 remote "
                      "annunciator RA-1 in corridor 101, beside FACP-1 (E-605).",
                      "- Neutral **not** bonded to the frame: the generator is not a separately derived system "
                      "(3-pole transfer switches)."],
    "2.2 Fuel tank": [f"- {G['tank']} gallon nominal UL 142 double-wall sub-base tank, with leak detection, low-fuel "
                      "alarm and overfill protection.",
                      f"- Capacity at least 133 % of the fuel for 48 hours at full load (NFPA 110 5.5.3): "
                      f"{G['gph']} gal/h x 48 h x 1.33 = {G['need']:.0f} gal.",
                      f"- Breaker handles at or below 79 in. above grade: {G['breaker_in']} in. on the {G['pad_in']} in. pad "
                      "(240.24(A))."],
    "2.3 Output breakers": ["CB-GE 40 A and CB-GS 100 A per 26 28 16 and 26 05 73.16."],
}, {
    "3.1 Installation": ["Set on the Contract G pad with anchors and vibration isolation as the manufacturer "
                         "requires; ground rod at the pad bonding the enclosure only."],
    "3.2 Field quality control": ["NFPA 110 acceptance test: cold start and transfer within 10 s, the building-load "
                                  "test in the steps above, a 2-hour full-load run on a load bank, and alarm and "
                                  "shutdown tests. The manufacturer's technician performs start-up."],
    "3.3 Warranty": ["5 years, parts and labor."],
})

S("26 36 00", "Transfer Switches", {
    "1.1 Summary": ["Emergency transfer switch ATS-E (Article 700), optional standby transfer switch ATS-S "
                    "(Article 702), and the permanent connection for a temporary generator TGC-1 with manual transfer "
                    "switch MTS-1 (700.3(F))."],
    "1.2 References": ["- UL 1008.", "- NFPA 110.", f"- {REF_NEC}: Articles 700 and 702."],
    "1.3 Submittals": ["Product data, withstand and closing ratings with the upstream devices, wiring diagrams and "
                       "the time-delay settings."],
}, {
    "2.1 Transfer switches": [f"- ATS-E: 3-pole, solid neutral, 40 A minimum (a 100 A frame is acceptable), listed for "
                              f"emergency systems, rated to "
                              f"withstand {a(FC['ATS-E'])} with the 40 A Class J fuses.",
                              f"- ATS-S: 3-pole, solid neutral, 100 A, rated to withstand {a(FC['ATS-S'])} with the "
                              "MSB's 100 A breaker (specific-breaker rating), in-phase monitor for the motor loads.",
                              "- Both: microprocessor controls, engine-start contacts, test switch, exerciser, dry "
                              "contacts for normal, emergency and trouble to the fire alarm monitor modules."],
    "2.2 Temporary generator connection TGC-1": [
        "- NEMA 3R lockable cabinet outside room 102 (ES-101), in the feeder from CB-GE to ATS-E, with manual transfer "
        "switch MTS-1: 60 A, 3-pole, double-throw, solid neutral, UL 1008.",
        "- Five color-coded cam-type inlets (three phases, neutral, ground); 40 A Class J time-delay fuses in the "
        "temporary source's phases.",
        "- Auxiliary contact to RA-1: GEN-1 disconnected (E-605).",
        "- Two start terminals beside the inlets, wired to a second engine-start contact on ATS-E, so that a loss of power "
        "starts the temporary generator and ATS-E transfers within 10 s (700.12).",
        "- Sign: A-B-C rotation, 208Y/120 V, and 'Neutral bonded at the service: remove the neutral-to-ground bond of "
        "the portable generator'. Also: 'Connect the start terminals. A generator without automatic start must run "
        "the whole time GEN-1 is out of service'."],
}, {
    "3.1 Settings": ["- ATS-E transfers as soon as GEN-1 reaches voltage and frequency (within 10 s).",
                     "- ATS-S transfers 5 s after ATS-E, 15 s after the loss of power; the sequencer adds the exhaust "
                     "fans at 25 s and the unit heater blowers at 35 s (E-605).",
                     "- MTS-1 stays in the GEN-1 position, padlocked, except while a temporary generator is connected.",
                     "- Retransfer delay 30 min; engine cool-down 5 min."],
    "3.2 Field quality control": ["Transfer and retransfer tests on both sources; verify the priority of ATS-E "
                                  "(700.4(B)). Operate MTS-1, check that both positions cannot be closed at once, and "
                                  "verify phase rotation at the TGC-1 inlets and the signal at RA-1. Open the normal "
                                  "source and verify that the TGC-1 start terminals close."],
})

# ---------------------------------------------------------------------------------------------------------------
# lighting and devices
# ---------------------------------------------------------------------------------------------------------------
S("26 09 23", "Lighting Control Devices", {
    "1.1 Summary": ["Standalone occupancy sensors, the lot lighting relay panel LCP-1 with photocell and time clock, "
                    "and UL 924 emergency lighting relays."],
    "1.2 References": ["- UL 917, UL 924.", "- 2025 Energy Conservation Construction Code of New York State."],
}, {
    "2.1 Products": ["- Dual-technology ceiling and wall occupancy sensors as on E-101 (corridor, lockers, crew room and "
                     "offices). Electrical room 102, mechanical room 103 and radio and IT room 109 have toggle "
                     "switches (E-603).",
                     "- LCP-1: relays for the lot lighting and canopy lights, astronomical time clock, photocell, "
                     "manual override.",
                     "- UL 924 load control relays for luminaire types AE, CE and DE: full output on loss of normal "
                     "power, overriding the controls."],
}, {
    "3.1 Installation": ["Sensors placed for full coverage as on E-101; time-outs 15 minutes."],
    "3.2 Field quality control": ["Functional testing as the energy code requires; record the results."],
})

S("26 09 43.16", "Addressable-Luminaire Lighting Controls", {
    "1.1 Summary": ["Networked lighting controls with luminaire-level sensors in the garage, offices and crew room."],
    "1.2 References": ["- 2025 Energy Conservation Construction Code of New York State.", "- UL 916, UL 924."],
    "1.3 Submittals": ["Riser, zone map, sequence of operations and programming plan."],
}, {
    "2.1 System": ["- Luminaire-integrated occupancy and daylight sensors (types A, AE, B, D, DE), wireless or wired "
                   "network, gateway with scheduling, high-end trim and demand response.",
                   "- Wall stations as on E-101; BACnet IP interface for the owner's BMS."],
}, {
    "3.1 Sequence": ["- Bays: on to 100 % with occupancy, dim to 20 % after 15 minutes vacant, off after 30 minutes; "
                     "daylight dimming near the overhead doors.",
                     "- Offices and crew room: manual on, occupancy off, daylight dimming in the window zone.",
                     "- Emergency types AE, CE, DE go to full output on loss of normal power (UL 924 relay)."],
    "3.2 Field quality control": ["Manufacturer's representative programs and tests the system; functional tests "
                                  "with the commissioning authority (01 91 13)."],
})

S("26 27 26", "Wiring Devices", {
    "1.1 Summary": ["Receptacles, switches and cord reels."],
    "1.2 References": ["- UL 498, UL 943.", f"- {REF_NEC}: 210.8(B) and Articles 406, 511 and 630."],
}, {
    "2.1 Devices": ["- Specification grade, 20 A, 125 V receptacles; GFCI protection by breaker or device where "
                    "210.8(B) requires it, including every repair bay receptacle.",
                    "- Weather-resistant receptacles with in-use covers outdoors.",
                    "- Welding receptacle WR-1: NEMA 6-50R, 50 A, on a 2-pole 50 A GFCI breaker (210.8(B), Article 630), "
                    "as on E-102.",
                    "- Ceiling cord reels with GFCI receptacles in the bays."],
}, {
    "3.1 Installation": ["- Repair bay receptacles at 48 in. above the floor, above the classified zone (Table "
                         "511.3(C)).",
                         "- Label each receptacle with its panel and circuit."],
    "3.2 Field quality control": ["Test polarity, grounding and GFCI trip of every receptacle."],
})

lums = [(t, d["desc"], f"{d['lm']:,}" if d["lm"] else "-", d["w"], d["mount"])
        for t, d in JM.FIXTURE_TYPES.items() if t not in ("S1", "CL", "X", "EM", "XL")]
S("26 51 19", "LED Interior Lighting", {
    "1.1 Summary": ["Interior LED luminaires."],
    "1.2 References": ["- UL 1598, UL 8750; IES LM-79, LM-80, TM-21.", "- DesignLights Consortium qualified."],
    "1.3 Submittals": ["Product data, photometric files and, for any substitution, a point-by-point calculation "
                       "showing the maintained targets."],
}, {
    "2.1 Luminaires": [table(["Type", "Description", "Lumens", "Watts", "Mounting"], lums),
                       "- 0-10 V dimming; CRI 80 minimum; L70 of at least 60,000 hours.",
                       "- Garage luminaires IP65 for the repair environment."],
}, {
    "3.1 Installation": ["Pendant-mount type A at 18 ft clear of the lifts and door tracks; verify clearances in "
                         "the field."],
    "3.2 Field quality control": ["Measure illuminance at ten points in a bay at night after burn-in; report "
                                  "against the 50 fc maintained target with the 0.81 light loss factor."],
    "3.3 Warranty": ["10 years for the luminaires and drivers."],
})

S("26 52 13", "Emergency and Exit Lighting", {
    "1.1 Summary": ["Exit signs, emergency units and the egress luminaires on the emergency panel EP-1."],
    "1.2 References": ["- UL 924.", "- 2025 Building Code of New York State 1008.3, 1013.", f"- {REF_NEC}: Article 700."],
}, {
    "2.1 Products": ["- Type X: LED exit sign, red letters, on EP-1, no battery.",
                     "- Type EM: LED emergency unit with a 90-minute battery and self-test, at the service "
                     "disconnect (backup lighting in room 102).",
                     "- Type XL: LED exterior egress light at each exit discharge, on EP-1."],
}, {
    "3.1 Installation": ["Egress luminaires AE, CE and DE through UL 924 relays per 26 09 23."],
    "3.2 Field quality control": ["Measure egress illumination on emergency power: 1 fc average and 0.1 fc minimum "
                                  "along the path, 40:1 maximum-to-minimum (design: 22 fc average)."],
})

S("26 56 13", "Lighting Poles and Standards", {
    "1.1 Summary": ["Alternate E-2 only: six new lot poles and bases in place of the existing poles."],
    "1.2 References": ["- AASHTO LTS (structural supports for luminaires).",
                       "- 2025 Building Code of New York State (design wind speed for the site)."],
    "1.3 Submittals": ["Pole and base calculations stamped by a professional engineer licensed in New York."],
}, {
    "2.1 Poles": ["25 ft round tapered aluminum, handhole with cover and grounding lug, anchor-base with bolt covers."],
    "2.2 Bases": ["Drilled cast-in-place concrete, 24 in. diameter, depth by the pole manufacturer's calculation, "
                  "3 ft exposed in the lot (E-501)."],
}, {
    "3.1 Installation": ["Remove the existing poles and bases; set and plumb the new poles; ground each to a rod at "
                         "the base."],
})

S("26 56 19", "LED Exterior Lighting", {
    "1.1 Summary": ["Lot lighting heads and fuel island canopy lights."],
    "1.2 References": ["- UL 1598; IES LM-79, TM-15 (BUG rating).",
                       "- 2025 Energy Conservation Construction Code of New York State (exterior lighting "
                       "controls)."],
}, {
    "2.1 Luminaires": [f"- Type S1: {JM.FIXTURE_TYPES['S1']['desc']}, {JM.FIXTURE_TYPES['S1']['w']} W, full "
                       "cutoff (zero uplight).",
                       f"- Type CL: {JM.FIXTURE_TYPES['CL']['desc']}, {JM.FIXTURE_TYPES['CL']['w']} W."],
}, {
    "3.1 Installation": ["Fit S1 to the existing pole tenons (base bid) or the new poles (Alternate E-2); controls "
                         "through LCP-1."],
    "3.2 Field quality control": ["Aim and verify the lot at night; confirm the photocell and time clock schedule."],
})

S("26 27 43", "Electric-Vehicle Service Equipment, AC Level 1 and Level 2", {
    "1.1 Summary": ["Dual-port Level 2 pedestals and the energy management system EMS-1."],
    "1.2 References": ["- UL 2594, UL 2231.", f"- {REF_NEC}: Articles 625 and 750.",
                       "- Executive Order 22 (state fleet targets)."],
    "1.3 Submittals": ["Product data, the listing that covers the load-management function, network data and "
                       "the base template."],
}, {
    "2.1 Pedestals": ["- Dual-port, 2 x 32 A continuous at 208 V, single-phase per port, SAE J1772 connectors, cable "
                      "management, ADA reach 48 in. or less.",
                      "- Networked (OCPP 1.6J or later), per-port metering, user authorization.",
                      "- Base bid: EVC-1 to EVC-4 (8 ports). Alternate E-1: EVC-5 to EVC-8."],
    "2.2 Energy management system EMS-1": [f"- Listed load management that limits the total EV load on EVP-1 to "
                                           f"{JM.EMS_AMPS:.0f} A per phase (625.42(A), 750.30); setpoint adjustable "
                                           "only by the owner.",
                                           "- Schedules charging after 7 p.m.; reports to the owner's network."],
}, {
    "3.1 Installation": ["Bases per E-501 and the manufacturer's template; bollards by Contract G where shown."],
    "3.2 Field quality control": [f"With all base-bid ports charging, confirm EVP-1 stays at or below "
                                  f"{JM.EMS_AMPS:.0f} A per phase on the EVP-1 meter (26 27 13)."],
    "3.3 Warranty": ["3 years, parts and labor."],
})

fa = jl_plans.FA
S("28 31 01.0", "Protected Premises Fire Alarm System", {
    "1.1 Summary": ["New addressable fire alarm system replacing the conventional two-zone panel."],
    "1.2 References": ["- NFPA 72.", f"- {REF_NEC}: Article 760.", "- 2025 Building and Fire Codes of New York State.",
                       "- ICC A117.1 (visible notification)."],
    "1.3 Submittals": ["Shop drawings signed by a NICET Level III technician: device layout, riser, battery and "
                       "voltage drop calculations, sequence of operations."],
}, {
    "2.1 System": ["- Addressable FACP-1 in corridor 101 (FA-101) on EP-1, with a digital communicator to the owner's central "
                   "station; batteries for 24 hours standby plus 5 minutes in alarm.",
                   f"- Devices as on FA-101: {len(fa['pulls'])} manual stations, {len(fa['heat'])} heat detectors "
                   f"in the garage, {len(fa['smoke'])} smoke detectors, {len(fa['hs'])} horn-strobes, "
                   f"{len(fa['st'])} strobes, a duct detector at RTU-1, {len(fa['mm'])} monitor modules and "
                   f"{len(fa['cm'])} control module.",
                   "- Monitor modules supervise GEN-1 running and trouble and both transfer switches on emergency."],
}, {
    "3.1 Sequence": ["- Alarm: notification throughout, RTU-1 shutdown, signal to the central station.",
                     "- Supervisory: generator running, generator trouble, ATS-E or ATS-S on emergency."],
    "3.2 Field quality control": ["NFPA 72 acceptance test of every device and the sequence; record of completion "
                                  "to the owner. Keep the old system working until the new one is accepted (phase "
                                  "3)."],
})


# ---------------------------------------------------------------------------------------------------------------
def render(num, title, p1, p2, p3):
    out = [f"# {num} {title}", "",
           f"**{P['name']}, {P['facility']} (fictional).** Project {P['number']}, Contract E (Electrical). Issued for "
           f"bid {JM.STAGE_DATE['100']}" + (f"; revised by Addendum No. 1, {JM.STAGE_DATE[JM.ADDENDUM]}." if num in REVISED else "."),
           "", NOTICE, ""]
    if num in REVISED:
        out += [f"**Changed by Addendum No. 1:** {REVISED[num]}.", ""]
    for part, arts in (("Part 1 General", p1), ("Part 2 Products", p2), ("Part 3 Execution", p3)):
        out += [f"## {part}", ""]
        for h, paras in arts.items():
            out += [f"### {h}", ""]
            for x in paras:
                if x.startswith("|") and out[-1] != "":
                    out.append("")
                out.append(x)
                if not x.startswith("- "):
                    out.append("")
            if paras and paras[-1].startswith("- "):
                out.append("")
    out += ["End of section.", ""]
    return "\n".join(out)


def fname(num):
    return num.replace(" ", "-") + ".md"


def outline60():
    M60 = JM.model("60")
    g = M60["gen"]
    rows = [
        ("01 10 00.01", "Two prime contracts; occupied facility; Saturday outages of 4 hours; switchboard replaced in "
                        "phase 2"),
        ("01 21 00", "Allowances: none yet (National Grid figure requested)"),
        ("01 23 00", "Alternate E-1 (four pedestals), Alternate E-2 (new lot poles)"),
        ("01 33 00", "Standard submittal procedures; long-lead equipment first"),
        ("01 51 16", "Temporary generator: not needed (single cutover outage)"),
        ("01 73 29.01", "Removals; lamp recycling and PCB ballast disposal"),
        ("01 77 16", "Closeout documents and training"),
        ("01 91 13", "Commissioning of generator, transfer switches, lighting controls, EMS and fire alarm"),
        ("26 05 19", "Copper THHN/THWN-2, #12 minimum"),
        ("26 05 23", "Control cables in raceway; empty conduit for BMS and EMS"),
        ("26 05 26", "Electrode system, water-meter jumper; generator grounding per E-501 detail 1"),
        ("26 05 29", "Strut supports; stainless at the fuel island"),
        ("26 05 33", "EMT indoors, RMC in bays and at the fuel island, sealing fittings"),
        ("26 05 43", "PVC Schedule 40 at 30 in. cover; concrete-encased service duct bank; handholes"),
        ("26 05 53", "Nameplates, labels, directories"),
        ("26 05 73.13", "Contractor's short-circuit study"),
        ("26 05 73.16", "Contractor's coordination study (requirements to follow at 90 %)"),
        ("26 05 73.19", "Contractor's arc-flash study and labels"),
        ("26 24 13", "800 A switchboard, 42 kA, LSI main, metering compartment"),
        ("26 24 16", "Panelboards LP-1, PP-1, SP-1, EVP-1, FIP-1; EP-1 with a 60 A main breaker"),
        ("26 27 13", "Submeters on EVP-1 and the generator output"),
        ("26 28 16", "Safety switches; generator breakers CB-GE 100 A and CB-GS 250 A thermal-magnetic"),
        ("26 43 13", "SPD at the MSB and EP-1"),
        ("26 32 13.13", f"{g['kw']} kW diesel generator, {g['tank']} gal sub-base tank ({g['hours']:.0f} h), "
                        "Level 1, Type 10"),
        ("26 36 00", "ATS-E and ATS-S, 3-pole"),
        ("26 09 23", "Standalone sensors, LCP-1, UL 924 relays"),
        ("26 09 43.16", "Networked luminaire-level controls"),
        ("26 27 26", "Receptacles, GFCI in bays, welding receptacle"),
        ("26 51 19", "LED interior luminaires types A, AE, B, C, CE, D, DE"),
        ("26 52 13", "Exit signs and emergency units on EP-1"),
        ("26 56 13", "Lot poles (Alternate E-2)"),
        ("26 56 19", "LED retrofit heads S1; canopy lights CL"),
        ("26 27 43", "Dual-port Level 2 pedestals; EMS-1 at 125 A"),
        ("28 31 01.0", "Addressable fire alarm with generator and transfer switch supervision"),
    ]
    write("specs/outline-60pct.md", "\n".join([
        "# Outline specifications, 60 % design development", "",
        f"**{P['name']}, {P['facility']} (fictional).** Project {P['number']}, Contract E. 60 % submission, "
        f"{JM.STAGE_DATE['60']}.", "", NOTICE, "",
        "One line per section for the 34 Contract E sections, numbered as in OGS MF24. The full sections follow at "
        "90 %. The outline records the 60 % design as reviewed, including the choices the review changed (the EP-1 "
        "main breaker, the thermal-magnetic generator breakers, the 100 kW generator, the single cutover outage).", "",
        table(["Section", "Outline"], rows), ""]))


def main():
    rows = []
    for num, title, p1, p2, p3 in SECTIONS:
        write(f"specs/{fname(num)}", render(num, title, p1, p2, p3))
        rows.append((num, f"[{title}]({fname(num)})", "Addendum No. 1" if num in REVISED else ""))
    outline60()
    groups = [("Division 01", "01"), ("Basic electrical, studies, distribution, standby power, lighting, devices "
                                       "and EV charging", "26"), ("Fire alarm", "28")]
    out = ["# Contract E project manual: specification sections", "", NOTICE, "",
           f"{len(SECTIONS)} sections for the Contract E project manual, numbered and titled as in the NYS OGS Master "
           "Specifications 2024 (MF24), written for this project in three-part format and issued with the 100 % bid "
           "set. Ratings, settings and sizes come from the same design model as the drawings and studies. "
           f"[Addendum No. 1](../milestones/A1/addendum-01.md) changed {len(REVISED)} sections; they are shown here as "
           "changed and marked in the lists. The [60 % outline](outline-60pct.md) records the earlier version.", ""]
    for g, pre in groups:
        out += [f"## {g}", "", table(["Section", "Title", "Changed by"], [r for r in rows if r[0].startswith(pre)]), ""]
    out.append(f"Written to {BRIEF_REV}.")
    write("specs/README.md", "\n".join(out) + "\n")
    print(len(SECTIONS), "sections")


if __name__ == "__main__":
    main()
