"""Coverage of the slope-only interval and of a candidate rule, on the same fits.

Usage: [RULE=plan|ratio|exact] python cover.py LAW[,LAW] R
RULE plan is the rule of plan rev 1, ratio adds the exact movement of the ratio for PAF, and
exact uses the exact movements without the slope. "shown today" are the fits whose limits main
shows, "withheld" the ones with the status few_responders.
"""

import sys, warnings
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import numpy as np, pandas as pd
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.tree import DecisionTreeClassifier
from cleverly.estimators import TMLE
from cleverly.inference import _hidden
from cleverly.sensitivity.missingness import missingness_tilt
from fix import candidate


def lr():
    return LogisticRegression(C=1e6, max_iter=500)


def ix():
    return make_pipeline(PolynomialFeatures(2, interaction_only=True), lr())


# law: pw, g1(w), q[a][w], pi[a][w], n, gamma, options
L = {
    # study cells of the plan
    "ordinary": dict(
        pw=[0.75, 0.25],
        g=[0.4, 0.4],
        q=[[0.05, 0.05], [0.05, 0.22]],
        pi=[[0.9, 0.9], [0.9, 0.65]],
        n=2000,
        t=2,
    ),
    "few": dict(
        pw=[0.75, 0.25],
        g=[0.4, 0.4],
        q=[[0.05, 0.05], [0.05, 0.22]],
        pi=[[0.9, 0.9], [0.9, 0.01]],
        n=2000,
        t=2,
    ),
    "multi": dict(
        pw=[0.5, 0.25, 0.25],
        g=[0.4] * 3,
        q=[[0.05] * 3, [0.05, 0.22, 0.22]],
        pi=[[0.9] * 3, [0.9, 0.01, 0.01]],
        n=2000,
        t=2,
        tree=True,
    ),
    "multi_dummy": dict(
        pw=[0.5, 0.25, 0.25],
        g=[0.4] * 3,
        q=[[0.05] * 3, [0.05, 0.22, 0.22]],
        pi=[[0.9] * 3, [0.9, 0.01, 0.01]],
        n=2000,
        t=2,
        tree=True,
        sat=True,
    ),
    "multi_cf": dict(
        pw=[0.5, 0.25, 0.25],
        g=[0.4] * 3,
        q=[[0.05] * 3, [0.05, 0.22, 0.22]],
        pi=[[0.9] * 3, [0.9, 0.01, 0.01]],
        n=2000,
        t=2,
        cf=True,
        sat=True,
    ),
    "pm_p2": dict(
        pw=[0.5, 0.5],
        g=[0.04, 0.04],
        q=[[0.035, 0.065]] * 2,
        pi=[[0.9, 0.7], [0.7, 0.5]],
        n=3000,
        t=2,
    ),
    "pm_m1": dict(
        pw=[0.5, 0.5],
        g=[0.04, 0.04],
        q=[[0.035, 0.065]] * 2,
        pi=[[0.9, 0.7], [0.7, 0.5]],
        n=3000,
        t=-1,
    ),
    "smooth": dict(
        pw=[0.75, 0.25],
        g=[0.4, 0.4],
        q=[[0.05, 0.05], [0.05, 0.22]],
        pi=[[0.9, 0.9], [0.9, 0.01]],
        n=2000,
        t=2,
        smooth=True,
    ),
    "few_m2": dict(
        pw=[0.75, 0.25],
        g=[0.4, 0.4],
        q=[[0.05, 0.05], [0.05, 0.60]],
        pi=[[0.9, 0.9], [0.9, 0.01]],
        n=2000,
        t=-2,
    ),
    # mine: the sparse stratum carries most of the natural risk
    "ratio_m1": dict(
        pw=[0.5, 0.5],
        g=[0.5, 0.5],
        q=[[0.02, 0.02], [0.02, 0.30]],
        pi=[[0.9, 0.9], [0.9, 0.004]],
        n=2000,
        t=-1,
    ),
    "ratio_p1": dict(
        pw=[0.5, 0.5],
        g=[0.5, 0.5],
        q=[[0.02, 0.02], [0.02, 0.30]],
        pi=[[0.9, 0.9], [0.9, 0.004]],
        n=2000,
        t=1,
    ),
    "ratio_p2": dict(
        pw=[0.5, 0.5],
        g=[0.5, 0.5],
        q=[[0.02, 0.02], [0.02, 0.15]],
        pi=[[0.9, 0.9], [0.9, 0.004]],
        n=2000,
        t=2,
    ),
    "ratio_mild": dict(
        pw=[0.75, 0.25],
        g=[0.4, 0.4],
        q=[[0.05, 0.05], [0.05, 0.30]],
        pi=[[0.9, 0.9], [0.9, 0.01]],
        n=2000,
        t=-1,
    ),
    # sparse in the reference arm
    "ref_p2": dict(
        pw=[0.75, 0.25],
        g=[0.4, 0.4],
        q=[[0.05, 0.22], [0.10, 0.10]],
        pi=[[0.9, 0.007], [0.9, 0.9]],
        n=2000,
        t=2,
    ),
    "ref_m1": dict(
        pw=[0.75, 0.25],
        g=[0.4, 0.4],
        q=[[0.05, 0.30], [0.10, 0.10]],
        pi=[[0.9, 0.007], [0.9, 0.9]],
        n=2000,
        t=-1,
    ),
    # two sparse strata, saturated parametric
    "two_p2": dict(
        pw=[0.5, 0.25, 0.25],
        g=[0.4] * 3,
        q=[[0.05] * 3, [0.05, 0.22, 0.22]],
        pi=[[0.9] * 3, [0.9, 0.01, 0.01]],
        n=2000,
        t=2,
        sat=True,
    ),
    "two_p1": dict(
        pw=[0.5, 0.25, 0.25],
        g=[0.4] * 3,
        q=[[0.05] * 3, [0.05, 0.5, 0.5]],
        pi=[[0.9] * 3, [0.9, 0.01, 0.01]],
        n=2000,
        t=1,
        sat=True,
    ),
}
SEED = {
    k: i
    for i, k in enumerate(sorted(set(L) - {"multi_dummy", "multi_cf", "pm_p2", "pm_m1", "smooth", "few_m2"}))
}
SEED.update(pm_p2=90, pm_m1=90, smooth=91, few_m2=92)
SEED["multi_dummy"] = 99
SEED["multi_cf"] = 99


