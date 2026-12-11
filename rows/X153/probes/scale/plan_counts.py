"""Planned fits (no fitting) for C-TMLE strategies and DR-TMLE at n = 100k, p = 100 and 300."""
import sys, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, ".")
from harness.data import point
from harness.learners import l0
from harness.routes import Context
sys.path.insert(0, "../../rows/X153/probes/scale")
from x153_route import build

for p in (100, 300):
    frame, truth = point(100_000, p, outcome="binary", n_truth=10_000)
    learners = {"outcome_classification": l0("classification"), "outcome_regression": l0("regression"),
                "treatment": l0("classification"), "classification": l0("classification"), "regression": l0("regression")}
    for opts in (dict(method="ctmle"), dict(method="ctmle", cross_fit=False), dict(method="ctmle", strategy="ordered"),
                 dict(method="ctmle", strategy="lasso"), dict(method="ctmle", patience=3),
                 dict(method="ctmle", strategy="oat"), dict(method="drtmle"), dict(method="drtmle", reduced_crossfit="pooled"),
                 dict(method="drtmle", cross_fit=False)):
        ctx = Context(frame=frame, truth=truth, learners=learners, options=opts)
        t0 = time.time()
        try:
            plan = build(ctx).plan()
            print(p, opts, plan, f"({time.time()-t0:.1f}s)", flush=True)
        except Exception as ex:
            print(p, opts, "->", type(ex).__name__, str(ex)[:200], flush=True)
