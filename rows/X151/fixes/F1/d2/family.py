"""X151-F1 D2: the components of one estimate's curve (D1's `family.py`, with `Tw` added).

D2 (plan rev 5.1 section 4) copies D1's file unchanged except: `components` also returns the
within-cluster test `Tw` (plan (E6), "The gate": its statistic `tw_T`, its Satterthwaite reference
`tw_c` x chi2(`tw_nu`), its p-value `pw`, and `nmulti`, the clusters of two or more rows it reads)
and `kt_branch`, which branch of Ktest's gate fired (0 none, 1 the chi-square, 2 the fallback of
fewer than two clusters of two or more rows). D1's 165-candidate list and `readout` are kept so
that `rules.py` can check its vectorised candidates 5 to 7 against D1's code; D2 stores no
per-candidate readout (`rules.py` computes the seven candidates from the stored scalars).

D1's description follows.

`components` turns one estimate's influence curve (and its design: clusters, weights, centring
mass, arms) into the numbers every candidate reads: the six variances, the eleven counts (with the
IK form per variance), the dominance inflation `I`, the curve ICC and Ktest's test outcome.
`readout` turns those numbers into one candidate's `K`, label and interval half-width. Plan rev 4
adds the reference-df modes (section 3, "Reference df"): a candidate's count string may end in
`@r`, `@rT` or `@rL`, which reads the Satterthwaite df of V3 under the random-effects working model
(`Krho_ik - 1`, Imbens and Kolesar's K_IK) for the t reference, always (`r`) or when the one-way
ANOVA F test of the curve's cluster means rejects at 0.001 (`rT`), and with `rL` also for the
label. Both `d1.py` (per replicate) and `d1_select.py` use them, so the rule the runner records and
the rule the selection reads are the same code. Plan rev 4.1 adds `variant_label`, a reported,
non-competing variant of an `rT` candidate (section 3, R4-3), read by `d1_select.py` only.

The count and variance algebra is the oracle screen's (`../screen/cand3.py`: `gstar`, `satt`,
`icc`, the arm Kish with Bernoulli debiasing, the chi-square of Ktest, V3a's arm form), imported
where it is a plain function and generalised here from the screen's two Hajek arms to a list of
arm indicators (LTMLE follow indicators per node, plan section 3 "Estimand families").
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "screen"))
from cand3 import gstar, icc, satt  # noqa: E402  (the screen's functions, reused unchanged)

TMIN, TREF = 3, 40          # withholding count, t/normal switch (read on floor(K + 0.5))
I_MAX = 1.07                # (E5) dominance condition
KTEST_LEVEL = 0.001         # convention (vii)
JK1_FLOOR = 10              # section 6: replicate fits take the default point floor

VARIANCES = ("V0", "V1", "V2", "V3", "V3a", "V3t")
CSS_COUNTS = ("K0_css", "Krho_css", "KA_css", "KP_css", "Karm_css", "Kcarry_css", "Kclus_css", "Ktest_css")
IK_PROXIES = ("K0", "Krho", "KA")
COUNTS = ("K0_css", "K0_ik", "Krho_css", "Krho_ik", "KA_css", "KA_ik", "KP_css", "Karm_css",
          "Kcarry_css", "Kclus_css", "Ktest_css")                       # the 11 of section 3
# stored count columns: the CSS counts, the IK counts per variance base, and two extras
# (Kmass_css, the `sum w` mutation of section 8 G4; raw, the positive-mass J)
IK_BASES = ("V1", "V2", "V3")   # V3a and V3t read V3's per-cluster weights (cand3: aw)
KCOLS = (*CSS_COUNTS, *(f"{p}_ik_{b}" for p in IK_PROXIES for b in IK_BASES), "Kmass_css", "raw")

# 5 variances x 2 conditions x 11 counts = 110, plus today's control (V0, raw J) first
CANDIDATES = [("V0", "raw")] + [(v + c, k) for v in ("V1", "V2", "V3", "V3a", "V3t") for c in ("", "c")
                                for k in COUNTS]
# plan rev 4: the reference-df modes, on the conditioned V3 forms and the design-only counts
DF_MODES = ("rT", "r", "rL")
DF_TEST_LEVEL = 0.001       # convention (viii): the ANOVA F pretest of "rT" and "rL"
DF_COUNTS = ("K0_css", "K0_ik", "Karm_css", "Kcarry_css", "Kclus_css", "Ktest_css")
CANDIDATES += [(v, f"{k}@{d}") for v in ("V3tc", "V3ac", "V3c") for k in DF_COUNTS for d in DF_MODES]
assert len(CANDIDATES) == 165

WITHHELD, PLUGIN, SUPPORTED = 0, 1, 2
LABEL_NAMES = {WITHHELD: "withheld", PLUGIN: "few_cluster_plugin", SUPPORTED: "supported"}
# plan rev 4.1 (R4-3): the reported variant of the leader; not a candidate, never selected
VARIANT_OF = ("V3tc", "Ktest_css@rT")


def _arm_kish(arm, w, cl, m, J, debias):
    na = np.bincount(cl, w * arm, minlength=J)
    sq = na ** 2
    if debias:
        cnt = np.bincount(cl, arm.astype(float), minlength=J)
        corr = np.where(m > 1, cnt * (m - cnt) / np.maximum(m - 1, 1), 0.0) * (na / np.maximum(cnt, 1)) ** 2
        sq = sq - corr
    return na.sum() ** 2 / sq.sum() if sq.sum() > 0 else np.inf


def _chi2_rejects(arm, cl, m, J):
    """Ktest's homogeneity test of one indicator's share over the clusters of 2 or more rows."""
    multi = m >= 2
    if multi.sum() < 2:
        return True      # no test possible: apply the arm count (section 3)
    n1 = np.bincount(cl, arm.astype(float), minlength=J)[multi]
    mm = m[multi].astype(float)
    p = n1.sum() / mm.sum()
    if not 0 < p < 1:
        return False
    chi = np.sum((n1 - mm * p) ** 2 / (mm * p * (1 - p)))
    return bool(stats.chi2.sf(chi, multi.sum() - 1) < KTEST_LEVEL)


def _anova_p(ic, cl, m, J):
    """One-way ANOVA F test of the curve's cluster means (the "rT"/"rL" pretest)."""
    n = ic.size
    if J < 2 or n - J < 1:
        return 1.0
    tot = np.bincount(cl, ic, minlength=J)
    ssb = np.sum(tot ** 2 / m) - tot.sum() ** 2 / n
    ssw = np.sum(ic ** 2) - np.sum(tot ** 2 / m)
    if ssw <= 0:
        return 0.0
    return float(stats.f.sf((ssb / (J - 1)) / (ssw / (n - J)), J - 1, n - J))


