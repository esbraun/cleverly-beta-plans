"""Every route with one constant treated level, before and after the prototype.  usage: routes.py OUTCOME (cost|yn)"""
import sys, warnings, io, tempfile
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import proto
from cleverly import ReplicateDesign, load
from cleverly.interventions import Incremental, Stochastic
from cleverly.longitudinal import *
from cleverly.riesz.longitudinal import RieszLTMLE
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
kind = sys.argv[1]; proto.install()
n = 400; g = np.random.default_rng(3)
w = g.uniform(size=n); a = g.binomial(1, .5, n); on = (a == 1) & (w > .8)
y = g.gamma(2, 2.5, n).round(2) if kind == "cost" else g.binomial(1, .3, n) * 1.0
y[on] = 5.0 if kind == "cost" else 0.0
f = pd.DataFrame(dict(W=w, A=a, Y=y))
rule = DynamicRegimen("rule", (lambda h: (h["W"] > .8).astype(float),), rule_kind="known")
R = {"never": 0, "rule": rule}
base = dict(random_state=0, **({"q_bounds": (0, 100)} if kind == "cost" else {}))
L = dict(outcome_learner=Lin(), treatment_learner=Log(), n_folds=1)
spec = dict(outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
def show(tag, make):
    try:
        r = make(); est = r if isinstance(r, dict) else r.estimates
        print(f"{tag:26s}", {k.replace("_regimen", ""): e.inference + ("" if e.supplies_inference else " (withheld)") for k, e in est.items()})
        return r
    except Exception as x:
        print(f"{tag:26s}", type(x).__name__, str(x)[:150])
fit = lambda c, f=f, R=R, k={}, **s: c(R, reference="never", **{**base, **L, **s}).fit(f, **{**spec, **k})
r = show("LTMLE", lambda: fit(LTMLE))
show("LTMLE five folds", lambda: fit(LTMLE, n_folds=5))
show("LTMLE three repeats", lambda: fit(LTMLE, n_folds=2, repeats=3))
show("LTMLE policy_weighted", lambda: fit(LTMLE, variance="policy_weighted", simultaneous=False))
show("SDR", lambda: fit(SDR))
for c in (SequentialIPW, SequentialGComputation):
    show(c.__name__, lambda: c(R, reference="never", **base, **({})).fit(f, **spec, **({"treatment_probabilities": np.full((n, 1), .5)} if c is SequentialIPW else {})))
show("RieszLTMLE", lambda: fit(RieszLTMLE, n_folds=2))
mix = lambda q, l: DynamicRegimen(l, (Stochastic(lambda h: np.tile([1 - q, q], (len(h["W"]), 1)), l, density_kind="known"),))
z = f.copy(); z.loc[a == 1, "Y"] = 5.0 if kind == "cost" else 0.0
show("IPSI 2", lambda: IPSI({"obs": Incremental(1.0), "up": Incremental(2.0)}, reference="obs", **base, **L).fit(z, **spec))
show("stochastic .04", lambda: fit(LTMLE, f=z, R={"never": 0, "rule": mix(.04, "rule")}))
c2 = f.assign(id=np.arange(n) // 4)
show("clusters", lambda: fit(LTMLE, f=c2, k=dict(id="id")))
show("cluster jackknife", lambda: fit(LTMLE, f=c2, k=dict(id="id"), cluster_variance="jackknife"))
J = 9; psu = np.arange(n) % J; cols = tuple(f"r{j}" for j in range(J)); s = f.assign(wt=1.0)
for j, k in enumerate(cols): s[k] = (psu != j) * J / (J - 1)
D = LongitudinalData.from_frame(s, **spec, weights="wt", replicates=ReplicateDesign(columns=cols, type="JK1"))
survey = lambda **m: LTMLE(R, reference="never", **base, **L, **m).fit(D)
show("survey linearized", lambda: survey())
show("survey refit", lambda: survey(replicate_variance="refit"))
if r is not None:
    h, l = [k for k in r.estimates if k.startswith("ey")][::-1]
    show("contrast x100", lambda: {"d": r.contrast(lambda x: 100 * (x[0] - x[1]), [h, l])})
    if kind == "yn": show("ratio", lambda: {"rr": r.ratio(h, l)})
    show("replay at other bounds", lambda: proto.E._refit_bound(r, r.repeats[0], (.05, .95)))
    with tempfile.TemporaryDirectory() as t:
        r2 = LTMLE({"never": 0, "always": 1}, reference="never", **base, **L).fit(f, **spec)
        r2.save(t + "/x"); show("static, saved and loaded", lambda: load(t + "/x"))
if kind == "yn":  # a two-visit event curve: the treated level has no event at visit 2
    y1 = g.binomial(1, .1, n) * 1.0; y2 = np.where(y1 == 1, np.nan, np.where(on, 0, g.binomial(1, .15, n)))
    q = dict(outcome=["Y1", "Y2"], treatment="A", baseline=["W"], time_varying=[[], []])
    e = pd.DataFrame(dict(W=w, A=a, Y1=y1, Y2=y2))
    v = show("event curve", lambda: LTMLE(R, reference="never", **base, **L).fit(e, **q))
    if v is not None: show("restricted mean", lambda: {"rmst": v.rmst("rule", 2)})
    show("event curve, hazard", lambda: LTMLE(R, reference="never", survival_model="hazard", **base, **{**L, "outcome_learner": Log()}).fit(e, **q))
