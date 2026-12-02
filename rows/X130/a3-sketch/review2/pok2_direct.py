"""P-ok2 direct simulation on the real law L1 at n = 1000 (entry preview). Usage: python pok2_direct.py START COUNT OUT"""
import os
import sys, json, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
from sklearn.ensemble import HistGradientBoostingClassifier
from tests.studies import _learner_assessment_laws as L
def _p_ok2(binary, n, seed):
    outcome, _ = L._p_ok(binary, n, seed)
    return outcome, HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1,
                                                   min_samples_leaf=40, early_stopping=False, random_state=seed)
L.PIPELINES = dict(L.PIPELINES); L.PIPELINES["P-ok2"] = L.Pipeline("P-ok2", _p_ok2, cross_fit=True)
start, count, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
with open(out, "a") as fh:
    for r in range(start, start + count):
        d = L.direct_row("L1", "P-ok2", 1000, 8_100_000 + r)
        fh.write(json.dumps(d) + "\n"); fh.flush()
