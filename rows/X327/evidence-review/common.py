"""Shared fits for the probes. Choose the library with PYTHONPATH."""
import warnings
import numpy as np, pandas as pd
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean

FIRST, SECOND, MODIFIER = "blip[A1:1:intercept]", "blip[A2:1:intercept]", "blip[A2:1:A1]"
CONTRAST = "ate_regimen[always vs never]"

def fit(frame, features=("A1",), family="gaussian", n_folds=5, dose=False, regimens="d", first=(), **s):
    cols = {k: s.pop(k) for k in ("weights", "id") if k in s}
    if dose: cols["continuous_treatment"] = ["A2"]
    if regimens == "d": regimens = {"always": [1, 1], "never": [0, 0]}
    opt = dict(blip_features={1: list(first), 2: list(features)}, outcome_learner=GLM(family=family),
               treatment_learner=GLM(family="binomial"), regression_learner=GLM(family="gaussian"),
               n_folds=n_folds, random_state=1, simultaneous=False)
    opt.update(s)
    if regimens is not None: opt.setdefault("reference", "never")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return StructuralNestedMean(regimens, **opt).fit(frame, outcome="Y", treatment=["A1", "A2"],
            baseline=["W"], time_varying=[[], ["L2"]], family=family, **cols)

def show(e, tag=""):
    ci = tuple(round(float(x), 5) for x in e.ci) if e.supplies_inference else "withheld"
    f = lambda v: None if v is None else round(float(v), 2)
    return (f"{tag:26s} psi {e.psi:.5g} se {float(e.std_error if e.supplies_inference else e.plugin_std_error):.5g} "
            f"ref_df {f(e.reference_df)} dec_df {f(getattr(e,'deciding_df',None))} eff {f(getattr(e,'effective_df',None))} ci {ci} {e.inference}")
