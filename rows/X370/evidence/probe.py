"""learners() on longitudinal fits with a dose visit: which plans stop it. Arguments: LTMLE or SDR, and 1 or 4 folds. About a minute."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import JointPolicy, ModifiedPolicy, Shift, Stochastic
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
rng = np.random.default_rng(0); n = 800
d = pd.DataFrame(dict(W=rng.normal(size=n), A=rng.integers(0, 2, n), F=rng.integers(0, 2, n)))
d["D"] = rng.normal(size=n) + .3 * d.W; d["Y"] = d.A + d.D + rng.normal(size=n)
keep = ModifiedPolicy("keep", apply=lambda a, h: np.asarray(a), policy_kind="known")
draw = Stochastic(lambda h: np.tile([.5, .5], (len(h), 1)), "draw", density_kind="known")
shift = Shift(.2, cap=None)
joint = JointPolicy("joint", {"D": shift}, policy_kind="known")
cases = {
    "policy, then shift": ((keep, shift), ["A", "D"]), "random draw, then shift": ((draw, shift), ["A", "D"]),
    "fixed level, then shift": ((1, shift), ["A", "D"]), "shift, then policy": ((shift, keep), ["D", "A"]),
    "policy, then level and dose": ((keep, joint), ["A", ["F", "D"]]), "policy, then policy (no dose)": ((keep, keep), ["A", "F"]),
}
import sys
for E in ({"LTMLE": LTMLE, "SDR": SDR}[sys.argv[1]],):
    for name, (plan, treatment) in cases.items():
        for folds in (int(sys.argv[2]),):
            r = E([DynamicRegimen("q", plan)], outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=folds, q_bounds=(-8., 9.), random_state=0, simultaneous=False).fit(d, outcome="Y", treatment=treatment, baseline=["W"], **({"continuous_treatment": ["D"]} if "D" in str(treatment) else {}))
            out = []
            for call in ("learners",):
                try: getattr(r.diagnostics, call)(); out.append("ok")
                except Exception as e: out.append(f"{type(e).__name__}: {str(e)[:45]}")
            print(E.__name__, folds, "fold(s) |", name, "|", *out, sep=" ; ", flush=True)
