"""X149 probe 04: the full-refit bootstrap of a point TMLE fit, by hand.

Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE

warnings.simplefilter("ignore")
results = []


def ok(name, cond, detail=""):
    results.append((name, bool(cond), detail))


def data(n, seed, clusters=None):
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n)
    a = rng.binomial(1, expit(0.4 * w1))
    y = rng.binomial(1, expit(-0.5 + 0.7 * a + 0.8 * w1)).astype(float)
    f = pd.DataFrame({"Y": y, "A": a, "W1": w1})
    if clusters:
        f["cl"] = rng.integers(0, clusters, size=n)
    return f


def est(**kw):
    return TMLE(
        outcome_learner=LogisticRegression(max_iter=1000),
        treatment_learner=LogisticRegression(max_iter=1000),
        cross_fit=False,
        random_state=7,
        **kw,
    )


f = data(600, 1)
res = est(n_bootstrap=60).fit(f, outcome="Y", treatment="A", covariates=["W1"]).single()
e = res.estimates["ate"]
b = e.bootstrap
draws = np.asarray(b.draws)
ok("bootstrap SE = sd(draws, ddof=1)", np.isclose(b.std_error, np.std(draws[np.isfinite(draws)], ddof=1), rtol=1e-12), f"{b.std_error} vs {np.std(draws, ddof=1)}")
q = np.quantile(draws[np.isfinite(draws)], [0.025, 0.975])
ok("percentile ci = np.quantile", np.allclose(b.ci, q, rtol=1e-12), f"{b.ci} vs {q}")
ok("n_replicates + n_failed = 60", b.n_replicates + b.n_failed == 60, f"{b.n_replicates} {b.n_failed}")
print("bootstrap support:", b.support.label, "|", b.support.reason[:160])

# repeat bit for bit; n_jobs=1 against n_jobs=4
res2 = est(n_bootstrap=60).fit(f, outcome="Y", treatment="A", covariates=["W1"]).single()
ok("bootstrap repeats bit for bit", np.array_equal(res2.estimates["ate"].bootstrap.draws, draws))
res4 = est(n_bootstrap=60, n_jobs=4).fit(f, outcome="Y", treatment="A", covariates=["W1"]).single()
ok("n_jobs=4 equals n_jobs=1", np.array_equal(res4.estimates["ate"].bootstrap.draws, draws))
# the point estimate and its influence-curve interval do not move with n_bootstrap
res0 = est().fit(f, outcome="Y", treatment="A", covariates=["W1"]).single()
ok("bootstrap leaves the point and IC interval", res0.estimates["ate"].psi == e.psi and res0.estimates["ate"].ci == e.ci)

# hand-replicate draw 0 from the documented construction: SeedSequence(seed).spawn(B)[0]
for seed in (7,):
    seq = np.random.SeedSequence(seed).spawn(60)[0]
    idx = np.random.default_rng(seq).integers(0, 600, size=600, dtype=np.int64)
    sub = f.iloc[idx].reset_index(drop=True)
    r = est().fit(sub, outcome="Y", treatment="A", covariates=["W1"]).single()
    hit = np.isclose(r.estimates["ate"].psi, draws, rtol=0, atol=1e-10)
    ok(f"draw reproduced by hand (seed {seed})", hit.any(), f"hand {r.estimates['ate'].psi:.6f}; first draws {draws[:3]}")

# cluster bootstrap: resamples whole clusters
fc = data(800, 2, clusters=50)
rc = est(n_bootstrap=40).fit(fc, outcome="Y", treatment="A", covariates=["W1"], id="cl").single()
bc = rc.estimates["ate"].bootstrap
print("cluster bootstrap: n_replicates", bc.n_replicates, "support", bc.support.label, "|", bc.support.reason[:120])
ri = est(n_bootstrap=40, bootstrap_resampling="iid").fit(fc, outcome="Y", treatment="A", covariates=["W1"], id="cl").single()
bi = ri.estimates["ate"].bootstrap
print("iid on clustered data: support", bi.support.label, "|", bi.support.reason[:200])
ok("cluster and iid resampling differ", not np.array_equal(bc.draws, bi.draws))

# BCa refused on a point fit, as documented
try:
    est(n_bootstrap=20, bootstrap_interval="bca").fit(f, outcome="Y", treatment="A", covariates=["W1"])
    ok("point fit refuses bca", False, "accepted")
except Exception as exc:  # noqa: BLE001
    ok("point fit refuses bca", True)
    print("bca refusal:", type(exc).__name__, str(exc)[:200])

# n_bootstrap=1 and negative
for bad in (1, -3):
    try:
        est(n_bootstrap=bad).fit(f, outcome="Y", treatment="A", covariates=["W1"])
        ok(f"n_bootstrap={bad} refused", False, "accepted")
    except Exception as exc:  # noqa: BLE001
        ok(f"n_bootstrap={bad} refused", True)
        print(f"n_bootstrap={bad}:", type(exc).__name__, str(exc)[:160])

for name, good, detail in results:
    print(("PASS " if good else "FAIL ") + name + ("" if good else "  " + detail))
print(f"{sum(g for _, g, _ in results)}/{len(results)} pass")
