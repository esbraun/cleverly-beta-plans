"""X149 probe 08: diagnostics.influence() columns by hand, and when SparseInfluenceWarning fires.

Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import math
import warnings

import numpy as np
from scipy.stats import norm
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import SparseInfluenceWarning
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE

results = []
frame, _ = make_longitudinal(n=300, seed=0)
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    res = LTMLE(
        {"always": 1, "never": 0},
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        censoring_learner=LogisticRegression(max_iter=1000),
        n_folds=1,
        random_state=0,
    ).fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
sparse_warnings = [w for w in caught if issubclass(w.category, SparseInfluenceWarning)]
report = res.diagnostics.influence()
frame_r = report.to_frame() if hasattr(report, "to_frame") else report
print(frame_r)
flagged = set()
for name, e in res.estimates.items():
    D = np.asarray(e.influence_curve, float)
    D = D - D.mean()
    n = D.size
    m2, m3, m4 = (D**2).mean(), (D**3).mean(), (D**4).mean()
    g, k = m3 / m2**1.5, m4 / m2**2
    rel = math.sqrt((k - 1) / n)
    z = norm.ppf(0.975)
    q2 = (k - 3) * (z**3 - 3 * z) / 6 - g**2 * (z**5 + 2 * z**3 - 3 * z) / 9 - (z**3 + 3 * z) / 2
    loss = -norm.pdf(z) * q2 / n
    row = frame_r.loc[name] if name in frame_r.index else frame_r[frame_r.iloc[:, 0] == name].iloc[0]
    for col, want in (("kish", n / k), ("skewness", g), ("kurtosis", k), ("variance_rel_sd", rel), ("edgeworth_loss", loss)):
        got = float(row[col])
        results.append((f"{name} {col}", math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-12), f"{got} vs {want}"))
    if rel > 0.125:
        flagged.add(name)
msg = " ".join(str(w.message) for w in sparse_warnings)
print("flagged by hand:", flagged, "| warnings:", len(sparse_warnings))
results.append(("warning fires iff some variance_rel_sd > 0.125", bool(flagged) == bool(sparse_warnings), msg[:200]))
for name in flagged:
    results.append((f"warning names {name}", name in msg, msg[:200]))
for nm, good, detail in results:
    print(("PASS " if good else "FAIL ") + nm + ("" if good else "  " + detail))
print(f"{sum(g for _, g, _ in results)}/{len(results)} pass")
