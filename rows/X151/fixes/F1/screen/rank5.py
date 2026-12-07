"""Read cand5.py's pilot: the family-3 components per replicate, then coverage, SE ratio and label.

  python rank5.py OUTDIR [cell ...]

Per (cell, estimand) it prints, for V3 and for V3h (the arm jackknife on each arm's Hajek mass):
the SE ratio sqrt(mean se^2)/sd(psi), and for a set of (label count, reference df) rules the
supported share and the coverage of the supported replicates. Components (plan-fable section 3):

  V3h   (J-1)/J sum_g (sum_p rc(S_pg; s_pg)/(1 - s_pg))^2 / n^2, parts p = treated residual,
        control residual, plug-in; s_pg the cluster's share of the part's mass (Hajek weights
        M1, M0; the weight mass for the plug-in); rc() re-centres a part on its own shares.
  KH    1 + Satterthwaite df of V3 (cand3.satt) under gamma_g = sig1 H1_g + sig0 H0_g + sigP q_g,
        sig_a = sum_g S_ag^2 / sum_g H_ag (three pooled scales; screening form of section 3)
  Tw    the within-cluster cross-product test: sum over clusters of 2+ rows of S_g^2 against
        sum_g e_g chi2_1, e_g = Qc_g (1 - 2 s_g) + s_g^2 sum Qc (plan (E1)), by Satterthwaite;
        rejects at 0.001. Tf is D1's ANOVA F pretest (stored fp < 0.001).
"""
import glob
import os
import pickle
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "d1"))
sys.path.insert(0, HERE)
import family as F  # noqa: E402
from cand3 import satt  # noqa: E402

KI = {k: i for i, k in enumerate(F.KCOLS)}
VI = {v: i for i, v in enumerate(F.VARIANCES)}


def rc(S, s):
    return S - s * S.sum()


def comps(x):
    n = x["n"].sum(); J = x["n"].size
    W = x["W"].astype(float); s = W / W.sum()
    S = rc(x["S1"] + x["S0"] + x["P"], s)
    one = 1 - s
    v3 = (J - 1) / J * np.sum((S / one) ** 2) / n ** 2
    tot = np.zeros(J); whole = False
    for part, mass in ((x["S1"], x["M1"]), (x["S0"], x["M0"]), (x["P"], W)):
        if mass.sum() <= 0:
            continue
        sp = mass / mass.sum()
        if np.any(sp >= 1 - 1e-12):
            whole = True; break
        tot += rc(part, sp) / (1 - sp)
    v3h = np.nan if whole else (J - 1) / J * np.sum(tot ** 2) / n ** 2
    # pooled part scales and the Hajek-leverage count
    sig1 = np.sum(x["S1"] ** 2) / x["H1"].sum() if x["H1"].sum() > 0 else 0.0
    sig0 = np.sum(x["S0"] ** 2) / x["H0"].sum() if x["H0"].sum() > 0 else 0.0
    sigP = np.sum(rc(x["P"], s) ** 2) / n
    gam = sig1 * x["H1"] + sig0 * x["H0"] + sigP * x["n"]
    aw = (J - 1) / J / one ** 2
    KH = satt(gam, s, aw) + 1
    # per-arm Hajek Kish counts (clusters carrying each arm's mass), H-weighted
    ka = [m.sum() ** 2 / np.sum(m ** 2) for m in (x["M1"], x["M0"]) if m.sum() > 0]
    # within-cluster cross-product test
    multi = x["n"] >= 2
    Q = x["Qc"]; e = (Q * (1 - 2 * s) + s * s * Q.sum())[multi]
    if multi.any() and e.sum() > 0:
        c = np.sum(e ** 2) / e.sum(); nu = e.sum() ** 2 / np.sum(e ** 2)
        pw = float(stats.chi2.sf(np.sum(S[multi] ** 2) / c, nu))
    else:
        pw = 1.0
    return dict(v3=v3, v3h=v3h, KH=KH, Karm_h=min(ka), pw=pw, smax=s.max(), nmulti=int(multi.sum()))


def read(path):
    reps = [r for r in pickle.load(open(path, "rb")) if "error" not in r]
    out = {}
    for e in reps[0]:
        rows = [dict(comps(r[e]), psi=r[e]["psi"], truth=r[e]["truth"], K=r[e]["K"], var=r[e]["var"],
                     I=r[e]["I"], fp=r[e]["fp"], rej=float(r[e]["rej"]), floor=r[e]["floor"], rho=r[e]["rho"]) for r in reps]
        out[e] = {k: np.array([row[k] for row in rows]) for k in rows[0]}
    return out


def cover(err, se, df):
    crit = np.where(np.isfinite(df), stats.t.ppf(0.975, np.where(np.isfinite(df) & (df > 0), df, 1)), stats.norm.ppf(0.975))
    return np.abs(err) <= crit * se


