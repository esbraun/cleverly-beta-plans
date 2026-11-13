"""Held design, order-0 window: does the iterated-mean path drop A at later nodes?"""
import itertools, sys, warnings
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly import LongitudinalTreatment
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from tests.discrete_law_longitudinal import CellMeans
warnings.simplefilter("ignore")
Q = (0.2, 0.45, 0.75)
def q(*b):
    return Q[(sum(x * (1 + i % 2) for i, x in enumerate(b)) + len(b)) % 3]
def bern(p, x): return p if x else 1 - p
CENS = "--cens" in sys.argv
# law: W, L1, A, C1?, L2, C2, L3, C3, Y. censoring at nodes 2,3 reads W, L_t, A
def pL(t, w, lprev, a): return q(w, lprev, a, t)
def pA(w, l1): return q(w, l1, 1)
def pC(t, w, lt, a): return 0.6 + 0.3 * q(a, lt, w, t)  # retention
def pY(w, l3, a): return q(w, l3, a, 0)
rows = []
for w, l1, a, l2, l3, y in itertools.product((0, 1), repeat=6):
    base = 0.5 * bern(pL(1, w, 0, 0), l1) * bern(pA(w, l1), a)
    # C1 = 1 always (observed), C2,C3
    p2 = bern(pL(2, w, l1, a), l2); p3 = bern(pL(3, w, l2, a), l3); py = bern(pY(w, l3, a), y)
    if not CENS:
        rows.append(dict(W=w, L1=l1, A=a, L2=l2, L3=l3, Y=y, C1=1, C2=1, C3=1, wt=base * p2 * p3 * py))
        continue
    r2 = pC(2, w, l2, a); r3 = pC(3, w, l3, a)
    rows.append(dict(W=w, L1=l1, A=a, L2=l2, L3=l3, Y=y, C1=1, C2=1, C3=1, wt=base * p2 * r2 * p3 * r3 * py))
    if y == 0:
        rows.append(dict(W=w, L1=l1, A=a, L2=l2, L3=l3, Y=np.nan, C1=1, C2=1, C3=0, wt=base * p2 * r2 * p3 * (1 - r3)))
    if y == 0 and l3 == 0:
        rows.append(dict(W=w, L1=l1, A=a, L2=l2, L3=np.nan, Y=np.nan, C1=1, C2=0, C3=0, wt=base * p2 * (1 - r2)))
frame = pd.DataFrame(rows)
frame = frame[frame.wt > 0].reset_index(drop=True)
# censored rows: later values are arbitrary; collapse duplicates by keeping them (weights sum correctly)
def truth(assign):
    """assign(w, l1) -> prob of A=1."""
    tot = 0
    for w, l1, a, l2, l3 in itertools.product((0, 1), repeat=5):
        p = 0.5 * bern(pL(1, w, 0, 0), l1) * bern(assign(w, l1), a)
        p *= bern(pL(2, w, l1, a), l2) * bern(pL(3, w, l2, a), l3)
        tot += p * pY(w, l3, a)
    return tot
half = Stochastic(lambda h: np.column_stack([0.3 + 0.4 * np.asarray(h["L1"]), 0.7 - 0.4 * np.asarray(h["L1"])]), "pol", density_kind="known")
regs = {
    "never": DynamicRegimen("never", (0, 0, 0)) if False else 0,
    "always": 1,
    "rule": DynamicRegimen("rule", (lambda h: 1 - np.asarray(h["L1"], dtype=float),), rule_kind="known"),
    "pol": DynamicRegimen("pol", (half,)),
}
truths = {"never": truth(lambda w, l: 0.0), "always": truth(lambda w, l: 1.0),
          "rule": truth(lambda w, l: float(1 - l)), "pol": truth(lambda w, l: 0.7 - 0.4 * l)}
class MeanReg(DummyClassifier):
    def fit(self, X, y, sample_weight=None):
        self.m = float(np.average(np.asarray(y, float), weights=sample_weight)); return self
    def predict(self, X): return np.full(len(np.asarray(X)), self.m)
def run(order, est=LTMLE, mech="cell", out="cell"):
    design = LongitudinalTreatment(outcome="Y", treatment="A", baseline=["W"],
        time_varying=[["L1"], ["L2"], ["L3"]], censoring=["C1", "C2", "C3"], weights="wt", markov_order=order)
    data = design.prepare(frame)
    g = (lambda: CellMeans()) if mech == "cell" else (lambda: DummyClassifier(strategy="prior"))
    qo = (lambda: CellMeans()) if out == "cell" else (lambda: DummyClassifier(strategy="prior"))
    kw = dict(reference="never", n_folds=1, random_state=0, outcome_learner=qo(),
              pseudo_learner=CellMeans() if out == "cell" else MeanReg(),
              treatment_learner=g(), censoring_learner=g(), simultaneous=False)
    if est.__name__ == "SequentialIPW":
        for k in ("outcome_learner", "pseudo_learner"): kw.pop(k)
    if est.__name__ == "SequentialGComputation":
        for k in ("treatment_learner", "censoring_learner"): kw.pop(k)
    res = est(regs, **kw).fit(data)
    return {k: res.fits[k].psi_scaled - truths[k] for k in regs}
for est_name in sys.argv[1:]:
    pass
import cleverly.longitudinal as L
ests = [LTMLE, SDR] + [getattr(L, n) for n in ("SequentialGComputation", "SequentialIPW") if hasattr(L, n)]
for est in ests:
    for order in (None, 0):
        for mech, out in (("cell", "cell"), ("wrong", "cell"), ("cell", "wrong")):
            if est.__name__ == "SequentialGComputation" and mech == "wrong": continue
            if est.__name__ == "SequentialIPW" and out == "wrong": continue
            try:
                e = run(order, est, mech, out)
                print(f"{est.__name__:24s} order={order} mech={mech:5s} out={out:5s} " + " ".join(f"{k}={v:+.2e}" for k, v in e.items()))
            except Exception as ex:
                print(f"{est.__name__:24s} order={order} mech={mech} out={out} ERR {type(ex).__name__}: {str(ex)[:200]}")
