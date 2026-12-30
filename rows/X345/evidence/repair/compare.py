"""Compare reported numbers exactly on the same inputs. Run from tmle."""

import hashlib
import json
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
import cleverly
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.targeting_curves import targeting_fit
from sklearn.linear_model import LinearRegression, LogisticRegression
from tests.unit.test_constant_arm_any_outcome import frame, point, settings

warnings.filterwarnings("ignore")
here = Path(__file__).resolve().parent
tree = sys.argv[1]
source = Path(cleverly.__file__).resolve().relative_to(Path.cwd().parent)
assert source.parts[0] == tree
print(source.as_posix())
out = {}


def exact(x):
    if isinstance(x, (float, np.floating)):
        return float(x).hex()
    if isinstance(x, np.generic):
        return x.item()
    return x


def record(name, f):
    out[name] = {}
    for key, e in f.estimates.items():
        r = dict(
            psi=e.psi,
            variance=e.variance,
            plugin=e.plugin_std_error,
            inference=e.inference,
            label=e.support.label,
            curve=hashlib.sha256(np.asarray(e.influence_curve, dtype="<f8").tobytes()).hexdigest(),
        )
        if e.supplies_inference:
            r.update(se=e.std_error, lower=e.ci[0], upper=e.ci[1], p=e.pvalue)
        out[name][key] = {k: exact(v) for k, v in r.items()}


def curve(name, fit, w):
    result = targeting_fit(
        fit, fit.data, {"s": w}, pair=(1.0, 0.0), groups=5, n_half_samples=200, random_state=1
    )
    out[name] = {
        str(r["quantity"]) + ":" + str(r["q"]): {k: exact(v) for k, v in r.items()}
        for r in pd.DataFrame(result.estimates).to_dict("records")
    }


d = frame(5.0)
d.Y = np.where(d.A, d.Y, 2 + d.W.abs())
d["wt"] = np.random.default_rng(3).uniform(0.5, 2, len(d))
for name, kw in [
    ("plain", {}),
    ("weighted", dict(weights="wt")),
    ("strata", dict(strata="V")),
    ("both", dict(weights="wt", strata="V")),
]:
    f = point(d, **kw)
    record(name, f)
    if name in ("plain", "weighted"):
        curve(name + "_curve", f, d.W.to_numpy())
record("binary", point(d.assign(Y=(d.Y > 3).astype(int)), binary=True, strata="V"))
record("constant", point(frame(5.0), strata="V"))


def iptw(x):
    return (
        AdaptiveIPTW(
            treatment_learner=LogisticRegression(),
            reduced_outcome_learner=LinearRegression(),
            cross_fit=False,
            random_state=0,
            simultaneous=False,
            estimands=["ate", "ey1", "ey0"],
        )
        .fit(
            x,
            outcome="Y",
            treatment="A",
            covariates=["W", "V"],
            treatment_probabilities=np.full((len(x), 2), 0.5),
            strata="V",
        )
        .single()
    )


record("iptw", iptw(d))
r = np.random.default_rng(1)
n = 800
w = r.normal(size=n)
v = r.integers(0, 2, n)
a = r.integers(0, 2, n)
y = np.where(v == 1, r.choice([0.1 + 0.2, 0.3], n) - 0.3, r.gamma(2, 2.5, n))
x = pd.DataFrame(dict(W=w, V=v, A=a, Y=y))
record(
    "scale",
    TMLE(estimands=("ey0", "ey1", "ate"), **{**settings(), "q_bounds": (0.0, 200.0)})
    .fit(x, outcome="Y", treatment="A", covariates=["W", "V"], strata="V")
    .single(),
)
record("scale_iptw", iptw(x))
r = np.random.default_rng(0)
n = 600
w = r.normal(size=n)
a = r.binomial(1, 0.5, n)
wt = r.uniform(0.5, 2, n)
y = np.where(a, r.gamma(2, 2.5, n), r.gamma(2, 2.0, n))
order = np.argsort(-w)
rank = np.empty(n)
rank[order] = np.cumsum(wt[order]) / wt.sum()
y[(a == 0) & (rank > 0.58) & (rank < 0.82)] = 5.0
x = pd.DataFrame(dict(W=w, A=a, Y=y, wt=wt))
f = (
    TMLE(estimands=("ate",), **settings())
    .fit(x, outcome="Y", treatment="A", covariates=["W"], weights="wt")
    .single()
)
curve("fifths", f, w)
(here / (tree + ".json")).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", newline="\n")
if tree == "tmle":
    old = json.loads((here / "ref-9318aa3d.json").read_text())
    assert old.keys() == out.keys()
    for name, rows in out.items():
        assert old[name].keys() == rows.keys()
        diffs = {}
        for key, row in rows.items():
            prev = old[name][key]
            changed = sorted(k for k in prev.keys() | row.keys() if prev.get(k) != row.get(k))
            if changed:
                diffs[key] = changed
                assert name in ("scale", "scale_iptw", "fifths")
                assert not {"psi", "estimate", "curve"} & set(changed)
        print(name, len(rows), diffs or "identical")
