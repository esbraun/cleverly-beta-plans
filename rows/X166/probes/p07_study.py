"""X166 p07: the study path (CausalStudy + method name / method object) against the direct
class, planned_fits against counted fits, available_methods, the point-design redirection."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
warnings.simplefilter("ignore")
import numpy as np
import cleverly
from cleverly.learners import GLM
from _common import COLS, REG, frame, fit, vals, attempt

CALLS = [0]
class CountingGLM(GLM):
    def fit(self, *a, **k):
        CALLS[0] += 1
        return super().fit(*a, **k)

data, _ = frame(1500, 0)
study = cleverly.CausalStudy(data, design=cleverly.LongitudinalTreatment(**COLS))
est = cleverly.RegimeContrast(REG, reference="never")
print("available:", [m for m in study.available_methods(est)] if hasattr(study, "available_methods") else None)
for name, obj, kind, ek in [("gcomp", cleverly.GComputationMethod(), "gcomp", {}),
                            ("ipw", cleverly.IPWMethod(normalization="horvitz_thompson"), "ipw", {"normalization": "horvitz_thompson"}),
                            ("parametric_gformula", cleverly.ParametricGFormulaMethod(covariate_types={"L2": "normal"}), "gformula", {})]:
    dres = fit(kind, data, est_kw=dict(ek, **({"random_state": 0} if kind == "gformula" else {})))
    dframe = dres.to_frame().set_index("estimand")
    r, _ = attempt(name, lambda: study.estimate(est, method=obj, random_state=0))
    if not isinstance(r, Exception):
        sf = r.to_frame().set_index("estimand")
        d = (sf[["psi", "std_err"]] - dframe.loc[sf.index, ["psi", "std_err"]]).abs().to_numpy().max()
        print(f"{name}: study rows {list(sf.index)} vs direct, max diff {d:.2e}")
    learners = dict(treatment_learner=CountingGLM(), censoring_learner=CountingGLM())
    if kind != "ipw":
        learners["outcome_learner"] = CountingGLM()
    if kind == "gcomp":
        learners["pseudo_learner"] = CountingGLM()
    if kind == "gformula":
        obj = cleverly.ParametricGFormulaMethod(covariate_types={"L2": "normal"}, covariate_learner=CountingGLM())
    p, _ = attempt("plan", lambda: study.planned_fits(est, method=obj, **learners))
    CALLS[0] = 0
    attempt("fit", lambda: study.estimate(est, method=obj, random_state=0, **learners))
    total = int(p.to_frame()["fits"].sum()) if not isinstance(p, Exception) and "fits" in p.to_frame() else p
    print(f"{name}: planned={total} counted={CALLS[0]}")
    if not isinstance(p, Exception):
        print(p.to_frame().to_string())
# point design redirection
pf = data[["W1", "W2", "A1", "Y"]].dropna()
ps = cleverly.CausalStudy(pf, design=cleverly.PointTreatment(outcome="Y", treatment="A1", adjustment=["W1", "W2"]))
for m in ("gcomp", "ipw", "parametric_gformula"):
    attempt(f"point design method={m}", lambda: ps.estimate(cleverly.ATE(), method=m))
