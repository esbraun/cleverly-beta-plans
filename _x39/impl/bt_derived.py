"""Scratch: Wald and BCa intervals of every estimand (derived contrasts included), fresh seeds."""
import os, sys, json, warnings; warnings.simplefilter("ignore")
from joblib import Parallel, delayed
import tests.long_horizon_pilots as P, tests.long_horizon_design as D
from tests.studies import long_horizon_primary as primary

LABEL = sys.argv[1]
OUT = "/home/claude/x39-bt/derived_" + LABEL.strip("|").replace(":", "_")
os.makedirs(OUT, exist_ok=True)
part = next(p for p in P.parts() if p.family == "truth_boot" and LABEL in p.name)
stream = P._stream(part.name)
study, name = stream.scenario
module = D.STUDIES[study]
sc = next(s for s in module.SCENARIOS if s.name == name)

def one(r):
    path = f"{OUT}/{r}.json"
    if os.path.exists(path):
        return
    warnings.simplefilter("ignore")
    key = (r, D.stream_seed(stream.ident, r))
    res = primary.fit(P._draw(stream, key), sc, module.ESTIMATOR, bootstrap=True)
    rows = {row["estimand"]: [row["ci_lower"], row["ci_upper"], row["truth"], row["estimate"], row["std_error"]]
            for row in primary.rows(module.STUDY, res, sc, r, stream.n)}
    with open(path + ".tmp", "w") as f:
        json.dump(rows, f)
    os.replace(path + ".tmp", path)

Parallel(n_jobs=int(os.environ.get("JOBS", 4)))(
    delayed(one)(r) for r in range(int(os.environ["FROM"]), int(os.environ["TO"])))
print("complete")
