"""Milestone documents: 30 % survey report and utility service request, the 60 % review log, construction-phase
documents, transmittals, Addendum No. 1, the job-level README and the resume entry.

usage: python jl_admin.py      (run jl_docs.py and jl_estimate.py first; transmittals link to their outputs)
"""
import jl_cad  # noqa: F401
import jl_model as JM
import jl_plans
import jl_diagrams
from jl_docs import ROOT, NOTICE, BRIEF_REV, head, table, money, write, kA, STAGE_LABEL
import jl_estimate as JE

P = JM.PROJECT
M60, M90, MA = JM.model("60"), JM.model("90"), JM.model(JM.ADDENDUM)
F90 = M90["fault300"]["points"]
G60, G90, GA = M60["gen"], M90["gen"], MA["gen"]
BID_TRENCH = 38.00          # low bidder's unit price per LF (fictional)


# ---------------------------------------------------------------------------------------------------------------
# 30 % survey report
# ---------------------------------------------------------------------------------------------------------------
def survey_report():
    ls = JM.model("30")["load"]
    # ED-601 was issued with the exit signs called incandescent; the survey table has them as compact fluorescent
    rows = [(n, d.replace("Incandescent", "Compact fluorescent"), c, w) for n, d, c, w in jl_diagrams.SURVEY]
    lights = [(t, d, f"{w} W", n, r or "throughout") for t, d, w, n, r in JM.D.EXISTING_LIGHTS]
    conflicts = [
        ("C-1", "Outages only on Saturdays, 6 a.m. to 2 p.m., at most 4 hours",
         "Replacing the switchboard and moving the service to a new lateral cannot be done in one 4-hour window, "
         "and National Grid has to de-energize T-1 for the service transfer.",
         "Split the cutover into four Saturday outages (O-1 to O-4, E-104) with a temporary back-feed from the new "
         "MSB to the old switchboard and a rented 25 kW generator for the radio and IT room and the fuel island. "
         "Ask National Grid to schedule O-1 on a Saturday; the owner may have to pay the utility's premium time.",
         "Accept the four-outage plan and the possible utility premium time."),
        ("C-2", "25 % spare in the switchboard, plus the 60 kW heat-pump reserve",
         f"The load study gives {ls['amps']:.0f} A, {ls['with_spare']:.0f} A with the spare, so the service is "
         f"{ls['rating']} A. An {ls['rating']} A service needs about 290 kVA; the existing utility transformer is "
         "225 kVA.",
         "Send National Grid the service request (attached) and ask whether T-1 stays or is replaced, and what the "
         "upgrade costs. Rate equipment for a 300 kVA transformer meanwhile.",
         "Accept that utility charges are unknown until National Grid answers; carry them as an allowance."),
        ("C-3", "Submeters readable by the building management system",
         "Telecom and BMS cabling are out of scope, so Contract E cannot connect the meters to the BMS.",
         "Contract E furnishes BACnet or Modbus meters and empty conduit to the BMS panel; the owner's BMS vendor "
         "provides the cable and the integration.",
         "Confirm the BMS vendor and protocol."),
        ("C-4", "Standby power list versus the fleet charging goal",
         "EV charging is not on the standby list. As the fleet moves to electric vehicles under Executive Order 22, "
         "a long outage would leave the vehicles without charge while the fuel island stays on standby.",
         "Keep EV charging off standby for now: four ports alone add about 27 kW of continuous load, which would "
         "take a larger generator and tank. If the owner wants it later, a separate generator and transfer switch "
         "for EVP-1 can be added without touching the emergency system.",
         "Confirm that EV charging stays off standby."),
        ("C-5", "PCB ballasts handled separately",
         "With two prime contracts (State Finance Law 135) there is no separate abatement contract.",
         "Handle PCB ballasts under Contract E with a licensed transporter and disposal facility, priced by a unit "
         "price per ballast, with the manifests going to the owner.",
         "Confirm that PCB ballast disposal stays in Contract E."),
    ]
    text = [head("Existing conditions survey report", "30",
                 "Part of the 30 % schematic submission: findings, the code-issue list and conflicts in the owner's "
                 "requirements."),
            "## Summary", "",
            "The building is a single-story vehicle maintenance facility near Albany with a 4-bay repair garage "
            "(7,200 sq ft), an office and crew wing (2,400 sq ft), a two-dispenser fuel island 60 ft east of the "
            "garage and a 40-space lot. National Grid serves it from a utility-owned 225 kVA pad-mount transformer "
            "through a 1978, 400 A, 208Y/120 V fusible switchboard and five panels. The survey found thirteen "
            "conditions the new work must correct; they are tagged S-1 to S-13 on the existing one-line (ED-601) "
            "and the demolition plan (ED-101).",
            "",
            "## Existing systems", "",
            table(["System", "As found"], [
                ("Service", "National Grid T-1, 225 kVA pad-mount (impedance to be confirmed); service lateral "
                            "assumed 2 sets of 4 x 250 kcmil Cu"),
                ("Switchboard", "1978, 400 A, 208Y/120 V, 3-phase 4-wire, fusible switches; no available fault "
                                "current marking; storage crates in the working space"),
                ("Panels", "LP-1 garage lighting 100 A; LP-2 office lighting and receptacles 100 A (Federal Pacific "
                           "Stab-Lok); PP-1 garage power 225 A (Federal Pacific Stab-Lok); PP-2 fuel island and lot "
                           "lighting 100 A; MP-1 RTU-1 and water heater 100 A"),
                ("Garage power", "Receptacles at 18 in. above the floor; exhaust fans on manual switches"),
                ("Lighting", "See the table below; some magnetic ballasts unlabeled (possible PCBs)"),
                ("Egress", "Compact fluorescent exit signs; no emergency lighting on the garage egress path or in the "
                           "electrical room"),
                ("Fire alarm", "1990s conventional two-zone panel, horns only"),
                ("Fuel island", "Dispensers fed from PP-2; the only emergency shutoff is a pushbutton inside room 108, "
                                "97 ft from D-1 and 101 ft from D-2, out of reach when the building is locked"),
                ("Grounding", "No bonding jumper around the water meter; grounding electrode conductor corroded "
                              "where it leaves the slab"),
                ("Lot lighting", "Six 25 ft poles with one 400 W metal-halide head each, photocell and time clock "
                                 "from PP-2"),
            ]),
            "",
            table(["Type", "Existing luminaire", "Input", "Count", "Rooms"], lights, ["l", "l", "r", "r", "l"]),
            "",
            "The table groups the fluorescent units by size. Six of the fourteen E2 troffers and all five E4 strips are "
            "T12 units on magnetic ballasts without a 'No PCBs' label, 17 ballasts in all; ED-101 tags them E2M and E4M "
            "and lists them at 120 W and 86 W.",
            "",
            "## Code-issue list", "",
            "Each item the new work must correct, the code behind it and where the design corrects it.",
            "",
            table(["Tag", "Condition", "Code basis", "Corrected on"], rows),
            "",
            "## Load data", "",
            f"National Grid supplied 12 months of 15-minute interval data. The peak was {JM.PEAK_KW:.0f} kW in "
            "January; at an assumed 0.90 power factor that is 69 kVA, about 191 A at 208 V, or 48 % of the existing "
            "400 A switchboard. Under 220.87 the existing load counts at 125 % of the peak in the new load study. "
            "Panel-by-panel readings were not taken; ask the owner for an outage-free afternoon to clamp each "
            "feeder before the 60 % submission.",
            "",
            "## Conflicts in the owner's requirements", "",
            "The brief asks that conflicts between the owner's requirements be raised at 30 %. Each needs an owner "
            "decision before the 60 % submission.",
            "",
            table(["#", "Requirement", "Conflict", "Recommendation", "Decision needed"], conflicts),
            "",
            "## Other findings for the design", "",
            "- One generator may carry both the emergency (Article 700) and optional standby (Article 702) loads if it "
            "has the capacity or sheds load in priority order (700.4(B)). ATS-E transfers first; the sequencer "
            "brings the standby loads on after it.",
            "- The fuel island needs emergency shutoffs outdoors, between 20 and 100 ft from the dispensers, "
            "interconnected and with a manual reset (514.11(A), FCNYS 2303.2). The design opens every conductor to "
            "the island, neutral included, through one 4-pole contactor.",
            "- Garage ventilation is not interlocked, so the receptacles must be above the classified zone (18 in.) "
            "or suitable for it; moving them to 48 in. is simpler (Table 511.3(C)).",
            "- Door 102 swings in, across the switchboard's working space. The new 800 A equipment needs an "
            "outward-swinging door with panic hardware (110.26(C)(3)); Contract G rehangs it.",
            "",
            "## Attachments", "",
            "- Existing one-line diagram, ED-601, and demolition plan, ED-101 (30 % set, "
            "[milestones/30](./)).",
            "- [National Grid service request](national-grid-service-request.md).",
            "- [Preliminary load study](../../calcs/30pct-study-package.md).",
            "- [30 % estimate](../../bid/estimate-30pct.md).", ""]
    write("milestones/30/survey-report.md", "\n".join(text))


