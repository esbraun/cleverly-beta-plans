"""X151-F1 D2: the seven declared candidates and the G4 mutations, computed from stored scalars.

Plan rev 5.1, section 3 ("The rule") and section 4 ("Candidates"). Every function here reads only
the per-replicate scalars `d2.py` stores (`family.components` and the library row), vectorised
over the replicates of one (cell, estimand), so `d2_select.py` and the smoke read the same code.

Candidates, in the declared list order (the tie order):

  1 lead        variance V3; label count K = Ktest_css (K0, or the arm count where Ktest's gate
                fires); withheld where K < 3; `supported` where floor(K + 0.5) reaches the floor
                and I <= 1.07; df count Kdf = min(K, Krho_ik) where Tw rejects at 0.001, else K;
                reference t(max(Kdf - 2, 1)) when floor(K + 0.5) < 40 or floor(Kdf + 0.5) < 40,
                else normal. The label never reads Tw.
  2 lead/W      the lead, withheld also where floor(Kdf + 0.5) < 3.
  3 F3          label and df count Kf = min(K, Krho_ik) where Tw rejects at 0.001, else K;
                withheld where Kf < 3; reference t(Kf - 2) when floor(Kf + 0.5) < 40.
  4 F3/0.01     F3 with Tw at 0.01 (control).
  5 rT (rev 4)  D1's V3c/Ktest_css@rT (`family.readout`), the ANOVA pretest (control).
  6 no gate     D1's V3c/Ktest_css (control).
  7 today       D1's V0/raw (control).

JK1 cells: the replicate path keeps survey's variance and df (section 6); a candidate only labels
it, at the default point floor 10, and never withholds (as D1's `readout`).

L3 (decision (a), option (ii) only; candidates 1 to 3): where Ktest's chi-square itself rejects
(`kt_branch == 1`, not the fallback), `supported` also needs floor(Karm + 0.5) to reach the
arm-mean floor of the fit's family (15 for the stacked point family, 9 for LTMLE).
"""
from __future__ import annotations

import numpy as np
from scipy import stats

import family as F

WITHHELD, PLUGIN, SUPPORTED = F.WITHHELD, F.PLUGIN, F.SUPPORTED
CANDIDATES = ("lead", "lead/W", "F3", "F3/0.01", "rT (rev 4)", "no gate", "today")
CONTROLS = ("F3/0.01", "rT (rev 4)", "no gate", "today")
L3_CANDIDATES = ("lead", "lead/W", "F3")
TW_LEVEL = 0.001
ARM_FLOOR = {"point": 15, "jk1": 15, "ltmle": 9}
Z975 = float(stats.norm.ppf(0.975))

_K = F._KIDX
_V = F._VIDX


def inputs(z, ok, j, cell):
    """The per-replicate arrays a rule reads, for estimand column `j` of a cell's unit data `z`."""
    K = z["K"][ok, j]; var = z["var"][ok, j]
    return {
        "kt": K[:, _K["Ktest_css"]], "k0": K[:, _K["K0_css"]], "kr": K[:, _K["Krho_ik_V3"]],
        "raw": K[:, _K["raw"]], "kmass": K[:, _K["Kmass_css"]], "karm": K[:, _K["Karm_css"]],
        "v3": var[:, _V["V3"]], "v0": var[:, _V["V0"]], "I": z["I"][ok, j], "pw": z["pw"][ok, j],
        "fp": z["fp"][ok, j], "kt_branch": z["kt_branch"][ok, j], "floor": z["floor"][ok, j],
        "lib_se": z["lib_se"][ok, j], "lib_df": z["lib_df"][ok, j], "lib_var": z["lib_var"][ok, j],
        "jk1": cell["kind"] == "jk1", "kind": cell["kind"],
    }


def crit(df):
    """97.5% quantile of t(df), normal where df is infinite; NaN where df is NaN or below 1e-9."""
    df = np.asarray(df, float)
    out = np.full(df.shape, np.nan)
    inf = np.isinf(df)
    out[inf] = Z975
    fin = np.isfinite(df) & (df > 1e-9)
    out[fin] = stats.t.ppf(0.975, df[fin])
    return out


def _rd(k):
    """floor(k + 0.5), with NaN kept (comparisons with NaN are False)."""
    return np.floor(np.asarray(k, float) + 0.5)


def _finish(d, kl, v, cond, df, withheld):
    """(label, df, se, half-width) from a label count, variance, condition, df and withholding."""
    if d["jk1"]:
        sup = (_rd(kl) >= F.JK1_FLOOR) & cond
        lab = np.where(sup, SUPPORTED, PLUGIN).astype(np.int8)
        se = d["lib_se"]; jdf = d["lib_df"]
        return lab, jdf, se, crit(jdf) * se
    se = np.sqrt(np.where(np.isfinite(v) & (v >= 0), v, np.nan))
    withheld = withheld | ~np.isfinite(se) | ~np.isfinite(kl)
    sup = ~withheld & (_rd(kl) >= d["floor"]) & cond
    lab = np.where(withheld, WITHHELD, np.where(sup, SUPPORTED, PLUGIN)).astype(np.int8)
    hw = np.where(withheld, np.nan, crit(df) * se)
    return lab, df, se, hw


