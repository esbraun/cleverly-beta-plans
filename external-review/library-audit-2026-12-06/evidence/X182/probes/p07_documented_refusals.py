"""X182 probe 7: a sample of the refusals docs/technical-reference/scope-and-refusals.md lists,
reachable from the study API, with the code the table states. The full table (about 650 rows)
is cross-checked against X145's composition fuzzer; this sample spans the sections.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly as cl
from cleverly.datasets import make_binary_outcome

warnings.simplefilter("ignore")
LR = lambda: LogisticRegression(max_iter=500)
b, _ = make_binary_outcome(n=600, seed=1)
d = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))
s = cl.CausalStudy(b, design=cl.PointTreatment(**d))
ate = s.identify(cl.ATE(reference=0))
rng = np.random.default_rng(0)
bc = b.copy(); bc["cid"] = rng.integers(0, 60, len(bc))
sc = cl.CausalStudy(bc, design=cl.PointTreatment(**d, cluster="cid"))
fit = lambda: ate.estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1)
from sklearn.linear_model import LinearRegression
dr = lambda: ate.estimate(cl.DRTMLEMethod(reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression()), outcome_learner=LR(), treatment_learner=LR(), random_state=1)

cases = [
    ("CTMLE with cluster (greedy)", "implementation_gap",
     lambda: sc.identify(cl.ATE(reference=0)).estimate("collaborative_tmle", outcome_learner=LR(), treatment_learner=LR(), random_state=1)),
    ("stratify_by='treatment'", "implementation_gap",
     lambda: ate.estimate(cl.TMLEMethod(cross_fitting=cl.CrossFitting(stratify_by="treatment")), outcome_learner=LR(), treatment_learner=LR(), random_state=1)),
    ("method='sdr' on point", "api_redirection", lambda: ate.estimate("sdr")),
    ("omitted confounding on DRTMLE", "implementation_gap", lambda: dr().sensitivity.omitted_confounding()),
    ("corrections after TMLE", "invalid_declaration", lambda: fit().diagnostics.corrections()),
    ("benchmark naming every covariate", "implementation_gap", lambda: fit().sensitivity.benchmark(["W1", "W2", "W3"])),
    ("ATT E-value binomial", "implementation_gap",
     lambda: s.identify(cl.ATT(reference=0)).estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1).sensitivity.evalue()),
    ("ReplicateDesign JK2", "invalid_declaration", lambda: cl.ReplicateDesign(columns=("r1", "r2"), type="JK2")),
    ("ReplicateDesign fpc", "different_estimand", lambda: cl.ReplicateDesign(columns=("r1", "r2"), type="BRR", fpc=0.1)),
    ("CTMLE greedy ci", "inference_gap",
     lambda: ate.estimate("collaborative_tmle", outcome_learner=LR(), treatment_learner=LR(), random_state=1)["ate"].ci),
    ("CTMLE ATT", "implementation_gap",
     lambda: s.identify(cl.ATT(reference=0)).estimate("collaborative_tmle", outcome_learner=LR(), treatment_learner=LR(), random_state=1)),
    ("riesz direct in sample", "inference_gap",
     lambda: ate.estimate("riesz_tmle", outcome_learner=LR(), cross_fit=False, random_state=1)),
    ("riesz direct with treatment learner", "invalid_declaration",
     lambda: ate.estimate("riesz_tmle", outcome_learner=LR(), treatment_learner=LR(), random_state=1)),
    ("riesz ATT", "implementation_gap",
     lambda: s.identify(cl.ATT(reference=0)).estimate("riesz_tmle", outcome_learner=LR(), random_state=1)),
    ("EP on ATE", "different_estimand", lambda: ate.estimate("ep")),
    ("atmle without trial", "invalid_declaration", lambda: ate.estimate("atmle")),
]
bad = []
for name, code, fn in cases:
    try:
        fn()
        got, msg = "no refusal", ""
    except cl.CleverlyError as e:
        got = getattr(getattr(getattr(e, "refusal", None), "reason", None), "value", None)
        msg = str(e)[:150]
    except Exception as e:
        got, msg = f"{type(e).__name__} (not CleverlyError)", str(e)[:150]
    ok = got == code
    print(f"{'ok ' if ok else 'DIFF'} {name:36s} doc={code:20s} got={got} | {msg if not ok else ''}")
    if not ok:
        bad.append((name, code, got, msg))
print("DIFFERENCES", len(bad))