def service_request():
    ls = JM.model("30")["load"]
    std_rows, std_va, std_a = JM.model("30")["std"]
    sm90 = JE.summary("90", JE.price(JE.takeoff("90")))
    text = [head("National Grid service request", "30",
                 "Request for a new 800 A service, with the utility's answer appended at 90 % (fictional)."),
            "**To:** National Grid, New Business and Service Upgrades, Eastern New York (fictional contact)  ",
            f"**From:** K. Fahrier, design engineer, for the owner's project {P['number']}  ",
            f"**Date:** {JM.STAGE_DATE['30']}  ",
            f"**Re:** Service upgrade, {P['facility']} (fictional), near Albany, NY",
            "",
            "## Request", "",
            "We ask National Grid to upgrade the electric service to this facility for a renovation that adds fleet "
            "electric-vehicle charging, a standby generator and capacity for a future heat-pump conversion. The work "
            "will follow National Grid's Specifications for Electrical Installations (ESB 750).",
            "",
            table(["Item", "Existing", "Requested"], [
                ("Service", "400 A, 208Y/120 V, 3-phase, 4-wire", "800 A, 208Y/120 V, 3-phase, 4-wire"),
                ("Transformer", "Utility-owned 225 kVA pad-mount (T-1)", "Confirm whether T-1 can stay or must be "
                                                                         "replaced"),
                ("Service lateral", "2 sets 4 x 250 kcmil Cu (assumed)", "3 sets 4 x 300 kcmil Cu in 4 x 4 in. PVC "
                                                                         "(one spare), about 35 ft"),
                ("Metering", "Self-contained (assumed)", "Transformer-rated (CT) metering in the new MSB's utility "
                                                        "compartment, to National Grid's requirements"),
                ("Requested in service", "", "Before outage O-1 in phase 1 (fall 2027)"),
            ]),
            "",
            "## Load information", "",
            table(["Item", "Value"], [
                ("12-month peak from interval data", f"{JM.PEAK_KW:.0f} kW (January)"),
                ("Calculated load, 220.87 method", f"{ls['kva']:.1f} kVA, {ls['amps']:.0f} A"),
                ("Standard-method check", f"{std_va / 1000:.1f} kVA, {std_a:.0f} A"),
                ("New EV charging", f"{JM.EV_PORTS} Level 2 ports at full build-out, limited by a listed energy "
                                    f"management system to {JM.EMS_AMPS:.0f} A per phase ({JM.EMS_VA / 1000:.0f} kVA)"),
                ("Largest motors", "10 hp air compressor AC-1 (208 V, 3-phase); rooftop unit RTU-1, 38 A minimum circuit ampacity"),
                ("Future", "60 kW heat pump (reserve only)"),
                ("Standby generator", "Diesel, open-transition transfer switches; never parallels with the utility"),
                ("Power factor", "About 0.90"),
            ]),
            "",
            "## Information we need from National Grid", "",
            "1. Whether the existing 225 kVA transformer stays, and if it is replaced, its kVA, impedance and X/R "
            "ratio, for the short-circuit study and the 110.24 marking.",
            "2. The time-current curve of the transformer's primary fuse, for the arc-flash study at the line side "
            "of the main breaker.",
            "3. A preliminary figure for National Grid's charges, so the owner can carry it as an allowance in the "
            "bid.",
            "4. Metering requirements for an 800 A service and the CT cabinet arrangement.",
            "5. Lead time, and whether the service transfer can be done on a Saturday between 6 a.m. and 2 p.m.",
            "",
            "## Attachments", "",
            "- Site plan with the transformer, service route and generator pad (ES-101, 30 % set).",
            "- One-line concepts (E-601, 30 % set) and the preliminary load study.",
            "",
            "---",
            "",
            "## National Grid's answer (fictional, received after the 60 % review)", "",
            "This reply is invented for the exercise; it answers review comment 12.",
            "",
            table(["Item", "Answer"], [
                ("Transformer", "T-1 (225 kVA, 2.5 % impedance) stays. National Grid sizes it on expected demand, "
                                "not on the 800 A rating, and may change it to 300 kVA on the same pad if metered "
                                "demand grows. Rate the equipment for a 300 kVA unit."),
                ("Short-circuit data", "Use the nameplate impedance with an infinite primary"),
                ("Primary fuse curve", "To follow with the work order; until then the study caps arc duration at 2 s"),
                ("Preliminary charges", f"{money(JE.NG_ALLOWANCE)}: CT metering, new secondary terminations at "
                                        "T-1, the work order, and a contingency for a transformer change"),
                ("Scheduling", "Saturday work is available with four weeks' notice; the premium time is in the figure above"),
            ]),
            "",
            f"The owner carries {money(sm90['ng'])} as the National Grid allowance on the Contract E bid form "
            "(01 21 00). The equipment ratings already assume a 300 kVA transformer, so no design change follows.",
            ""]
    write("milestones/30/national-grid-service-request.md", "\n".join(text))


# ---------------------------------------------------------------------------------------------------------------
# 60 % review log
# ---------------------------------------------------------------------------------------------------------------
def review_log():
    a60, a90 = M60["selectivity"], M90["selectivity"]
    gen_steps = "; ".join(f"step {n}, {k:.1f} kVA and {d * 100:.1f} %" for n, _, k, d in G90["steps"])
    worst = max(G90["steps"], key=lambda s: s[3])
    L60, L90 = JM.lighting("60"), JM.lighting("90")
    f60, f90 = M60["feeders"]["FIP-1"], M90["feeders"]["FIP-1"]
    e60, e90 = JM.estop_xy("60"), JM.estop_xy("90")
    faces = [(x - 1.25, y) for x, y in JM.FUEL["disp"].values()]     # west face of each dispenser, as on ES-101
    d60, d90 = (min(JM.dist2(e, v) for v in faces) for e in (e60, e90))
    d2 = [JM.dist2(JM.FUEL["ess2"], v) for v in faces]
    afc = ", ".join(f"{b} {kA(F90[b]['total'])}" for b in ("MSB", "LP-1", "PP-1", "EVP-1", "ATS-S", "SP-1",
                                                             "ATS-E", "EP-1", "RTU-1", "FIP-1"))
    rows = [
        (1, "E-601", "No available fault current is shown. Add the values from the short-circuit study at each "
                     "bus, confirm every device's interrupting rating, and note the 110.24 marking at the service.",
         f"Added the available fault current at each bus for the 225 and 300 kVA transformer cases; equipment is "
         f"rated for the higher one ({afc}). Every rating clears the 300 kVA case by at least 10 %: MSB 42 kA fully "
         "rated, panels 22 kA (EVP-1 42 kA), transfer switches 22 kA withstand, EP-1 on 200 kA Class CF fuses, "
         "RTU-1 5 kA SCCR against 4.1 kA. Note 3 on E-601 requires the 110.24 marking with the date.",
         "E-601, E-602", "RC-1"),
        (2, "Device selection", "The breakers shown for the generator and the emergency panel main can't be "
                                "selectively coordinated (700.32). Change the devices now and prove coordination in "
                                "the 90 % study.",
         "Agreed: at 60 % every pair overlapped (for example the 60 A EP-1 main and the 100 A generator breaker "
         f"above about {a60[4]['at']:.0f} A on generator power). Changed to: ATS-E fed by 40 A Class J time-delay "
         "fuses in a 60 A fused switch; EP-1 a fusible panelboard with 20 A Class CF branch fuses and no main; "
         "CB-GE a 40 A electronic LSI breaker with the instantaneous trip off and a 0.3 s short-time delay. The 90 % "
         "study shows all three pairs selective: the fuses by the manufacturer's 2:1 ratio, the Class J fuses under "
         f"the MSB main up to the {kA(a90[1]['i_max'])} available there, and the Class CF fuses under CB-GE up to the "
         f"generator's {kA(a90[2]['i_max'])} "
         "(time-current curves in the 90 % study package).",
         "E-601, E-602, 26 24 13, 26 24 16, 26 28 16, 26 32 13.13", "RC-2"),
        (3, "Generator sizing", "The calculation starts every load at once. Show the starting steps and the voltage "
                                "dip at the largest motor step.",
         f"Re-sized in five steps, giving the starting kVA and voltage dip at each ({gen_steps}). The worst dip is {worst[3] * 100:.1f} % at step {worst[0]}, "
         f"under the 15 % limit. The generator drops from {G60['kw']} kW to {G90['kw']} kW, with the running load "
         f"at {G90['load_pct']:.0f} % of rating. A load sequencer on E-605 sets the steps.",
         "E-604, E-605, E-601, E-501", "RC-3"),
        (4, "E-401", "A unit heater hangs inside the switchboard's working space below 6.5 ft, and the room door "
                     "swings across that space. Move both and dimension the 110.26(A) depth, width and height.",
         "EUH-1 moved out of the working spaces to the clear zone between them, bottom 7 ft 6 in. above the "
         "floor. Door 102 now opens outward with panic hardware, as 110.26(C)(3) requires for "
         "800 A equipment (rehung by Contract G). E-401 dimensions each working space: 3 ft deep (120 V to "
         "ground), the equipment width or 30 in., and 6.5 ft or the equipment height, in plan and elevation.",
         "E-401, E-102, E-002", "RC-4"),
        (5, "E-402", "Two bay receptacles are still 18 in. above the floor, inside the area Article 511 classifies "
                     "unless the ventilation meets 511.3. Raise them or document the ventilation, and confirm GFCI "
                     "protection (210.8(B)).",
         "Raised both to 48 in. like the rest, above the classified zone, so the design does not rely on the "
         "ventilation. All bay receptacles are on GFCI breakers (210.8(B)).",
         "E-402, E-102", "RC-5"),
        (6, "E-604", "The fuel island feeder was upsized for voltage drop, but its equipment grounding conductor "
                     "wasn't. Increase it in proportion (250.122(B)).",
         f"The phase conductors went from #{f90['base']} to #{f90['wire']} for voltage drop; the EGC rises in the "
         f"same proportion, from #{f60['egc']} to #{f90['egc']} (area ratio 16,510 / 10,380 cmil). The feeder's "
         f"voltage drop is now {f90['vd']:.2f} %.",
         "E-604, E-601, E-602", "RC-6"),
        (7, "E-601 and E-103", "The one-line shows 3-pole transfer switches, but the generator detail bonds neutral "
                               "to ground at the generator. Choose 3-pole or 4-pole and make the one-line, grounding "
                               "plan and specifications agree (250.30).",
         "Kept 3-pole switches (Concept A). The neutral is solid from the service to GEN-1, so the generator is "
         "not a separately derived system: removed the neutral-to-ground bond and the grounding electrode "
         "conductor at GEN-1 (E-501 detail 1, E-103). The only bond is at the service. 26 36 00 and 26 32 13.13 "
         "now say the same.",
         "E-601, E-103, E-501, 26 32 13.13, 26 36 00", "RC-7"),
        (8, "E-603", "Office lighting exceeds the energy code's lighting power allowance. Reduce wattage or fixture "
                     "count and update the compliance calculation.",
         f"Re-laid the offices and crew room with fewer type B troffers (16 to 12). The building total falls from "
         f"{L60['total_w']:,.0f} W to {L90['total_w']:,.0f} W against {L90['total_allow']:,.0f} W allowed, and the "
         "offices average about 29 fc, just under the 30 fc target.",
         "E-101, E-603", "RC-8"),
        (9, "ES-101", "The fuel island emergency shutoff is 15 ft from the nearest dispenser. Move it to between 20 "
                      "and 100 ft (514.11) and dimension it.",
         f"ESS-1 moved to {d90:.0f} ft from the face of the nearest dispenser (was {d60:.0f} ft) and dimensioned; ESS-2, on "
         f"the east wall beside the main entry, is {min(d2):.0f} ft from D-1 and {max(d2):.0f} ft from D-2, also inside the "
         "100 ft limit. Both remove power from all dispenser and pump conductors "
         "through contactor C-FI.",
         "ES-101, E-502", "RC-9"),
        (10, "E-104", "Phase 2 replaces the switchboard in one 4-hour Saturday window, which isn't realistic. Split "
                      "the cutover and show a temporary generator for the radio and IT room and the fuel island.",
         "Split into four Saturday outages, each 4 hours or less: "
         + "; ".join(f"{o[0]} {o[1].lower()} ({o[5]:.1f} h)" for o in jl_plans.OUTAGES)
         + ". A rented 25 kW generator (TG-1) carries the radio and IT room and the fuel island during O-1. The "
           "method of procedure is in construction/.",
         "E-104, E-002, 01 10 00.01, 01 51 16", "RC-10"),
        (11, "E-501", "The sub-base tank holds about 24 hours at full load. Resize it for 48 hours, show the effect "
                      "on pad height, and check whether the new tank changes the facility's petroleum bulk storage "
                      "registration with DEC.",
         f"With the smaller generator, 48 hours takes {G90['hours_target']} h x {G90['gph']} gal/h / 0.95 = "
         f"{G90['hours_target'] * G90['gph'] / 0.95:.0f} gal; the {G90['tank']} gal nominal tank gives "
         f"{G90['hours']:.0f} h (Class 48). The tank is {G90['tank_ht_in']} in. tall on the smaller footprint, so the "
         f"breaker handle is at {G90['breaker_in']} in. above grade (79 in. maximum, 240.24(A)) and the enclosure "
         f"top at {G90['top_in']} in. "
         "DEC: the facility is already a registered petroleum bulk storage facility, so the owner must notify DEC at "
         "least 30 days before installing the tank and obtain a revised registration before it first receives fuel "
         f"(6 NYCRR 613-1.9). Addendum No. 1 later raised the tank to {GA['tank']} gal: NFPA 110 5.5.3 asks for 133 % of the "
         "fuel for the class.",
         "E-501, E-604, 01 10 00.01", "RC-11"),
        (12, "Estimate", "There's no figure for National Grid's service charges. Get a preliminary number from the "
                         "utility and carry it as an allowance in the bid form.",
         f"National Grid's preliminary figure (fictional) is {money(JE.NG_ALLOWANCE)}; it is carried as a fixed "
         "allowance on the bid form and in 01 21 00, and in the 90 % and 100 % estimates.",
         "Bid form, 01 21 00, estimates", "RC-12 (no drawing)"),
    ]
    out = [head("Mock 60 % design review: comment and response log", "90",
                "Twelve comments from the mock 60 % review, each answered at 90 % and clouded on the 90 % set with "
                "the tag in the last column. All were closed at 100 %."),
           table(["#", "Sheet or topic", "Comment (60 %)", "Response (90 %)", "Revised", "Cloud"],
                 [(n, s, c, r, rv, t) for n, s, c, r, rv, t in rows]),
           "",
           "**Status.** Every comment was closed at the 100 % submission; the 100 % sheets are revision 0 without "
           "clouds. Comments 2, 3 and 11 changed the design the most: fused emergency distribution, a 40 kW "
           "generator in place of 100 kW, and the same 175 gal tank now holding 48 hours (260 gal since Addendum No. 1).",
           ""]
    write("reviews/60pct-review-log.md", "\n".join(out))


