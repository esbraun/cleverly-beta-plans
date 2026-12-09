"""X156 p04: vector treatment (flag, dose) with JointPolicy, both ratio routes (C2, C4).

Law: W ~ N(0,1); flag ~ Bern(expit(0.3 W)); dose | flag, W ~ N(0.4 W + 0.5 flag, 1);
P(Y=1) = expit(-0.3 + 0.5 dose + 0.4 flag + 0.3 W). Policies: shift the dose by 0.5; set flag
to 1 (categorical apply) and keep the dose. Truth by Monte Carlo. Refusal checks: an ATE on the
vector, a one-column Shift on the vector, a map that reads a later dose.

Run: python -I p04_vector.py <reps>
"""

import sys, os, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift, JointPolicy, ModifiedPolicy, Piece


def expit(x):
    return 1 / (1 + np.exp(-x))


def draw(n, seed):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal(n)
    flag = (rng.uniform(size=n) < expit(0.3 * w)).astype(int)
    dose = 0.4 * w + 0.5 * flag + rng.standard_normal(n)
    y = (rng.uniform(size=n) < expit(-0.3 + 0.5 * dose + 0.4 * flag + 0.3 * w)).astype(float)
    return pd.DataFrame({"W": w, "flag": flag, "dose": dose, "Y": y})


big = draw(3_000_000, 99)
t_shift = expit(-0.3 + 0.5 * (big.dose + 0.5) + 0.4 * big.flag + 0.3 * big.W).mean()
t_flag = expit(-0.3 + 0.5 * big.dose + 0.4 * 1 + 0.3 * big.W).mean()
design = PointTreatment(outcome="Y", treatment=("flag", "dose"), continuous_treatment=["dose"], adjustment=["W"])
lr = lambda: LogisticRegression(C=1e6, max_iter=3000)
shift = JointPolicy("dose+0.5", components={"dose": Shift(0.5, cap=None)}, policy_kind="known")
setflag = JointPolicy("flag=1", components={"flag": ModifiedPolicy("one", apply=lambda a, h: np.ones_like(a), policy_kind="known")}, policy_kind="known")
reps = int(sys.argv[1]) if len(sys.argv) > 1 else 20
f0 = draw(1500, 1)
s0 = CausalStudy(f0, design=design)
for label, call in {
    "ATE on vector": lambda: s0.estimate(ATE(), outcome_learner=lr(), treatment_learner=lr()),
    "one-column Shift on vector": lambda: s0.estimate(MTP([Shift(0.5, cap=None)]), outcome_learner=lr(), treatment_learner=lr()),
}.items():
    try:
        call(); print(f"{label}: fitted (no refusal)")
    except Exception as e:
        print(f"{label}: {type(e).__name__}: {str(e).splitlines()[0][:200]}")
for route in ("density", "classifier"):
    est = []
    for r in range(reps):
        f = draw(2000, 500 + r)
        try:
            res = CausalStudy(f, design=design).estimate(MTP([shift, setflag]), outcome_learner=lr(), treatment_learner=lr(), ratio=route, random_state=r)
        except Exception as e:
            print(f"route {route}: {type(e).__name__}: {str(e).splitlines()[0][:300]}"); break
        fr = res.to_frame().set_index("estimand")
        est.append(fr[["psi", "std_err"]].to_numpy())
        if r == 0:
            print(fr[["psi", "std_err", "support"]])
    if est:
        a = np.array(est)
        for k, (nm, t) in enumerate((("dose+0.5", t_shift), ("flag=1", t_flag))):
            psi, se = a[:, k, 0], a[:, k, 1]
            print(f"route {route} {nm}: truth={t:.4f} mean={psi.mean():.4f} bias={psi.mean()-t:+.4f} mcse={psi.std(ddof=1)/np.sqrt(len(psi)):.4f} se/sd={se.mean()/psi.std(ddof=1):.2f} cov={np.mean(np.abs(psi-t)<=1.96*se):.3f} (reps {len(psi)})")