def _recentre(S, s):
    return S - s * S.sum()


def components(ic, cl, w, centring, arms, tests, v3a_parts=None):
    """Every number the 165 candidates read, for one estimate.

    ic : (n,) the library's influence curve of the estimate.
    cl : (n,) cluster codes 0..J-1, every code holding positive weight mass.
    w : (n,) weights (`q_g = sum w^2`, `m_g = sum w`).
    centring : (n,) the estimate's centring mass (weights; treated weights for `att`).
    arms : list of (n,) bool, the arms (or LTMLE follow indicators) the curve reads.
    tests : list of (n,) bool, the indicators Ktest's chi-square reads (rejects if any rejects).
    v3a_parts : list of ((n,) part, (n,) mass) or None. V3a sums each part per cluster,
        re-centres it on its own mass share and divides by 1 - that share (section 3); None
        means V3a falls back to V3 (LTMLE, continuous exposure).
    """
    ic = np.asarray(ic, float)
    n = ic.size
    J = int(cl.max()) + 1
    m = np.bincount(cl, minlength=J)                      # rows per cluster
    mass = np.bincount(cl, w, minlength=J)
    cm = np.bincount(cl, centring, minlength=J)
    s = cm / cm.sum()
    S = _recentre(np.bincount(cl, ic, minlength=J), s)   # section 2 re-centring
    q = np.bincount(cl, w * w, minlength=J)
    tq = q / q.sum()
    Q = np.bincount(cl, ic * ic, minlength=J)
    tQ = Q / Q.sum()
    lev_ok = bool(np.all(s < 1 - 1e-12))
    one_s = np.where(s < 1 - 1e-12, 1 - s, np.nan)
    c1 = 1 - 2 * np.sum(s * tQ) + np.sum(s * s)
    var = {
        "V0": J / (J - 1) * np.sum(S ** 2) / n ** 2,
        "V1": np.sum(S ** 2) / c1 / n ** 2 if c1 > 0 else np.nan,
        "V2": np.sum(S ** 2 / one_s) / n ** 2,
        "V3": (J - 1) / J * np.sum((S / one_s) ** 2) / n ** 2,
    }
    # arm quantities (section 3); V3a and V3t only after the arm counts
    carry = min(int(np.sum(np.bincount(cl, w * a, minlength=J) > 0)) for a in arms) if arms else J
    single = all(np.all((np.bincount(cl, a.astype(float), minlength=J) % m) == 0) for a in arms) if arms else False
    kish_d = min((_arm_kish(a, w, cl, m, J, True) for a in arms), default=np.inf)
    kish_u = min((_arm_kish(a, w, cl, m, J, False) for a in arms), default=np.inf)
    rej = any(_chi2_rejects(a, cl, m, J) for a in tests) if tests else False
    # D2: which branch of Ktest's gate fired (the fallback does not depend on the indicator)
    kt_branch = (2 if int(np.sum(m >= 2)) < 2 else 1) if rej else 0
    arm_whole = False     # one cluster carries a whole arm: the arm count withholds, V3a never runs
    if v3a_parts is None:
        var["V3a"] = var["V3"]
    else:
        tot = np.zeros(J)
        for part, pm in v3a_parts:
            pmc = np.bincount(cl, pm, minlength=J)
            if pmc.sum() <= 0:
                continue
            sa = pmc / pmc.sum()
            if np.any(sa >= 1 - 1e-12):
                arm_whole = True
                break
            tot += _recentre(np.bincount(cl, part, minlength=J), sa) / (1 - sa)
        var["V3a"] = np.nan if arm_whole else (J - 1) / J * np.sum(tot ** 2) / n ** 2
    var["V3t"] = var["V3a"] if rej else var["V3"]
    # counts
    rh = icc(ic, cl, m.astype(float))
    R4g = np.bincount(cl, ic ** 4, minlength=J)
    kap = n * np.sum(ic ** 4) / np.sum(ic ** 2) ** 2
    g2 = np.sum(Q ** 2 - R4g) + R4g.sum() / kap
    K0 = gstar(q)
    prox = {"K0": q, "Krho": q + rh * (mass ** 2 - q), "KA": mass ** 2}
    K = {"K0_css": K0, "Krho_css": gstar(prox["Krho"]), "KA_css": gstar(prox["KA"]),
         "KP_css": min(J, Q.sum() ** 2 / g2) if g2 > 0 else float(J),
         "Karm_css": min(K0, kish_d), "Kcarry_css": min(K0, carry),
         "Kclus_css": min(K0, kish_u) if single else K0,
         "Ktest_css": min(K0, kish_d) if rej else K0,
         "Kmass_css": gstar(mass), "raw": float(J)}
    aw = {"V1": np.full(J, 1 / c1) if c1 > 0 else np.full(J, np.nan), "V2": 1 / one_s,
          "V3": (J - 1) / J / one_s ** 2}
    for p, g in prox.items():
        for b in IK_BASES:
            K[f"{p}_ik_{b}"] = satt(g, s, aw[b]) + 1 if lev_ok and np.all(np.isfinite(aw[b])) else np.nan
    infl = math.sqrt((J - 1) / J * np.sum((tq * (1 - 2 * s) + s * s) / one_s ** 2)) if lev_ok else np.inf
    tw = within_test(S, Q, s, m)
    return {"J": J, "var": np.array([var[v] for v in VARIANCES]), "K": np.array([K[k] for k in KCOLS]),
            "I": infl, "rho": rh, "rej": rej, "smax": float(s.max()), "arm_whole": arm_whole,
            "fp": _anova_p(ic, cl, m.astype(float), J), "kt_branch": kt_branch, **tw}


