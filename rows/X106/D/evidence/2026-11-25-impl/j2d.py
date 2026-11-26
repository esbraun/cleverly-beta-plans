import sys, json
from sklearn.linear_model import LogisticRegression
from tests.unit import _longitudinal_memory_guard_support as support
from cleverly.longitudinal import _memory_guard
est, B, solver = sys.argv[1], int(sys.argv[2]), sys.argv[3]
orig = support._settings
def settings(case):
    kw = orig(case)
    kw["treatment_learner"] = LogisticRegression(max_iter=1000, solver=solver)
    return kw
support._settings = settings
case = {"est": est, "T": 4, "R": 4, "folds": 3, "H": 1, "B": B}
peak, counts = support.traced(case, 2000)
pred = _memory_guard.predicted_bytes(counts)
from dataclasses import replace
idx = _memory_guard.predicted_bytes(replace(counts, family=counts.family + "_index"))
print(json.dumps(dict(idx_ratio=round(idx/peak,2), in_range=_memory_guard.in_range(replace(counts, family=counts.family + "_index")), est=est, B=B, solver=solver, family=counts.family, peak_mib=round(peak/2**20,1), predicted_mib=round(pred/2**20,1), ratio=round(pred/peak,2))))
