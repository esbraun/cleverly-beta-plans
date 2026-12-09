"""Extra focus: a declared treatment mechanism is never replaced by a learned one.

For each composition, fit with a treatment learner that raises when fitted (Tripwire),
and again with a deliberately wrong constant learner; the estimates must be identical
and the tripwire must never fire. Missing-outcome and CDE fits still learn their second
mechanism (missingness / intermediate learner), which is allowed.
"""
import sys, warnings, traceback
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import (CausalStudy, PointTreatment, ATE, ATT, ATC, RiskRatio, OddsRatio,
    CounterfactualMean, NaturalCourseMean, PopulationAttributableRisk,
    PopulationAttributableFraction, ControlledDirectEffect)
from _law import *
warnings.simplefilter("ignore")
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
LR = LogisticRegression(max_iter=500)

def study(df, **kw):
    d = dict(outcome="Y", treatment="A", adjustment=COV, treatment_probabilities={0: "p0", 1: "p1"})
    d.update(kw)
    df = df.copy(); df["p0"] = 1 - df["p1"]
    return CausalStudy(df, design=PointTreatment(**d))

cases = []
base = draw(n, 1); miss = draw(n, 2, missing=True); cde = draw(n, 3, intermediate=True)
for cf in (False, True):
    for est in (ATE(), ATT(), ATC(), RiskRatio(), OddsRatio(), CounterfactualMean(),
                NaturalCourseMean(), PopulationAttributableRisk(reference=0),
                PopulationAttributableFraction(reference=0)):
        cases.append((f"complete {type(est).__name__} cf={cf}", base, {}, est, dict(cross_fit=cf)))
    cases.append((f"missing ATE cf={cf}", miss, dict(missingness="D"), ATE(), dict(cross_fit=cf, missingness_learner=LR)))
    cases.append((f"missing PAR cf={cf}", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0), dict(cross_fit=cf, missingness_learner=LR)))
    cases.append((f"CDE z=0 cf={cf}", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=0.0), dict(cross_fit=cf, intermediate_learner=LR)))
cases.append(("ATT known_score", base, {}, ATT(), dict(cross_fit=True, conditional_form="known_score")))
cases.append(("ATE bootstrap 20", base, {}, ATE(), dict(cross_fit=False, n_bootstrap=20)))
cases.append(("ATE repeats=3", base, {}, ATE(), dict(cross_fit=True, repeats=3)))
cases.append(("ATE fold scheme", base, {}, ATE(), dict(cross_fit=True, targeting_scheme="fold")))
cases.append(("ATE one_step", base, {}, ATE(), dict(cross_fit=True, algorithm="one_step")))
w = base.copy(); w["wt"] = np.exp(0.3*w["w0"])
cases.append(("ATE weights target", w, dict(weights="wt", mechanism_law="target"), ATE(), dict(cross_fit=True)))

res = {}
for name, df, dkw, est, ekw in cases:
    out = []
    for tl in (Tripwire(), Constant(0.3)):
        try:
            r = study(df, **dkw).identify(est).estimate(outcome_learner=LR, treatment_learner=tl, random_state=7, **ekw)
            fr = r.to_frame()
            out.append(("ok", fr["psi"].to_numpy(), fr["std_err"].to_numpy(), str(r.config.treatment_mechanism) if hasattr(r, "config") else "?"))
        except Exception as e:
            out.append(("err", f"{type(e).__name__}: {str(e)[:160]}"))
    a, b = out
    if a[0] == "ok" and b[0] == "ok":
        same = np.array_equal(a[1], b[1]) and np.array_equal(a[2], b[2])
        print(f"{'PASS' if same else 'FAIL-moved'} {name}: psi={np.round(a[1],5)} mech={a[3]}")
    else:
        print(f"ERR {name}: tripwire={a[1] if a[0]=='err' else 'ok'} | constant={b[1] if b[0]=='err' else 'ok'}")
