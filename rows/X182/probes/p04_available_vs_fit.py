"""X182 probe 4: available_methods() against what each method actually does on a binary-outcome
point design, for every point estimand that needs no extra declaration.

capabilities.md: "`effect.available_methods()` carries the same record for each method before any
fit." So: available=True -> the fit runs (or refuses only for an option we passed); available=False
-> the fit refuses with the same reason code.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import warnings, sys, time
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly as cl
from cleverly.datasets import make_binary_outcome

warnings.simplefilter("ignore")
b, _ = make_binary_outcome(n=600, seed=1)
study = cl.CausalStudy(b, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
LR = lambda: LogisticRegression(C=np.inf, max_iter=1000)
estimands = {
    "ATE": cl.ATE(reference=0), "RR": cl.RiskRatio(reference=0), "OR": cl.OddsRatio(reference=0),
    "CM1": cl.CounterfactualMean(1) if True else None, "ATT": cl.ATT(reference=0), "ATC": cl.ATC(reference=0),
    "NCM": cl.NaturalCourseMean(), "PAR": cl.PopulationAttributableRisk(reference=0),
    "PAF": cl.PopulationAttributableFraction(reference=0),
}
mismatch = []
for ename, est in estimands.items():
    try:
        eff = study.identify(est)
    except Exception as e:
        print(ename, "identify error", type(e).__name__, str(e)[:150]); continue
    av = eff.available_methods().to_frame()
    for _, r in av.iterrows():
        m = r["method"]
        t0 = time.time()
        try:
            eff.estimate(m, outcome_learner=LR(), treatment_learner=LR(), random_state=1)
            got = ("fit", None)
        except cl.CapabilityError as e:
            ref = getattr(e, "refusal", None)
            got = ("refused", getattr(ref, "reason", None).value if getattr(ref, "reason", None) is not None else None, str(e)[:160])
        except Exception as e:
            got = ("error", type(e).__name__, str(e)[:160])
        dt = time.time() - t0
        ok = (r["available"] and got[0] == "fit") or ((not r["available"]) and got[0] == "refused" and got[1] == r["reason_code"])
        tag = "ok " if ok else "MISMATCH"
        print(f"{tag} {ename:4s} {m:20s} available={r['available']!s:5s} code={r['reason_code']!s:20s} -> {got[0]} {got[1:] if not ok else ''} {dt:.1f}s")
        if not ok:
            mismatch.append((ename, m, r["available"], r["reason_code"], got))
print("MISMATCHES", len(mismatch))
for x in mismatch:
    print("  ", x)
