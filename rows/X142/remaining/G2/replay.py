"""X142 part G replay: the coverage-test cells of learner_assessment_dose and
learner_assessment_longitudinal at their declared seeds, first replicates. Prints one JSON line
per key with every numeric reading.  Run from a cleverly-tmle worktree root (PYTHONPATH=src:.)."""
import json, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
from tests.studies import learner_assessment_dose as D
from tests.studies import learner_assessment_longitudinal as L
reps = int(sys.argv[1])

def flat(x, pre=""):
    out = {}
    if isinstance(x, dict):
        for k, v in x.items(): out.update(flat(v, f"{pre}{k}."))
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x): out.update(flat(v, f"{pre}{i}."))
    elif isinstance(x, (bool, np.bool_)): out[pre[:-1]] = bool(x)
    elif isinstance(x, (int, float, np.integer, np.floating)): out[pre[:-1]] = float(x)
    elif isinstance(x, str): out[pre[:-1]] = x
    return out

for i in range(reps):
    for pipe in ("Q-ok", "Q-drop"):
        print(json.dumps({"key": f"dose/coverage/{pipe}/{i}", "r": flat(D.coverage_set(pipe, i))}), flush=True)
    for law in ("D1", "D1-C"):
        print(json.dumps({"key": f"dose/oracle/{law}/{i}", "r": flat(D.oracle_set(law, "coverage", i))}), flush=True)
    for kind, pipe in (("density", "P-dok"), ("density", "P-ddrop"), ("coverage_oracle", "oracle")):
        print(json.dumps({"key": f"long/{kind}/{pipe}/{i}", "r": flat(L.sample("declared", kind, pipe, i))}), flush=True)
