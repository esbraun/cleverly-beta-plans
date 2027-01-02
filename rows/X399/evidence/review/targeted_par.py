"""Farthest risk with the fitted part taken from the targeted surface (targ) or the initial one (init).

Usage: targeted.py LAW[,LAW] R [cf|shrunk]. Each fit is scored under both, and against main.
"""

import os, sys, warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("X399", os.path.join(HERE, "../../X399/independent-plan-review")))
sys.path.insert(0, os.environ.get("X424", HERE))
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from unittest.mock import patch
import numpy as np, pandas as pd
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
import cover as c, fix, pole
import importlib

T_ = importlib.import_module("cleverly.estimators.tmle")
from cleverly.targets import base as BASE
from cleverly.inference import _hidden as H, results as R_
from cleverly.sensitivity import _tilt_targeting as TT
from cleverly.sensitivity.missingness import missingness_tilt

SEEN = {}
MODE = ["main"]; PAF=[True]
ORIG = R_.attributable
OBS = H.observed_variance
arm0, nat0, comp0 = TT.arm_mean_curves, TT.natural_course_curve, T_._with_arm_components


def arm_curves(solve, *a, **k):
    SEEN["arm"] = (solve.outcome, solve.mechanism)
    return arm0(solve, *a, **k)


def nat_curve(solve, *a, **k):
    SEEN["nat"] = (solve.outcome, solve.mechanism)
    return nat0(solve, *a, **k)


def components(est, context, *a, **k):
    SEEN["context"] = context
    return comp0(est, context, *a, **k)


mean0 = BASE.natural_course_mean


def natural_mean(scaled, targeted, *a, **k):
    SEEN["natq"] = np.asarray(targeted.observed, float)
    return mean0(scaled, targeted, *a, **k)


def M(x, p, t):
    x = np.broadcast_to(np.asarray(x, float), p.shape)
    with np.errstate(divide="ignore"):
        return x if np.all(t == 0) else p * x + (1 - p) * expit(logit(x) + t)


def bound(arm, nat, alpha, B, O, mode):
    p = arm.population
    w = p.weights / p.weights.sum()
    node = p.nodes[0]
    n = len(w)
    pi, G = nat.response, nat.chances[0]
    pred = arm.predictions[0]
    K = G.shape[1]
    A = node.taken
    t = np.zeros(K) if nat.tilt is None else nat.tilt
    kap = np.ones_like(G) if nat.kappa is None else nat.kappa
    ref = int(np.argmax(arm.chances[0][0]))
    rows = np.arange(n)
    z = H.reference_quantile(alpha)
    add = 0.0
    if nat.tilt is None:
        ctx = SEEN["context"]
        code = ctx.reference
        qa = np.asarray(ctx.targeted.arms[code], float)
        qo = SEEN["natq"]
        mb, mo, pb, po = qa, qo, pi[:, ref], pi[rows, A]
    else:
        (qa, ga), (qn, gn) = SEEN["arm"], SEEN["nat"]
        pb, po = ga[:, ref], gn[rows, A]
        mb, mo = M(qa[:, ref], pb, t[ref]), M(qn[rows, A], po, t[A])
    gap = max(abs(w @ mb - B), abs(w @ mo - O))
    SEEN["gap"] = max(SEEN.get("gap", 0), gap)
    b, cc = (-1 / O, B / O**2) if PAF[0] else (-1.0, 1.0)
    for a in range(K):
        on = b * arm.chances[0][:, a]
        base = w * abs(on + cc * G[:, a])
        use = base > 0
        if not use.any():
            continue
        k = kap[:, a]
        mass = base * k
        left = w * k * on / node.bounded[:, a]
        right = w * k * cc / pi[:, a]
        f = (A == a) & np.isfinite(p.outcome)
        y = np.where(f, p.outcome, np.nan)[use]
        credit = np.sum(np.where(f, left * arm.residuals[0] + right * nat.residuals[0], 0.0) ** 2)
        with np.errstate(divide="ignore"):
            raw = mass / np.where(G[:, a] > 0, node.raw[:, a], 1.0)
        reach = 0.0
        for order, value in ((abs(left + right), None), (raw, None), (-pred[:, a], 0), (pred[:, a], 1)):
            reach = max(reach, H._reach(order[use], mass[use], y, alpha, value))
            if nat.tilt is not None:
                reach = max(
                    reach,
                    H._reach(
                        order[use], mass[use], y, alpha, value, exact=(base[use], pi[use, a], float(t[a]))
                    ),
                )
            idx, end, v, q = fix.cuts(order[use], y, alpha, value)
            at = np.flatnonzero(use)[idx]
            isb = float(a == ref)
            if mode == "init":
                u = M(pred[at, a], pi[at, a], t[a])
                cb, co = np.cumsum(isb * w[at] * u), np.cumsum(w[at] * G[at, a] * u)
                wo = w[at] * G[at, a]
                p1, p2 = pi[at, a], pi[at, a]
            else:
                own = A[at] == a
                cb, co = np.cumsum(isb * w[at] * mb[at]), np.cumsum(w[at] * own * mo[at])
                wo = w[at] * own
                p1, p2 = pb[at], po[at]
            sb, sbp, so, sop = (np.cumsum(x) for x in (isb * w[at], isb * w[at] * p1, wo, wo * p2))
            for e, seen, qq in zip(end, v, q):
                for to in [qq] if seen == 0 else [1 - qq] if seen == 1 else [0.0, 1.0]:
                    h = to if to in (0.0, 1.0) or t[a] == 0 else float(expit(logit(to) + t[a]))
                    B1 = np.clip(B - cb[e] + to * sbp[e] + h * (sb[e] - sbp[e]), 0, 1)
                    O1 = O - co[e] + to * sop[e] + h * (so[e] - sop[e])
                    if not PAF[0]:
                        reach = max(reach, abs((O1 - B1) - (O - B)))
                    elif O1 > 1e-12:
                        reach = max(reach, abs(B / O - B1 / O1))
                    else:
                        SEEN["pole"] = True
        add += max(0.0, (reach / z) ** 2 - credit)
    return add


