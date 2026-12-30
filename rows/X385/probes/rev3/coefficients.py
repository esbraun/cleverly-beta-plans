"""Working models whose coefficients read only some people of a regimen.  usage: coefficients.py
Cost laws of the second challenge (rule W > .5, columns 1 - V and V), for LTMLE, SDR and IPSI; then the same model
written as an intercept and a slope in V; then the hazard recursion with an event."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, proto
from cleverly.interventions import Incremental
from cleverly.longitudinal import IPSI, LTMLE, SDR, DynamicRegimen
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
proto.install()
part = lambda l, t, h: np.column_stack((1 - np.asarray(h["V"]), np.asarray(h["V"])))
slope = lambda l, t, h: np.column_stack((np.ones(len(h["V"])), np.asarray(h["V"])))
rule = DynamicRegimen("r", (lambda h: 1. * (h["W"] > .5),), rule_kind="known")
def run(est, design, draws, prob, terms=("low", "high")):
    m = MSM(design=design, terms=terms, link="identity", design_kind="known"); n = [0] * 5
    for s in range(draws):
        g = np.random.default_rng(38500 + s); a, v = g.integers(2, size=(2, 400)); w = g.random(400)
        hot = (a == 1) & (v == 1) & ((w > .5) | (est is IPSI))
        y = np.where(hot, 10 / prob * g.binomial(1, prob, 400), g.gamma(2, 2.5, 400)); flat = not np.ptp(y[hot])
        r = est({"r": Incremental(2.) if est is IPSI else rule}, msm=m, n_folds=1, random_state=0, q_bounds=(-1, 2000), outcome_learner=Lin(), treatment_learner=Log()).fit(
            pd.DataFrame(dict(A=a, V=v, W=w, Y=y)), outcome="Y", treatment=["A"], baseline=["V", "W"], time_varying=[[]])
        lo, hi = (r.estimates[f"msm_regimen[{t}]"].supplies_inference for t in terms)
        n[0] += flat; n[1] += flat and hi; n[2] += flat and lo; n[3] += not flat and not (hi and lo)
        if flat:  # today's interval of the second coefficient: the truth is 7.5, or 2.5 for the slope
            c, d = r.estimates[f"msm_regimen[{terms[1]}]"].plugin_interval; n[4] += c <= (2.5 if terms[1] == "slope" else 7.5) <= d
    print(est.__name__, prob, terms, "constant draws, second shown there, first shown there, varying draws that lose one, second covers today:", n, flush=True)
run(LTMLE, part, 120, .01); run(LTMLE, part, 120, .05); run(SDR, part, 40, .01); run(IPSI, part, 40, .01)
run(LTMLE, slope, 60, .01, ("one", "slope"))
# Hazard recursion, two visits: the treated with V = 1 have no event at visit 2.  One coefficient per visit and V.
got = []
for s in range(12):
    g = np.random.default_rng(s); n = 900; a, v = g.integers(2, size=(2, n)); w = g.random(n)
    y1 = g.binomial(1, .15, n) * 1.; y2 = np.where(y1 == 1, np.nan, np.where((a == 1) & (v == 1), 0, g.binomial(1, .25, n)))
    m = MSM(design=lambda l, t, h: np.column_stack([(t == k) * (np.asarray(h["V"]) == j) * 1. for k in (1, 2) for j in (0, 1)]), terms=("a", "b", "low", "high"), link="identity", design_kind="known")
    for model, extra in (("iterated_mean", dict(pseudo_learner=Lin())), ("hazard", dict(targeting="one_step"))):
        for on in (False, True):
            keep = proto.constant_levels
            if not on: proto.constant_levels = lambda *a, **k: ()
            try:
                r = LTMLE({"r": rule}, msm=m, survival_model=model, n_folds=1, random_state=0, outcome_learner=Log(), treatment_learner=Log(), **extra).fit(
                    pd.DataFrame(dict(A=a, V=v, W=w, Y1=y1, Y2=y2)), outcome=["Y1", "Y2"], treatment="A", baseline=["V", "W"], time_varying=[[], []])
                got.append((model, on, *(r.estimates[k].supplies_inference for k in ("msm_regimen[low]", "msm_regimen[high]"))))
            except Exception as x: got.append((model, on, type(x).__name__ + str(x)[:120], ""))
            proto.constant_levels = keep
print(pd.DataFrame(got, columns=["recursion", "rule on", "low shown", "high shown"]).value_counts().to_string())