# ---------------------------------------------------------------------------------------------------------------
# construction phase
# ---------------------------------------------------------------------------------------------------------------
def submittals():
    g = GA
    L = JM.lighting("90")
    garage = next(r for r in L["rooms"] if r["num"] == "100")
    sub_lm = 22000
    fc_sub = garage["pbp_avg"] * sub_lm / JM.FIXTURE_TYPES["A"]["lm"]
    docs = [
        ("S-01", "26 24 13, 26 24 16", "Switchboard MSB and panelboards LP-1, PP-1, SP-1, EVP-1, EP-1, FIP-1",
         "Revise and resubmit", [
             ("MSB rating and interrupting", "800 A, 42 kA fully rated", "800 A, 42 kA fully rated", "Complies"),
             ("MSB main", "LSI with ERMS, local indication", "LSI with ERMS switch and blue light", "Complies"),
             ("ATS-E feeder", "60 A fused switch, 40 A Class J time-delay", "60 A fused switch, Class J", "Complies"),
             ("EP-1", "Fusible panelboard, Class CF, no main", "Breaker panelboard, 20 A thermal-magnetic",
              "**Does not comply**: breaks selective coordination (700.32)"),
             ("EVP-1 interrupting rating", "42 kA", "22 kA",
              f"**Does not comply**: available {kA(F90['EVP-1']['total'])} leaves less than the 10 % margin"),
             ("Free spaces, at least 25 % of the poles in use", "Every panel", "Every panel", "Complies"),
             ("SPD at the MSB and EP-1", "Type 1, 100 kA per phase at the MSB; Type 2 at EP-1 (700.8)", "As specified",
              "Complies"),
         ], "Resubmit EP-1 as specified and EVP-1 at 42 kA. The rest may be released for manufacture once the "
            "contractor's coordination study (26 05 73.16) confirms the settings."),
        ("S-02", "26 32 13.13, 26 36 00", "Generator GEN-1, transfer switches ATS-E and ATS-S", "Approved as noted", [
             ("Rating", f"{g['kw']} kW / {g['kva']:.0f} kVA, 208Y/120 V", f"{g['kw']} kW / {g['kva']:.0f} kVA",
              "Complies"),
             ("Manufacturer's sizing run", "Dip at most 15 % at each step on E-604",
              "Worst step 13.4 % (step 2), with the manufacturer's X'd of 0.21", "Complies"),
             ("Sub-base tank", f"{g['tank']} gal, 133 % of the 48 h fuel, UL 142 double wall, leak detection",
              f"{g['tank']} gal UL 142, {g['tank_ht_in'] + 2} in. tall, leak switch",
              "Complies; tank 2 in. taller than E-501 assumed"),
             ("Breaker handle height", "79 in. or less (240.24(A))", f"{g['breaker_in'] + 2} in.", "Complies"),
             ("Neutral bonding", "No neutral-to-ground bond at GEN-1 (not separately derived)",
              "Factory bonding jumper installed", "**Remove the jumper**; tag the terminal"),
             ("CB-GE", "40 A LSI, instantaneous off, short-time 0.3 s", "As specified", "Complies"),
             ("CB-GS", "100 A LSI, short-time pickup 3 x, instantaneous off", "Adjustable 2 x to 10 x, shipped at 6 x",
              "Complies; **set to 3 x** at start-up (26 05 73.16)"),
             ("ATS-E", f"3-pole, UL 1008, emergency use, withstand at least {kA(F90['ATS-E']['total'])} with the 40 A "
                       "Class J fuses", "3-pole, 40 A, 200 kA with Class J fuses", "Complies"),
             ("ATS-S withstand", f"At least {kA(F90['ATS-S']['total'])} with the MSB feeder breaker",
              "14 kA any-breaker rating", "**Provide** the specific-breaker rating for the MSB's breaker"),
             ("TGC-1 and MTS-1", "60 A, 3-pole double-throw, UL 1008, cam-type inlets, start terminals, contact to RA-1 "
                                 "(700.3(F))",
              "As specified", "Complies"),
             ("Annunciator and FA contacts", "Remote annunciator; dry contacts for running, trouble and transfer",
              "Included", "Complies"),
         ], "Remove the factory neutral bond before start-up and show it on the as-built wiring diagram. Submit the "
            "ATS-S specific-breaker withstand rating. Update E-501's tank height on the record drawings."),
        ("S-03", "26 51 19, 26 09 43.16", "LED luminaires and networked lighting controls", "Revise and resubmit", [
             ("Type A lumens and watts", "26,000 lm, 185 W", f"{sub_lm:,} lm, 165 W",
              f"**Does not comply**: garage average drops to about {fc_sub:.0f} fc against 50 fc"),
             ("Type B", "5,000 lm, 38 W, 0-10 V, networked", "5,100 lm, 38 W", "Complies"),
             ("Listings and data", "DLC listed; LM-79 and LM-80 reports", "Provided", "Complies"),
             ("UL 924 relays for AE, CE, DE", "Listed relay per zone", "Provided", "Complies"),
             ("Controls", "Occupancy, daylight, scheduling, demand response ready", "Provided, with daylight zones "
                                                                                     "in the offices and at the overhead doors", "Complies"),
         ], "Resubmit type A at 26,000 lm or more, or with a point-by-point calculation showing 50 fc maintained "
            "at the 0.81 light loss factor without adding fixtures (the lighting power must stay within the "
            "allowance)."),
        ("S-04", "26 27 43", "EV pedestals and energy management system EMS-1", "Approved as noted", [
             ("Pedestal", "Dual-port Level 2, 2 x 32 A, UL 2594, networked (OCPP)",
              "As specified; networked by built-in cellular modem", "Complies"),
             ("Personnel protection", "Listed CCID protection (625.22)", "Integral", "Complies"),
             ("Load management", f"Listed EMS limiting EVP-1 to {JM.EMS_AMPS:.0f} A (625.42(A), 750.30)",
              "Cloud software; listing for the power-management function not shown",
              "**Provide** the listing that covers the load-management function"),
             ("Base and conduit window", "E-501 detail 2", "4 x 6 in. window, room for two conduits", "See RFI-02"),
             ("Reach range", "Connector and controls at 48 in. or less", "46 in.", "Complies"),
         ], "Release the pedestals. The feeder and EVP-1 are sized on the EMS limit, so the EMS listing must be "
            "accepted before the chargers are energized; without it, the feeder and panel would have to carry all "
            "sixteen ports."),
    ]
    out = [head("Submittal reviews", None,
                "Construction phase, Contract E, from September 2027 (practice). Four practice submittal reviews against the drawings and specifications, with an action for each. "
                "The submittals themselves are fictional.")]
    for n, sec, item, action, checks, comment in docs:
        out += [f"## {n}: {item}", "", f"**Specification:** {sec}  ", f"**Action:** {action}", "",
                table(["Requirement", "Specified", "Submitted", "Finding"], checks), "", f"**Comments.** {comment}",
                ""]
    out += ["Actions follow 01 33 00: Approved, Approved as noted (proceed and correct), Revise and resubmit, or "
            "Rejected. Review does not relieve the contractor of meeting the contract documents.", ""]
    write("construction/submittal-reviews.md", "\n".join(out))