def attributable(e, arm, nat, B, O, **k):
    old = ORIG(e, arm, nat, B, O, **k)
    if MODE[0] == "main" or old._contrast is None or k.get("fold"):
        return old
    PAF[0] = e.scale == "fraction"
    return replace(
        old, _contrast=replace(old._contrast, bound=bound(arm, nat, e.alpha, B, O, MODE[0]), exact=0.0)
    )


LAWS = dict(c.L)
LAWS.update({k: dict(v, t=0) for k, v in pole.LAWS.items() if k not in c.L})
EXTRA = {
    "refshift": dict(
        pw=[0.5, 0.5],
        g=[0.5, 0.5],
        q=[[0.05, 0.01], [0.30, 0.30]],
        pi=[[0.9, 0.002], [0.9, 0.9]],
        n=2000,
        t=0,
    )
}
LAWS.update(EXTRA)


def one(arg):
    name, i, t, kind = arg
    l = dict(LAWS[name], t=t)
    tr = c.means(l)["paf"]
    rng = np.random.default_rng([399, 77003, sorted(LAWS).index(name), i])
    n = l["n"]
    q, pi = np.array(l["q"]), np.array(l["pi"])
    w = rng.choice(len(l["pw"]), n, p=l["pw"])
    a = rng.binomial(1, np.array(l["g"])[w])
    r = rng.binomial(1, pi[a, w])
    y = np.where(r, rng.binomial(1, q[a, w]), np.nan)
    d = pd.DataFrame(dict(A=a, R=r, Y=y, W=w))
    m = int(r[pi[a, w] < 0.05].sum())
    o = (
        c.ix()
        if kind != "shrunk"
        else make_pipeline(PolynomialFeatures(2, interaction_only=True), LogisticRegression(C=0.1))
    )
    row = dict(law=name, m=m)
    SEEN.clear()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            for mode in ("main", "init", "targ"):
                MODE[0] = mode if t == 0 else "main"
                f = (
                    c.TMLE(
                        outcome_learner=o,
                        treatment_learner=c.lr(),
                        missingness_learner=c.ix(),
                        cross_fit=kind == "cf",
                        n_folds=5,
                        simultaneous=False,
                        random_state=i,
                        estimands=("par", "paf"),
                    )
                    .fit(d, delta="R", outcome="Y", treatment="A", covariates=["W"])
                    .single()
                )
                MODE[0] = mode
                if t == 0:
                    e = f["paf"]
                    lo, hi = e.plugin_interval
                    row["label"] = e.support.label
                else:
                    F = missingness_tilt(f, [float(t)], estimands=["paf"]).to_frame().iloc[0]
                    lo, hi = F.ci_lower, F.ci_upper
                    if mode == "main":
                        row["hide"] = bool(np.isnan(lo))
                row[mode] = lo <= tr <= hi
                row[mode + "_len"] = hi - lo
        except ValueError as x:
            return dict(law=name, err=repr(x)[:80])
    row.update(gap=SEEN.get("gap", 0), pole="pole" in SEEN)
    return row


TT.arm_mean_curves, TT.natural_course_curve, T_._with_arm_components, R_.attributable = (
    arm_curves,
    nat_curve,
    components,
    attributable,
)
BASE.natural_course_mean = natural_mean
if hasattr(T_, "natural_course_mean"):
    T_.natural_course_mean = natural_mean
if __name__ == "__main__":
    kind = sys.argv[3] if len(sys.argv) > 3 else ""
    for nm in sys.argv[1].split(","):
        nm, _, tt = nm.partition(":")
        t = float(tt) if tt else LAWS[nm]["t"]
        with ProcessPoolExecutor(4) as p:
            d = pd.DataFrame(
                list(p.map(one, [(nm, i, t, kind) for i in range(int(sys.argv[2]))], chunksize=5))
            )
        if "err" in d:
            print(nm, "errors", d.err.notna().sum(), d.err.dropna().iloc[:1].tolist())
            d = d[d.err.isna()]
        print(f"{nm} t={t} {kind} gap {d.gap.max():.1e} pole {d.pole.mean():.3f}")
        for lab, x in [
            ("all", d),
            ("restored", d[d.hide == True] if "hide" in d else d[:0]),
            ("empty", d[d.m == 0]),
            ("supported", d[d.label == "supported"] if "label" in d else d[:0]),
        ]:
            if len(x):
                print(
                    f"  {lab:9s} n={len(x)} main {x.main.mean():.3f} init {x.init.mean():.3f} targ {x.targ.mean():.3f} | median length {x.main_len.median():.2f} {x.init_len.median():.2f} {x.targ_len.median():.2f}",
                    flush=True,
                )
