"""X424 review: the skipped direction (moved O <= 0) at tilt 0. Usage: pole.py LAW R"""

import os, sys, warnings

sys.path.insert(
    0,
    os.environ.get(
        "X399", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../X399/independent-plan-review")
    ),
)
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from unittest.mock import patch
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
import cover as c, fix
from cleverly.inference import _hidden as H

ORIG = H.observed_variance
# empty or one-sided stratum A=1, W=1; the outcome model extrapolates or shrinks
LAWS = {
    "few": c.L["few"],
    "ref_p2": c.L["ref_p2"],
    "ordinary": c.L["ordinary"],
    "extrap": dict(
        pw=[0.5, 0.5], g=[0.5, 0.5], q=[[0.01, 0.30], [0.05, 0.01]], pi=[[0.9, 0.9], [0.9, 0.002]], n=2000
    ),
    "extrap_mild": dict(
        pw=[0.5, 0.5], g=[0.5, 0.5], q=[[0.03, 0.20], [0.06, 0.05]], pi=[[0.9, 0.9], [0.9, 0.002]], n=2000
    ),
    "additive": dict(
        pw=[0.5, 0.5], g=[0.5, 0.5], q=[[0.02, 0.10], [0.04, 0.18]], pi=[[0.9, 0.9], [0.9, 0.002]], n=2000
    ),
    "shrunk": dict(
        pw=[0.5, 0.5],
        g=[0.5, 0.5],
        q=[[0.01, 0.01], [0.01, 0.06]],
        pi=[[0.9, 0.9], [0.9, 0.002]],
        n=2000,
        C=0.1,
    ),
}


def reach(order, y, alpha, value, wb, wo, pi, B, O, pred, mode, info):
    """mode skip: plan rev 1. mode end: at a pole only, replace the fitted risk of the cut by its farthest allowed value."""
    idx, k, v, q = fix.cuts(order, y, alpha, value)
    if not k.size:
        return 0.0
    cum = lambda x: np.cumsum(x[idx])[k]
    out = 0.0
    for s in (1.0, -1.0):
        ok = np.isnan(v) | (v == (0 if s > 0 else 1))
        if not ok.any():
            continue
        B1, O1 = np.clip(B + s * q * cum(wb), 0, 1), O + s * q * cum(wo)
        pole = O1 <= 0
        if np.any(pole & ok):
            info["pole"] = True
        if mode == "end":
            B1 = np.where(pole, np.clip(B - cum(wb * pred) + (1 - q) * cum(wb), 0, 1), B1)
            O1 = np.where(pole, O - cum(wo * pred) + (1 - q) * cum(wo), O1)
        if mode == "set":  # every direction: put the cut at its farthest allowed risk
            to = q if s > 0 else 1 - q
            B1 = np.clip(B - cum(wb * pred) + to * cum(wb), 0, 1)
            O1 = O - cum(wo * pred) + to * cum(wo)
        good = ok & (O1 > 1e-9)
        if good.any():
            out = max(out, float(np.max(abs(B1[good] / O1[good] - B / O))))
    return out


def rule(mode, info):
    def f(arm, nat, alpha, slopes):
        if nat.tilt is not None or np.ndim(slopes[0]) or tuple(slopes) == (-1.0, 1.0):
            return ORIG(arm, nat, alpha, slopes)
        O = -1 / slopes[0]
        B = slopes[1] * O * O
        p = arm.population
        node = p.nodes[0]
        pi = nat.response
        g = nat.chances[0]
        pred = arm.predictions[0]
        tot = p.weights.sum()
        z = H.reference_quantile(alpha)
        add = 0.0
        for a in range(g.shape[1]):
            on = slopes[0] * arm.chances[0][:, a]
            mass = p.weights * abs(on + slopes[1] * g[:, a])
            use = mass > 0
            if not use.any():
                continue
            left = p.weights * on / node.bounded[:, a]
            right = p.weights * slopes[1] / pi[:, a]
            f_ = (node.taken == a) & np.isfinite(p.outcome)
            y = np.where(f_, p.outcome, np.nan)[use]
            credit = (
                np.sum(np.where(f_, left * arm.residuals[0] + right * nat.residuals[0], 0.0) ** 2) / tot**2
            )
            with np.errstate(divide="ignore"):
                raw = mass / np.where(g[:, a] > 0, node.raw[:, a], 1.0)
            T = 0.0
            for order, value in ((abs(left + right), None), (raw, None), (-pred[:, a], 0), (pred[:, a], 1)):
                T = max(
                    T,
                    H._reach(order[use], mass[use], y, alpha, value) / tot,
                    reach(
                        order[use],
                        y,
                        alpha,
                        value,
                        (p.weights * arm.chances[0][:, a])[use] / tot,
                        (p.weights * g[:, a])[use] / tot,
                        pi[use, a],
                        B,
                        O,
                        pred[use, a],
                        mode,
                        info,
                    )
                    if mode != "base"
                    else 0.0,
                )
            add += max(0.0, (T / z) ** 2 - credit)
        return add, add

    return f


def one(a):
    name, i = a
    l = LAWS[name]
    tr = c.means(dict(l, t=0.0))["paf"]
    rng = np.random.default_rng([424, 5501, list(LAWS).index(name), i])
    n = l["n"]
    w = rng.choice(2, n, p=l["pw"])
    A = rng.binomial(1, np.array(l["g"])[w])
    r = rng.binomial(1, np.array(l["pi"])[A, w])
    y = np.where(r, rng.binomial(1, np.array(l["q"])[A, w]), np.nan)
    d = pd.DataFrame(dict(A=A, R=r, Y=y, W=w))
    m = int(r[(A == 1) & (w == 1)].sum())
    o = (
        c.ix()
        if "C" not in l
        else make_pipeline(PolynomialFeatures(2, interaction_only=True), LogisticRegression(C=l["C"]))
    )
    row = dict(law=name, m=m, truth=tr)
    for mode in ("base", "skip", "end", "set"):
        info = {}
        with warnings.catch_warnings(), patch.object(H, "observed_variance", rule(mode, info)):
            warnings.simplefilter("ignore")
            e = (
                c.TMLE(
                    outcome_learner=o,
                    treatment_learner=c.lr(),
                    missingness_learner=c.ix(),
                    cross_fit=False,
                    simultaneous=False,
                    random_state=1,
                    estimands=("par", "paf"),
                )
                .fit(d, delta="R", outcome="Y", treatment="A", covariates=["W"])
                .single()["paf"]
            )
        lo, hi = e.plugin_interval
        row.update({mode: lo <= tr <= hi, mode + "_len": hi - lo, "label": e.support.label, "psi": e.psi})
        row["pole"] = row.get("pole", False) or "pole" in info
    return row


if __name__ == "__main__":
    for nm in sys.argv[1].split(","):
        with ProcessPoolExecutor(4) as p:
            d = pd.DataFrame(list(p.map(one, [(nm, i) for i in range(int(sys.argv[2]))], chunksize=5)))
        print(f"{nm}: truth {d.truth[0]:.3f} labels {dict(d.label.value_counts())}")
        for lab, x in [
            ("all", d),
            ("pole", d[d.pole]),
            ("empty", d[d.m == 0]),
            ("supported", d[d.label == "supported"]),
        ]:
            print(
                f"  {lab:9s} n={len(x)} main {x.base.mean():.3f} plan(skip) {x.skip.mean():.3f} pole fixed {x.end.mean():.3f} farthest risk {x.set.mean():.3f} | median length {x.base_len.median():.2f} {x.skip_len.median():.2f} {x.end_len.median():.2f} {x.set_len.median():.2f}",
                flush=True,
            )