def rfis():
    out = [head("Requests for information and responses", None, "Construction phase, Contract E, from September 2027 (practice). Three practice RFIs from "
                "construction (fictional) and the engineer's responses."),
           "## RFI-01: Unmarked conduit in the EV trench path", "",
           "**Question.** Excavating the EV trench about 30 ft south of the building, the crew found an unmarked "
           "2 in. steel conduit crossing the trench at 24 in. depth. It is not on the drawings or the utility mark-out. "
           "How should we proceed?",
           "",
           "**Response.** Stop digging at the crossing and treat the conduit as live until it is proven dead.",
           "",
           "1. Have the owner's facilities staff trace it with a locator from both ends; check the Dig Safely New "
           "York mark-out and the owner's records (lot lighting, former fuel island or telephone).",
           "2. If it is energized or in use, keep it: lower the new conduits to pass under it with at least 12 in. "
           "of separation (their cover then exceeds the 24 in. Table 300.5 requires under a parking lot), and "
           "support it across the open trench.",
           "3. If it is abandoned and empty, the owner may authorize removal of the section in the trench path; cap "
           "both cut ends.",
           "4. Show the conduit, its depth and its owner on the record drawings.",
           "",
           "Crossing under or removing a short section is incidental to the trench work. If the contractor thinks it "
           "changes the cost or the time, submit a proposal within the contract's time limit before doing the work.",
           "",
           "## RFI-02: Conduit stub-ups at the pedestal base", "",
           "**Question.** The approved pedestal (submittal S-04) has a 4 x 6 in. conduit window in its base plate, "
           "which takes two conduits. E-501 detail 2 shows three stub-ups at each base: two 1-1/4 in. power and one "
           "1 in. data. Where does the data conduit go?",
           "",
           "**Response.** The approved pedestals connect to the network through their built-in cellular modems "
           "(S-04), so the 1 in. data conduit is a spare for wired networking later.",
           "",
           "1. Stub the two power conduits up inside the window, with bushings, 2 in. above the base (1-1/4 in. at EVC-1 to "
           "EVC-4; 1-1/2 in. at EVC-5 to EVC-8 if Alternate E-1 is accepted).",
           "2. Stub the 1 in. data conduit up inside the base footprint, 3 in. behind the window, capped 2 in. above "
           "the base, with a pull string.",
           "3. Set the anchor bolts with the manufacturer's template, as the detail says, keeping at least 4 in. of "
           "concrete outside each bolt on the 24 x 24 in. base.",
           "",
           "No change in cost or time. Show the stub-up locations on the record drawings.",
           "",
           "## RFI-03: Substitute transfer switch for lead time", "",
           "**Question.** The specified transfer switches have a 26-week lead time. A second manufacturer can deliver "
           "in 8 weeks. May we substitute?",
           "",
           "**Response.** The substitute is acceptable if the contractor submits it under 01 33 00 and it meets "
           "every point below. Offer a credit if the substitute costs less.",
           "",
           table(["Requirement", "Why it matters"], [
               ("UL 1008 listed; ATS-E listed for emergency use", "Article 700 transfer equipment"),
               ("3-pole with a solid neutral", "Concept A: the generator is not separately derived (250.30)"),
               (f"ATS-E withstand at least {kA(F90['ATS-E']['total'])} with the 40 A Class J fuses",
                "Available fault current from the short-circuit study"),
               (f"ATS-S withstand at least {kA(F90['ATS-S']['total'])} with the MSB's breaker (specific-breaker "
                "rating)", "Same; an any-breaker rating is usually lower"),
               ("Transfer within 10 s for ATS-E (Type 10), adjustable time delays, in-phase monitor or delayed "
                "transition for the motor loads on ATS-S", "NFPA 110 and the generator steps on E-604"),
               ("Engine-start contacts, test switch, dry contacts for the fire alarm monitor modules MM-3 and MM-4",
                "E-605 and FA-101"),
               ("Fits the working space shown on E-401", "110.26(A)"),
               ("No integral overcurrent protection", "Otherwise the coordination study must be redone"),
           ]),
           "",
           "If the substitute fails any point, keep the specified product and resequence: set the switches during "
           "phase 2 instead of phase 1. The temporary generator plan for O-1 does not depend on the new transfer "
           "switches.",
           ""]
    write("construction/rfi-responses.md", "\n".join(out))


def change_order():
    f = M90["feeders"]["FIP-1"]
    replaced, rerouted = 50.0, 80.0               # ft of the drawn route given up, ft of new trench around it
    added = rerouted - replaced                   # net added trench and feeder length (ft)
    vd_new = f["vd"] * (f["length"] + added) / f["length"]
    lf = getattr(JE, "LABOR_FACTOR", 1.0)

    def cost(mat, hours):                         # escalated to construction, with overhead and profit
        return (mat + hours * lf * JE.RATE) * (1 + JE.ESC) * (1 + JE.OH) * (1 + JE.PROFIT)

    trench = added * BID_TRENCH
    feeder = cost(5 * added * JE.WIRE["8"][0], 5 * added * JE.WIRE["8"][1])
    loop = cost(added * (JE.PVC["1"][0] + 4 * JE.WIRE["14"][0]), added * (JE.PVC["1"][1] + 4 * JE.WIRE["14"][1]))
    standby = (3 * 2.0 * JE.RATE) * (1 + JE.ESC) * (1 + JE.OH) * (1 + JE.PROFIT)
    total = trench + feeder + loop + standby
    out = [head("Change order CO-01: reroute of the fuel island trench", None,
                "Construction phase, Contract E, from September 2027 (practice). Priced with the bid unit price; "
                "the bid figures are fictional."),
           table(["Item", "Detail"], [
               ("Contract", "Contract E (Electrical)"),
               ("Reason", "Differing site condition: an old concrete foundation found during excavation"),
               ("Location", "FIP-1 feeder trench on its run east along the drive, about 40 ft east of the "
                            "building's north-east corner (ES-101)"),
               ("Time", "No change to the contract time (the fuel island feed is not on the critical path)"),
           ]),
           "",
           "## Description", "",
           "Potholing ahead of the trench for the FIP-1 feeder, the contractor found the buried foundation of a "
           "former fuel canopy, about 3 ft below grade and 18 ft across, directly on the route shown on ES-101. The "
           "foundation is not shown on the drawings or the survey and could not have been found by a reasonable "
           "site visit. Breaking it out would undermine the drive and add cost, so the engineer directed the "
           f"contractor to go around its north side. The reroute replaces {replaced:.0f} ft of the drawn route with "
           f"{rerouted:.0f} ft of new trench, so the trench and both conduits in it (the feeder and the shutoff "
           f"loop) grow by {added:.0f} ft. The crew stood by for 2 hours while the engineer looked at the "
           "foundation.",
           "",
           "## Price", "",
           table(["Item", "Quantity", "Unit price", "Amount"], [
               ("Added trench with one conduit (the feeder's), bid unit price 1", f"{added:.0f} LF",
                f"${BID_TRENCH:.2f}", money(trench)),
               (f"Added feeder conductors, 4 #8 + #8 EGC Cu, {added:.0f} ft", f"{5 * added:.0f} LF", "",
                money(feeder)),
               (f"Second conduit in the trench: 1 in. PVC with the shutoff loop's 4 #14, {added:.0f} ft",
                f"{added:.0f} LF", "", money(loop)),
               ("Crew standby while the foundation was assessed, 3 workers", "6 h", "", money(standby)),
               ("**Total add to the contract sum**", "", "", f"**{money(total)}**"),
           ], ["l", "r", "r", "r"]),
           "",
           "The unit price covers a trench with one conduit, including overhead and profit, so no markup is added "
           "to it. The other lines are not covered by a unit price; they are priced at material plus labor at the "
           "prevailing wage, escalated to the construction period, with 10% overhead and 8% profit, as the "
           "contract's change clause allows.",
           "",
           "## Justification", "",
           "- The condition is concealed and materially different from what the contract documents show, which "
           "entitles the contractor to an adjustment under the differing-site-conditions clause.",
           "- The bid form's unit price for trench with conduit exists for this case, so most of the price needs "
           "no negotiation and is fair to both parties.",
           "- Going around is the lowest-cost fix: removing the foundation would need saw-cutting, hauling, and "
           "compaction testing under the drive.",
           f"- The longer feeder still meets the voltage drop target: {f['vd']:.2f}% rises to {vd_new:.2f}% "
           "(2% limit for feeders). Conductor sizes do not change.",
           "- The record drawings will show the new route and the foundation's location.",
           ""]
    write("construction/change-order-01.md", "\n".join(out))
    return total


