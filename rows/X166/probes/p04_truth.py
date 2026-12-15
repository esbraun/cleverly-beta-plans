"""X166 p04: the three baselines against make_longitudinal's truth at n = 50,000 (asymptotic,
k = 4 SE), all five regimens of the law; also LTMLE with GLM as the reference."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula, LTMLE
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from _common import COLS

data, truth = make_longitudinal(n=50000, seed=3)
reg = {"always": 1, "never": 0}
for name, est in [
    ("gcomp", SequentialGComputation(reg, reference="never")),
    ("ipw", SequentialIPW(reg, reference="never")),
    ("ipw_ht", SequentialIPW(reg, reference="never", normalization="horvitz_thompson")),
    ("gformula", ParametricGFormula(reg, reference="never", covariate_types={"L2": "normal"}, random_state=0)),
    ("ltmle_glm", LTMLE(reg, reference="never", outcome_learner=GLM(), treatment_learner=GLM(), censoring_learner=GLM(), pseudo_learner=GLM(), n_folds=1)),
]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = est.fit(data, **COLS).to_frame()
    for _, r in f.iterrows():
        t = truth[r["estimand"]]
        z = (r["psi"] - t) / r["std_err"]
        print(f"{name:10s} {r['estimand']:30s} psi={r['psi']:.4f} truth={t:.4f} se={r['std_err']:.4f} z={z:+.2f} {'ALARM' if abs(z) > 4 else ''}")
