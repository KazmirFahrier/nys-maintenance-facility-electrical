"""IEEE 1584-2018 arc-flash incident energy, low-voltage path (Voc <= 600 V).

Written for this project from the equations in IEEE Std 1584-2018, clauses 4.4 to 4.10:
Eq. (1) intermediate arcing current at 600 V, Eq. (25) final arcing current below 600 V,
Eq. (2) and the VarCf polynomial (reduced arcing current), Eq. (6) incident energy below
600 V, Eq. (10) arc-flash boundary (solved from Eq. (6) for 1.2 cal/cm2), and the enclosure
size correction of clause 4.8 (Table 6, Eqs. (11) to (15)).

The coefficient tables (Tables 1, 2, 3 and 7) are data from IEEE 1584-2018 as transcribed in
the MIT-licensed `arcflash` library by Li-aung Yip (penwatch.net); the code below is new.

`validate()` repeats the low-voltage worked example of Annex D.2 (480 V, VCB, 45 kA bolted,
32 mm gap, 610 x 610 x 254 mm enclosure, 609.6 mm working distance) and asserts every
published intermediate value, so the study cannot run on a broken implementation.

Units: kV, kA, mm, ms, J/cm2 (1 cal/cm2 = 4.184 J/cm2).
"""
from math import log10, sqrt

J_PER_CAL = 4.184

# Table 1, 600 V row only: k1..k10 for Eq. (1)
T1_600 = {
    "VCB": (-0.04287, 1.035, -0.083, 0, 0, -4.783e-09, 1.962e-06, -0.000229, 0.003141, 1.092),
    "VCBB": (-0.017432, 0.98, -0.05, 0, 0, -5.767e-09, 2.524e-06, -0.00034, 0.01187, 1.013),
    "HCB": (0.054922, 0.988, -0.11, 0, 0, -5.382e-09, 2.316e-06, -0.000302, 0.0091, 0.9725),
    "VOA": (0.043785, 1.04, -0.18, 0, 0, -4.783e-09, 1.962e-06, -0.000229, 0.003141, 1.092),
    "HOA": (0.111147, 1.008, -0.24, 0, 0, -3.895e-09, 1.641e-06, -0.000197, 0.002615, 1.1),
}
# Table 2: k1..k7 for the arcing current variation correction factor VarCf
T2 = {
    "VCB": (0, -0.0000014269, 0.000083137, -0.0019382, 0.022366, -0.12645, 0.30226),
    "VCBB": (1.138e-06, -6.0287e-05, 0.0012758, -0.013778, 0.080217, -0.24066, 0.33524),
    "HCB": (0, -3.097e-06, 0.00016405, -0.0033609, 0.033308, -0.16182, 0.34627),
    "VOA": (9.5606e-07, -5.1543e-05, 0.0011161, -0.01242, 0.075125, -0.23584, 0.33696),
    "HOA": (0, -3.1555e-06, 0.0001682, -0.0034607, 0.034124, -0.1599, 0.34629),
}
# Table 3: k1..k13 for Eq. (6), Voc <= 600 V
T3 = {
    "VCB": (0.753364, 0.566, 1.752636, 0, 0, -4.783e-09, 0.000001962, -0.000229, 0.003141, 1.092, 0, -1.598, 0.957),
    "VCBB": (3.068459, 0.26, -0.098107, 0, 0, -5.767e-09, 0.000002524, -0.00034, 0.01187, 1.013, -0.06, -1.809, 1.19),
    "HCB": (4.073745, 0.344, -0.370259, 0, 0, -5.382e-09, 0.000002316, -0.000302, 0.0091, 0.9725, 0, -2.03, 1.036),
    "VOA": (0.679294, 0.746, 1.222636, 0, 0, -4.783e-09, 0.000001962, -0.000229, 0.003141, 1.092, 0, -1.598, 0.997),
    "HOA": (3.470417, 0.465, -0.261863, 0, 0, -3.895e-09, 0.000001641, -0.000197, 0.002615, 1.1, 0, -1.99, 1.04),
}
# Table 7: b1..b3 for the enclosure size correction factor
T7 = {
    ("Typical", "VCB"): (-0.000302, 0.03441, 0.4325),
    ("Typical", "VCBB"): (-0.0002976, 0.032, 0.479),
    ("Typical", "HCB"): (-0.0001923, 0.01935, 0.6899),
    ("Shallow", "VCB"): (0.002222, -0.02556, 0.6222),
    ("Shallow", "VCBB"): (-0.002778, 0.1194, -0.2778),
    ("Shallow", "HCB"): (-0.0005556, 0.03722, 0.4778),
}
# Eq. (11)/(12) constants A, B by electrode configuration
AB = {"VCB": (4, 20), "VCBB": (10, 24), "HCB": (10, 22)}
MM_TO_IN = 0.03937          # the factor printed in Table 6

