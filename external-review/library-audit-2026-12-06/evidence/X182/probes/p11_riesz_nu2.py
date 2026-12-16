"""X182 probe 11: the doubly robust nu^2 of omitted-variable sensitivity on a direct Riesz fit.
For the ATE, nu^2 = E[alpha^2] = E[1/g + 1/(1-g)] > 0. Compare direct and analytic representers
and plain TMLE across n, on make_binary_outcome (the probe that showed -9.6 at n = 600).
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly as cl
from cleverly.riesz import AnalyticRepresenter
from cleverly.datasets import make_binary_outcome

warnings.simplefilter("ignore")
LR = lambda: LogisticRegression(max_iter=500)
for n in (600, 2000, 8000):
    for seed in (1, 2):
        b, _ = make_binary_outcome(n=n, seed=seed)
        eff = cl.CausalStudy(b, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).identify(cl.ATE(reference=0))
        out = []
        for tag, fn in (
            ("tmle", lambda: eff.estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1)),
            ("analytic", lambda: eff.estimate(cl.RieszTMLEMethod(representer=AnalyticRepresenter()), outcome_learner=LR(), treatment_learner=LR(), random_state=1)),
            ("direct", lambda: eff.estimate("riesz_tmle", outcome_learner=LR(), random_state=1)),
        ):
            try:
                r = fn()
                el = r.sensitivity.elements()
                out.append(f"{tag}: ate={r['ate'].psi:.3f} nu2={getattr(el, 'nu2', el)}")
            except Exception as e:
                msg = str(e)
                out.append(f"{tag}: ate={r['ate'].psi:.3f} REFUSED {msg[msg.find('returned'):msg.find('returned')+40]}")
        print(n, seed, " | ".join(out))
