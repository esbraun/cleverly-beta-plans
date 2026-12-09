"""X156 p08: C5 on the supported path. T-point-shift-learned-density covers a Gaussian or bounded
outcome on the density route with a learned density on 40 bins, cross-fitted, for additive shifts
(+0.5 capped and uncapped, +1.0; `_support_rows.py` limits). Fit each policy kind on that
composition and print its label, plus the controls (20 bins, in sample, classifier route).
Run: python -I p08_supported_labels.py
"""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import numpy as np
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift, Scale, Piecewise, ModifiedPolicy, Piece
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

f = L.draw(3000, 8)
rng = np.random.default_rng(8)
f["Y"] = 0.4 * f.A + 0.3 * f.A ** 2 / 4 + 0.5 * f.W1 + rng.standard_normal(len(f))
lo, hi = float(f.Y.min()) - 1, float(f.Y.max()) + 1
learn = dict(outcome_learner=make_pipeline(PolynomialFeatures(2), LinearRegression()),
             treatment_learner=HistGradientBoostingClassifier(max_depth=2, learning_rate=0.05, max_iter=200, l2_regularization=1.0))
double = ModifiedPolicy("double", pieces=(Piece(-np.inf, np.inf, lambda a, h: 2 * a, lambda b, h: b / 2, lambda b, h: 0.5),), policy_kind="known")
policies = {
    "Shift(+0.5)": Shift(0.5, cap=None),
    "Shift(+0.5, cap=1.5)": Shift(0.5, cap=1.5),
    "Shift(+1.0)": Shift(1.0, cap=None),
    "Shift(-0.5)": Shift(-0.5, cap=None),
    "Scale(1.2)": Scale(1.2, cap=None),
    "Piecewise": Piecewise(((-np.inf, 0.0, Shift(0.5, cap=None)), (0.0, np.inf, Scale(1.1, cap=None)))),
    "ModifiedPolicy(2a)": double,
}
settings = {
    "supported path (40 bins, cross-fitted)": dict(ratio="density", density_bins=40),
    "control: 20 bins": dict(ratio="density", density_bins=20),
    "control: in sample": dict(ratio="density", density_bins=40, cross_fit=False),
    "control: classifier route": {},
}
for sname, kw in settings.items():
    print(f"== {sname}")
    for pname, pol in policies.items():
        try:
            r = CausalStudy(f, design=L.design()).estimate(MTP([pol]), **learn, q_bounds=(lo, hi), random_state=4, **kw)
            row = r.to_frame().iloc[0]
            print(f"   {pname}: {row.support}  psi={row.psi:.4f}")
        except Exception as e:
            print(f"   {pname}: {type(e).__name__}: {str(e)[:150]}")
