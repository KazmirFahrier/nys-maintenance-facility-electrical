"""Study packages (calcs/), time-current figures and the energy memo for each milestone.

Every number comes from jl_model, the same model that draws the sheets, so the packages and the drawings agree.

usage: python jl_docs.py          (writes calcs/; jl_admin.py writes the rest of the documents)
"""
from pathlib import Path
import re
import string
import numpy as np
import jl_cad  # noqa: F401  (puts ../../src on the path)
import jl_model as JM

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/KazmirFahrier/nys-maintenance-facility-electrical"
BRIEF_REV = "revision 5 of the brief (2026-12-09 19:34 UTC)"
NOTICE = ("> Self-directed portfolio project. The facility, the owner, the utility's responses and all data are "
          "fictional. Not for construction; not reviewed by a licensed engineer or an authority having jurisdiction.")
STAGE_LABEL = {"30": "30% schematic design", "60": "60% design development", "90": "90% construction documents",
               "100": "100% bid set", JM.ADDENDUM: "Addendum No. 1"}
SQ3, V = JM.SQ3, JM.V_LL


# ---------------------------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------------------------
def table(header, rows, align=None):
    align = align or ["l"] * len(header)
    sep = {"l": "---", "r": "---:", "c": ":---:"}
    out = ["| " + " | ".join(header) + " |", "| " + " | ".join(sep[a] for a in align) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def head(title, stage=None, subtitle=None):
    p = JM.PROJECT
    out = [f"# {title}", "",
           f"**{p['name']}, {p['facility']} (fictional), {p['place']}.** "
           f"Project {p['number']}, Contract E (Electrical)."]
    if stage:
        out[-1] += "  "
        out.append(f"{STAGE_LABEL[stage][0].upper() + STAGE_LABEL[stage][1:]}"
                   f"{'' if stage == JM.ADDENDUM else ' submission'}, {JM.STAGE_DATE[stage]}.")
    if subtitle:
        out += ["", subtitle]
    out += ["", NOTICE, ""]
    return "\n".join(out)


def kA(a):
    return f"{a / 1000:.1f} kA"


def money(x):
    return f"${x:,.0f}"


def write(rel, text):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    text = re.sub(r"(\d) %", r"\1%", text)          # US style: 30%, not 30 %
    path.write_text(text.rstrip() + "\n")
    return path


def wire(s):
    return f"{s} kcmil" if s.isdigit() and int(s) >= 250 else f"#{s}"


NO_NEUTRAL = {"RTU-1"}          # 3-phase equipment feeder, no neutral


def feeder_text(k, f):
    n = 3 if k in NO_NEUTRAL else 4
    egc = f" + {wire(f['egc'])} G" if f.get("egc") else ""
    sets = f"{f['sets']} sets of " if f["sets"] > 1 else ""
    return f"{sets}{n} {wire(f['wire'])}{egc} Cu, {f['conduit']} in. {f['route']}"


def andlist(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def room_name(n):
    return string.capwords(n.lower()).replace(" It", " IT")


def assemble(items, top=""):
    """items: (key, text) with each text starting '## N. Title'; renumber and resolve [[sec:key]] references."""
    nums, out = {}, []
    for i, (k, t) in enumerate(items, 1):
        nums[k] = i
        out.append(re.sub(r"^## [0-9]+\. ", f"## {i}. ", t, count=1))
    text = top + "\n".join(out)
    return re.sub(r"\[\[sec:(\w+)\]\]", lambda m: f"section {nums[m.group(1)]}", text)


# path voltage drop: feeders between the MSB and each panel
PATH = {"LP-1": ["LP-1"], "PP-1": ["PP-1"], "EVP-1": ["EVP-1"], "SP-1": ["ATS-S", "SP-1"],
        "EP-1": ["ATS-E", "EP-1"], "FIP-1": ["ATS-S", "SP-1", "FIP-1"]}


# ---------------------------------------------------------------------------------------------------------------
# sections
# ---------------------------------------------------------------------------------------------------------------
def sec_load(M, st):
    ls = M["load"]
    rows = [(d, f"{v:.1f}") for d, v in ls["items"]]
    rows += [("**Total calculated load**", f"**{ls['kva']:.1f}**"),
             ("Amperes at 208 V, 3-phase", f"{ls['amps']:.0f} A"),
             ("With 25 % spare capacity (owner's requirement)", f"{ls['with_spare']:.0f} A"),
             ("**Service and switchboard rating**", f"**{ls['rating']} A**")]
    std_rows, std_va, std_a = M["std"]
    srows = [(n, f"{va / 1000:.1f}") for n, va in std_rows] + [("**Total**", f"**{std_va / 1000:.1f} kVA = "
                                                                     f"{std_a:.0f} A**")]
    spec = JM.panel_spec(st, M)
    prow = []
    for p in ("LP-1", "PP-1", "EVP-1", "SP-1", "EP-1", "FIP-1"):
        P = M["panels"][p]
        sp = spec[p]
        prow.append((p, f"{P['connected'] / 1000:.1f}", f"{P['demand'] / 1000:.1f}", f"{P['amps']:.0f}",
                     f"{sp['bus']} A", f"{sp['used']} / {sp['spaces']}",
                     "Yes" if sp["spare_ok"] else "**No**"))
    return "\n".join([
        "## 1. Load study (Article 220)", "",
        "**Inputs.** Twelve months of 15-minute interval data from National Grid (peak 62 kW in January, power "
        "factor 0.90 assumed); the new loads on E-602; the EV charging limit set by the energy management system "
        f"(EMS-1, {JM.EMS_AMPS:.0f} A per phase, [[sec:ems]]); a 60 kW reserve for the future heat-pump conversion; "
        "and the owner's 25 % spare capacity.",
        "",
        "**Method.** 220.87: the existing load is the 12-month peak demand at 125 %. New continuous loads are added "
        "at 125 % (210.19, 215.2, 625.42). The heat-pump reserve is added at full rating. The 25 % spare is applied "
        "to the total. LED lighting savings are not subtracted from the measured peak, which keeps the result on the "
        f"safe side (the retrofit removes about {ls['credit']:.1f} kW).",
        "",
        table(["Item", "kVA"], rows, ["l", "r"]),
        "",
        "**Cross-check by the standard method** (Article 220 Part III, every new panel at its calculated demand, "
        "EV at the EMS limit, RTU-1 at its MCA, plus the heat-pump reserve):",
        "",
        table(["Load", "kVA"], srows, ["l", "r"]),
        "",
        f"Both methods give about 600 A; with the 25 % spare the service is **{ls['rating']} A, 208Y/120 V, "
        "3-phase, 4-wire**. An 800 A service needs about 290 kVA, more than the existing 225 kVA transformer can "
        "carry continuously, so the service request asks National Grid to confirm or replace T-1 (the short-circuit "
        "study carries a 300 kVA case for that reason).",
        "",
        "**Panels.** Calculated demand and space use; the owner wants 25 % of each panel's spaces left spare.",
        "",
        table(["Panel", "Connected kVA", "Demand kVA", "Demand A", "Bus", "Spaces used / total",
               "25 % spare"], prow, ["l", "r", "r", "r", "r", "c", "c"]),
        "",
        "**Shown on:** E-601 (service and switchboard rating), E-602 (panel totals), E-604 (feeders), E-001 design "
        "summary.", ""])


def sec_ems(M):
    e = M["ems"]
    return "\n".join([
        "## 2. EV charging limit (625.42, 750.30)", "",
        f"**Inputs.** {JM.EV_PORTS} ports at full build-out (8 in the base bid, 8 on Alternate E-1), each "
        "32 A continuous at 208 V, single-phase. Fleet use assumed: about 25 kWh per vehicle per night (a light-duty "
        f"vehicle driving 70 to 80 miles), a {JM.EV_DWELL_H:.0f}-hour overnight dwell, and 90 % charger and "
        "battery efficiency.",
        "",
        "**Method.** Size the limit to recharge the whole fleet within the dwell time, then set EMS-1 to that limit. "
        "With an EMS listed for the purpose, the EV load is the EMS setpoint (625.42(A), 750.30), so the feeder, "
        "panel and service are sized for the setpoint rather than the sum of the ports.",
        "",
        table(["Item", "Value"], [
            (f"Unmanaged load, {JM.EV_PORTS} ports x {JM.D.EV_CALC_VA / 1000:.1f} kVA (220.57: 7,200 VA or the nameplate, "
             "whichever is larger)",
             f"{e['unmanaged_kva']:.1f} kVA"),
            ("Energy needed each night, 16 x 25 kWh / 0.90", f"{e['need_kwh']:.0f} kWh"),
            (f"EMS setpoint, {JM.EMS_AMPS:.0f} A per phase at 208 V", f"{e['setpoint_kva']:.1f} kVA"),
            ("Hours to deliver the nightly energy at the setpoint", f"{e['hours']:.1f} h (dwell {JM.EV_DWELL_H:.0f} h)"),
            (f"Average current per port with all {JM.EV_PORTS} charging, {e['setpoint_kva']:.1f} kVA / {JM.EV_PORTS} / "
             "208 V", f"{e['per_port_a']:.1f} A"),
        ], ["l", "r"]),
        "",
        f"The {JM.EMS_AMPS:.0f} A setpoint recharges the full fleet in about {e['hours']:.0f} hours, inside the "
        "overnight dwell, at about 40 % of the unmanaged load. EMS-1 also lets the owner shift charging away from "
        "the daytime peak, which keeps the monthly demand charge down (energy memo). The EMS label at EVP-1 states "
        "the maximum current (750.30(C)).",
        "",
        "**Shown on:** E-601, E-602 (EVP-1), E-605 (EMS-1), E-604.", ""])


def sec_concepts():
    rows = [("Neutral-to-ground bond", "One, at the service (250.24(A)(5))",
             "At the service and at GEN-1 (250.30(A)(1))"),
            ("Generator is a separately derived system", "No; EGC sized by 250.35(B)",
             "Yes: grounding electrode conductor and electrode at GEN-1 (250.30(C))"),
            ("Ground-fault protection of equipment", "Not required: 800 A at 208Y/120 V (230.95 does not apply)",
             "Not required"),
            ("Equipment cost (two transfer switches)", "Base", "About $6,000 more"),
            ("Risk", "None identified",
             "Neutral contacts to maintain; parallel neutral paths if a bond is left in place"),
            ("Recommendation", "**Use Concept A**", "")]
    return "\n".join([
        "## 3. Transfer-switch concepts (owner decision at 30 %)", "",
        "Two concepts are drawn on E-601. Both use separate emergency (ATS-E, Article 700) and optional standby "
        "(ATS-S, Article 702) transfer switches on one generator, with ATS-E given priority (700.4(B)).",
        "",
        table(["Criterion", "Concept A: 3-pole, solid neutral", "Concept B: 4-pole, switched neutral"], rows),
        "",
        "With 3-pole switches the neutral runs solid from the service to the generator, so the generator is not a "
        "separately derived system and must **not** have a neutral-to-ground bond. A bond at both ends would put "
        "neutral current on the grounding conductors and raceways (250.24(A)(5), 250.142). Concept A is simpler and "
        "has no need for ground-fault protection at 208 V. The recommendation is Concept A.",
        "",
        "**Shown on:** E-601 (30 % concepts), E-103 and E-501 detail 1 from 60 % on.", ""])


def sec_fault(M, st):
    f2, f3 = M["fault"], M["fault300"]
    spec = JM.panel_spec(st, M)
    rows = []
    for bus in ("MSB", "LP-1", "PP-1", "EVP-1", "ATS-S", "SP-1", "ATS-E", "EP-1", "RTU-1", "FIP-1"):
        p2, p3 = f2["points"][bus], f3["points"][bus]
        if bus == "MSB":
            rating = "42 kA fully rated" if JM.fixed(st) else "42 kA"
        elif bus in spec:
            rating = f"{spec[bus]['aic'] // 1000} kA"
            if bus == "EP-1" and JM.fixed(st):
                rating = "200 kA (Class CF fuses)"
        elif bus.startswith("ATS"):
            rating = "22 kA withstand"
        else:
            rating = "5 kA SCCR (unit nameplate)"
        rows.append((bus, p2["upstream"], f"{p2['f']:.3f}", f"{p2['M']:.3f}", kA(p2["total"]), kA(p3["total"]),
                     rating))
    g = M["gen"]
    shown = ("**Shown on:** E-601 (available fault current at each bus and the 110.24 marking), E-602 (panel "
             "ratings), the specifications (26 24 13, 26 24 16, 26 36 00 withstand ratings)."
             if JM.fixed(st) else
             "**Shown on:** the equipment ratings on E-602. The 60 % one-line does not yet show these values "
             "(review comment 1).")
    return "\n".join([
        "## 4. Short-circuit study (point-to-point)", "",
        f"**Inputs.** National Grid transformer T-1: {f2['xfmr_kva']:.0f} kVA, {f2['z']} % impedance, taken at "
        f"90 % of nameplate impedance for the manufacturing tolerance, with an infinite primary. Because the 800 A "
        f"service may lead National Grid to install a larger unit, a {f3['xfmr_kva']:.0f} kVA, {f3['z']} % case is "
        f"run as well and equipment is rated for the higher of the two. "
        + ("National Grid's answer after the 60 % review (fictional) keeps T-1 and reserves a change to 300 kVA "
           "on the same pad if demand grows, so both cases stand. " if JM.fixed(st) else "")
        + f"Motor contribution: 4 x the full-load "
        f"current of the running motors ({f2['i_m']:.0f} A). Conductor constants (C values) for copper in "
        "nonmagnetic (PVC) or steel (EMT) raceway from the Eaton/Bussmann point-to-point tables.",
        "",
        "**Method.** I(sc) at the transformer = FLA x 100 / (Z x 0.9). At each bus, f = 1.732 x L x I / (C x n x V) "
        "and M = 1 / (1 + f); the bus current is M times the upstream value, plus the motor contribution.",
        "",
        table(["Item", f"{f2['xfmr_kva']:.0f} kVA", f"{f3['xfmr_kva']:.0f} kVA"], [
            ("Transformer full-load current", f"{f2['fla']:.0f} A", f"{f3['fla']:.0f} A"),
            ("Bolted fault at the secondary terminals", kA(f2["i_x"]), kA(f3["i_x"])),
            ("Motor contribution", f"{f2['i_m']:.0f} A", f"{f3['i_m']:.0f} A")], ["l", "r", "r"]),
        "",
        table(["Bus", "Fed from", "f (225 kVA)", "M (225 kVA)", "Available, 225 kVA", "Available, 300 kVA",
               "Equipment rating"], rows, ["l", "l", "r", "r", "r", "r", "l"]),
        "",
        f"Every rating exceeds the higher case by at least 10 %. The generator alone delivers about "
        f"{kA(g['i_fault'])} subtransient at its terminals ({g['kw']} kW, X\"d = {JM.XD_2PRIME} per unit assumed), "
        "far below the utility case, so the utility case sets the ratings.",
        "",
        f"**Service marking (110.24(A)).** The MSB is field-marked with the maximum available fault current, "
        f"{kA(f3['points']['MSB']['total'])}, and the date of the calculation ({JM.STAGE_DATE[st]}). The marking is "
        "updated whenever National Grid changes the transformer.",
        "",
        "**Cross-check.** Eaton's FC2 app uses the same point-to-point method; enter the transformer and feeder data "
        "above into FC2 and compare before the 100 % set is sealed (open item for the reviewer, not run here).",
        "",
        shown, ""])


def _cross(I, t_arr, t):
    """Smallest current at which a falling curve is at or below time t."""
    ok = ~np.isnan(t_arr) & (t_arr <= t)
    return I[np.argmax(ok)] if ok.any() else None


def tcc_figure(path, title, devices, marks, note=None):
    """devices: (tag, legend label, device); marks: (current, label, side L/R, time); note: (x, y, text, (ax, ay)) or None."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    colors = ["#257de0", "#f47230", "#00b894", "#f2a600"]       # categorical slots 1-4, validated (light)
    ink, ink2 = "#191919", "#5c5c5c"
    fig, ax = plt.subplots(figsize=(8.0, 6.6), dpi=150)
    I = np.logspace(1, 5, 800)
    curves = []
    for k, (tag, label, dev) in enumerate(devices):
        c = colors[k]
        tmin = np.array([JM.tcc(dev, i, "min") or np.nan for i in I], dtype=float)
        tclr = np.array([JM.tcc(dev, i, "clear") or np.nan for i in I], dtype=float)
        ax.fill_between(I, tmin, tclr, color=c, alpha=0.12, lw=0)
        ax.plot(I, tmin, color=c, lw=1.2, ls="--")
        ax.plot(I, tclr, color=c, lw=2)
        curves.append((tag, tmin, tclr))
    # direct labels: put each tag beside its band (right of the clearing curve or left of the minimum curve),
    # at the time where the free space next to the band is widest
    used = []
    for k, (tag, tmin, tclr) in enumerate(curves):
        need = 0.06 + 0.042 * len(tag)                      # decades of current the tag needs
        best = None
        for t in np.logspace(np.log10(0.6), np.log10(400), 60):
            if any(abs(np.log10(t / u)) < 0.3 for u in used):
                continue
            xr, xl = _cross(I, tclr, t), _cross(I, tmin, t)
            if xr is None or xl is None:
                continue
            xn, xp = 1e5, 10.0
            for j, (_, tm2, tc2) in enumerate(curves):
                if j == k:
                    continue
                a_, b_ = _cross(I, tm2, t), _cross(I, tc2, t)
                if a_ is not None and a_ > xr * 1.02:
                    xn = min(xn, a_)
                if b_ is not None and b_ < xl / 1.02:
                    xp = max(xp, b_)
            for side, gap in (("R", np.log10(xn / xr) - need), ("L", np.log10(xl / xp) - need)):
                score = min(gap, 0.25) - 0.02 * abs(np.log10(t) - 1.3)
                if best is None or score > best[0]:
                    best = (score, t, side, xr if side == "R" else xl)
        if best:
            _, t, side, x = best
            used.append(t)
            ax.text(x * (1.12 if side == "R" else 1 / 1.12), t, tag, fontsize=8.5, color=ink, fontweight="bold",
                    va="center", ha="left" if side == "R" else "right",
                    bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.85))
    for x, lab, side, y in marks:
        ax.axvline(x, color=ink2, lw=1, ls=":")
        ax.text(x * (1.05 if side == "R" else 0.95), y, lab, rotation=90, fontsize=8, color=ink2, va="bottom",
                ha="left" if side == "R" else "right")
    if note:
        x, y, txt, (axx, ayy) = note
        ax.annotate(txt, xy=(axx, ayy), xytext=(x, y), fontsize=8.5, color=ink, ha="left", va="center",
                    arrowprops=dict(arrowstyle="->", color=ink2, lw=1))
    handles = [Line2D([], [], color=colors[k], lw=2, label=lab) for k, (_, lab, _) in enumerate(devices)]
    handles += [Line2D([], [], color=ink2, lw=2, label="Solid: total clearing time"),
                Line2D([], [], color=ink2, lw=1.2, ls="--", label="Dashed: minimum melt or pickup")]
    ax.legend(handles=handles, fontsize=7.5, loc="upper right", frameon=True, facecolor="white", edgecolor="none",
              framealpha=0.92)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(10, 1e5)
    ax.set_ylim(0.005, 1000)
    ax.set_xlabel("Current at 208 V (A)", color=ink)
    ax.set_ylabel("Time (s)", color=ink)
    ax.set_title(title, fontsize=11, loc="left", color=ink)
    ax.grid(True, which="both", color="#e6e6e6", lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def tcc_cb_gs(path):
    """CB-GS at the bid set's 6 x and the addendum's 3 x short-time pickup, against what GEN-1 can sustain."""
    M = JM.model(JM.ADDENDUM)
    g, c = M["gen"], JM.cb_gs_check(M)
    tcc_figure(path, "CB-GS, 100 A LSI: short-time pickup 6 x (bid set) and 3 x (Addendum No. 1)",
               [("6 x", "Bid set: short-time pickup 6 x (600 A)", JM.devices("100", g)["cb_gs"]),
                ("3 x", "Addendum No. 1: short-time pickup 3 x (300 A)", M["devices"]["cb_gs"])],
               [(c["load"], f"Largest load, motors starting {c['load']:.0f} A", "L", 0.012),
                (g["i_sustained"], f"GEN-1 sustained fault {g['i_sustained']:.0f} A", "R", 0.012)])


def tcc_stage(st):
    """The stage whose time-current figures apply: the emergency system's devices are final from 90 % on."""
    return "90" if JM.fixed(st) else st


def make_tccs():
    figs = {}
    tcc_cb_gs(ROOT / "calcs" / "figures" / f"tcc-{JM.ADDENDUM}-cb-gs.png")
    for st in ("60", "90"):
        M = JM.model(st)
        dv, g = M["devices"], M["gen"]
        fp = M["fault"]["points"]
        note_n = note_g = None
        if st == "60":
            normal = [("20 A TM", "EP-1 branch, 20 A thermal-magnetic", dv["ep1_branch"]),
                      ("60 A TM", "EP-1 main and MSB feeder, 60 A TM (same curve)", dv["ep1_main"]),
                      ("800 A LSI", "MSB main, 800 A LSI", dv["msb_main"])]
            gen = [("20 A TM", "EP-1 branch, 20 A thermal-magnetic", dv["ep1_branch"]),
                   ("60 A TM", "EP-1 main, 60 A thermal-magnetic", dv["ep1_main"]),
                   ("100 A TM", "CB-GE, 100 A thermal-magnetic", dv["cb_ge"])]
            note_n = (900, 0.12, "Bands overlap:\nnot selective", (2500, 0.016))
            note_g = (4500, 0.15, "Bands overlap:\nnot selective", (9000, 0.016))
        else:
            normal = [("20 A CF", "EP-1 branch, 20 A Class CF fuse", dv["ep1_branch"]),
                      ("40 A J", "ATS-E feed, 40 A Class J fuse (2:1 ratio)", dv["ats_e_feed"]),
                      ("800 A LSI", "MSB main, 800 A LSI (ERMS off)", dv["msb_main"])]
            gen = [("20 A CF", "EP-1 branch, 20 A Class CF fuse", dv["ep1_branch"]),
                   ("40 A LSI", "CB-GE, 40 A LSI, short-time 0.3 s, inst. off", dv["cb_ge"])]
        p1 = ROOT / "calcs" / "figures" / f"tcc-{st}-normal.png"
        p2 = ROOT / "calcs" / "figures" / f"tcc-{st}-generator.png"
        tail = ": review comment 2" if st == "60" else ""
        tcc_figure(p1, f"{st}% devices, normal source (utility){tail}", normal,
                   [(fp["EP-1"]["total"], f"EP-1 bus {kA(fp['EP-1']['total'])}", "L" if st == "60" else "R", 0.45),
                    (fp["ATS-E"]["total"], f"ATS-E {kA(fp['ATS-E']['total'])}", "R", 0.45)], note_n)
        tcc_figure(p2, f"{st}% devices, generator source ({g['kw']} kW){tail}", gen,
                   [(g["i_sustained"], f"Sustained 3 x rated {g['i_sustained']:.0f} A", "L" if st == "60" else "R",
                     2.0 if st == "60" else 0.45),
                    (g["i_fault"], f"GEN-1 subtransient {kA(g['i_fault'])}", "R", 0.45)], note_g)
        figs[st] = (p1.name, p2.name)
    return figs


def sec_coord(M, st):
    dv = M["devices"]
    rows = []
    for r in M["selectivity"]:
        at = r["at"]
        res = ("Selective (manufacturer's 2:1 fuse ratio)" if at == "ratio" else
               f"Selective up to {kA(r['i_max'])}" if r["ok"] else f"**Not selective** above about {at:.0f} A")
        rows.append((r["source"], r["down"], r["up"], kA(r["i_max"]), res))
    settings = [
        ("MSB main", dv["msb_main"]["desc"], "LT 1.0 x In; STPU 6 x; STD 0.3 s (I2t off); INST 12 x; ERMS INST 2 x "
                                              "when switched on"),
        ("ATS-E feeder (MSB)", dv["ats_e_feed"]["desc"], "60 A fused switch, Class J time-delay 40 A"),
        ("CB-GE (on GEN-1)", dv["cb_ge"]["desc"], "LT 1.0 x In; STPU 8 x; STD 0.3 s (I2t off); INST off"),
        ("CB-GS (on GEN-1)", dv["cb_gs"]["desc"], f"LT 1.0 x In; STPU {dv['cb_gs'].get('Isd', '-')} x; STD 0.3 s; INST off"),
        ("EP-1 branches", dv["ep1_branch"]["desc"], "Fusible panelboard, Class CF time-delay, 20 A"),
    ]
    gs_text = []
    if JM.corrected(st):
        c, g = JM.cb_gs_check(M), M["gen"]
        gs_text = [
            f"**CB-GS's short-time pickup (Addendum No. 1).** The bid set had CB-GS at 6 x, {c['pickup_old']:.0f} A. GEN-1 "
            f"starts a bolted fault at {kA(g['i_fault'])}, but its current falls below {c['pickup_old']:.0f} A in about "
            f"{c['t_below'] * 1000:.0f} ms and settles at {g['i_sustained']:.0f} A, so the breaker would wait on its "
            f"long-time band, about {c['t_old']:.0f} s. At 3 x, {c['pickup_new']:.0f} A, the sustained current is above the "
            f"pickup with tolerance and the breaker clears in about {c['t_new']:.2f} s. The largest load it carries, every "
            f"standby load running plus the largest starting step, is about {c['load']:.0f} A, under half the new pickup.",
            "",
            "The lower setting has one cost. Between about 270 and 360 A a fault on the 30 A feeder to FIP-1 can open CB-GS "
            "before the feeder breaker. SP-1 is optional standby (Article 702), which has no selective coordination rule, "
            "and a generator breaker that clears a fault matters more here. Confirm both settings with the generator's "
            "decrement curve and the breaker's curves (26 05 73.16).",
            "",
            f"![CB-GS at 6 x and 3 x short-time pickup](figures/tcc-{JM.ADDENDUM}-cb-gs.png)",
            ""]
    return "\n".join([
        "## 5. Selective coordination of the emergency system (700.32)", "",
        "**Inputs.** The overcurrent devices on both sources of EP-1, the available fault current at each device "
        "([[sec:fault]]) and the generator's subtransient and sustained short-circuit current ([[sec:gen]]).",
        "",
        "**Method.** For each pair of devices in series, the downstream device must clear before the upstream device "
        "starts to open, at every current up to the fault current available at the downstream device (700.32). "
        "Breaker bands use representative long-time, short-time and instantaneous characteristics with "
        "manufacturing tolerances; fuse pairs use the manufacturer's published selectivity ratio (2:1 for "
        "time-delay Class J upstream of Class CF). The contractor's coordination study (26 05 73.16) repeats this "
        "with the manufacturer's software and the actual devices before the equipment is released for "
        "manufacture.",
        "",
        table(["Source", "Downstream device", "Upstream device", "Fault current", "Result"], rows),
        "",
        f"![Time-current curves, normal source](figures/tcc-{tcc_stage(st)}-normal.png)",
        "",
        f"![Time-current curves, generator source](figures/tcc-{tcc_stage(st)}-generator.png)",
        "",
        "**Why it works.** Thermal-magnetic breakers cannot coordinate here: at the generator's limited fault "
        "current, the instantaneous trips of a 60 A main and a 100 A generator breaker overlap the 20 A branch "
        "breaker's (the 60 % design, review comment 2). Fuses on the emergency side current-limit, so a 2:1 ratio "
        "is enough, and the generator breaker has no instantaneous trip and a 0.3 s short-time delay, which is "
        "longer than any Class CF fuse takes to clear the 1.2 kA the generator can deliver. On the utility side the "
        "MSB main's instantaneous pickup (12 x 800 A = 9.6 kA) is above the fault current at ATS-E, so a fault on "
        "the emergency system cannot trip it instantaneously.",
        "",
        *gs_text,
        "**Maintenance mode.** ERMS is provided by choice: 240.87 asks for a method to reduce clearing time only where "
        "the breaker can be set at 1,200 A or more. While it is switched on, the MSB main trips instantaneously above about "
        "1.6 kA and is no longer selective with the 40 A fuses. ERMS is used only while a qualified person works "
        "on the energized switchboard; if the main opens, ATS-E transfers EP-1 to GEN-1 within 10 seconds.",
        "",
        "**Device settings for the specifications:**",
        "",
        table(["Device", "Type", "Settings"], settings),
        "",
        "**Shown on:** E-601 (devices), E-602 (EP-1 fusible schedule), 26 24 13, 26 24 16, 26 28 16 and 26 36 00 "
        "(settings), 26 05 73.16 (study requirements).", ""])


def sec_arc(M, st):
    af, erms = M["arcflash"], M["arcflash_erms"]
    rows = []
    for bus, r in af.items():
        if bus == "MSB":
            r2 = erms["MSB"]
        rows.append((bus, f"{r['ibf']:.1f}", f"{r['iarc']:.2f}", r["device"].replace(" in fused switch", ""),
                     f"{r['t1'] * 1000:.0f} ms" if r["t1"] < 1.99 else "2 s (cap)",
                     f"{r['dist'] / 25.4:.0f}", f"{r['e_cal']:.2f}", f"{r['afb'] / 25.4:.0f}", r["case"],
                     JM.ppe_category_note(r["e_cal"])))
        if bus == "MSB":
            rows.append(("MSB, ERMS on", f"{r2['ibf']:.1f}", f"{r2['iarc']:.2f}", "800 A LSI, ERMS INST 2 x",
                         f"{r2['t1'] * 1000:.0f} ms", f"{r2['dist'] / 25.4:.0f}", f"{r2['e_cal']:.2f}",
                         f"{r2['afb'] / 25.4:.0f}", r2["case"], JM.ppe_category_note(r2["e_cal"])))
    m = af["MSB"]
    afg = M.get("arcflash_gen", {})
    gen_rows, gov_gen, low = [], [], []
    for bus, g in afg.items():
        u = af[bus]["e_cal"]
        src = "Generator" if g["e_cal"] > u else "Utility"
        if src == "Generator":
            gov_gen.append(bus)
        if not g["in_range"]:
            low.append(bus)
        gen_rows.append((bus, f"{g['ibf0']:.2f}", f"{g['ibf_end']:.2f}", f"{g['iarc_end']:.2f}",
                         g["device"].replace(" on GEN-1", ""), "2 s (cap)" if g["capped"] else f"{g['t'] * 1000:.0f} ms",
                         f"{g['e_cal']:.2f}", f"{g['afb'] / 25.4:.0f}", f"{u:.2f}", src))
    worst = max(afg.values(), key=lambda g: g["e_cal"]) if afg else None
    gen_text = (
        f"On generator power the arcing current at {andlist(gov_gen)} is too low to reach the instantaneous or "
        "short-time pickup of the clearing device, and its long-time band needs more than 2 s, so the arc runs to "
        "the 2 s cap. The incident energy there is "
        "higher than on utility power, so **the generator case governs those buses** and their labels carry the "
        f"generator value. The highest is {worst['e_cal']:.2f} cal/cm2 at {worst['bus']}"
        + (", above 1.2 cal/cm2, so arc-rated PPE is needed there on either source until the devices change."
           if worst["e_cal"] > 1.2 else ", still below 1.2 cal/cm2.")
        + (" The utility case still governs " + andlist([b for b in afg if b not in gov_gen]) + "."
           if len(gov_gen) < len(afg) else "")
        + (f" **Limits:** at {andlist(low)} the bolted current falls below 0.5 kA, the bottom of the IEEE "
           "1584-2018 range, before the 2 s cap; those values are extrapolated. The decrement constants are typical, "
           "not GEN-1's. Both stay open until the generator vendor's decrement curve and the breaker's trip curve "
           "are entered in the 26 05 73.19 study; the labels for these buses are to be issued from that study."
           if low else " The decrement constants are typical, not GEN-1's; confirm with the vendor's decrement curve.")
    ) if afg else ""
    return "\n".join([
        "## 6. Arc-flash hazard analysis (IEEE 1584-2018, NFPA 70E)", "",
        "**Inputs.** Bolted fault currents from [[sec:fault]] (both transformer cases on utility power; the generator "
        "case is computed separately below), the "
        "clearing times of the protective devices in [[sec:coord]], and IEEE 1584-2018 equipment classes: switchboard VCB, 32 mm gap, "
        "508 mm enclosure, 610 mm (24 in.) working distance; panelboards VCB, 25 mm gap, 355 x 305 x 250 mm "
        "(FIP-1 is a shallow enclosure), 457 mm (18 in.) working distance.",
        "",
        "**Method.** The IEEE 1584-2018 model at 208 V: intermediate arcing currents at 600 V, interpolated to "
        "208 V, with the arcing-current variation factor for the reduced current. The clearing time is read from "
        "the device curve at both the full and the reduced arcing current, incident energy is computed for both and "
        "the larger is kept, for each transformer case. Times are capped at 2 s (IEEE 1584-2018, B.1.2). The model "
        "used here reproduces the standard's low-voltage worked example (Annex D.2). The motor contribution "
        "(about 0.4 kA) is left out of the arcing current because it decays within a few cycles; leaving it out "
        "lowers the arcing current and lengthens the breaker clearing times, the conservative direction here. At "
        "the MSB it changes the result by less than 2 %.",
        "",
        table(["Bus", "Bolted kA", "Arcing kA", "Clearing device", "Time", "Working distance (in.)",
               "Incident energy (cal/cm2)", "Arc-flash boundary (in.)", "Governing case", "PPE"], rows,
              ["l", "r", "r", "l", "r", "r", "r", "r", "l", "l"]),
        "",
        "**Notes.**",
        "",
        f"1. The MSB is worse with the smaller transformer: at 225 kVA the reduced arcing current "
        f"({m['iarc_min']:.1f} kA) falls below the main's instantaneous pickup with tolerance, so the arc lasts "
        "the full 0.35 s short-time band. ERMS brings the MSB to about 1.1 cal/cm2 while it is on.",
        "2. The line side of the MSB main is cleared only by the utility's primary fuse, whose curve National Grid "
        "has not supplied; with the 2 s cap it is above 40 cal/cm2. The label says no energized work there.",
        "3. FIP-1's bolted fault current is about 1 kA. IEEE 1584-2018 notes that sustained arcs are possible but "
        "less likely below 2 kA at 240 V or less; the value is reported, not discounted.",
        "4. The buses that can be fed from GEN-1 are checked on generator power below. Lower fault current does not "
        "mean lower incident energy: it can push the arcing current below a device's short-time or instantaneous "
        "pickup, and the arc then lasts much longer.",
        "",
        "**On generator power.** GEN-1 is "
        f"{M['gen']['kw']} kW ({M['gen']['i_rated']:.0f} A rated). Its fault current decays from the subtransient "
        f"value (X''d = {JM.XD_2PRIME}) through the transient value (X'd = {JM.XD_PRIME}) to a sustained "
        f"{JM.GEN_SUSTAIN:.0f} x rated, held by the permanent-magnet excitation, with time constants "
        f"T''d = {JM.GEN_T2 * 1000:.0f} ms and T'd = {JM.GEN_T1 * 1000:.0f} ms (typical values, assumed). The study "
        "steps through the fault one millisecond at a time: the bolted current at the bus is recomputed from the "
        "decrement curve, then the IEEE 1584-2018 arcing current, the incident-energy rate, and the device's "
        "progress toward clearing (the sum of dt over its clearing time at that current). This is done for Iarc "
        "and Iarc,min, and the larger energy is kept. The 2 s cap applies.",
        "",
        table(["Bus", "Bolted kA at fault start", "Bolted kA at clearing", "Arcing kA at clearing",
               "Clearing device", "Time", "Incident energy (cal/cm2)", "Arc-flash boundary (in.)",
               "Utility case (cal/cm2)", "Governing source"], gen_rows,
              ["l", "r", "r", "r", "l", "r", "r", "r", "r", "l"]),
        "",
        gen_text,
        "",
        "**Labels (NFPA 70E 130.5(H)).** NEC 110.16(B) asks for a detailed label only on equipment rated 1,000 A or "
        "more, so at 800 A these are provided by choice. Each label carries the larger result of the utility and "
        "generator cases. It gives the nominal voltage (208Y/120 V), the "
        "available fault current, the clearing time of the protective device, the date of the study, the "
        "incident energy and its working distance, the arc-flash boundary, the limited approach boundary "
        "(3 ft 6 in. for exposed fixed parts) and the restricted approach boundary (1 ft 0 in.). Example for the "
        "MSB load side:",
        "",
        "```",
        "WARNING - ARC FLASH AND SHOCK HAZARD",
        f"Equipment: MSB (load side)     Nominal voltage: 208Y/120 V",
        f"Available fault current: {kA(M['fault300']['points']['MSB']['total'])}   "
        f"Clearing time: 0.35 s (800 A LSI, ERMS off)",
        f"Incident energy: {m['e_cal']:.1f} cal/cm2 at 24 in.   Arc-flash boundary: {m['afb'] / 25.4:.0f} in.",
        f"With ERMS on: {erms['MSB']['e_cal']:.1f} cal/cm2 at 24 in., boundary {erms['MSB']['afb'] / 25.4:.0f} in.",
        "Limited approach 3 ft 6 in.   Restricted approach 1 ft 0 in.",
        f"Study date: {JM.STAGE_DATE[st]}   Review the study every 5 years or after any change (130.5(G))",
        "```",
        "",
        "**Shown on:** label content in 26 05 53 and 26 05 73.19; E-401 (label locations).", ""])


def sec_gen(M, st):
    g = M["gen"]
    rows = [(n, d, f"{k:.1f}", f"{dp * 100:.1f} %") for n, d, k, dp in g["steps"]]
    worst = max(g["steps"], key=lambda s: s[3])
    L, W = g["footprint"]
    out = ["## 7. Generator sizing (NFPA 110)", "",
           "**Inputs.** The standby and emergency load lists (E-604): radio and IT UPS and cooling unit, fuel island "
           "pumps and electronics, overhead doors, unit heater blowers, exhaust fans, egress lighting, exit signs "
           "and the fire alarm panel. Motor starting kVA from NEC Table 430.251(B) locked-rotor currents. Alternator "
           f"transient reactance X'd = {JM.XD_PRIME} per unit (typical; confirm with the manufacturer). Dip limit "
           f"{JM.DIP_LIMIT * 100:.0f} %.",
           ""]
    if JM.fixed(st):
        out += ["**Method.** The loads start in steps: ATS-E first (NFPA 110 Type 10, within 10 s), then ATS-S, "
                "then a load sequencer brings on the exhaust fans and the unit heater blowers; door operators run one "
                "at a time. Voltage dip at each step: dip = X'd S / (1 + X'd S), with S the step kVA over the "
                "alternator kVA. The generator is the smallest standard size whose dip stays under the limit at "
                "every step and whose running load stays under 80 % of rating."]
    else:
        out += ["**Method (60 %).** Every load was assumed to start at once, and the generator was sized so its "
                "kVA covered the total starting kVA (review comment 3 asks for starting steps instead)."]
    out += ["", table(["Step", "Loads", "Starting kVA", "Voltage dip"], rows, ["c", "l", "r", "r"]), "",
            table(["Result", "Value"], [
                ("Running load", f"{g['run_kva']:.1f} kVA, {g['run_kw']:.1f} kW"),
                ("Generator", f"**{g['kw']} kW / {g['kva']:.0f} kVA**, 208Y/120 V, diesel"),
                ("Running load as a share of rating", f"{g['load_pct']:.0f} %"),
                ("Largest step", f"Step {worst[0]}: {worst[2]:.1f} kVA, dip {worst[3] * 100:.1f} %"),
                ("NFPA 110 classification", g["nfpa110"]),
                ("Fuel use at full load", f"{g['gph']} gal/h"),
                ("Fuel required", f"{g['hours_target']} h x {g['gph']} gal/h x {JM.FUEL_MARGIN} (NFPA 110 5.5.3) = "
                                  f"{g['need']:.0f} gal" if JM.corrected(st) else
                                  f"{g['hours_target']} h x {g['gph']} gal/h" + (" / 0.95 usable" if JM.fixed(st) else " (nominal tank volume)")),
                ("Sub-base tank", f"**{g['tank']} gal** nominal, {g['hours']:.1f} h at full load"),
                ("Enclosure footprint (typical)", f"{L} x {W} ft"),
                ("Tank height / pad / breaker centerline / top", f"{g['tank_ht_in']} in. / {g['pad_in']} in. / "
                                                                 f"{g['breaker_in']} in. / {g['top_in']} in."),
                ("Subtransient fault current at the terminals", kA(g["i_fault"])),
            ], ["l", "l"]), ""]
    if JM.fixed(st):
        tank_text = (
            f"NFPA 110 5.5.3 asks for a main tank that holds at least 133 % of the fuel for the class, {g['need']:.0f} gal "
            f"for 48 hours, so Addendum No. 1 raises the tank from 175 to {g['tank']} gal, the next standard size. The tank is "
            f"{g['tank_ht_in'] - JM.model('100')['gen']['tank_ht_in']} in. taller; the output breaker's handle, "
            f"{g['breaker_in']} in. above grade, stays under the 79 in. limit "
            "(240.24(A)). The rule was read in secondary sources, not in the standard itself; confirm it there before the "
            "tank is released." if JM.corrected(st) else
            "The 48-hour tank is the "
            "same nominal size as at 60 % because the smaller generator burns less than half the fuel; it is "
            "taller because the footprint is smaller, and the output breaker stays well under the 79 in. "
            "handle limit (240.24(A)).")
        out += ["The worst step stays under the 15 % limit with a 40 kW set, and the running load is about 57 % of "
                "rating, which avoids light-load wet stacking during the monthly exercise. " + tank_text,
                "",
                "**Petroleum bulk storage (6 NYCRR Part 613).** The facility is already a registered petroleum bulk "
                "storage facility (its fuel island tanks exceed 110 gallons, 613-1.3). " + f"The new {g['tank']} gallon sub-base "
                "tank is also over 110 gallons, so the owner must notify DEC at least 30 days before it is installed "
                "(613-1.9(h)) and obtain a revised registration certificate before the tank first receives fuel "
                "(613-1.9(a)). The added capacity may move the facility into a higher fee tier at renewal. These "
                "steps are listed in 01 10 00.01 and on E-501.",
                "",
                "**Cross-check.** The brief calls for the manufacturer's sizing software. The submittal for 26 32 "
                "13.13 must include the manufacturer's run with these steps; if its dip at any step exceeds 15 %, "
                "the next size up (50 kW) fits the same pad.", ""]
    out += ["**Shown on:** E-501 detail 1 (pad, tank, heights), E-604 (steps and sizing), E-605 (sequencer), "
            "E-601.", ""]
    return "\n".join(out)


def sec_temporary(M):
    f = M["feeders"]["GEN-ATS-E"]
    return "\n".join([
        "## 7. Temporary generator connection (700.3(F))", "",
        "**Why.** The emergency system has one alternate source, GEN-1. 700.3(F) asks for a permanent means to connect "
        "a portable or temporary source while that generator is out of service for maintenance or repair. The bid set had "
        "none; Addendum No. 1 adds it.",
        "",
        f"**Design.** TGC-1, a NEMA 3R cabinet outside room 102, holds a 60 A, 3-pole, double-throw manual transfer switch "
        f"(MTS-1) with a solid neutral in the {f['ocpd']} A feeder from CB-GE to ATS-E, and five color-coded cam-type "
        "inlets (three phases, neutral, ground) with 40 A Class J time-delay fuses in the temporary source's phases.",
        "",
        table(["What 700.3(F) asks for", "How it is met"], [
            ("Connecting the temporary source needs no change to the permanent wiring", "Cam-type inlets on the cabinet"),
            ("The emergency loads transfer to it as 700.12 asks, within 10 s",
             "A second engine-start contact on ATS-E goes to TGC-1, so a loss of power starts the temporary generator (E-605)"),
            ("Phase rotation and system bonding are marked at the connection",
             "Sign: A-B-C rotation; neutral bonded at the service, so the portable unit's neutral-to-ground bond is removed"),
            ("The two sources cannot feed each other", "One double-throw switch: only one position can be closed"),
            ("A contact signals away from the switch that the permanent source is disconnected",
             "MTS-1's auxiliary contact lights 'GEN-1 disconnected' on RA-1 in corridor 101 (E-605)"),
        ]),
        "",
        "**Start signal.** ATS-E calls for a generator by closing an engine-start contact, which is wired to GEN-1. A second "
        "contact is wired to two terminals beside the inlets, for the start input of the temporary generator. GEN-1's own "
        "start circuit is not touched. The temporary generator needs an automatic start, a battery charger and an engine "
        "heater. One without an automatic start has to run the whole time GEN-1 is out of service.",
        "",
        "**Coordination.** On the temporary source EP-1's 20 A Class CF fuses sit behind the same 40 A Class J fuses as on "
        "the normal source, so the 2:1 ratio holds (700.32). MTS-1 stays in the GEN-1 position in normal use, and moving it "
        f"does not affect ATS-E's transfer. The emergency load is {JM.emergency_kva(JM.ADDENDUM):.1f} kVA, small enough for "
        "a towable set of 10 kW or more.",
        "",
        "The wording of 700.3(F) was read in published code commentary, not in the code book itself.",
        "",
        "**Shown on:** ES-101 (keynote 11), E-601, E-604, E-605, 26 36 00.", ""])


def sec_vd(M, st):
    F = M["feeders"]
    frows = []
    for k in ("SERVICE", "LP-1", "PP-1", "EVP-1", "ATS-S", "SP-1", "ATS-E", "EP-1", "RTU-1", "FIP-1",
              "GEN-ATS-E", "GEN-ATS-S"):
        f = F[k]
        egc_note = ""
        if f.get("egc") and f.get("egc_base") and f["egc"] != f["egc_base"]:
            egc_note = f" (EGC up from #{f['egc_base']}, 250.122(B))"
        elif f["wire"] != f.get("base", f["wire"]) and f.get("egc") == f.get("egc_base"):
            egc_note = " (EGC not increased: review comment 6)" if not JM.fixed(st) else ""
        frows.append((k, f"{f['demand_amps']:.0f}", f"{f['ocpd']}", feeder_text(k, f) + egc_note,
                      f"{f['length']:.0f}", f"{f['vd']:.2f} %"))
    crow = []
    for c in sorted(M["circuits"], key=lambda c: -(c.vd_pct or 0))[:12]:
        feed = sum(F[k]["vd"] for k in PATH.get(c.panel, []))
        up = "" if c.wire == c.base_wire else f" (from #{c.base_wire})"
        crow.append((f"{c.panel}-{c.num}", c.desc, f"{c.length:.0f}", f"{wire(c.wire)}{up}, {wire(c.egc)} G",
                     f"{c.vd_pct:.2f} %", f"{feed + c.vd_pct:.2f} %"))
    worst_total = max(sum(F[k]["vd"] for k in PATH.get(c.panel, [])) + (c.vd_pct or 0) for c in M["circuits"])
    return "\n".join([
        "## 8. Voltage drop", "",
        "**Inputs.** Calculated load on each feeder and branch circuit (E-602), routed lengths measured on the "
        "plans (E-102, ES-101), copper at 75 C, power factor 0.90, Chapter 9 Table 9 resistance and reactance.",
        "",
        "**Method.** VD = 1.732 (or 2 for single-phase) x I x L x Z(eff) / V, with Z(eff) = R cos(theta) + "
        "X sin(theta). Targets: 2 % on feeders, 3 % on branch circuits, 5 % overall. Where a conductor is upsized "
        "for voltage drop, its equipment grounding conductor is increased in proportion to the circular-mil "
        "increase (250.122(B)).",
        "",
        "**Feeders:**",
        "",
        table(["Feeder", "Load (A)", "OCPD (A)", "Conductors and raceway", "Length (ft)", "VD"], frows,
              ["l", "r", "r", "l", "r", "r"]),
        "",
        "**Branch circuits with the highest drop:**",
        "",
        table(["Circuit", "Load", "Length (ft)", "Conductors", "Branch VD", "Total from the MSB"], crow,
              ["l", "l", "r", "l", "r", "r"]),
        "",
        f"Worst total from the MSB to any outlet: **{worst_total:.2f} %** (limit 5 %).",
        "",
        "**Shown on:** E-604 (feeder schedule and VD summary), E-602 (wire sizes).", ""])


def sec_raceway(M, st):
    F = M["feeders"]
    rows = []
    for k in ("LP-1", "PP-1", "EVP-1", "ATS-S", "SP-1", "ATS-E", "EP-1", "RTU-1", "FIP-1", "GEN-ATS-E",
              "GEN-ATS-S"):
        f = F[k]
        n = {f["wire"]: 3 if k in NO_NEUTRAL else 4}
        if f.get("egc"):
            n[f["egc"]] = n.get(f["egc"], 0) + 1
        area = sum(JM.D.AREA_THHN[s] * q for s, q in n.items())
        table40 = dict(JM.D.PVC40 if f["route"] == "PVC" else JM.D.EMT40)
        full = table40[f["conduit"]] / 0.40
        rows.append((k, " + ".join(f"{q} {wire(s)}" for s, q in n.items()), f"{area:.3f}",
                     f"{f['conduit']} in. {f['route']}", f"{area / full * 100:.0f} %"))
    ad = JM.corrected(st)
    if ad:
        for r in JM.ev_conduits(st, M["circuits"]):
            rows.append((f"{r['tag']} ({', '.join(r['pair'])})", " + ".join(f"{q} {wire(s)}" for s, q in r["phase"].items())
                         + f" + 1 {wire(r['egc'])} G", f"{r['area']:.3f}", f"{r['size']} in. PVC", f"{r['fill'] * 100:.0f} %"))
        ev_text = [
            "**EV branch circuits.** Each PVC conduit EV-C1 to EV-C4 carries the four 2-pole circuits of two pedestals and "
            "one shared EGC sized for the largest of them (250.122(C)). The circuits to EVC-6, EVC-7 and EVC-8 are #4 for "
            "voltage drop, with #4 EGCs (250.122(B)), so the bid set's 1-1/4 in. would have been 42 % full in EV-C3 and 51 % "
            "in EV-C4, over the 40 % limit. Addendum No. 1 makes those two 1-1/2 in.; the EMT inside the building follows the "
            "same sizes. Eight current-carrying conductors take the 70 % adjustment (310.15(C)(1)): #6 THWN-2 at 75 A (90 C "
            "column) x 0.70 = 52.5 A, above the 40 A breaker."]
        hh = JM.pull_box(angle=("2", ["1-1/2", "1-1/2"]))
        hh_row = ("Angle pull at EV handholes, 2 in. future conduit with two 1-1/2 in.",
                  "6 x 2 in. + 1.5 + 1.5 in. (314.28(A)(2))", f"{hh:.1f} in.")
    else:
        ev_text = [
            "**EV branch circuits.** Two pedestals share each 1-1/4 in. PVC conduit (EV-C1 to EV-C4): four 2-pole "
            "circuits, 8 current-carrying #6 conductors plus #8 EGCs. Eight conductors take the 70 % adjustment "
            "(310.15(C)(1)): #6 THWN-2 at 75 A (90 C column) x 0.70 = 52.5 A, above the 40 A breaker, and the 75 C "
            "terminations still allow 65 A. Circuits EVC-6 to EVC-8 on Alternate E-1 are #4 for voltage drop.",
            *(["", "**Not checked here:** the fill of EV-C3 and EV-C4 with those #4 circuits. It is over 40 % in 1-1/4 in.; "
               "[Addendum No. 1](addendum-01-study-package.md) corrects the size."] if JM.fixed(st) else [])]
        hh_row = ("Angle pull at EV handholes, 2 in. future conduit with two 1-1/4 in.",
                  "6 x 2 in. + 1.25 + 1.25 in. (314.28(A)(2))", f"{JM.pull_box(angle=('2', ['1-1/4', '1-1/4'])):.1f} in.")
    svc = F["SERVICE"]
    a300 = 4 * JM.D.AREA_THHN["300"]
    return "\n".join([
        "## 9. Raceway, box and pull-box fill", "",
        "**Method.** Conduit fill by Chapter 9 Table 1 (40 % for three or more conductors) with THHN/THWN-2 areas "
        "from Table 5 and raceway areas from Table 4; device boxes by 314.16(B); pull boxes and handholes by "
        "314.28(A).",
        "",
        table(["Feeder", "Conductors", "Conductor area (in2)", "Raceway", "Fill"], rows,
              ["l", "l", "r", "l", "r"]),
        "",
        f"**Service lateral.** {svc['sets']} sets of 4 x 300 kcmil in 4 in. PVC Schedule 40 plus one spare, "
        f"concrete-encased under the slab: {a300:.2f} in2 in a 12.55 in2 raceway, "
        f"{a300 / 12.554 * 100:.0f} % fill.",
        "",
        *ev_text,
        "",
        table(["Pull point", "Rule", "Minimum size"], [
            ("Straight pull, 4 in. service conduits", "8 x 4 in. (314.28(A)(1))", f"{JM.pull_box('4'):.0f} in. long"),
            hh_row,
            ("Angle pull at FIP-1 junction, two 3/4 in. with one 1 in.", "6 x 1 in. + 0.75 + 0.75 in.",
             f"{JM.pull_box(angle=('1', ['3/4', '3/4'])):.1f} in."),
            ("Device box with a duplex receptacle, four #12 and EGC", "314.16(B)",
             f"{JM.box_fill(n_12=4, devices=1):.2f} in3 (use a 4 in. square, 1-1/2 in. deep box, 21 in3)"),
        ]),
        "",
        "Handholes HH-1 to HH-4 on ES-101 are 17 x 30 in. (Tier 15), above the angle-pull minimum.",
        "",
        "**Shown on:** E-604 (conduit sizes), ES-101 (EV conduit schedule, handholes), E-501 (duct bank).", ""])


def sec_ground(M, st):
    gr = JM.grounding(M)
    fx = JM.fixed(st)
    rows = [("Grounding electrode conductor to water pipe and building steel",
             f"{gr['total_kcmil']:.0f} kcmil service conductors, Table 250.66", f"#{gr['gec']} Cu"),
            ("Main bonding jumper", "250.28(D), Table 250.102(C)(1)", f"#{gr['mbj']} Cu"),
            ("Water-meter bonding jumper (survey item S-12)", "250.53(D)(1), 250.68(B)", f"#{gr['water_jumper']} Cu"),
            ("Bond to building steel", "250.104(C)", f"#{gr['building_steel']} Cu"),
            ("Ground rods (two, 8 ft apart; 6 ft is the minimum)", "250.53(A)(2), 250.66(A)",
             f"#{gr['rod_gec']} Cu"),
            ("Concrete-encased electrode", "Not accessible in the existing footings (250.50 Exception, E-103)", "Not used")
            if JM.corrected(st) else
            ("Concrete-encased electrode at the MSB pad", "250.52(A)(3), 250.66(B)", f"#{gr['ufer_gec']} Cu"),
            ("EGC, GEN-1 to ATS-E", "Table 250.122, 40 A", f"#{gr['gen_egc_e']} Cu"),
            ("EGC, GEN-1 to ATS-S", "Table 250.122, 100 A", f"#{gr['gen_egc_s']} Cu"),
            ("EGC, SP-1 to FIP-1 (upsized feeder)", "250.122(B)" if fx else "Table 250.122 (not increased at 60 %)",
             f"#{gr['fip_egc']} Cu" if fx else "#10 Cu"),
            ("Intersystem bonding termination", "250.94", "At the MSB")]
    gen_txt = ("**Generator.** With 3-pole transfer switches (Concept A) the neutral is solidly connected from the "
               "service to GEN-1, so GEN-1 is not a separately derived system: there is no neutral-to-ground bond "
               "and no grounding electrode conductor at the generator. Its frame is bonded through the feeder EGCs "
               "sized by 250.35(B) and Table 250.122, and the sign at the service lists both sources (700.7(B), "
               "702.7). A ground rod at the pad bonds the enclosure for lightning only (250.54)."
               if fx else
               "**Generator (60 %).** E-501 detail 1 bonds neutral to ground at GEN-1 while E-601 shows 3-pole "
               "transfer switches with a solid neutral. That combination puts neutral current on the grounding "
               "conductors (review comment 7).")
    return "\n".join([
        "## 10. Grounding and bonding", "",
        "**Method.** Grounding electrode conductor from Table 250.66 on the total service conductor area; main and "
        "supply-side bonding jumpers from Table 250.102(C)(1); equipment grounding conductors from Table 250.122, "
        "increased in proportion where the phase conductors were upsized (250.122(B)).",
        "",
        table(["Item", "Basis", "Size"], rows),
        "",
        gen_txt,
        "",
        "**Fuel island.** Dispenser and pump enclosures, the canopy steel, the e-stop stations and the metal "
        "conduits are bonded with #8 Cu through bonding-type locknuts or jumpers around the sealing fittings "
        "(514.16, 501.30(A)). The dispenser sump bond ties to the island grid (E-502 detail 7).",
        "",
        "**Shown on:** E-103, E-501 detail 7, E-502 detail 7, E-601.", ""])


def sec_lighting(M, st):
    L = JM.lighting(st)
    rows = []
    for r in L["rooms"]:
        fx = ", ".join(f"{n} {t}" for t, n in r["fixtures"].items())
        rows.append((r["num"], room_name(r["name"]), f"{r['area']:,.0f}", fx, f"{r['pbp_avg']:.0f}",
                     f"{r['pbp_min']:.0f}", f"{r['target']}", f"{r['llf']:.2f}", f"{r['watts']:,.0f}",
                     f"{r['lpd']:.2f}", f"{r['lpa']:.2f}"))
    eg = JM.egress_check(st)
    res = ("complies" if L["complies"] else "**does not comply** (review comment 8)")
    low = [r for r in L["rooms"] if r["pbp_avg"] < r["target"] - 0.5]
    low_text = ("Below target: " + "; ".join(f"room {r['num']}, {r['pbp_avg']:.0f} fc of {r['target']}" for r in low) + ". "
                "Reflected light, left out here, makes up a gap of about 1 fc in a light-colored office; confirm it in "
                "DIALux."
                + (" Room 103's gap is larger, and Addendum No. 1 adds a second strip there." if JM.fixed(st) and
                   any(r["num"] == "103" for r in low) else "")
                + (" The second strip in room 103 (Addendum No. 1) brings it from 16 fc to "
                   f"{next(r['pbp_avg'] for r in L['rooms'] if r['num'] == '103'):.0f} fc." if JM.corrected(st) else "")
                if low else "Every room meets its target.")
    return "\n".join([
        "## 11. Lighting", "",
        "**Inputs.** Luminaire photometry from the fixture schedule (E-603): lumens, input watts and a cosine-power "
        "intensity distribution for each type. Light loss factors: 0.81 in the garage (lamp lumen depreciation "
        "0.90 x dirt 0.90 for vehicle repair) and 0.85 elsewhere. Work plane 2.5 ft. Targets: 50 fc maintained in "
        "the repair bays and 30 fc in the offices (owner).",
        "",
        "**Method.** Point-by-point direct illuminance on a 2 ft grid in each room (inverse-square and cosine "
        "laws), times the light loss factor. Inter-reflections are left out, which understates the result a "
        "little. Lighting power is checked by the space-by-space method of the 2025 Energy Conservation "
        "Construction Code of New York State (ASHRAE 90.1-2022 Table 9.6.1 allowances).",
        "",
        table(["Room", "Name", "Area (ft2)", "Luminaires", "Avg fc", "Min fc", "Target fc", "LLF", "Watts",
               "W/ft2", "Allowed W/ft2"], rows, ["l", "l", "r", "l", "r", "r", "r", "r", "r", "r", "r"]),
        "",
        f"**Light levels.** {low_text}",
        "",
        f"**Lighting power:** {L['total_w']:,.0f} W installed against {L['total_allow']:,.0f} W allowed: {res}. "
        "The garage alone is slightly above its own allowance; the space-by-space method compares the building "
        "totals.",
        "",
        f"**Egress illumination on emergency power** (BCNYS 1008.3.5, NEC 700.16): average {eg['avg']:.1f} fc, "
        f"minimum {eg['mn']:.1f} fc, maximum-to-minimum {eg['ratio']:.1f}:1, against 1 fc average, 0.1 fc minimum "
        "and 40:1.",
        "",
        "**Cross-check.** The brief calls for DIALux evo. Model the garage and the office wing in DIALux with the "
        "selected products' IES files before the 100 % set; the direct-only method here should come out a little "
        "low.",
        "",
        "**Shown on:** E-101, E-603 (fixture schedule, compliance table, egress notes).", ""])


# ---------------------------------------------------------------------------------------------------------------
# packages
# ---------------------------------------------------------------------------------------------------------------
def study_package(st):
    M = JM.model(st)
    top = head(f"{STAGE_LABEL[st][0].upper() + STAGE_LABEL[st][1:]} study package", st,
               "Inputs, method, results and the sheets each result appears on. Each study is updated at every "
               "milestone.")
    if st == "30":
        items = [("load", sec_load(M, st)), ("ems", sec_ems(M)), ("concepts", sec_concepts()),
                 ("later", "## 4. Studies that start at 60 %\n\nShort circuit, generator sizing, voltage drop, "
                           "raceway fill, grounding, lighting and a first energy estimate start in the 60 % package, "
                           "once the 30 % concepts are decided. Coordination and arc flash follow in the 90 % package, "
                           "after the devices are chosen, with the full energy and cost memo.\n")]
    elif st == "60":
        items = [("load", sec_load(M, st)), ("ems", sec_ems(M)), ("fault", sec_fault(M, st)),
                 ("gen", sec_gen(M, st)), ("vd", sec_vd(M, st)), ("raceway", sec_raceway(M, st)),
                 ("ground", sec_ground(M, st)), ("light", sec_lighting(M, st)),
                 ("later", "## 9. Coordination and arc flash\n\nPart of the 90 % package, once the devices are "
                           "final. The device choices in this package are the ones review comment 2 found cannot "
                           "coordinate.\n"),
                 ("energy", sec_energy_prelim(st))]
    else:
        items = [("load", sec_load(M, st)), ("ems", sec_ems(M)), ("fault", sec_fault(M, st)),
                 ("coord", sec_coord(M, st)), ("arc", sec_arc(M, st)), ("gen", sec_gen(M, st)),
                 *([("temp", sec_temporary(M))] if JM.corrected(st) else []),
                 ("vd", sec_vd(M, st)), ("raceway", sec_raceway(M, st)), ("ground", sec_ground(M, st)),
                 ("light", sec_lighting(M, st)),
                 ("energy", "## 11. Energy and cost\n\nSee the [energy memo](energy-memo.md)." + (
                     " It is not reissued: the second strip in room 103 adds about 70 kWh a year.\n" if JM.corrected(st) else "\n"))]
    if st == "100":
        top += ("\nNo study result changed between the 90 % and 100 % submissions; this package is the 90 % "
                "package reissued for bid with every review comment closed.\n"
                "\n**Superseded in part.** [Addendum No. 1](addendum-01-study-package.md) replaces this package for bidding. "
                "It corrects the fuel tank (175 to 260 gal), the size of EV conduits EV-C3 and EV-C4, CB-GS's short-time "
                "pickup and room 103's lighting, adds the temporary generator connection of 700.3(F), and drops the "
                "concrete-encased electrode, which E-103 does not use.\n")
    if st == JM.ADDENDUM:
        top += ("\nThis package replaces the 100 % package. What changed: the fuel tank ([[sec:gen]]), CB-GS's setting "
                "([[sec:coord]]), the temporary generator connection ([[sec:temp]]), EV conduit sizes ([[sec:raceway]]), the "
                "electrode list ([[sec:ground]]) and room 103's lighting ([[sec:light]]). The other results are the same as "
                "in the bid set, except LP-1's load, which rises by 32 W. The change list is in "
                "[Addendum No. 1](../milestones/A1/addendum-01.md).\n")
    return write(f"calcs/{JM.stem(st)}-study-package.md", assemble(items, top + "\n"))


# ---------------------------------------------------------------------------------------------------------------
# energy memo
# ---------------------------------------------------------------------------------------------------------------
def lighting_kw(st):
    """Existing and new interior lighting kW (garage, office, life safety) for the stage's layout."""
    lc = JM.lum_counts(st)
    old = JM.D.EXISTING_LIGHTS
    old_kw = (sum(w * n for t, d, w, n, r in old if t == "E1") / 1000,
              sum(w * n for t, d, w, n, r in old if t in ("E2", "E3", "E4")) / 1000,
              sum(w * n for t, d, w, n, r in old if t == "E5") / 1000)
    new_kw = tuple(sum(lc[t]["w"] * lc[t]["n"] for t in grp if t in lc) / 1000
                   for grp in (("A", "AE"), ("B", "C", "CE", "D", "DE"), ("X", "EM", "XL")))
    return old_kw, new_kw


def sec_energy_prelim(st):
    """A first lighting-energy estimate on the stage's layout, by the energy memo's method."""
    (og, oo, ol), (ng, no, nl) = lighting_kw(st)
    kwh_old = og * HOURS["garage"] + oo * HOURS["office"] + ol * HOURS["life"]
    kwh_new = ng * HOURS["garage"] * CTRL["garage"] + no * HOURS["office"] * CTRL["office"] + nl * HOURS["life"]
    d_kw = (og + oo + ol) - (ng + no + nl)
    save = (kwh_old - kwh_new) * RATE_KWH + d_kw * RATE_KW * 12
    rows = [("Repair garage (100)", f"{og:.2f}", f"{og * HOURS['garage']:,.0f}", f"{ng:.2f}",
             f"{ng * HOURS['garage'] * CTRL['garage']:,.0f}"),
            ("Office and crew wing", f"{oo:.2f}", f"{oo * HOURS['office']:,.0f}", f"{no:.2f}",
             f"{no * HOURS['office'] * CTRL['office']:,.0f}"),
            ("Exits, emergency units, exterior egress", f"{ol:.3f}", f"{ol * 8760:,.0f}", f"{nl:.3f}",
             f"{nl * 8760:,.0f}"),
            ("**Total**", f"**{og + oo + ol:.2f}**", f"**{kwh_old:,.0f}**", f"**{ng + no + nl:.2f}**",
             f"**{kwh_new:,.0f}**")]
    out = ["## 10. Energy and cost (preliminary)", "",
           "**Inputs:** the existing fixtures from the survey and this package's lighting layout; "
           f"{HOURS['garage']:,} h a year in the garage and {HOURS['office']:,} h in the office wing, with the "
           f"sensors cutting those hours to {CTRL['garage']:.0%} and {CTRL['office']:.0%}; exits and emergency units "
           f"on 8,760 h; ${RATE_KWH:.2f}/kWh and ${RATE_KW:.2f}/kW-month (assumed, as in the 90 % memo).  ",
           "**Method:** connected kW times hours, before and after, the method of the energy memo.  ",
           f"**Result:** interior lighting falls from {og + oo + ol:.1f} kW to {ng + no + nl:.1f} kW and from "
           f"{kwh_old:,.0f} to {kwh_new:,.0f} kWh a year, about {money(save)} a year in energy and demand charges. "
           "The office layout here is the one review comment 8 found over the lighting power allowance, so the "
           "office figure falls further at 90 %. Lot lighting, EV charging energy, demand charges and the simple "
           "payback follow in the 90 % [energy and cost memo](energy-memo.md).  ",
           "**Shown on:** no sheet at 60 %; the 90 % memo carries the final figures.", "",
           "| Area | Existing kW | Existing kWh/yr | New kW | New kWh/yr |",
           "| --- | ---: | ---: | ---: | ---: |"]
    out += [f"| {' | '.join(r)} |" for r in rows]
    return "\n".join(out) + "\n"


RATE_KWH = 0.16          # $/kWh blended (assumed; same as the seven-sheet memo)
RATE_KW = 15.58          # $/kW-month distribution delivery demand (National Grid Upstate rates page; column to confirm)
HOURS = {"garage": 3120, "office": 2600, "life": 8760}
CTRL = {"garage": 0.70, "office": 0.80}


def energy_memo(lighting_cost=None):
    st = "90"
    lc = JM.lum_counts(st)
    old = JM.D.EXISTING_LIGHTS
    old_g = sum(w * n for t, d, w, n, r in old if t == "E1") / 1000
    old_o = sum(w * n for t, d, w, n, r in old if t in ("E2", "E3", "E4")) / 1000
    old_l = sum(w * n for t, d, w, n, r in old if t == "E5") / 1000
    new_g = sum(lc[t]["w"] * lc[t]["n"] for t in ("A", "AE")) / 1000
    new_o = sum(lc[t]["w"] * lc[t]["n"] for t in ("B", "C", "CE", "D", "DE") if t in lc) / 1000
    new_l = sum(lc[t]["w"] * lc[t]["n"] for t in ("X", "EM", "XL") if t in lc) / 1000
    kwh_old = old_g * HOURS["garage"] + old_o * HOURS["office"] + old_l * HOURS["life"]
    kwh_new = (new_g * HOURS["garage"] * CTRL["garage"] + new_o * HOURS["office"] * CTRL["office"]
               + new_l * HOURS["life"])
    d_kw = (old_g + old_o + old_l) - (new_g + new_o + new_l)
    save = (kwh_old - kwh_new) * RATE_KWH + d_kw * RATE_KW * 12
    # Addendum No. 1's second strip in room 103 (32 W), noted under the assumptions; the totals stay the 100 % set's
    strip = JM.lighting(JM.ADDENDUM)["total_w"] / 1000 - JM.lighting("100")["total_w"] / 1000
    strip_kwh = strip * HOURS["office"] * CTRL["office"]
    # lot lighting: 6 x 400 W MH (458 W input) to 6 x 150 W LED, dusk to dawn 4,100 h
    lot_old, lot_new = 6 * 0.458, 6 * lc["S1"]["w"] / 1000
    lot_save = (lot_old - lot_new) * 4100 * RATE_KWH
    # EV charging
    ev_kwh_base = 8 * JM.EV_KWH_PER_NIGHT / 0.90 * 260
    ev_kwh_full = 16 * JM.EV_KWH_PER_NIGHT / 0.90 * 260
    unmanaged_kw = JM.EV_PORTS * 32 * 208 / 1000
    ems_kw = JM.EMS_VA / 1000 * 0.99
    demand_unmanaged = unmanaged_kw * RATE_KW * 12
    rows_l = [("Repair garage (100)", f"{old_g:.2f}", f"{HOURS['garage']:,}", f"{old_g * HOURS['garage']:,.0f}",
               f"{new_g:.2f}", f"{HOURS['garage']:,} x {CTRL['garage']}",
               f"{new_g * HOURS['garage'] * CTRL['garage']:,.0f}"),
              ("Office and crew wing", f"{old_o:.2f}", f"{HOURS['office']:,}", f"{old_o * HOURS['office']:,.0f}",
               f"{new_o:.2f}", f"{HOURS['office']:,} x {CTRL['office']}",
               f"{new_o * HOURS['office'] * CTRL['office']:,.0f}"),
              ("Exits, emergency units, exterior egress", f"{old_l:.3f}", "8,760", f"{old_l * 8760:,.0f}",
               f"{new_l:.3f}", "8,760", f"{new_l * 8760:,.0f}"),
              ("**Total**", f"**{old_g + old_o + old_l:.2f}**", "", f"**{kwh_old:,.0f}**",
               f"**{new_g + new_o + new_l:.2f}**", "", f"**{kwh_new:,.0f}**")]
    text = [head("Energy and cost memo", "90", "Lighting, lot lighting, EV charging energy and demand charges. "
                 "Reissued unchanged with the 100 % set."),
            "**To:** Facility manager (fictional)  ",
            "**From:** K. Fahrier, design engineer (self-directed portfolio project)  ",
            "",
            "## Summary", "",
            f"- Interior lighting falls from **{old_g + old_o + old_l:.1f} kW to {new_g + new_o + new_l:.1f} kW** and "
            f"from **{kwh_old:,.0f} to {kwh_new:,.0f} kWh a year**, saving about **{money(save)} a year**.",
            f"- LED heads on the six lot poles save about **{money(lot_save)} a year** "
            f"({(lot_old - lot_new) * 4100:,.0f} kWh).",
            f"- The eight base-bid EV ports will use about **{ev_kwh_base:,.0f} kWh a year** "
            f"({money(ev_kwh_base * RATE_KWH)}); all sixteen about {ev_kwh_full:,.0f} kWh ({money(ev_kwh_full * RATE_KWH)}).",
            f"- Without the energy management system, sixteen ports charging at once at shift end could add about "
            f"{unmanaged_kw:.0f} kW of demand, about **{money(demand_unmanaged)} a year** in demand charges. With EMS-1 "
            f"capped at {ems_kw:.0f} kW and scheduled for overnight charging, the monthly peak stays near today's "
            "daytime peak.",
            "",
            "## Interior lighting", "",
            "Operating hours are assumed: garage 12 h a day and office wing 10 h a day, 260 days a year; exits and "
            "emergency lighting all year. The new hours include an assumed control factor for occupancy and daylight "
            "control (0.70 garage, 0.80 office). Measure real hours with loggers before relying on these numbers.",
            "",
            table(["Area", "Existing kW", "Hours", "Existing kWh", "New kW", "New hours", "New kWh"], rows_l,
                  ["l", "r", "r", "r", "r", "r", "r"]),
            "",
            table(["Savings", "Value"], [
                ("Energy", f"{kwh_old - kwh_new:,.0f} kWh x ${RATE_KWH:.2f} = {money((kwh_old - kwh_new) * RATE_KWH)}/yr"),
                ("Demand", f"{d_kw:.1f} kW x ${RATE_KW}/kW-month x 12 = {money(d_kw * RATE_KW * 12)}/yr"),
                ("**Total**", f"**{money(save)}/yr**")], ["l", "r"]),
            ""]
    if lighting_cost:
        text += [f"Installed cost of the interior lighting work (estimate lines for removal, luminaires, controls and "
                 f"lighting circuits, with markups): **{money(lighting_cost)}**. Simple payback: "
                 f"**{lighting_cost / save:.0f} years**, before incentives and avoided relamping. The payback is long "
                 "because much of the cost is work the building needs anyway: removing the PCB ballasts, adding "
                 "egress lighting on the emergency system and meeting the energy code's control requirements. "
                 "Avoided relamping of the metal-halide high-bays is not counted.", ""]
    text += [
        "## EV charging energy and demand", "",
        f"Each port is assumed to deliver {JM.EV_KWH_PER_NIGHT:.0f} kWh a night, 260 nights a year, at 90 % "
        "efficiency.",
        "",
        table(["Case", "Energy (kWh/yr)", "Energy cost", "Added demand", "Demand cost"], [
            ("8 ports (base bid), EMS scheduled overnight", f"{ev_kwh_base:,.0f}", money(ev_kwh_base * RATE_KWH),
             "about 0 kW (overnight, below the daytime peak)", "$0"),
            ("16 ports (with Alternate E-1), EMS scheduled overnight", f"{ev_kwh_full:,.0f}",
             money(ev_kwh_full * RATE_KWH), f"up to {ems_kw:.0f} kW if it overlaps the day peak",
             f"up to {money(ems_kw * RATE_KW * 12)}"),
            ("16 ports, no EMS, all start at shift end", f"{ev_kwh_full:,.0f}", money(ev_kwh_full * RATE_KWH),
             f"{unmanaged_kw:.0f} kW", money(demand_unmanaged)),
        ], ["l", "r", "r", "l", "r"]),
        "",
        "Overnight, the building's own load is far below its 62 kW daytime peak, so EV charging held to the EMS "
        "setpoint and scheduled after 7 p.m. should not set a new monthly peak. The EMS therefore pays for itself "
        "in avoided demand charges once the fleet grows past a few vehicles.",
        "",
        "## Rates and assumptions", "",
        f"- Energy: ${RATE_KWH:.2f}/kWh blended (assumed, same as the seven-sheet memo).",
        f"- Demand: ${RATE_KW}/kW-month, the distribution delivery demand charge on National Grid's Upstate service "
        "rates page. Confirm the service classification (SC-3 applies above 100 kW) and the column with National "
        "Grid before using this figure.",
        "- Lot lighting: dusk to dawn, about 4,100 h a year, photocell and time clock.",
        f"- Addendum No. 1 adds a second {strip * 1000:.0f} W strip in mechanical room 103. It is not in the totals above. It "
        f"uses about {strip_kwh:.0f} kWh and {money(strip_kwh * RATE_KWH + strip * RATE_KW * 12)} a year, too little to "
        "change a conclusion here.",
        "- The 2x4 troffers and the 4 ft strips are taken at their T8 wattages, 86 W and 59 W. On ED-101 six of the "
        "fourteen troffers and all five strips are T12 units, which draw about 120 W and 86 W, so the existing load, and "
        "the savings, are about 0.3 kW low.",
        "- Incentives from NYSERDA and National Grid are not counted; they would shorten the payback.",
        ""]
    return write("calcs/energy-memo.md", "\n".join(text)), save


def calcs_readme():
    rows = [(f"[{STAGE_LABEL[s]}]({JM.stem(s)}-study-package.md)", d) for s, d in [
        ("30", "Preliminary load study, EV charging limit, transfer-switch concepts"),
        ("60", "Load, short circuit, generator (as first sized), voltage drop, raceway fill, grounding, lighting"),
        ("90", "All studies, with coordination and arc flash, after the 60 % review"),
        ("100", "The 90 % package reissued for bid"),
        (JM.ADDENDUM, "**Current.** The bid package with the corrections of Addendum No. 1: fuel tank, EV conduits, CB-GS "
                      "setting, temporary generator connection, room 103 lighting, electrode list")]]
    return write("calcs/README.md", "\n".join([
        "# Study packages", "",
        NOTICE, "",
        "One package per milestone and one for the addendum, each with inputs, method, results and the sheets where the results appear. "
        "They are generated by [src/jl_docs.py](../src/jl_docs.py) from the same model that draws the sheets "
        "([src/jl_model.py](../src/jl_model.py)), so the numbers here and on the drawings cannot drift apart.",
        "",
        table(["Package", "Contents"], rows),
        "",
        "Also here: the [energy and cost memo](energy-memo.md) and the time-current curves in "
        "[figures/](figures/).",
        "",
        "**Tools.** The brief names Eaton's FC2 app, manufacturers' coordination and generator sizing software and "
        "DIALux evo. Those were not available for this exercise; each package says which check is still open and "
        "how to run it.", ""]))


def main():
    make_tccs()
    for st in JM.ISSUES:
        print("wrote", study_package(st).relative_to(ROOT))
    print("wrote", calcs_readme().relative_to(ROOT))


if __name__ == "__main__":
    main()
