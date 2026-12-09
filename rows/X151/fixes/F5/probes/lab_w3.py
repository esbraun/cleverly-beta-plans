"""X151-F5 re-review item 9: labels of the D3 weighted cell and 3-arm cell (no fits beyond 10 seeds
each). Does the shipped grid read `supported` at these laws, so the floor's label checks there have
something to measure?

Weighted cell: D2 mix30 law at lo = 0.05, no `id`; sampling weight w = exp(0.5 z) * (1.5 in the 70
low clusters, 1 in the 30 high ones), z ~ N(0, 1) iid, normalized to mean 1 (`weights="w"`).
3-arm cell: arm 2 at probability 0.03 in the 70 low clusters and 0.2 in the 30 high ones, arms 0 and
1 split the rest equally; Y ~ Bernoulli(expit(_lq(min(A, 1), W) + 0.3 * [A = 2])); no `id`;
D2 learners. Seeds default_rng(300 + s). Each cell is fitted twice: the default `TMLE()`
(cross-fitted; the weighted fit also asks for the ATT) and the configuration T06 / T08 register
(`cross_fit=False`; the weighted fit reads ey0, ey1, ate, rr, or as T06 does).
Usage: OMP_NUM_THREADS=1 python lab_w3.py
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, warnings, collections, time
import numpy as np, pandas as pd
from scipy.special import expit
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2")
import d2, cells as C  # noqa: E402
from cleverly.estimators import TMLE  # noqa: E402

warnings.simplefilter("ignore")
C.MIX30 = (30, 0.9, 0.05)
cell = [x for x in C.build_cells() if x["name"] == "iid_mix30"][0]
cnt = collections.Counter(); t0 = time.process_time()
for s in range(10):
    rng = np.random.default_rng(300 + s)
    d, cov, cl, _ = d2.point_draw(cell, rng)
    low = d["v"].to_numpy() < 0.5
    w = np.exp(0.5 * rng.normal(size=len(d))) * np.where(low, 1.5, 1.0); d["w"] = w / w.mean()
    for tag, kw in (("default", dict(estimands=("ate", "ey1", "ey0", "att"))),
                    ("in-sample", dict(cross_fit=False, estimands=("ey0", "ey1", "ate", "rr", "or")))):
        q, g = d2.learners()
        r = TMLE(outcome_learner=q, treatment_learner=g, random_state=s, **kw).fit(
            d, outcome="Y", treatment="A", covariates=cov, weights="w").single()
        for e in r.keys():
            cnt[("weighted", tag, str(e), str(r[e].support.label), str(r[e].support.row))] += 1
    # 3-arm
    rng = np.random.default_rng(300 + s)
    d, cov, cl, _ = d2.point_draw(cell, rng)
    hr = d["v"].to_numpy() > 0.5; n = len(d)
    p2 = np.where(hr, 0.2, 0.03); u = rng.random(n)
    A = np.where(u < p2, 2, np.where(u < p2 + (1 - p2) / 2, 1, 0))
    W = d[list(d2.COV)].to_numpy()
    lq = np.where(A == 0, d2._lq(0, W), d2._lq(1, W)) + 0.3 * (A == 2)
    d["A"] = A; d["Y"] = rng.binomial(1, expit(lq)).astype(float)
    for tag, kw in (("default", {}), ("in-sample", dict(cross_fit=False))):
        q, g = d2.learners()
        r = TMLE(outcome_learner=q, treatment_learner=g, random_state=s, **kw).fit(
            d, outcome="Y", treatment="A", covariates=cov).single()
        for key in r.keys():
            cnt[("3arm", tag, str(key), str(r[key].support.label), str(r[key].support.row))] += 1
for k, v in sorted(cnt.items()):
    print(k, v)
print("cleverly-tmle", os.environ.get("CLEVERLY_COMMIT", "(commit not set)"), "CPU s %.0f" % (time.process_time() - t0))
