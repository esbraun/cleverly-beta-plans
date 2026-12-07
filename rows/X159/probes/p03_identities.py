"""X159 p03: exact identities and label checks for the projection and EP fits (C2, C5).

1. Constant basis: projection TMLE vs ATE (same nuisances, seeds); EP model=Constant vs ATE.
2. Arm relabel: treatment=0, reference=1 negates every coefficient (TMLE and EP fixed).
3. EP score equations solved (diagnostics.score_equations()).
4. Labels: EP model=None at size=5 vs size=lambda n: 5 (identical computation);
   EP on a binary outcome, difference scale, declared schedule.
"""
import os, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Constant, Cosine, Linear, Modifiers, Sieve
from _law import make

def kw(binary=False):
    d = dict(outcome_learner=LogisticRegression(max_iter=1000) if binary else LinearRegression(),
             treatment_learner=LogisticRegression(max_iter=1000), outcome_by_arm=True, random_state=3)
    if not binary:
        d["q_bounds"] = (-8, 8)
    return d

frame, tr = make(3000, seed=7)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
mods = Modifiers(["x1"], domains={"x1": (-1, 1)})
from sklearn.dummy import DummyRegressor
from sklearn.tree import DecisionTreeRegressor
for name, learner in (("linear (well specified)", LinearRegression()), ("dummy (misspecified)", DummyRegressor()),
                      ("depth-2 tree (misspecified)", DecisionTreeRegressor(max_depth=2, random_state=0))):
    k = {**kw(), "outcome_learner": learner}
    a = st.identify(ATE()).estimate(**k).to_frame().iloc[0]
    c = st.identify(ConditionalContrast(mods, model=Constant())).estimate(**k).to_frame().iloc[0]
    e = st.identify(ConditionalContrast(mods, model=Constant())).estimate("ep", **k)
    ep_psi = float(e.predict({"x1": [0.0]})[0])
    print(f"{name}: ATE {a.psi:.10f} (se {a.std_err:.6f}); Constant TMLE - ATE {c.psi - a.psi:+.2e} "
          f"(se diff {c.std_err - a.std_err:+.2e}); Constant EP - ATE {ep_psi - a.psi:+.2e} (EP reports no SE)")

# 2 arm relabel
lin = st.identify(ConditionalContrast(mods, model=Linear(["x1"]))).estimate(**kw()).to_frame()
rev = st.identify(ConditionalContrast(mods, model=Linear(["x1"]), treatment=0, reference=1)).estimate(**kw()).to_frame()
print("relabel TMLE sum (should be 0):", (lin.psi.to_numpy() + rev.psi.to_numpy()), "se diff", lin.std_err.to_numpy() - rev.std_err.to_numpy())
epl = st.identify(ConditionalContrast(mods, model=Linear(["x1"]))).estimate("ep", **kw())
epr = st.identify(ConditionalContrast(mods, model=Linear(["x1"]), treatment=0, reference=1)).estimate("ep", **kw())
g = {"x1": np.array([-0.5, 0.0, 0.5])}
print("relabel EP sum:", epl.predict(g) + epr.predict(g))

# 3 score equations
se = epl.diagnostics.score_equations()
print(se.to_frame() if hasattr(se, "to_frame") else se)

# 4 labels
emod = st.identify(ConditionalContrast(mods))
for label, sz in (("int 5", 5), ("lambda 5", lambda n: 5)):
    r = emod.estimate("ep", sieve=Sieve(Cosine(["x1"], 6), size=sz), **kw())
    print("label", label, "->", r.status if hasattr(r, "status") else r.summary().__str__().split("Status:")[1][:40])
fb, _ = make(3000, seed=8, binary=True)
stb = CausalStudy(fb, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
r = stb.identify(ConditionalContrast(mods)).estimate("ep", sieve=Sieve(Cosine(["x1"], 6), size=lambda n: 3), **kw(True))
print("binary-outcome EP difference schedule ->", getattr(r, "status", None))