# Typical gaps and enclosure sizes, IEEE 1584-2018 Table 8 (low-voltage classes used here)
EQUIP_CLASS = {
    "LV switchboard": dict(G=32.0, h=508.0, w=508.0, d=508.0, D=609.6),
    "LV panelboard": dict(G=25.0, h=355.6, w=304.8, d=250.0, D=457.2),
    "LV panelboard (shallow)": dict(G=25.0, h=355.6, w=304.8, d=100.0, D=457.2),
    "Cable junction box": dict(G=13.0, h=355.6, w=304.8, d=250.0, D=457.2),
}


def iarc_600(ec, ibf, gap):
    """Eq. (1): intermediate average arcing current at 600 V, kA."""
    k = T1_600[ec]
    x1 = k[0] + k[1] * log10(ibf) + k[2] * log10(gap)
    x2 = (k[3] * ibf ** 6 + k[4] * ibf ** 5 + k[5] * ibf ** 4 + k[6] * ibf ** 3 + k[7] * ibf ** 2
          + k[8] * ibf + k[9])
    return 10 ** x1 * x2


def iarc_lv(voc, ia600, ibf):
    """Eq. (25): final arcing current for Voc <= 600 V, kA."""
    x1 = (0.6 / voc) ** 2
    x2 = 1 / ia600 ** 2
    x3 = (0.6 ** 2 - voc ** 2) / (0.6 ** 2 * ibf ** 2)
    return 1 / sqrt(x1 * (x2 - x3))


def var_cf(ec, voc):
    k = T2[ec]
    return sum(c * voc ** p for c, p in zip(k, (6, 5, 4, 3, 2, 1, 0)))


def enclosure_cf(ec, voc, h, w, d):
    """Clause 4.8: returns (enclosure type, width1 in, height1 in, EES in, CF)."""
    if ec in ("VOA", "HOA"):
        return "Open", None, None, None, 1.0
    etype = "Shallow" if (voc < 0.6 and h < 508 and w < 508 and d <= 203.2) else "Typical"
    A, B = AB[ec]

    def eq11(dim):
        return (660.4 + (dim - 660.4) * (voc + A) / B) / 25.4

    if w < 508:
        w1 = 20.0 if etype == "Typical" else MM_TO_IN * w
    elif w <= 660.4:
        w1 = MM_TO_IN * w
    elif w <= 1244.6:
        w1 = eq11(w)
    else:
        w1 = eq11(1244.6)
    if h < 508:
        h1 = 20.0 if etype == "Typical" else MM_TO_IN * h
    elif h <= 660.4:
        h1 = MM_TO_IN * h
    elif h <= 1244.6:
        h1 = MM_TO_IN * h if ec == "VCB" else eq11(h)
    else:
        h1 = 49.0 if ec == "VCB" else eq11(1244.6)
    ees = (h1 + w1) / 2
    b1, b2, b3 = T7[(etype, ec)]
    x = b1 * ees ** 2 + b2 * ees + b3
    cf = x if etype == "Typical" else 1 / x
    return etype, w1, h1, ees, cf