def rules(z):
    """name -> (label count K, variance, arm-floor flag) per replicate.

    df = K - 2 below 40; label: floor(K + .5) >= floor and I <= 1.07; withheld at K < 3.
    F3 is plan-fable's rule: K = K0; min with the arm count where Ktest's test rejects; min with
    Krho_ik where the within-cluster test Tw rejects. "F3 arm15" also requires, where Ktest's
    chi-square itself rejects (not its fewer-than-two-clusters fallback), that the arm count
    reaches the arm-mean floor 15 (section 3, L3)."""
    K = z["K"]; k0 = K[:, KI["K0_css"]]; ktest = K[:, KI["Ktest_css"]]; krho = K[:, KI["Krho_ik_V3"]]
    tf = z["fp"] < 0.001; tw = z["pw"] < 0.001
    none = np.zeros(k0.size, bool)
    return {
        "today (V0, raw J)": (K[:, KI["raw"]], z["var"][:, VI["V0"]], none),
        "rev 4 leader V3c/Ktest@rT": None,
        "V3c/Ktest, no mode": (ktest, z["v3"], none),
        "F3 with the ANOVA pretest": (np.where(tf, np.minimum(ktest, krho), ktest), z["v3"], none),
        "F3 (Tw)": (np.where(tw, np.minimum(ktest, krho), ktest), z["v3"], none),
        "F3 arm15 (Tw)": (np.where(tw, np.minimum(ktest, krho), ktest), z["v3"], (z["rej"] > 0) & (z["nmulti"] >= 2)),
    }


def table(name, res):
    for e, z in res.items():
        err = z["psi"] - z["truth"]; sd = z["psi"].std(ddof=1); R = err.size
        K = z["K"]
        print(f"{name}/{e} R={R} floor {np.median(z['floor']):.0f}: SE ratio V0 {np.sqrt(np.mean(z['var'][:, VI['V0']])) / sd:.3f} V3 {np.sqrt(np.mean(z['v3'])) / sd:.3f} "
              f"V3h {np.sqrt(np.nanmean(z['v3h'])) / sd:.3f} | median K0 {np.median(K[:, KI['K0_css']]):.1f} arm {np.median(K[:, KI['Karm_css']]):.1f} "
              f"Krho_ik {np.median(K[:, KI['Krho_ik_V3']]):.1f} | rejects: Ktest {z['rej'].mean():.3f} ANOVA {np.mean(z['fp'] < 0.001):.3f} Tw {np.mean(z['pw'] < 0.001):.3f}")
        for nm, rule in rules(z).items():
            if rule is None:   # rev 4's rT: label on Ktest, df min(K - 2, Krho_ik - 1) where the ANOVA pretest rejects
                Kl = K[:, KI["Ktest_css"]]; v = z["v3"]; arm = np.zeros(R, bool)
                use = z["fp"] < 0.001
                df = np.where(use, np.minimum(Kl - 2, K[:, KI["Krho_ik_V3"]] - 1), Kl - 2)
                df = np.where((np.floor(Kl + 0.5) < 40) | (use & (np.floor(K[:, KI["Krho_ik_V3"]] + 0.5) < 40)), df, np.inf)
            else:
                Kl, v, arm = rule
                df = np.where(np.floor(Kl + 0.5) < 40, Kl - 2, np.inf)
            kr = np.floor(Kl + 0.5)
            cond = (z["I"] <= 1.07) if not nm.startswith("today") else np.ones(R, bool)
            lab = np.where(Kl < 3, 0, np.where((kr >= z["floor"]) & cond, 2, 1))
            lab = np.where((lab == 2) & arm & (np.floor(K[:, KI["Karm_css"]] + 0.5) < np.maximum(z["floor"], 15)), 1, lab)
            ok = np.isfinite(v)
            cov = np.where((lab > 0) & ok, cover(err, np.sqrt(np.where(ok, v, 1)), df), False)
            sup = lab == 2
            cs = cov[sup].mean() if sup.any() else np.nan
            rs = np.sqrt(np.mean(v[sup & ok])) / z["psi"][sup & ok].std(ddof=1) if (sup & ok).sum() > 2 else np.nan
            hw = np.where(lab > 0, stats.t.ppf(0.975, np.where(np.isfinite(df) & (df > 0), df, 1e6)) * np.sqrt(np.where(ok, v, np.nan)), np.nan)
            cl = cov[lab > 0].mean() if (lab > 0).any() else np.nan
            print(f"   {nm:28s} supported {sup.mean():.3f} withheld {np.mean(lab == 0):.3f} | coverage: supported {cs:.3f}, every interval {cl:.3f} | SE ratio (supported) {rs:.3f} | median half-width/sd {np.nanmedian(hw) / sd:.2f}")


if __name__ == "__main__":
    d = sys.argv[1]; names = sys.argv[2:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(d, "*.pkl")))
    for nm in names:
        table(nm, read(os.path.join(d, nm + ".pkl")))