def mop():
    O = jl_plans.OUTAGES
    out = [head("Method of procedure: switchboard cutover", "90",
                "Sample procedure issued with the bid documents for the weekend outages O-1 to O-4 that move the "
                "building from the 1978 switchboard to the new MSB while the facility stays in use (E-104). The "
                "contractor submits its own procedure on this basis."),
           "## Outages", "",
           table(["Outage", "Work", "What is switched", "Off", "Temporary power", "Hours"],
                 [(o[0], o[1], o[2], o[3], o[4], f"{o[5]:.1f}") for o in O], ["l", "l", "l", "l", "l", "r"]),
           "",
           "Each outage happens on a Saturday between 6 a.m. and 2 p.m., lasts no more than 4 hours, and gets 10 "
           "business days' written notice to the owner. The 4-hour limit sets the go/no-go points below.",
           "",
           "## Notices", "",
           "1. Owner's facility manager: written notice 10 business days ahead, with this procedure, the outage "
           "times and what will be off.",
           "2. National Grid (O-1 only): service transfer scheduled at least four weeks ahead; confirm two days "
           "before.",
           "3. Fleet manager: fuel island off about 2 hours during O-4; fuel vehicles on Friday.",
           "4. Radio and IT room: the owner's radio and IT staff on site for O-1 to watch UPS-1.",
           "5. Fire alarm: the panels ride through each outage on their batteries. Tell the central station before "
           "and after. If a panel goes into trouble or its batteries cannot last the outage, notify the fire "
           "department and keep a fire watch until it is restored (FCNYS 901.7).",
           "",
           "## Prerequisites (complete before O-1)", "",
           "- New MSB set, anchored and tested to ANSI/NETA ATS: insulation resistance of the bus and every feeder, "
           "torque checks, breaker trip tests at the settings in 26 05 73.16, ERMS function.",
           "- New service lateral pulled, insulation-resistance tested at 1,000 V dc and phase-identified to match "
           "the existing rotation; temporary 400 A back-feed feeder installed and tested.",
           "- TG-1 delivered the day before, load-tested and fueled; TS-1 installed during an earlier short fuel "
           "island outage; SB-1 in room 109.",
           "- No energized work is planned: conductors are landed only after lockout and a test for absence of "
           "voltage. Operating the old switchboard's main switch counts as normal operation only if its "
           "maintenance can be shown (NFPA 70E 130.2(A)(4)); otherwise operators wear the PPE on its arc-flash "
           "label. The contractor's arc-flash study (26 05 73.19) covers SWBD (E) as found, and it is labeled "
           "before O-1.",
           "",
           "## Lockout points", "",
           table(["Point", "Who locks", "Purpose"], [
               ("T-1 primary", "National Grid, under its own switching order", "De-energize the service for O-1"),
               ("SWBD (E) 400 A main switch", "Contractor", "Isolate the old switchboard"),
               ("New MSB main breaker", "Contractor", "Hold the new board dead until tests pass"),
               ("Temporary back-feed breaker in the MSB", "Contractor", "Opened and locked at O-4"),
               ("TS-1 (temporary double-throw)", "Contractor", "Fuel island on TG-1 during O-1"),
           ]),
           "",
           "## Sequence for O-1 (service transfer, 6:30 to 10:00)", "",
           table(["Time", "Step", "Go/no-go and back-out"], [
               ("6:00", "Briefing; confirm notices, TG-1 running, UPS-1 on SB-1, fuel island on TS-1 to TG-1",
                "If TG-1 fails its test, cancel: nothing has been switched"),
               ("6:30", "Open the SWBD (E) main. National Grid opens T-1's primary and tests for absence of voltage; "
                        "the contractor tests before touching", ""),
               ("6:45", "National Grid disconnects the old lateral at T-1 and lands the three new sets, which the "
                        "contractor has trained into the transformer", ""),
               ("8:00", "National Grid energizes T-1. Check voltage and rotation on the MSB line side",
                "Wrong rotation: National Grid opens T-1 and swaps two phases at T-1"),
               ("8:15", "Close the MSB main; check voltage and rotation at the MSB load side and at the back-feed", ""),
               ("8:45", "Close the back-feed breaker; SWBD (E) is now fed from the new MSB; close its switches one at "
                        "a time", "Go/no-go at 9:00: if SWBD (E) is not back by then, back out (below)"),
               ("9:15", "Return the fuel island from TG-1 to PP-2 (E) through TS-1; UPS-1 back to its normal inputs",
                ""),
               ("9:30", "Walk-through with the owner: fire alarm panel, RTU-1, the doors and the radio room", ""),
               ("10:00", "Release the outage. The old lateral stays in place, tagged and isolated, until a weekday",
                ""),
           ]),
           "",
           "## Back-out plan", "",
           "If the building is not back on by 9:00, National Grid opens T-1 and relands the old lateral (kept intact "
           "and tagged), and the building returns to the old switchboard by 10:30, inside the 4-hour window. TG-1 "
           "keeps the radio room and the fuel island running throughout. The outage is rescheduled with new "
           "notices.",
           "",
           "## Tests after each outage", "",
           "- Voltage and rotation at every re-fed panel; motor rotation checked on the doors, fans and lift.",
           "- Fire alarm panels normal and the central station signal restored.",
           "- ATS-E and ATS-S transfer tests once they are connected (from O-2), with GEN-1 starting and carrying "
           "its loads in steps.",
           "- Record the as-left settings and readings in the outage log and send it to the owner.",
           "",
           "## O-2 to O-4", "",
           "Each later outage follows the same pattern: notices, lockout of the panel being moved, circuits moved "
           "and labeled one at a time against the panel schedule (E-602), tests, then restoration and a "
           "walk-through. At O-4 the back-feed breaker is opened and locked and the old switchboard is removed on "
           "the following weekdays.",
           ""]
    write("construction/mop-switchboard-cutover.md", "\n".join(out))


def closeout():
    out = [head("Testing, punch list and closeout", None,
                "Construction phase, Contract E, from September 2027 (practice). What the engineer witnesses, a sample punch list, and the closeout documents."),
           "## Tests to witness", "",
           table(["Test", "Standard", "What to see"], [
               ("Switchboard, panelboards and feeders", "ANSI/NETA ATS",
                "Insulation resistance; bolted connection torque or low-resistance readings; primary-injection "
                "trip tests of the MSB main at its settings, including ERMS; ground-fault and SPD indicators"),
               ("Grounding electrode system", "ANSI/NETA ATS",
                "Fall-of-potential test of the electrode system; continuity of the water-meter jumper and the "
                "building steel bond"),
               ("Transfer switches", "ANSI/NETA ATS, NFPA 110",
                "Transfer and retransfer times, time delays, in-phase or delayed transition, engine-start "
                "contacts, alarms to the fire alarm panel; MTS-1 cannot close on both sources, phase "
                "rotation and the start signal at TGC-1"),
               ("Generator acceptance", "NFPA 110",
                "Cold start and transfer of the emergency loads within 10 s; the building-load test in the E-604 "
                "steps; a 2-hour full-load run on a load bank; shutdown alarms; fuel tank leak detection"),
               ("Fire alarm acceptance", "NFPA 72",
                "Every device tested; audibility and strobe visibility; sequence of operations (RTU-1 shutdown, "
                "generator and transfer switch supervisory signals); battery calculation; record of completion"),
               ("Lighting controls", "ECCCNYS C408.3 functional testing",
                "Occupancy and daylight response, time-outs, scheduling, emergency relays (UL 924) dropping to "
                "full output on loss of normal power"),
               ("EV charging", "26 27 43",
                f"Load all base-bid ports and confirm EVP-1 stays at or below {JM.EMS_AMPS:.0f} A per phase; "
                "network reporting; CCID trip test at each port"),
               ("Fuel island shutoffs", "514.11(A), FCNYS 2303.2",
                "Each ESS removes power from all dispenser and pump conductors and needs a manual reset"),
           ]),
           "",
           "## Punch list (sample)", "",
           table(["#", "Location", "Item", "Responsible"], [
               (1, "Room 102", "MSB missing the 110.24 available-fault-current label with the date", "Contract E"),
               (2, "Room 102", "Arc-flash labels on ATS-E and EP-1 not yet installed", "Contract E"),
               (3, "Room 102", "EP-1 spare Class CF fuses not delivered to the owner", "Contract E"),
               (4, "Room 102", "Storage crates back in the MSB working space", "Owner"),
               (5, "Garage bay 3", "Two receptacles at 44 in. instead of 48 in.", "Contract E"),
               (6, "Garage", "Type A fixture over bay 2 not aimed; sensor time-out set to 5 min, specified 15 min",
                "Contract E"),
               (7, "Garage", "EF-2 does not start when sensor CO-3 is tested with calibration gas (EFC-1)", "Contract E"),
               (8, "Fuel island", "Sealing fitting at D-2 not poured", "Contract E"),
               (9, "Fuel island", "ESS-1 sign missing", "Contract E"),
               (10, "Lot", "Pole P-4 handhole cover missing", "Contract E"),
               (11, "EV row", "Paving patch over the EV trench settled at HH-2", "Contract G"),
               (12, "Generator", "Neutral terminal tag ('not bonded') missing", "Contract E"),
               (13, "Corridor 101", "Exit sign at the garage door shows the wrong direction arrow", "Contract E"),
               (14, "Room 102", "Panel directory for LP-1 handwritten; typed directory required", "Contract E"),
               (15, "Roof", "RTU-1 conduit support loose near the roof penetration", "Contract E"),
           ]),
           "",
           "## Closeout documents (01 77 16)", "",
           "- Record drawings: every change from RFIs and CO-01, the rerouted trench, the unmarked conduit from "
           "RFI-01, actual tank height and handle heights.",
           "- Operation and maintenance manuals for the switchboard, panels, generator, transfer switches, EMS, "
           "lighting controls and fire alarm, with as-left settings.",
           "- Test reports: NETA, NFPA 110 acceptance, NFPA 72 record of completion, lighting functional tests, "
           "grounding test.",
           "- The contractor's final short-circuit, coordination and arc-flash study, and the labels installed.",
           "- Warranties: generator 5 years, LED luminaires 10 years, EV pedestals 3 years (as specified).",
           "- PCB ballast manifests and certificates of disposal; lamp recycling receipts.",
           "- DEC acknowledgment of the tank notification and the revised PBS registration.",
           "",
           "## Owner training", "",
           table(["System", "Hours", "Audience"], [
               ("Generator and transfer switches: exercise, alarms, manual transfer", "4", "Facility staff"),
               ("Switchboard: ERMS, resetting breakers, arc-flash labels and PPE", "2", "Facility staff"),
               ("Lighting controls: schedules, overrides, sensors", "2", "Facility staff"),
               ("EV charging and EMS-1: setpoint, reports, faults", "2", "Fleet manager, facility staff"),
               ("Fire alarm: operation, silence and reset, testing", "2", "Facility staff"),
           ]),
           ""]
    write("construction/testing-and-closeout.md", "\n".join(out))


def construction_readme(co_total):
    write("construction/README.md", "\n".join([
        "# Construction-phase work", "",
        NOTICE, "",
        "Practice for the work a state engineer does while the contractor builds. The contractor's questions and "
        "submittals are invented; the responses are checked against the drawings, the studies and the "
        "specifications.", "",
        "- [Submittal reviews](submittal-reviews.md): switchboard and panelboards, generator and transfer switches, "
        "LED fixtures and controls, EV charging equipment.",
        "- [RFI responses](rfi-responses.md): an unmarked conduit in the trench, a pedestal base that does not "
        "match the detail, a substitute transfer switch.",
        f"- [Change order CO-01](change-order-01.md): 80 ft of rerouted trench around an old foundation, "
        f"{money(co_total)} at the bid unit price.",
        "- [Method of procedure](mop-switchboard-cutover.md) for the weekend switchboard cutover.",
        "- [Testing, punch list and closeout](testing-and-closeout.md).", ""]))


