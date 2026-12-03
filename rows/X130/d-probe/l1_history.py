"""Part D probe for G10 and K5: Part C's history test on law L1's propensity (n = 1000).

Run from a cleverly-tmle checkout of the Part C branch (library and tests/studies):
  PYTHONPATH=src python l1_history.py N
Pipelines: P-ok-L1 (Part A's P-ok) and P-gdrop-L1 (its propensity without W1), fitted through
CausalStudy; the propensity read is the fit's stored out-of-fold nuisance.propensity.arm(1).
Windows: the full window W (G10's) and the own-input window W without W1 (K5's).
Family of one, M + 1 = 400.
"""
import sys, time, warnings, json
warnings.simplefilter("ignore")
sys.path.insert(0, ".")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.validation import _density_checks as dc
from tests.studies import _learner_assessment_laws as law
from sklearn.base import BaseEstimator, ClassifierMixin, clone


class DropW1(BaseEstimator, ClassifierMixin):
    """Part A's interaction logistic on the treatment learner's columns without W1 (column 0)."""

    def fit(self, x, y, sample_weight=None):
        self.model_ = law._interactions(LogisticRegression(C=100.0, max_iter=5000)).fit(np.asarray(x, float)[:, 1:], y)
        self.classes_ = self.model_.classes_
        return self

    def predict_proba(self, x):
        return self.model_.predict_proba(np.asarray(x, float)[:, 1:])

draws = 399
full = [False, False, False, False, True, True]
def gdrop(outcome, treatment):
    return outcome, DropW1()
cells = {"P-ok-L1": None, "P-gdrop-L1": gdrop}
out = {f"{c} {w}": [] for c in cells for w in ("full", "own")}
secs = []
for i in range(int(sys.argv[1])):
    seed = 9_700_000 + i
    frame = law.draw_law("L1", 1000, seed)
    x = frame[list(law.COVARIATES)].to_numpy(float); a = frame["A"].to_numpy(int)
    for c, wrap in cells.items():
        s = time.process_time()
        r = law.fit("L1", "P-ok", frame, seed, wrap=wrap)
        secs.append(time.process_time() - s)
        p1 = np.asarray(r.nuisance.propensity.arm(1.0), float)
        probs = np.column_stack([1 - p1, p1])
        for w, xx, ind in (("full", x, full), ("own", x[:, 1:], full[1:])):
            t = dc.history_test(a, probs, xx, ind, np.random.default_rng(31 * i + len(c) + len(w)), draws=draws)
            out[f"{c} {w}"].append(float(t.pvalue))
print(json.dumps({**{k: {"flag_5pct": int(sum(p <= 0.05 for p in v)), "sets": len(v)} for k, v in out.items()},
                  "cpu_seconds_per_fit": round(float(np.mean(secs)), 2)}, indent=1))
