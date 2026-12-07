"""X178 probe 7: argument routing, seeds, refusals and global state of the combined reports.

Binary-outcome point fit (L0-like logistic learners, cross-fitted, seeded and unseeded).
"""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

frame, _ = make_linear_ate(n=800, seed=2)
frame["Y"] = (frame["Y"] > frame["Y"].median()).astype(int)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
def fit(seed=0):
    return st.identify(ATE()).estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), random_state=seed)

def attempt(label, f):
    try:
        out = f(); print(label, "->", out if isinstance(out, (str, int, float, bool, tuple)) else type(out).__name__)
    except Exception as e:
        print(label, "-> raises", type(e).__name__, str(e)[:160])

r = fit(0)
attempt("unknown operation", lambda: r.assess(arguments={"nope": {}}))
attempt("random_state both places", lambda: r.assess(include_refits=True, random_state=3, arguments={"refute": {"random_state": 4}}))
attempt("score_equations with arguments", lambda: r.assess(arguments={"score_equations": {"tolerance": 1e-9}}))
attempt("score_equations empty mapping", lambda: r.assess(arguments={"score_equations": {}}))
attempt("support with an argument", lambda: r.assess(arguments={"support": {"x": 1}}))
attempt("estimand never reported (refute)", lambda: r.assess(include_refits=True, arguments={"refute": {"estimand": "att"}}).to_frame().set_index("check").loc["refute", "status"])
attempt("unknown refute test", lambda: r.assess(include_refits=True, arguments={"refute": {"tests": ("bogus",)}}))
attempt("tuning on a fit with no tuned cap", lambda: r.diagnostics.tuning())
attempt("run_all arguments not a mapping", lambda: r.diagnostics.run_all(arguments=[("refute", {})]))

# seeds: a seeded fit's combined refits repeat; random_state reaches refute
state0 = np.random.get_state()[1][:4].copy(); filters0 = list(warnings.filters)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
figs0 = plt.get_fignums()
a = r.assess(include_refits=True, include_retargets=True, arguments={"benchmark": {"covariates": ("W1",)}})
row = a.to_frame().set_index("check")
print("refute row arguments seed:", [i.arguments.get("random_state") for i in a.diagnostics.items if i.name == "refute"])
b = fit(0).assess(include_refits=True, include_retargets=True, arguments={"benchmark": {"covariates": ("W1",)}})
same = a.report("refute").to_frame().equals(b.report("refute").to_frame())
print("seeded fit: two combined runs give the same refute table:", same)
c = r.assess(include_refits=True, random_state=99)
print("random_state=99 on the same result: new refute table:", not c.report("refute").to_frame().equals(a.report("refute").to_frame()))
print("global RNG unchanged:", np.array_equal(np.random.get_state()[1][:4], state0), "| warning filters unchanged:", list(warnings.filters) == filters0, "| open figures:", plt.get_fignums() == figs0)
u = fit(None)
d = u.assess(include_refits=True)
print("unseeded fit: recorded seed on the refute row:", [i.arguments.get("random_state") for i in d.diagnostics.items if i.name == "refute"])
print("statuses:", a.to_frame()["status"].value_counts().to_dict())
# P2: every deferred row of the no-flag report names what runs it
plain = fit(0).assess()
for item in plain.omissions:
    if item.status == "deferred":
        print("deferred", item.name, "->", item.next_steps)