# ---------------------------------------------------------------------------------------------------------------
# transmittals
# ---------------------------------------------------------------------------------------------------------------
def transmittal(st, sm):
    sheets = jl_diagrams.sheets_in(st)
    srows = [(n, t.replace("\n", " ").title().replace("And", "and").replace("Of", "of"), jl_cad.REVS[st][0])
             for n, t in sheets]
    docs = {
        "30": [("Survey report with the code-issue list and owner conflicts", "survey-report.md"),
               ("National Grid service request", "national-grid-service-request.md"),
               ("Study package: preliminary load study, EV limit, transfer-switch concepts",
                "../../calcs/30pct-study-package.md"),
               ("Estimate, 20 % contingency", "../../bid/estimate-30pct.md")],
        "60": [("Study package: load, short circuit, generator, voltage drop, raceway, grounding, lighting",
                "../../calcs/60pct-study-package.md"),
               ("Outline specifications", "../../specs/outline-60pct.md"),
               ("Estimate, 15 % contingency", "../../bid/estimate-60pct.md")],
        "90": [("Study package with coordination and arc flash", "../../calcs/90pct-study-package.md"),
               ("Responses to the 60 % review comments", "../../reviews/60pct-review-log.md"),
               ("Specifications, 34 sections", "../../specs/README.md"),
               ("Bid form with alternates and unit prices", "../../bid/bid-form.md"),
               ("Outage procedure", "../../construction/mop-switchboard-cutover.md"),
               ("Energy and cost memo", "../../calcs/energy-memo.md"),
               ("Estimate, 10 % contingency", "../../bid/estimate-90pct.md")],
        "100": [("Study package (90 % reissued for bid)", "../../calcs/100pct-study-package.md"),
                ("Specifications, 34 sections, ready to advertise", "../../specs/README.md"),
                ("Bid form", "../../bid/bid-form.md"),
                ("Review log, every comment closed", "../../reviews/60pct-review-log.md"),
                ("Final estimate, 5 % contingency", "../../bid/estimate-100pct.md")],
    }[st]
    asks = {
        "30": ["Decide the five conflicts in the survey report (C-1 to C-5).",
               "Choose a transfer-switch concept: A (3-pole, recommended) or B (4-pole).",
               "Approve sending the National Grid service request."],
        "60": ["Review the set and return comments by the 60 % review meeting."],
        "90": ["Confirm that the responses close all twelve 60 % comments.",
               "Approve the bid form, alternates and the National Grid allowance."],
        "100": ["Approve the set for advertising."],
    }[st]
    pdf = f"{st}pct_Electrical_Set.pdf"
    out = [head(f"Transmittal: {STAGE_LABEL[st]} submission", st),
           table(["", ""], [
               ("To", "Owner's project manager and the reviewing licensed engineer (fictional)"),
               ("From", "K. Fahrier, design engineer"),
               ("Date", JM.STAGE_DATE[st]),
               ("Project", f"{P['number']}, {P['name']}, Contract E"),
               ("Submission", f"{STAGE_LABEL[st].capitalize()}, revision {jl_cad.REVS[st][0]}"),
               ("Brief", f"Matches {BRIEF_REV}"),
           ]),
           "",
           "## Drawings", "",
           f"[{pdf}]({pdf}): {len(sheets)} sheets, 24 x 36 in. DXF sources in [dwg/{st}](../../dwg/{st}/).",
           "",
           table(["Sheet", "Title", "Revision"], srows, ["l", "l", "c"]),
           "",
           "## Documents", "",
           table(["Document", "Link"], [(d, f"[{l.split('/')[-1]}]({l})") for d, l in docs]),
           "",
           f"**Estimate at this milestone:** {money(sm['total'])} against the {money(P['budget_e'])} electrical "
           "budget.",
           "",
           "## Action requested", ""] + [f"- {a}" for a in asks] + [""]
    write(f"milestones/{st}/transmittal.md", "\n".join(out))


# ---------------------------------------------------------------------------------------------------------------
# Addendum No. 1
# ---------------------------------------------------------------------------------------------------------------
def addendum_built():
    """True once AutoCAD has built the addendum's sheets (jl_collect.py keeps the log in dwg/logs/A1)."""
    import json
    p = ROOT / "dwg" / "logs" / JM.ADDENDUM / "summary.json"
    return p.exists() and all(r["ok"] for r in json.loads(p.read_text())["sheets"])


def addendum(sms):
    import jl_specs
    st = JM.ADDENDUM
    g0, c = JM.model("100")["gen"], JM.cb_gs_check(MA)
    old, new = (JM.ev_conduits(s, m["circuits"]) for s, m in (("100", JM.model("100")), (st, MA)))
    fc0, fc1 = (next(r["pbp_avg"] for r in JM.lighting(s)["rooms"] if r["num"] == "103") for s in ("100", st))
    L = JM.lighting(st)
    items = [  # (item, change, why, sheets and sections)
        (f"Fuel tank: {GA['tank']} gal in place of {g0['tank']} gal",
         f"NFPA 110 5.5.3 asks for a main tank of at least 133 % of the fuel for the class: {GA['gph']} gal/h x "
         f"{GA['hours_target']} h x 1.33 = {GA['need']:.0f} gal. The tank is {GA['tank_ht_in'] - g0['tank_ht_in']} in. taller, so "
         f"the breaker handles are at {GA['breaker_in']} in. (79 in. maximum, 240.24(A)). The owner's notice to DEC gives the "
         "new size.", "E-001, E-501, E-601, E-604; 26 32 13.13"),
        ("Conduits EV-C3 and EV-C4: 1-1/2 in. in place of 1-1/4 in.",
         f"The longer circuits of Alternate E-1 use #4 conductors, which would fill the 1-1/4 in. conduits to "
         f"{old[2]['fill'] * 100:.0f} % and {old[3]['fill'] * 100:.0f} % (40 % maximum, Chapter 9 Table 1). In 1-1/2 in. they "
         f"fill {new[2]['fill'] * 100:.0f} % and {new[3]['fill'] * 100:.0f} %. The base bid buries these conduits, so the size has "
         "to be right now. The 2 in. future spare in the same trench, already priced, is now drawn as EV-S1.",
         "ES-101, E-501; 26 05 43"),
        ("Permanent connection for a temporary generator: TGC-1 with manual transfer switch MTS-1",
         "The emergency system has one alternate source. 700.3(F) asks for a permanent means to connect a temporary one "
         "while GEN-1 is out for maintenance or repair. A second start contact on ATS-E starts the temporary "
         "generator, so that it picks up the emergency loads within 10 s.", "E-001, ES-101, E-601, E-604, E-605; 26 36 00"),
        (f"CB-GS short-time pickup: 3 x ({c['pickup_new']:.0f} A) in place of 6 x ({c['pickup_old']:.0f} A)",
         f"GEN-1 sustains about {GA['i_sustained']:.0f} A into a bolted fault, below the old pickup, so the breaker would have "
         f"waited about {c['t_old']:.0f} s on its long-time curve. At 3 x it clears in about {c['t_new']:.2f} s.",
         "E-601, E-604; 26 05 73.16"),
        ("Mechanical room 103: a second 32 W strip (type C, LP-1-11)",
         f"One strip gave {fc0:.0f} fc against the 20 fc target; two give {fc1:.0f} fc. The building uses {L['total_w']:,.0f} W of "
         f"the {L['total_allow']:,.0f} W allowed.", "E-001, E-101, E-602, E-603"),
        (f"PCB ballasts in the base bid: {JM.PCB_BASE} in place of {JE.PCB_BID}",
         "The specification and the bid form now carry the count presumed on ED-101. Differences are still adjusted at unit "
         "price 2.", "01 21 00, bid form"),
        ("Concrete-encased electrode removed",
         "E-103 shows none (the footing steel of the existing building is not accessible, 250.50 Exception); the "
         "specification asked for a #4 connection.", "26 05 26"),
        ("Transfer sequence: ATS-S transfers 15 s after the loss of power, 5 s after ATS-E",
         "The specification said 10 s after ATS-E. E-605 stands.", "26 36 00"),
        ("Drawing index, wording and code references",
         "See the two lists below.", "E-001, E-501, E-601 to E-604"),
    ]
    refs = [
        "The Type 1 SPD on the MSB is by choice: 230.67 covers dwellings and similar occupancies (E-601, E-602).",
        "The disconnect in each EV pedestal is by choice: 625.43 asks for one above 60 A or 150 V to ground (E-501, E-604).",
        "The maintenance switch on the MSB main is by choice: 240.87 starts at 1,200 A (26 24 13, 26 05 73.16).",
        "The receptacle demand factor is 220.47 in the 2023 NEC, not 220.44 (every panel on E-602, not clouded one by one).",
        "Spare spaces are counted as 25 % of the poles in use, not 25 % of the panel (E-602, 26 24 16).",
        "The light levels on E-603 are the direct component only; reflected light is left out.",
    ]
    places = [
        "FACP-1 and the remote annunciator RA-1 are in corridor 101, not room 102 (28 31 01.0, 26 32 13.13).",
        "Mechanical room 103 has a toggle switch, not an occupancy sensor (26 09 23).",
        "Cover over buried raceways is 24 in. under paving and the lot and 30 in. under drives, as noted on ES-101 (26 05 43). "
        "Unit price 1 is still for a trench with 30 in. cover.",
        "ATS-E is a 40 A switch; a 100 A frame is acceptable (26 36 00).",
    ]
    by_sheet = {}
    for n, it in enumerate(items, 1):
        for sh, _ in jl_diagrams.sheets_in(st):
            sheets = it[2].split(";")[0].replace("E-601 to E-604", "E-601, E-602, E-603, E-604")
            if sh in sheets.split(", "):
                by_sheet.setdefault(sh, []).append(f"AD1-{n}")
    srows = [(n, t.replace("\n", " ").title().replace("And", "and"), jl_cad.REVS[st][0], ", ".join(by_sheet[n]))
             for n, t in jl_diagrams.sheets_in(st)]
    pdf = JM.set_pdf(st)
    sm0, sm = sms["100"], sms[st]
    src = ("AutoCAD built and plotted these sheets like the milestone sets (see [the build log](../../dwg/autocad-build-log.md))."
           if addendum_built() else
           "**This PDF is not an AutoCAD plot.** The repository's Python code drew it from the DXFs in "
           f"[dwg/{st}](../../dwg/{st}/). To replace it with DWGs and AutoCAD plots, run `build_jl.bat {st}` and then "
           f"`jl_collect.py <run folder> {st}` ([acad/](../../acad/)).")
    out = [head("Addendum No. 1 to the Contract E bid documents", None,
                f"Dated {JM.STAGE_DATE[st]}. Changes the 100 % bid set of {JM.STAGE_DATE['100']}."),
           "**To all bidders.** This addendum is part of the contract documents. Acknowledge it in the space for addenda on "
           "the [bid form](../../bid/bid-form.md).",
           "",
           "A review of the bid set after it was issued found four errors that change the design (items 1 to 4), one room "
           "below its light level target (item 5) and places where the drawings, the specifications and the bid form "
           "disagreed (items 6 to 9). The 30, 60, 90 and 100 % sets stay as they were issued.",
           "",
           "## Changes", "",
           table(["Item", "Change", "Why", "Where"], [(f"AD1-{n}", f"**{a}**", b, d) for n, (a, b, d) in enumerate(items, 1)]),
           "",
           "**Code references corrected (AD1-9).** The equipment stays; only the claim that a rule requires it changes.", ""]
    out += [f"- {r}" for r in refs]
    out += ["", "**Locations and wording corrected in the specifications.** The drawings were right.", ""]
    out += [f"- {r}" for r in places]
    out += ["",
            "## Drawings reissued", "",
            f"[{pdf}]({pdf}): {len(srows)} sheets at revision {jl_cad.REVS[st][0]}, with each change clouded and tagged with its "
            f"item. {src}",
            "",
            table(["Sheet", "Title", "Revision", "Items"], srows, ["l", "l", "c", "l"]),
            "",
            "The other ten sheets stand as issued, with one correction made here: on ED-601 (condition S-9) and ED-101 "
            "(keynote 5), read 'compact fluorescent' for 'incandescent' exit signs.",
            "",
            "## Specification sections changed", "",
            "The [sections](../../specs/README.md) are shown as changed.", "",
            table(["Section", "Change"], [(f"[{n}](../../specs/{jl_specs.fname(n)})", t) for n, t in jl_specs.REVISED.items()]),
            "",
            "## For information, not part of the addendum", "",
            f"- The engineer's estimate goes from {money(sm0['total'])} to {money(sm['total'])} "
            f"([estimate](../../bid/estimate-{JM.stem(st)}.md)). The prices of the larger tank and of TGC-1 are assumptions.",
            f"- The [study package](../../calcs/{JM.stem(st)}-study-package.md) replaces the 100 % package.",
            "- The rules in items 1 and 3 were read in published commentary, not in NFPA 110 or the NEC. Check them there before "
            "relying on them.",
            "- Items 1 and 4 rest on typical generator and breaker data. Confirm both with the manufacturer's tank data, "
            "decrement curve and breaker curves (26 32 13.13, 26 05 73.16).",
            ""]
    write(f"milestones/{st}/{JM.stem(st)}.md", "\n".join(out))


