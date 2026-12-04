import sys, time, json, warnings, dataclasses
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np
from tests.studies import _learner_assessment_dose_laws as laws
spec = laws.PIPELINES["Q-ok"]
fast = dataclasses.replace(spec, outcome=laws._polynomial)
P = dict(laws.PIPELINES); P["Q-okfast"] = fast; laws.PIPELINES = P
n = int(sys.argv[1]); seeds = range(int(sys.argv[2]), int(sys.argv[3]))
for s in seeds:
    t = time.time()
    frame = laws.draw_law("D1", n, 7_000_000 + s)
    res = laws.fit("Q-okfast", frame, 7_000_000 + s)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        rep = res.diagnostics.learners(checks=("density",), random_state=s)
    v = dict(rep["density"].values)
    print(json.dumps({"n": n, "seed": s, "flag": bool(rep["density"].flagged),
        "p": v.get("coverage_pvalue[A]"), "S": v.get("coverage_statistic[A]"),
        "local": {k: v[k] for k in v if k.startswith("local_pvalue")},
        "sec": round(time.time() - t, 1)}), flush=True)
