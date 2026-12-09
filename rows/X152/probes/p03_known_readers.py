"""Readers of a known-mechanism fit (TR "Readers" table): each refit reader carries or
replaces the declaration as documented and never fits the treatment learner (Tripwire).
Also the documented refusals of the known-mechanism section."""
import warnings, traceback, numpy as np, pandas as pd, tempfile, os
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import CausalStudy, PointTreatment, ATE, ATT, NaturalCourseMean
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500)
df = draw(1200, 5); df["p0"] = 1 - df["p1"]
dz = draw(1200, 6, intermediate=True); dz["p0"] = 1-dz["p1"]
def st(d=df, **kw):
    a = dict(outcome="Y", treatment="A", adjustment=COV, treatment_probabilities={0: "p0", 1: "p1"}); a.update(kw)
    return CausalStudy(d, design=PointTreatment(**a))
r = st().identify(ATE()).estimate(outcome_learner=LR, treatment_learner=Tripwire(), cross_fit=False, random_state=3)
print("summary header has known:", "known (declared)" in str(r.summary()))
print("to_frame treatment_mechanism:", r.to_frame().get("treatment_mechanism", pd.Series(["MISSING"])).iloc[0])
def run(tag, f):
    try:
        out = f(); print(f"OK   {tag}: {str(out)[:200]!r}")
    except Exception as e:
        print(f"RAISE {tag}: {type(e).__name__}: {str(e)[:300]}")
run("refute placebo", lambda: r.diagnostics.refute(tests=("placebo",), n_replicates=5).to_frame().iloc[:, :6].to_string())
run("refute subset", lambda: r.diagnostics.refute(tests=("subset",), n_replicates=5).to_frame().iloc[:, :6].to_string())
run("refute random_common_cause", lambda: r.diagnostics.refute(tests=("random_common_cause",), n_replicates=5).to_frame().iloc[:, :6].to_string())
run("simulated_confounding", lambda: r.sensitivity.simulated_confounding())
run("truncation_curve", lambda: r.diagnostics.truncation_curve().to_frame().to_string())
run("omitted_confounding", lambda: r.sensitivity.omitted_confounding())
run("benchmark (must refuse)", lambda: r.sensitivity.benchmark(["w0"]))
run("evalue", lambda: r.sensitivity.evalue())
run("marginal_bounds", lambda: r.sensitivity.marginal_bounds(gamma=1.5))
run("learners plan_only", lambda: r.diagnostics.learners(plan_only=True))
def saveload():
    p = os.path.join(tempfile.mkdtemp(), "r.cleverly"); r.save(p); r2 = cleverly.load(p)
    return (r2.to_frame()["psi"].iloc[0] == r.to_frame()["psi"].iloc[0], r2.to_frame().get("treatment_mechanism").iloc[0])
run("save/load", saveload)
# refusals
LRk = dict(outcome_learner=LR, treatment_learner=Tripwire(), random_state=3)
run("CTMLE refuses", lambda: st().identify(ATE()).estimate(method="ctmle", **LRk))
run("treatment_adjustment refuses", lambda: st(treatment_adjustment=["w0"]).identify(ATE()).estimate(**LRk))
run("screen_treatment refuses", lambda: st().identify(ATE()).estimate(screen_treatment=True, **LRk))
run("treatment_delta refuses", lambda: (lambda d: CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, treatment_probabilities={0:"p0",1:"p1"}, treatment_missingness="DA")).identify(ATE()).estimate(**LRk))(df.assign(DA=1)))
run("known_score without att", lambda: st().identify(ATE()).estimate(conditional_form="known_score", **LRk))
run("known_score without declaration", lambda: CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV)).identify(ATT()).estimate(conditional_form="known_score", outcome_learner=LR, treatment_learner=LR))
dd = df.copy(); dd.loc[0, "p1"] = 0.001; dd.loc[0, "p0"] = 0.999
run("declared value outside g_bounds refuses", lambda: st(dd).identify(ATE()).estimate(**LRk))
run("explicit g_bounds containing it", lambda: st(dd).identify(ATE()).estimate(g_bounds=(0.0005, 0.9995), **LRk).to_frame()["psi"].iloc[0])
bad = df.copy(); bad["p0"] = bad["p0"] + 0.05
run("probabilities not summing to one", lambda: st(bad).identify(ATE()).estimate(**LRk).to_frame()["psi"].iloc[0])
bad2 = df.copy(); bad2.loc[3, "p1"] = np.nan
run("NaN declared probability", lambda: st(bad2).identify(ATE()).estimate(**LRk).to_frame()["psi"].iloc[0])
bad3 = df.copy(); bad3.loc[3, "p1"] = 0.0; bad3.loc[3, "p0"] = 1.0
run("zero declared probability for an observed arm", lambda: st(bad3, ).identify(ATE()).estimate(g_bounds=(0.0, 1.0), **LRk).to_frame()["psi"].iloc[0])
w = df.copy(); w["wt"] = np.exp(0.3*w["w0"])
run("weights without mechanism_law refuses", lambda: st(w, weights="wt").identify(ATE()).estimate(**LRk))
run("continuous treatment refuses", lambda: CausalStudy(df.assign(Ac=df.w0), design=PointTreatment(outcome="Y", treatment="Ac", adjustment=COV[1:], treatment_kind="continuous", treatment_probabilities={0:"p0",1:"p1"})).identify(ATE()).estimate(**LRk))
run("probability column also in adjustment", lambda: st(adjustment=COV+("p1",)).identify(ATE()).estimate(**LRk).to_frame()["psi"].iloc[0])
run("label-keyed by string for int arms", lambda: st(treatment_probabilities={"0":"p0","1":"p1"}).identify(ATE()).estimate(**LRk).to_frame()["psi"].iloc[0])
run("missing an arm in the dict", lambda: st(treatment_probabilities={1:"p1"}).identify(ATE()).estimate(**LRk).to_frame()["psi"].iloc[0])
run("(n,) array form", lambda: st(treatment_probabilities=df["p1"].to_numpy()).identify(ATE()).estimate(**LRk).to_frame()["psi"].iloc[0])
run("(n,2) array form", lambda: st(treatment_probabilities=df[["p0","p1"]].to_numpy()).identify(ATE()).estimate(**LRk).to_frame()["psi"].iloc[0])
run("wrong-length array", lambda: st(treatment_probabilities=df["p1"].to_numpy()[:-5]).identify(ATE()).estimate(**LRk))
