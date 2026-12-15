"""X166 p15 (review gaps): a rule regimen on all three, one-node agreement with point TMLE,
and the g-formula's planned_fits against counted GLM fits."""
import importlib
import warnings

import numpy as np
import cleverly
from cleverly.learners import GLM
from cleverly.longitudinal import DynamicRegimen, ParametricGFormula, SequentialGComputation, SequentialIPW
from _common import COLS, frame

warnings.simplefilter("ignore")
data, _ = frame(4000, 0)
rule = DynamicRegimen("rule", (1, lambda h: (h["L2"] > 0).astype(float)), rule_kind="known")
regs = {"always": 1, "rule": rule}
print("-- rule regimen (A1 = 1, A2 = 1{L2 > 0}) at n = 4,000")
for name, est in [("gcomp", SequentialGComputation(regs, reference="always")),
                  ("ipw", SequentialIPW(regs, reference="always")),
                  ("gformula", ParametricGFormula(regs, reference="always", covariate_types={"L2": "normal"}, random_state=0))]:
    f = est.fit(data, **COLS).to_frame()
    print(f"  {name}: " + "; ".join(f"{e}={p:.4f} ({s:.4f})" for e, p, s in zip(f["estimand"], f["psi"], f["std_err"])))

print("-- one node against point TMLE (uncensored node-1 panel, GLM learners)")
one = data[["W1", "W2", "A1", "Y"]].dropna().reset_index(drop=True)
cols1 = dict(outcome="Y", treatment=["A1"], baseline=["W1", "W2"])
for name, est in [("gcomp", SequentialGComputation({"t": 1, "c": 0}, reference="c")),
                  ("ipw", SequentialIPW({"t": 1, "c": 0}, reference="c")),
                  ("gformula", ParametricGFormula({"t": 1, "c": 0}, reference="c", random_state=0))]:
    f = est.fit(one, **cols1).to_frame()
    row = f[f["estimand"].str.startswith("ate")].iloc[0]
    print(f"  {name}: ate={row['psi']:.4f} ({row['std_err']:.4f})")
pt = cleverly.CausalStudy(one, design=cleverly.PointTreatment(outcome="Y", treatment="A1", adjustment=["W1", "W2"]))
r = pt.estimate(cleverly.ATE(), outcome_learner=GLM(), treatment_learner=GLM(), random_state=0)
f = r.to_frame(); print(f"  point TMLE: ate={f['psi'].iloc[0]:.4f} ({f['std_err'].iloc[0]:.4f})")

print("-- g-formula planned_fits against counted GLM.fit calls")
glm_mod = importlib.import_module("cleverly.learners.glm")
calls = [0]
orig = glm_mod.GLM.fit
def counting(self, *a, **k):
    calls[0] += 1
    return orig(self, *a, **k)
small, _ = frame(1000, 0)
study = cleverly.CausalStudy(small, design=cleverly.LongitudinalTreatment(**COLS))
est = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
method = cleverly.ParametricGFormulaMethod(covariate_types={"L2": "normal"})
plan = study.planned_fits(est, method=method, random_state=0).to_frame()
glm_mod.GLM.fit = counting
study.estimate(est, method=method, random_state=0)
glm_mod.GLM.fit = orig
print(plan.to_string())
print("  planned total:", int(plan["fits"].sum()) if "fits" in plan else "?", " counted GLM.fit:", calls[0])