def energy_lv(ec, gap, dist, t_ms, ia600, ia, ibf, cf):
    """Eq. (6): incident energy for Voc <= 600 V, J/cm2."""
    k = T3[ec]
    x3d = (k[3] * ibf ** 7 + k[4] * ibf ** 6 + k[5] * ibf ** 5 + k[6] * ibf ** 4 + k[7] * ibf ** 3
           + k[8] * ibf ** 2 + k[9] * ibf)
    expo = (k[0] + k[1] * log10(gap) + k[2] * ia600 / x3d + k[10] * log10(ibf) + k[12] * log10(ia)
            + log10(1 / cf) + k[11] * log10(dist))
    return 12.552 / 50 * t_ms * 10 ** expo


def afb_from_energy(ec, dist, e):
    """Eq. (10) solved through Eq. (6): distance where the energy falls to 1.2 cal/cm2, mm."""
    k12 = T3[ec][11]
    f = e / dist ** k12
    return (1.2 * J_PER_CAL / f) ** (1 / k12)


def study(voc, ibf, ec, gap, dist, h, w, d, t_max_ms, t_min_ms=None):
    """Both arcing-current cases of clause 4.10. Times come from the coordination study:
    t_max_ms is the clearing time at Iarc, t_min_ms at Iarc_min (defaults to t_max_ms)."""
    etype, w1, h1, ees, cf = enclosure_cf(ec, voc, h, w, d)
    ia600 = iarc_600(ec, ibf, gap)
    ia = iarc_lv(voc, ia600, ibf)
    vcf = var_cf(ec, voc)
    ia_min = ia * (1 - 0.5 * vcf)
    e_max = energy_lv(ec, gap, dist, t_max_ms, ia600, ia, ibf, cf)
    tm = t_min_ms if t_min_ms is not None else t_max_ms
    e_min = energy_lv(ec, gap, dist, tm, ia600, ia_min, ibf, cf)
    e = max(e_max, e_min)
    return dict(voc=voc, ibf=ibf, ec=ec, gap=gap, dist=dist, box=(h, w, d), etype=etype, width1=w1,
                height1=h1, ees=ees, cf=cf, ia600=ia600, iarc=ia, varcf=vcf, iarc_min=ia_min,
                t_max=t_max_ms, t_min=tm, e_max=e_max, e_min=e_min, e=e, e_cal=e / J_PER_CAL,
                afb_max=afb_from_energy(ec, dist, e_max), afb_min=afb_from_energy(ec, dist, e_min),
                afb=afb_from_energy(ec, dist, e), governs="Iarc" if e_max >= e_min else "Iarc,min")


def validate():
    """IEEE 1584-2018 Annex D.2: every printed value must match to the printed precision."""
    r = study(0.48, 45.0, "VCB", 32.0, 609.6, 610.0, 610.0, 254.0, 61.3, 319.0)
    checks = [("Iarc_600 (D.82)", r["ia600"], 32.449, 0.0015), ("Iarc (D.84)", r["iarc"], 28.793, 0.0015),
              ("EES (D.88)", r["ees"], 24.016, 0.0015), ("CF (D.89)", r["cf"], 1.085, 0.0015),
              ("E at 61.3 ms (D.91)", r["e_max"], 11.585, 0.0015), ("AFB (D.95)", r["afb_max"], 1029, 0.6),
              ("VarCf (D.96)", r["varcf"], 0.247, 0.0015), ("Iarc_min (D.99)", r["iarc_min"], 25.244, 0.0015),
              ("E_min at 319 ms (D.103)", r["e_min"], 53.156, 0.0015), ("AFB_min (D.106)", r["afb_min"], 2669, 0.6)]
    out = []
    for name, got, want, tol in checks:
        ok = abs(got - want) <= tol
        out.append((name, want, got, ok))
        assert ok, f"IEEE 1584 Annex D.2 check failed: {name}: got {got:.4f}, expected {want}"
    return out


if __name__ == "__main__":
    for name, want, got, ok in validate():
        print(f"{name:28s} expected {want:>9} got {got:10.3f}  {'OK' if ok else 'FAIL'}")
