import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.datasets import make_binary_outcome
LR = lambda: LogisticRegression(max_iter=2000, C=1e6)
n, plow = 2000, 0.012
d = []; lab = set()
for s in range(30):
    pop, truth = make_binary_outcome(n=n, seed=200 + s)
    rng = np.random.default_rng(s)
    g = pop.copy(); g["pi"] = np.where(g.Y == 1, 1.0, np.where(g.W1 > 0, plow, 0.5)); g["cert"] = (g.Y == 1).astype(float)
    g["C"] = (rng.random(n) < g.pi).astype(float); g.loc[g.C == 0, "W3"] = np.nan
    st = CausalStudy(g, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"), phase_two="C", phase_one=("W1","W2","Y","A","cert"), sampling_probability="pi", certain="cert"))
    out = []
    for kw in ({}, {"sampling_bounds": 0.005}):
        try:
            r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0, **kw)
            e = r["ate"]; out.append((e.psi, e.std_error, r.extra["two_phase"]["bound_share"])); lab.add(str(getattr(e, "support", getattr(e, "inference_status", "?"))))
        except Exception as ex:
            out.append((np.nan, np.nan, type(ex).__name__))
    if not np.isnan(out[0][0]) and not np.isnan(out[1][0]):
        d.append(((out[0][0] - out[1][0]) / out[1][1], (out[0][0]-truth["ate"])/out[0][1], (out[1][0]-truth["ate"])/out[1][1], out[0][2]))
    else:
        print("seed", s, out)
d = np.array(d)
print("n ok", len(d), "median |psi_default - psi_declared| / SE", np.median(np.abs(d[:,0])), "max", np.abs(d[:,0]).max())
print("mean z default", d[:,1].mean(), "mean z declared-honoured", d[:,2].mean(), "sd", d[:,1].std(), d[:,2].std(), "bound share", d[:,3].mean())
print(lab)