def within_test(S, Q, s, m):
    """`Tw`, plan (E6) "The gate": the within-cluster cross-product test of the curve.

    S : re-centred cluster sums of the curve (section 2); Q : cluster sums of the squared curve;
    s : centring-mass shares; m : rows per cluster. Over the clusters of two or more rows,
    T = sum S_g^2 against sum_g e_g chi2_1 with e_g = Q_g (1 - 2 s_g) + s_g^2 sum_h Q_h ((E1)'s
    expectation under independent rows, the sum over every cluster), referred by Satterthwaite to
    c chi2(nu), c = sum e^2 / sum e, nu = (sum e)^2 / sum e^2. Singletons do not enter. With no
    cluster of two or more rows (or a zero reference) the test cannot reject: p = 1.
    (`../screen/rank5.py: comps`, which took the shares from the weight mass; here they are the
    estimate's centring shares, equal to those except for `att`.)
    """
    multi = m >= 2
    e = (Q * (1 - 2 * s) + s * s * Q.sum())[multi]
    T = float(np.sum(S[multi] ** 2))
    if not multi.any() or e.sum() <= 0:
        return {"pw": 1.0, "tw_T": T, "tw_c": np.nan, "tw_nu": np.nan, "nmulti": int(multi.sum())}
    c = float(np.sum(e ** 2) / e.sum()); nu = float(e.sum() ** 2 / np.sum(e ** 2))
    return {"pw": float(stats.chi2.sf(T / c, nu)), "tw_T": T, "tw_c": c, "tw_nu": nu, "nmulti": int(multi.sum())}