# ---------------------------------------------------------------------------------------------------------------
# README and resume entry
# ---------------------------------------------------------------------------------------------------------------
def readme_images():
    """Two 100 % sheets next to the README at 60 dpi: rendered from the published AutoCAD set once it is built,
    otherwise copied from the 100 % previews (the previews themselves are not kept in the repository)."""
    import shutil
    import subprocess
    src = ROOT / "milestones" / "100" / "previews"
    pdf = ROOT / "milestones" / "100" / "100pct_Electrical_Set.pdf"
    dst = ROOT / "docs" / "images"
    dst.mkdir(parents=True, exist_ok=True)
    order = [n for n, *_ in jl_diagrams.sheets_in("100")]
    for num, name, out in (("E-601", "E-601_One-Line.png", "E-601_One-Line_100pct.png"),
                           ("E-104", "E-104_Phasing_Temporary_Power.png", "E-104_Phasing_100pct.png")):
        if acad_done() and pdf.exists():
            page = str(order.index(num) + 1)
            subprocess.run(["pdftoppm", "-r", "60", "-png", "-singlefile", "-f", page, "-l", page, str(pdf),
                            str(dst / out)[:-4]], check=True)
        elif (src / name).exists():
            shutil.copyfile(src / name, dst / out)


def acad_runs():
    """AutoCAD build summaries kept by jl_collect.py in dwg/logs/<stage>/summary.json, by stage."""
    import json
    out = {}
    for st in JM.STAGES:
        p = ROOT / "dwg" / "logs" / st / "summary.json"
        if p.exists():
            out[st] = json.loads(p.read_text())
    return out


def acad_done():
    runs = acad_runs()
    return len(runs) == len(JM.STAGES) and all(r["ok"] for s in runs.values() for r in s["sheets"])


def readme(sms, n_specs, co_total):
    g, ls, ems, st = GA, MA["load"], MA["ems"], JM.ADDENDUM
    built = acad_done()
    af = MA["arcflash"]["MSB"]
    sm, sm0 = sms[st], sms["100"]
    L = JM.lighting(st)
    text = [f"# {P['name']}: job-level design (fictional)", "",
            "A self-directed portfolio project: the electrical design of a fictional state vehicle maintenance "
            "facility near Albany, New York, carried through 30, 60, 90 and 100 % submissions the way an "
            "engineer trainee at a state agency would support it. It expands the [original rehabilitation study](../README.md#original-rehabilitation-study-7-sheets) (seven sheets) in this "
            "repository with standby and emergency power, a fuel island, fire alarm, studies, a separate electrical "
            "bid package and construction-phase work.",
            "",
            "> **Fictional.** The facility, the owner, National Grid's answers, the contractor's submittals and all "
            "data are invented. The work is not for construction and has not been reviewed by a licensed engineer "
            "or an authority having jurisdiction.",
            "",
            "The current design is the 100 % bid set as changed by **[Addendum No. 1](milestones/A1/addendum-01.md)**, which "
            "corrects the errors found in the bid set after it was issued. The four milestone sets stay as issued.",
            "",
            "## Results", "",
            table(["Item", "Result"], [
                ("Service", f"{ls['rating']} A, 208Y/120 V, from a load study of {ls['kva']:.0f} kVA plus 25 % "
                            "spare (220.87, interval data)"),
                ("Generator", f"{g['kw']} kW diesel, sized in five starting steps (worst dip "
                              f"{max(s[3] for s in g['steps']) * 100:.1f} %), {g['tank']} gal sub-base tank for "
                              f"{g['hours']:.0f} h (NFPA 110 Class 48 with the 133 % margin)"),
                ("Emergency system", "Separate Article 700 and 702 transfer switches; fused emergency panel "
                                     "selectively coordinated on both sources (700.32)"),
                ("Transfer-switch decision", "3-pole switches with a solid neutral, so the generator is not a "
                                             "separately derived system and the only neutral bond is at the "
                                             "service (250.30)"),
                ("Fleet charging", f"8 ports now, 8 on an alternate; EMS limit {JM.EMS_AMPS:.0f} A recharges "
                                   f"the full fleet in {ems['hours']:.0f} h overnight"),
                ("Arc flash", f"MSB load side {af['e_cal']:.1f} cal/cm2 at 24 in. ({af['case']} case), "
                              f"{MA['arcflash_erms']['MSB']['e_cal']:.1f} cal/cm2 with ERMS on; panels under "
                              "1.2 cal/cm2 on utility or generator power (the generator case governs the standby "
                              "and emergency buses; to confirm with the vendor's decrement curve)"),
                ("Lighting", f"{L['total_w']:,.0f} W against {L['total_allow']:,.0f} "
                             "W allowed; 50 fc in the bays, 29 fc in the offices"),
                ("Estimate (Addendum No. 1)", f"{money(sm['total'])} base bid against the {money(P['budget_e'])} budget "
                                              f"({money(sm0['total'])} at 100 %)"),
                ("Bid package", f"{n_specs} specification sections, bid form with Alternates E-1 and E-2, two unit "
                                "prices, a National Grid allowance"),
                ("Review and construction", f"12-comment mock review closed; 4 submittal reviews, 3 RFIs, change "
                                            f"order CO-01 ({money(co_total)}), cutover procedure, closeout"),
            ]),
            "",
            "## Folders", "",
            table(["Folder", "Contents"], [
                ("[milestones/](milestones/)", "The 30, 60, 90 and 100 % sets as PDFs, each with a transmittal; "
                                               "the 30 % survey report and National Grid service request; "
                                               "[Addendum No. 1](milestones/A1/addendum-01.md) with its reissued sheets"),
                ("[dwg/](dwg/README.md)", ("Drawing files for each milestone, DXF from the generator and DWG "
                                           "(AutoCAD 2018) from the AutoCAD build, with the base-plan xref, the "
                                           "title block template, the plot style and the build log") if built else
                                          ("Drawing files (DXF, AutoCAD 2018 format) for each milestone with the "
                                           "base-plan xref, the title block template and the plot style")),
                ("[acad/](acad/)", "AutoCAD Core Console scripts that build the DXFs into DWG sheets and plot "
                                   "the PDF sets"),
                ("[audit-against-brief.md](audit-against-brief.md)", "Requirement-by-requirement check of both sets "
                                                                     "against the project description, with the two partial items"),
                ("[calcs/](calcs/)", "Study packages for each milestone and the addendum, time-current curves and the energy memo"),
                ("[specs/](specs/)", "The 60 % outline and the 34 Contract E sections, numbered as in OGS MF24"),
                ("[bid/](bid/)", "Bid form, alternates, unit prices and the estimate at each milestone and for the addendum"),
                ("[reviews/](reviews/)", "The mock 60 % review log"),
                ("[construction/](construction/)", "Submittal reviews, RFI answers, change order, outage procedure, "
                                                   "testing and punch list"),
                ("[src/](src/)", "The Python that generates the drawings, studies and documents from one model"),
            ]),
            "",
            "## Sheets", "",
            "Nineteen 24 x 36 in. sheets numbered to the U.S. National CAD Standard: E-001, E-002, ES-101, ED-101, "
            "ED-601, E-101 to E-104, E-401, E-402, E-501, E-502, E-601 to E-605 and FA-101. Plans at 1/8 in. = "
            "1 ft-0 in., the site plan at 1 in. = 20 ft, enlarged plans at 1/4 in. = 1 ft-0 in. Revisions A (30 %), "
            "B (60 %), C (90 %, with clouds RC-1 to RC-11) and 0 (100 %). Addendum No. 1 reissues nine sheets at revision 1, "
            "with clouds AD1-1 to AD1-9.",
            "",
            "![E-601 one-line diagram, 100% bid set](docs/images/E-601_One-Line_100pct.png)",
            "",
            "![E-104 phasing and temporary power plan, 100% bid set](docs/images/E-104_Phasing_100pct.png)",
            "",
            "## Tools", "",
            "- **Python** with ezdxf 1.4.5 writes every sheet as DXF from one design model (src/jl_model.py), so "
            "the drawings, studies, estimate and specifications use the same numbers. Matplotlib draws the "
            "previews and the time-current curves"
            + ("." if built else "; a small PDF writer (src/pdfout.py) renders the sets from the DXFs with the "
               "text kept as text, about 0.4 MB a set."),
            ("- **AutoCAD Electrical 2027** builds the published sheets: its Core Console audits each DXF, "
             "re-attaches the X-BASE xref, makes the plan notes annotative at the sheet scale, counts every block "
             "against the DXF, places a COUNT table beside each plan, saves the drawing as a 2018 DWG and plots it "
             "with the NYS-E-Monochrome.ctb plot style ([acad/](acad/)). The milestone PDFs are those plots, "
             "joined in sheet order; [dwg/autocad-build-log.md](dwg/autocad-build-log.md) lists the checks for "
             "every sheet." + ("" if addendum_built() else " The nine sheets of Addendum No. 1 have not been through "
                               "AutoCAD yet: they are DXFs, and src/pdfout.py rendered their PDF.")) if built else
            ("- **AutoCAD Electrical 2027** builds the published sheets with the scripts in [acad/](acad/): audit, "
             "xref, annotation scale, 2018 DWG and a plot with the NYS-E-Monochrome.ctb plot style. That build has "
             "not run yet, so the PDFs here are rendered from the DXFs."),
            "- **Checks not run.** The brief names Eaton's FC2 app (short circuit), manufacturers' coordination and "
            "generator sizing software, DIALux evo (lighting) and RSMeans (costs). None was available here. Each "
            "study package says which check is open and how to run it; the estimates use assumed unit costs with "
            "labor at the Albany County prevailing wage.",
            "",
            "## Code basis", "",
            "- 2025 Building, Existing Building, Fire and Energy Conservation Construction Codes of New York State "
            "(the 2025 Uniform Code and Energy Code).",
            "- NFPA 70 (NEC) 2023, as the 2025 Uniform Code references it, including Articles 220, 230, 240, 250, "
            "445, 511, 514, 625, 630, 700, 702, 750 and 760.",
            "- NFPA 110 (generator), NFPA 72 (fire alarm), NFPA 70E (2024) with IEEE 1584-2018 (arc flash).",
            "- National Grid ESB 750 (service), 6 NYCRR Part 613 (petroleum bulk storage).",
            "- NYS OGS Master Specifications 2024 (MF24) section numbers; State Finance Law 135 (separate prime "
            "contracts); Labor Law Article 8 (prevailing wage).",
            "",
            "## Rebuild", "",
            "```bash",
            "cd job-level/src",
            "../../venv/bin/python jl_build.py --pdf --png     # DXF sheets, PDF sets and previews for all stages and the addendum",
            "../../venv/bin/python jl_docs.py                  # study packages and time-current curves",
            "../../venv/bin/python jl_estimate.py              # estimates, bid form, energy memo",
            "../../venv/bin/python jl_specs.py                 # specifications",
            "../../venv/bin/python jl_admin.py                 # survey, reviews, construction, transmittals, addendum",
            "```",
            "",
            f"The design follows {BRIEF_REV}.",
            ""]
    write("README.md", "\n".join(text))


