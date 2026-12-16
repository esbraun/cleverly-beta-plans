"""Covariates dropped as constant/duplicate while another declaration names them."""
import numpy as np, pandas as pd
from _common import law, fit, run
from cleverly import PointTreatment, CausalStudy, ATE
df = law()
d = df.assign(K=df.W1, S=(df.W2 > 0).astype(float))
d["S2"] = d["S"]
run("treatment_adjustment names a duplicate that is dropped", lambda: (lambda s: (s.data.covariate_names, s.data.treatment_covariate_names))(CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","K"), treatment_adjustment=("K",)))))
run("treatment_adjustment names the kept twin", lambda: (lambda s: (s.data.covariate_names, s.data.treatment_covariate_names))(CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","K"), treatment_adjustment=("W1",)))))
run("strata on a dropped duplicate", lambda: fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4","S","S2"), strata=("S2",))).to_frame()[["estimand","psi"]].values.tolist())
run("strata on a constant column", lambda: fit(d.assign(C=1.0), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4","C"), strata=("C",))).to_frame()[["estimand","psi"]].values.tolist())
run("strata on continuous column", lambda: fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), strata=("W1",))).to_frame()[["estimand","psi"]].values.tolist()[:3])
run("strata not in adjustment", lambda: fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), strata=("S",))))
run("strata as a string", lambda: fit(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4","S"), strata="S")).to_frame()[["estimand","psi"]].values.tolist())
