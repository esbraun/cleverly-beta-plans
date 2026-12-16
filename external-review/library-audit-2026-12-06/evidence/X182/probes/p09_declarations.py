"""X182 probe 9: the rule declaration (FunctionDeclaration of src/cleverly/_declarations.py)
through the public Rule plan on a point fit: None and "estimated" refuse with CapabilityError
before any learner; an unknown value, an array and pd.NA raise DataError naming the field.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly as cl
from cleverly.interventions import Rule
from cleverly.datasets import make_binary_outcome

warnings.simplefilter("ignore")
b, _ = make_binary_outcome(n=500, seed=1)
s = cl.CausalStudy(b, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
fn = lambda X: (X["W1"] > 0).astype(int)
for kind in ("known", None, "estimated", "fixed", np.array(["known"]), pd.NA):
    try:
        rule = Rule(fn, "w1_pos", rule_kind=kind)
        r = s.identify(cl.RegimeMean(rule)).estimate(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=1)
        out = f"fit: {list(r.estimates)} {r[list(r.estimates)[0]].support.label}"
    except Exception as e:
        ref = getattr(e, "refusal", None)
        out = f"{type(e).__name__} code={getattr(getattr(ref, 'reason', None), 'value', None)} names_field={'rule_kind' in str(e)}: {str(e)[:120]}"
    print(f"rule_kind={kind!r:22s} -> {out}")
