"""X155 p04: Monte Carlo smoke (plan C2 alarm rule) of the default direct and the analytic point ATE,
and direct vs analytic agreement, on a known law. R reps at n = 1,000, GLM learners (the outcome
GLM is misspecified: the truth has w1 * w2; the representer is learned or the propensity GLM is right).
  $PY rows/X155/probes/p04_smoke.py R OUT.jsonl
Alarm: coverage < 0.90, or |bias| > 4 MC SE and > 0.1 outcome SD.
"""
import json
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.riesz import AnalyticRepresenter

warnings.simplefilter("ignore")
R, out = int(sys.argv[1]), open(sys.argv[2], "w")


def draw(n, r):
    w1, w2 = r.uniform(-1, 1, n), r.uniform(-1, 1, n)
    z = r.binomial(1, 0.5, n).astype(float)
    g = expit(0.8 * w1 - 0.5 * w2 + 0.4 * z)
    a = r.binomial(1, g)
    q = lambda t: expit(-0.2 + 0.8 * t + w1 * w2 + 0.3 * z)  # noqa: E731
    return pd.DataFrame({"Y": r.binomial(1, q(a)), "A": a, "W1": w1, "W2": w2, "Z": z}), q(1) - q(0)


big, ite = draw(2_000_000, np.random.default_rng(999))
truth = float(np.mean(ite))
for rep in range(R):
    frame, _ = draw(1000, np.random.default_rng(rep))
    eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "Z"))).identify(ATE())
    row = {"rep": rep, "truth": truth}
    for name, kw in [("direct", {}), ("analytic", {"representer": AnalyticRepresenter(), "treatment_learner": LogisticRegression()})]:
        try:
            f = eff.estimate("riesz_tmle", outcome_learner=LogisticRegression(), random_state=rep, **kw).to_frame().iloc[0]
            row[name] = [float(f["psi"]), float(f["std_err"])]
        except Exception as exc:  # noqa: BLE001
            row[name] = repr(exc)[:200]
    out.write(json.dumps(row) + "\n"); out.flush()
