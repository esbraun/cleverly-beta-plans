"""X137 part 2b (c) A/B: pooled fits predicted whole (before) and in row blocks (after).

Run with PYTHONPATH=<cleverly checkout>/src; prints JSON hashes of estimates and influence
curves for pooled iterated-mean and hazard fits, one fold and cross-fitted, on L0 and on the
library's default learners, at sizes where the stack exceeds one 65,536-row block.
"""
import hashlib, json, sys, warnings

import numpy as np

sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X168/probes")
from harness import data as hdata  # noqa: E402
from harness.learners import learner_set  # noqa: E402
from harness.routes import Context  # noqa: E402
import survival_route  # noqa: E402

warnings.simplefilter("ignore")
out = {}
cells = [(m, cf, "L0", 4000, 30) for m in ("iterated_mean", "hazard") for cf in (False, True)]
cells += [(m, False, "default", 3500, 10) for m in ("iterated_mean", "hazard")]
for model, cross_fit, learners, n, p in cells:
    frame, truth = hdata.make("discrete_survival", n=n, p=p, categorical="codes", n_truth=2000)
    opts = {"model": model, "pooled": True, "cross_fit": cross_fit}
    if learners == "default":
        ls = {k: None for k in ("regression", "classification", "outcome_regression",
                                "outcome_classification", "treatment")}
    else:
        ls = learner_set("L0")
    ctx = Context(frame=frame, truth=truth, learners=ls, options=opts)
    result = survival_route.build(ctx).fit()
    ests = result.estimates if hasattr(result, "estimates") else result.result.estimates
    raw = getattr(result, "result", result)
    rec = {"est": hashlib.sha256(repr([(k, v.psi, v.variance) for k, v in raw.estimates.items()]).encode()).hexdigest()[:16],
           "ic": hashlib.sha256(b"".join(np.ascontiguousarray(v).tobytes() for _, v in sorted(raw.influence_curves.items()))).hexdigest()[:16],
           "psi": {k: v.psi for k, v in list(raw.estimates.items())[:3]}}
    out[f"{model}/cf{int(cross_fit)}/{learners}"] = rec
    print(model, cross_fit, learners, rec, file=sys.stderr, flush=True)
json.dump(out, sys.stdout, indent=1, sort_keys=True)