def means(l):
    q, pi = np.array(l["q"]), np.array(l["pi"])
    pw = np.array(l["pw"])
    g = np.array(l["g"])
    m = pi * q + (1 - pi) * expit(logit(q) + l["t"])
    B = m[0] @ pw
    O = (m[0] * (1 - g) + m[1] * g) @ pw
    return dict(par=O - B, paf=1 - B / O)


def one(arg):
    name, i = arg
    l = L[name]
    tr = means(l)
    rng = np.random.default_rng([399, 77001, SEED[name], i])
    n = l["n"]
    q, pi = np.array(l["q"]), np.array(l["pi"])
    w = rng.choice(len(l["pw"]), n, p=l["pw"])
    a = rng.binomial(1, np.array(l["g"])[w])
    r = rng.binomial(1, pi[a, w])
    y = np.where(r, rng.binomial(1, q[a, w]), np.nan)
    d = pd.DataFrame(dict(A=a, R=r, Y=y))
    cov = ["W"]
    d["W"] = w
    if l.get("sat"):
        d["W"] = (w == 1) * 1
        d["V"] = (w == 2) * 1
        cov = ["W", "V"]
    sparse = pi[a, w] < 0.05
    m = int(r[sparse].sum())
    ev = int(np.nansum(np.where(sparse, y, 0)))
    o = ix()
    if l.get("smooth"):
        o = make_pipeline(PolynomialFeatures(2, interaction_only=True), LogisticRegression(C=0.1))
    if l.get("tree"):
        o = DecisionTreeClassifier(max_depth=3, random_state=i)
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f = (
                TMLE(
                    outcome_learner=o,
                    treatment_learner=lr(),
                    missingness_learner=ix(),
                    cross_fit=bool(l.get("tree") or l.get("cf")),
                    n_folds=5,
                    simultaneous=False,
                    random_state=i,
                    estimands=("par", "paf"),
                )
                .fit(d, delta="R", outcome="Y", treatment="A", covariates=cov)
                .single()
            )
            T = missingness_tilt(f, [float(l["t"])]).to_frame()
            with patch.object(_hidden, "withhold_tilt", return_value=False):
                S = missingness_tilt(f, [float(l["t"])]).to_frame()
                with patch.object(_hidden, "observed_variance", candidate):
                    E = missingness_tilt(f, [float(l["t"])]).to_frame()
        except Exception as e:
            return [dict(law=name, i=i, err=repr(e)[:150])]
    for (_, t), (_, s), (_, e) in zip(T.iterrows(), S.iterrows(), E.iterrows()):
        v = tr[t.estimand]
        rec = dict(
            law=name,
            i=i,
            target=t.estimand,
            m=m,
            ev=ev,
            truth=v,
            psi=t.psi,
            hide=t.interval_status == "few_responders",
            status=t.interval_status,
            estatus=e.interval_status,
        )
        for k, x in (("s", s), ("e", e)):
            rec.update(
                {
                    k + "lo": x.ci_lower,
                    k + "hi": x.ci_upper,
                    k + "c": x.ci_lower <= v <= x.ci_upper,
                    k + "miss_hi": x.ci_lower > v,
                    k + "miss_lo": x.ci_upper < v,
                }
            )
        out.append(rec)
    return out


def report(d):
    for (law, t), x in d.groupby(["law", "target"]):
        h = x[x.hide]
        s = x[~x.hide]
        print(
            f"{law:10s} {t} truth {x.truth.iloc[0]:.3f} R={len(x)} | slope {x.sc.mean():.3f} rule {x.ec.mean():.3f} (above {x.emiss_hi.mean():.3f} below {x.emiss_lo.mean():.3f}) | shown today {s.sc.mean():.3f} withheld {len(h) / len(x):.3f}: rule covers {h.ec.mean():.3f} (slope {h.sc.mean():.3f}) | len rule/slope {(x.ehi - x.elo).mean() / (x.shi - x.slo).mean():.2f} med len {(x.ehi - x.elo).median():.3f} | {dict(x.estatus.value_counts())}"
        )


if __name__ == "__main__":
    R = int(sys.argv[2])
    names = sys.argv[1].split(",")
    for nm in names:
        with ProcessPoolExecutor(4) as p:
            rows = [r for z in p.map(one, [(nm, i) for i in range(R)], chunksize=10) for r in z]
        d = pd.DataFrame(rows)
        if "err" in d:
            print(nm, "errors", d.err.notna().sum(), d.err.dropna().head(2).tolist())
            d = d[d.err.isna()] if "target" in d else d.iloc[:0]
        if len(d):
            report(d)
        sys.stdout.flush()