def lead_family(d, *, kl=None, kdf=None, v=None, cond=None, df=None, tw_level=TW_LEVEL, withhold_df=False):
    """The lead with any one component swapped (the G4 mutations and lead/W use it)."""
    tw = d["pw"] < tw_level
    kl = d["kt"] if kl is None else kl
    kdf = np.where(tw, np.minimum(kl, d["kr"]), kl) if kdf is None else kdf
    v = d["v3"] if v is None else v
    cond = (d["I"] <= F.I_MAX) if cond is None else cond
    dfv = np.maximum(kdf - 2, 1.0) if df is None else df
    tref = (_rd(kl) < F.TREF) | (_rd(kdf) < F.TREF)
    dfv = np.where(tref, dfv, np.inf)
    withheld = ~(kl >= 3)
    if withhold_df:
        withheld = withheld | ~(_rd(kdf) >= 3)
    return _finish(d, kl, v, cond, dfv, withheld)


def f3(d, tw_level=TW_LEVEL):
    tw = d["pw"] < tw_level
    kf = np.where(tw, np.minimum(d["kt"], d["kr"]), d["kt"])
    df = np.where(_rd(kf) < F.TREF, kf - 2, np.inf)
    return _finish(d, kf, d["v3"], d["I"] <= F.I_MAX, df, ~(kf >= 3))


def rt_rev4(d):
    """D1's V3c/Ktest_css@rT (`family.reference` and `family.readout`), vectorised."""
    k = d["kt"]; kik = d["kr"]; use = d["fp"] < F.DF_TEST_LEVEL
    df = k - 2
    tref = _rd(k) < F.TREF
    app = use & np.isfinite(kik)
    df = np.where(app, np.minimum(df, kik - 1), df)
    tref = tref | (app & (_rd(kik) < F.TREF))
    df = np.where(tref, df, np.inf)
    withheld = ~np.isfinite(k) | ~(_rd(k) >= F.TMIN) | (df < 1)
    return _finish(d, k, d["v3"], d["I"] <= F.I_MAX, df, withheld)


def plain(d, k, v, cond):
    """D1's mode-free readout: t(K - 2) when floor(K + 0.5) < 40; withheld where it rounds below 3."""
    df = np.where(_rd(k) < F.TREF, k - 2, np.inf)
    return _finish(d, k, v, cond, df, ~np.isfinite(k) | ~(_rd(k) >= F.TMIN))


def l3_block(d):
    """True where L3 removes `supported` (decision (a), option (ii))."""
    return (d["kt_branch"] == 1) & (_rd(d["karm"]) < ARM_FLOOR[d["kind"]])


def candidate(name, d, l3=False):
    """(label, df, se, half-width) per replicate of one declared candidate."""
    if name == "lead":
        out = lead_family(d)
    elif name == "lead/W":
        out = lead_family(d, withhold_df=True)
    elif name == "F3":
        out = f3(d)
    elif name == "F3/0.01":
        out = f3(d, 0.01)
    elif name == "rT (rev 4)":
        out = rt_rev4(d)
    elif name == "no gate":
        out = plain(d, d["kt"], d["v3"], d["I"] <= F.I_MAX)
    elif name == "today":
        out = plain(d, d["raw"], d["v0"], np.ones(d["kt"].shape, bool))
    else:
        raise ValueError(name)
    if l3 and name in L3_CANDIDATES:
        lab = out[0].copy()
        lab[(lab == SUPPORTED) & l3_block(d)] = PLUGIN
        out = (lab, *out[1:])
    return out


def variance_name(name):
    return "V0" if name == "today" else "V3"


# ------------------------------------------------------------------ G4 mutations (plan section 8)
def _m_raw(d):
    return lead_family(d, kl=d["raw"])


def _m_k0(d):
    return lead_family(d, kl=d["k0"])


def _m_v0(d):
    return lead_family(d, v=d["v0"])


def _m_nogate(d):
    return lead_family(d, kdf=d["kt"])


def _m_rho1(d):
    tw = d["pw"] < TW_LEVEL
    kt = d["kt"]; kr = d["kr"]
    kdf = np.where(tw, np.minimum(kt, kr), kt)
    df = np.where(tw, np.maximum(np.minimum(kt - 2, kr - 1), 1.0), np.maximum(kt - 2, 1.0))
    return lead_family(d, kdf=kdf, df=df)


def _m_cond(d):
    return lead_family(d, cond=np.ones(d["kt"].shape, bool))


def _m_sumw(d):
    kl = np.where(d["kt_branch"] > 0, np.minimum(d["kmass"], d["karm"]), d["kmass"])
    return lead_family(d, kl=kl)


# (mutation, function, witnesses ((cell, estimand), ...)); D2 reads each witness at the cell's own R
# (cells.py), and d2_select.mutation_readings states the clause that fires
MUTATIONS = (
    ("raw J for K", _m_raw, (("ctk4_equal40", "ate"),)),
    ("total for arm mass (K0 for Ktest)", _m_k0, (("ctk4_equal40", "ate"),)),
    ("V0 for V3", _m_v0, (("re+_fewlarge", "ate"),)),
    ("the df gate removed", _m_nogate, (("re+_fewlarge", "ate"),)),
    ("Krho_ik - 1 for Krho_ik - 2", _m_rho1, (("ltmle_re+_ltmle5", "ate_regimen[always vs never]"),)),
    ("the label reads Tw (F3)", f3, (("re_lnorm1_J30", "ey1"), ("re_lnorm1_J30", "ey0"))),
    ("no condition", _m_cond, (("ltmle_iid_giant0.5", "ate_regimen[always vs never]"),)),
    ("sum w for sum w^2 (unit witness only)", _m_sumw, (("iid_w10_equal100", "ate"),)),
)
