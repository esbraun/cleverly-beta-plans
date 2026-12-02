import sys, json, warnings, dataclasses
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np
from tests.studies import _learner_assessment_dose_laws as laws
from cleverly.validation import _density_checks as dc
P = dict(laws.PIPELINES)
for k in ("Q-ok", "Q-drop", "Q-ratio-ok", "Q-ratio-mis", "Q-ratio-int"):
    P[k + "f"] = dataclasses.replace(P[k], outcome=laws._polynomial)
laws.PIPELINES = P
pipe = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3])
for s in range(a, b):
    frame = laws.draw_law("D1", 1000, 8_000_000 + s)
    res = laws.fit(pipe + "f", frame, 8_000_000 + s)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        c = res.diagnostics.learners(checks=("ratio_balance",), random_state=s)["ratio_balance"]
    v = dict(c.values)
    t = [x for k, x in v.items() if k.startswith("tail_index")]
    print(json.dumps({"p": pipe, "s": s, "flag": bool(c.flagged), "tail": t,
                      "warn": any(np.isfinite(x) and x < dc.BALANCE_TAIL_INDEX for x in t)}), flush=True)
