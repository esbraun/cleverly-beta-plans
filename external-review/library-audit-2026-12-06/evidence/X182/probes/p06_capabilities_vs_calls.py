"""X182 probe 6: result.sensitivity.capabilities and result.diagnostics.capabilities against
the calls they describe. "available" -> the call with no arguments returns; anything else ->
the call raises a CleverlyError carrying a refusal. Heavy calls (refute, learners) are skipped.
Run: PYTHONPATH=. .venv/bin/python <this file> [family ...]
"""
from __future__ import annotations
import warnings, sys, time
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
bc = b.copy(); bc["cid"] = rng.integers(0, 5, len(bc))
sc = cl.CausalStudy(bc, design=cl.PointTreatment(**d, cluster="cid"))
fits = {
    "tmle_cf": lambda: ate.estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1),
    "tmle_in": lambda: ate.estimate(outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=1),
    "rr_only": lambda: s.identify(cl.RiskRatio(reference=0)).estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1),
    "ctmle_greedy": lambda: ate.estimate("collaborative_tmle", outcome_learner=LR(), treatment_learner=LR(), random_state=1),
    "adaptive_iptw": lambda: ate.estimate("adaptive_iptw", outcome_learner=__import__("sklearn.linear_model", fromlist=["LinearRegression"]).LinearRegression(), treatment_learner=LR(), random_state=1),
    "riesz_direct": lambda: ate.estimate("riesz_tmle", outcome_learner=LR(), random_state=1),
    "clustered_J5": lambda: sc.identify(cl.ATE(reference=0)).estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1),
}
SKIP = {"refute", "learners", "run_all", "support"}
mism = []
for name in (sys.argv[1:] or fits):
    try:
        r = fits[name]()
    except Exception as e:
        print(name, "FIT ERROR", type(e).__name__, str(e)[:160]); continue
    for fac_name in ("sensitivity", "diagnostics"):
        fac = getattr(r, fac_name)
        for cap in fac.capabilities:
            op = cap.operation
            status = "available" if cap.available else cap.status
            if op in SKIP or (cap.available and cap.requires_arguments):
                continue
            t0 = time.time()
            try:
                out = getattr(fac, op)()
                if fac_name == "sensitivity" and hasattr(out, "summary"):
                    out.summary()
                got = "ran"
            except cl.CleverlyError as e:
                got = f"refused({getattr(getattr(getattr(e, 'refusal', None), 'reason', None), 'value', None)})"
                msg = str(e)[:140]
            except Exception as e:
                got = f"ERROR {type(e).__name__}"
                msg = str(e)[:140]
            dt = time.time() - t0
            st = str(status)
            ok = (st == "available") == (got == "ran") and not got.startswith("ERROR")
            line = f"{'ok ' if ok else 'MISMATCH'} {name:14s} {fac_name[:5]}.{op:22s} capability={st:16s} -> {got} {dt:.1f}s"
            if not ok:
                line += f" | {msg}"
                mism.append(line)
            print(line)
print("MISMATCHES", len(mism))
for m in mism:
    print(m)
