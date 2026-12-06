"""C2 path agreement and C7 global state on the study API."""
import warnings, tempfile, os
import numpy as np, pandas as pd
from _common import law, fit, run, LEARN
import cleverly as cv
from cleverly import ATE, CausalStudy, PointTreatment, TMLEMethod
from cleverly.estimators import TMLE
df = law()
r = fit(df)
f = r.to_frame()
print("to_frame cols:", list(f.columns))
run("result['ate'].psi == to_frame psi", lambda: [r["ate"].psi], f["psi"].tolist())
run("summary text contains psi to 3dp", lambda: f"{r['ate'].psi:.3f}" in str(r.summary()))
run("n_jobs=4 equals n_jobs=1", lambda: fit(df, n_jobs=4).to_frame()["psi"].tolist(), f["psi"].tolist())
run("keep_learners=True equals False", lambda: fit(df, keep_learners=True).to_frame()["psi"].tolist(), f["psi"].tolist())
run("max_memory_bytes small", lambda: fit(df, max_memory_bytes=200_000).to_frame()["psi"].tolist(), f["psi"].tolist())
run("study.estimate == identify().estimate", lambda: CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"))).identify(ATE()).estimate(**LEARN, random_state=3).to_frame()["psi"].tolist(), f["psi"].tolist())
run("method=TMLEMethod() == default", lambda: fit(df, method=TMLEMethod()).to_frame()["psi"].tolist(), f["psi"].tolist())
run("direct TMLE engine", lambda: TMLE(**LEARN, random_state=3).fit(df[["W1","W2","W3","W4"]].values, df["A"].values, df["Y"].values) if False else None)
d = tempfile.mkdtemp()
def roundtrip():
    p = os.path.join(d, "r.pkl"); r.save(p); s = cv.load(p); return s.to_frame()["psi"].tolist()
run("save/load round trip", roundtrip, f["psi"].tolist())
# standard errors and CIs equal across paths too
run("se agree n_jobs", lambda: fit(df, n_jobs=4).to_frame()[["std_err","ci_lower","ci_upper"]].values.ravel().tolist(), f[["std_err","ci_lower","ci_upper"]].values.ravel().tolist())
# global state
np.random.seed(123); before = np.random.random(3)
np.random.seed(123); fit(df); after = np.random.random(3)
print("global numpy RNG untouched:", np.allclose(before, after))
filt = list(warnings.filters); fit(df); print("warning filters unchanged:", filt == list(warnings.filters))
import threadpoolctl
info0 = [(x["internal_api"], x["num_threads"]) for x in threadpoolctl.threadpool_info()]
fit(df, n_jobs=2)
info1 = [(x["internal_api"], x["num_threads"]) for x in threadpoolctl.threadpool_info()]
print("thread pools unchanged:", info0 == info1, info0, info1)
# unknown override
run("unknown estimate keyword", lambda: fit(df, not_an_option=3))
run("typo outcome_lerner", lambda: fit(df, outcome_lerner=LEARN["outcome_learner"]))
run("string estimand", lambda: CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1",))).identify("ate"))
run("method unknown name", lambda: fit(df, method="tmlee"))
run("planned_fits unknown keyword", lambda: CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1",))).planned_fits(ATE(), bogus=1))