_VIDX = {v: i for i, v in enumerate(VARIANCES)}
_KIDX = {k: i for i, k in enumerate(KCOLS)}


def split_mode(K):
    """("Ktest_css", "rT") from "Ktest_css@rT"; ("Ktest_css", "") without a mode."""
    k, _, d = K.partition("@")
    return k, d


def count_column(V, K):
    """The stored count column a candidate reads."""
    K = split_mode(K)[0]
    if K.endswith("_ik"):
        base = V.rstrip("c")
        base = "V3" if base in ("V3a", "V3t") else base
        return _KIDX[f"{K[:-3]}_ik_{base}"]
    return _KIDX[K]


def reference(kvec, fp, V, K):
    """(label count, reference df or inf for the normal) of one candidate, before the floors.

    The label count is the candidate's count; mode "rL" lowers it to Krho_ik when the pretest
    rejects. The df is `K - 2` (convention (ii)); modes "r", "rT" and "rL" (the last two when the
    pretest rejects) take `min(K - 2, Krho_ik - 1)`, the Satterthwaite df of V3 under the
    random-effects working model. The reference is normal when the label count rounds to 40 or
    more and no df mode applies (or the applied Krho_ik also rounds to 40 or more).
    """
    _, mode = split_mode(K)
    k = float(kvec[count_column(V, K)])
    if not mode:
        return k, (k - 2 if np.isfinite(k) and math.floor(k + 0.5) < TREF else np.inf)
    kik = float(kvec[_KIDX["Krho_ik_V3"]])
    use = mode == "r" or fp < DF_TEST_LEVEL
    if mode == "rL" and use and np.isfinite(kik):
        k = min(k, kik)
    if not np.isfinite(k):
        return k, np.nan
    df = k - 2
    tref = math.floor(k + 0.5) < TREF
    if use and np.isfinite(kik):
        df = min(df, kik - 1)
        tref = tref or math.floor(kik + 0.5) < TREF
    return k, (df if tref else np.inf)


def readout(var, kvec, infl, floor, V, K, jk1=None, fp=1.0):
    """One candidate's (K, label, half-width) from stored components.

    var, kvec : the `components` arrays; infl : `I`; floor : the estimate's floor.
    fp : the ANOVA F pretest's p-value (`components()["fp"]`), read by the "rT" and "rL" modes.
    jk1 : None, or (replicate se, replicate df) for a JK1 cell: the replicate path keeps
        survey's variance and df (section 6), the candidate only labels it, at the default
        point floor, and never withholds.
    """
    cond = V.endswith("c") and V != "V0"
    base = V[:-1] if cond else V
    k, df = reference(kvec, fp, V, K)
    v = float(var[_VIDX[base]])
    if jk1 is not None:
        se, jdf = jk1
        kr = math.floor(k + 0.5) if np.isfinite(k) else -1
        sup = kr >= JK1_FLOOR and (infl <= I_MAX or not cond)
        crit = stats.t.ppf(0.975, jdf) if np.isfinite(jdf) else stats.norm.ppf(0.975)
        return k, (SUPPORTED if sup else PLUGIN), crit * se
    if not (np.isfinite(k) and np.isfinite(v)) or np.isnan(df):
        return k, WITHHELD, np.nan
    kr = math.floor(k + 0.5)
    if kr < TMIN or (split_mode(K)[1] and df < 1):   # a df mode's df below 1 withholds
        return k, WITHHELD, np.nan
    sup = kr >= floor and (not cond or infl <= I_MAX)
    crit = stats.t.ppf(0.975, df) if np.isfinite(df) else stats.norm.ppf(0.975)
    return k, (SUPPORTED if sup else PLUGIN), crit * math.sqrt(v)


def variant_label(label, kvec, fp):
    """The reported, non-competing variant of an `rT` candidate (plan rev 4.1 section 3, R4-3).

    The `rT` label, except `few_cluster_plugin` where the pretest rejects and the applied
    `Krho_ik` rounds below the withholding count 3 (`floor(Krho_ik + 0.5) < TMIN`): the existing
    withholding count, applied as a label. The interval is the `rT` candidate's, unchanged.
    """
    kik = float(kvec[_KIDX["Krho_ik_V3"]])
    if label == SUPPORTED and fp < DF_TEST_LEVEL and np.isfinite(kik) and math.floor(kik + 0.5) < TMIN:
        return PLUGIN
    return label