def dwg_readme():
    built = acad_done()
    rows = [
        ("[30/](30/), [60/](60/), [90/](90/), [100/](100/)",
         ("One DXF and one DWG per sheet at each milestone, named by sheet number: the DXF from the generator "
          "(AutoCAD 2018 DXF, model space in inches at full size) and the DWG (AutoCAD 2018) that AutoCAD built "
          "from it") if built else
         "One DXF per sheet at each milestone (AutoCAD 2018 DXF, model space in inches at full size), named by "
         "sheet number"),
        ("[A1/](A1/)", "The nine sheets Addendum No. 1 reissues, with their X-BASE: DXF"
                       + (" and DWG" if addendum_built() else " only, until AutoCAD builds them (`build_jl.bat A1`)")),
        ("X-BASE in each folder", "The base floor and site plan for that milestone. The plan sheets attach "
                                  "X-BASE.dwg as an xref at 0,0 by relative path, so it resolves wherever the "
                                  "folder is copied, and a change to the base shows on every plan. Room names are "
                                  "not in the base: each plan sheet writes them at its own scale, clear of its own "
                                  "devices (abbreviated, or the number alone, in a small room with no clear spot)"
                                  + ("" if built else ". The AutoCAD build saves X-BASE.dxf as X-BASE.dwg first")),
        ("[TB-ARCH-D_24x36.dxf](TB-ARCH-D_24x36.dxf)", "The title block drawn on every sheet: ARCH D (36 x 24 in.) "
                                                     "in paper space at 1:1, with the sheet fields blank"),
        ("[NYS-E-Monochrome.ctb](NYS-E-Monochrome.ctb)", "Color-dependent plot style: every color plots black at "
                                                       "the object's lineweight, and existing work (color 8) is "
                                                       "screened to 50%"),
    ]
    if built:
        rows.append(("[autocad-build-log.md](autocad-build-log.md)", "What the AutoCAD build checked for every "
                                                                   "sheet, read from the console logs in "
                                                                   "[logs/](logs/)"))
    steps = ("[acad/build_jl.ps1](../acad/build_jl.ps1) runs them through the AutoCAD Core Console of AutoCAD "
             "Electrical 2027. X-BASE is saved as DWG first. Each sheet is audited and fixed and its model-space "
             "annotation scale is set to the plan scale. On single-scale sheets the notes and room names become "
             "annotative text and the viewport takes the same annotation scale. AutoCAD counts every block, and "
             "each plan sheet gets a COUNT table in model space, left of the plan and outside the viewport. The "
             "sheet is plotted with NYS-E-Monochrome.ctb (the page setup is saved in the drawing) and saved as a "
             "2018 DWG. Each DWG is then opened again read-only, audited, its xrefs listed and its annotative text "
             "and COUNT table counted. [src/jl_collect.py](../src/jl_collect.py) checks the logs, fails a sheet "
             "whose AutoCAD block count differs from its DXF, copies the DWGs here and joins the sheet PDFs into "
             "the milestone sets.")
    write("dwg/README.md", "\n".join([
        "# Drawing files", "",
        NOTICE, "",
        table(["File", "What it is"], rows),
        "",
        "## Conventions", "",
        "- Layers follow the U.S. National CAD Standard format, discipline-major-minor-status: E-LITE-N, E-POWR-E, "
        "E-POWR-D and so on. Status N is new work (color 5), E is existing to remain (color 8, plotted screened) "
        "and D is demolition (color 1, dashed). Title block and sheet text are on G-ANNO layers; revision clouds "
        "and their tags on E-ANNO-REVS.",
        "- Plans are scaled through paper-space viewports, locked at their scale: 1/8 in. = 1 ft-0 in. for floor "
        "plans, 1/4 in. = 1 ft-0 in. for the enlarged plans, 1 in. = 20 ft for the site plan. Each drawing opens "
        "on its sheet layout.",
        "- Page setup: ARCH D, 36 x 24 in., landscape, paper space at 1:1, plot style NYS-E-Monochrome.ctb, "
        "lineweights on.",
        "",
        "## AutoCAD build", "",
        "The DXFs are written by the Python in [src/](../src/) from one design model, and " + steps
        + (" The results are in [autocad-build-log.md](autocad-build-log.md)." if built else
           " That build has not run yet, so the PDFs in [milestones/](../milestones/) are rendered from these "
           "DXFs."),
        ""]))


def resume_entry(sms, n_specs):
    sm = sms[JM.ADDENDUM]
    m = sm["total"] / 1e6
    text = ["# Resume entry for the job-level version", "",
            "Use this in place of the seven-sheet entry once the job-level set is published. The brief's wording "
            "said the estimate was done with RSMeans; it was not, so that line is reworded.", "",
            "**Electrical Rehabilitation and Fleet Charging Design, State Vehicle Maintenance Facility "
            "(self-directed AutoCAD project)** · [Month Year] · "
            "github.com/KazmirFahrier/nys-maintenance-facility-electrical", "",
            "- Produced a 19-sheet AutoCAD electrical set through 30, 60, 90 and 100% submissions for an occupied "
            "facility: new service, standby and emergency power, fleet EV charging, LED lighting and fire alarm.",
            f"- Ran load, short-circuit, coordination, arc flash and voltage drop studies; sized a {G90['kw']} kW "
            "standby generator with 48 hours of fuel and separate Article 700 and 702 transfer switches.",
            f"- Wrote {n_specs} specification sections and a separate electrical bid package with alternates and "
            f"unit prices; estimated ${m:.2f} million from a quantity takeoff, with labor at the Albany County "
            "prevailing wage.",
            "- Responded to a 12-comment mock design review, completed 4 practice submittal reviews and 3 RFI "
            "responses, and wrote the method of procedure for a weekend switchboard cutover.",
            "",
            "**Interview talking point.** I chose 3-pole transfer switches. With the neutral solid from the service "
            "through both transfer switches to the generator, the generator is not a separately derived system, so "
            "the neutral is bonded to ground only at the service. Bonding it again at the generator, as the 60 % "
            "detail did, puts neutral current on the grounding conductors and conduits. 4-pole switches would make "
            "the generator separately derived, with its own bond and grounding electrode, at about $6,000 more and "
            "with neutral contacts to maintain; at 208 V there was no ground-fault protection reason to need them.",
            "",
            "Replace [Month Year] with the month you publish"
            + ("." if acad_done() else ", and keep the AutoCAD claim only after the DXFs are built into DWG sheets "
               "in AutoCAD."), ""]
    write("resume-entry.md", "\n".join(text))


def main():
    sms = {st: JE.summary(st, JE.price(JE.takeoff(st))) for st in JM.ISSUES}
    survey_report()
    service_request()
    review_log()
    submittals()
    rfis()
    co = change_order()
    mop()
    closeout()
    construction_readme(co)
    for st in JM.STAGES:
        transmittal(st, sms[st])
    addendum(sms)
    import jl_specs
    n_specs = len(jl_specs.SECTIONS)
    readme_images()
    readme(sms, n_specs, co)
    dwg_readme()
    resume_entry(sms, n_specs)
    print("change order", round(co))


if __name__ == "__main__":
    main()
