"""X151-F5: does any positivity or concentrated-weight warning fire on a D1 `iid_mix6` draw?

Draws D1's `iid_mix6` cell (rows/X151/fixes/F1/d1, read only) for REPS replicates, fits the library
TMLE as D1 does (with and without the cluster id) with warnings recorded, and prints every distinct
warning category and message head, the label, and the treated arm's inverse-propensity Kish count.
Usage: PYTHONPATH=<cleverly 7fec4e78>/src python p16_mix6_warnings.py [REPS]
"""
import os, sys, warnings
from collections import Counter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D1 = os.path.join(HERE, "..", "fixes", "F1", "d1")
sys.path.insert(0, D1)
import d1  # noqa: E402
import cells as C  # noqa: E402

REPS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
cell = next(c for c in C.build_cells() if c["name"] == "iid_mix6")
seen = Counter(); labels = Counter(); kish = []; warned = Counter()
EST = {"att request": tuple(cell["estimands"]), "no att": tuple(e for e in cell["estimands"] if e != "att")}
for rep in range(REPS):
    rng = np.random.default_rng(d1.seed_seq(cell["name"], rep))
    d, cov, cl, w = d1.point_draw(cell, rng)
    for with_id, est in ((True, "att request"), (True, "no att"), (False, "no att")):
        from cleverly.estimators import TMLE
        q, g = d1.learners()
        kw = {"id": "cl"} if with_id else {}
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            r = TMLE(outcome_learner=q, treatment_learner=g, random_state=rep,
                     estimands=EST[est]).fit(d, outcome="Y", treatment="A", covariates=cov, **kw).single()
        cats = sorted({x.category.__name__ for x in ws})
        warned[(with_id, est, ",".join(cats) or "none")] += 1
        for x in ws:
            seen[(with_id, est, x.category.__name__, str(x.message)[:60])] += 1
        for name in ("ate", "ey1"):
            labels[(with_id, est, name, str(r[name].support.label))] += 1
    A = d["A"].to_numpy().astype(bool); p = np.where(np.isin(cl, np.unique(cl[d["v"].to_numpy() > 0])), 0.9, 0.02)
    h = 1 / p[A]; kish.append(h.sum() ** 2 / (h ** 2).sum())
print("reps", REPS)
print("replicates by warning categories (with_id, request, categories):", dict(warned))
print("warning heads:", sorted({k[2] + ": " + k[3] for k in seen}))
print("labels:", dict(labels))
print("treated-arm Kish count of 1/g (true g): median %.1f, range %.1f-%.1f" % (np.median(kish), min(kish), max(kish)))
