"""M2, M5-M8: finite-arm MSM promises."""
import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly
from cleverly import CausalStudy, MSMProjection, PointTreatment
from cleverly.msm import MSM, working_model_means
rng = np.random.default_rng(5); n = 3000
w = rng.normal(size=n); v = rng.integers(0, 3, n)
p = np.exp(np.column_stack([0 * w, 0.4 * w, -0.3 * w + 0.2 * v])); p /= p.sum(1, keepdims=True)
a = np.array([rng.choice(3, p=pi) for pi in p]).astype(float)
y = rng.binomial(1, 1 / (1 + np.exp(-(-0.3 + 0.5 * a - 0.2 * a**2 + 0.4 * w + 0.1 * v)))).astype(float)
f = pd.DataFrame({"W": w, "V": v.astype(str), "A": a, "Y": y})
L = dict(outcome_learner=LogisticRegression(C=1e6, max_iter=5000), treatment_learner=LogisticRegression(C=1e6, max_iter=5000), random_state=0)
def study(**kw): return CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W", "V"], **kw))
def onehot(level, frame): z = np.zeros((len(frame), 3)); z[:, int(level)] = 1; return z
sat = MSM(design=onehot, terms=("a0", "a1", "a2"), design_kind="known")
r = study().estimate(MSMProjection(sat), **L)
print("M2 saturated coef:", {k: round(r[k].psi, 6) for k in r})
try:
    r2 = study().estimate("tmle", **L)
    print("M2 per-arm report:", {k: round(r2[k].psi, 6) for k in r2})
except Exception as x: print("per-arm route", type(x).__name__, str(x)[:200])
for link in ("identity", "logit", "log"):
    rl = study().estimate(MSMProjection(MSM.linear(link=link)), **L)
    print("M1 link", link, {k: (round(rl[k].psi, 4), rl[k].support.label) for k in rl})
m = working_model_means(study().estimate(MSMProjection(MSM.linear()), **L)); print("M6 means\n", m.to_frame())
def attempt(name, fn):
    try: fn(); print("M5", name, "FIT (no refusal)")
    except Exception as x: print("M5", name, "->", type(x).__name__, str(x)[:160])
attempt("design_kind None custom", lambda: study().estimate(MSMProjection(MSM(design=onehot, terms=("a0","a1","a2"))), **L))
attempt("design estimated", lambda: study().estimate(MSMProjection(MSM(design=onehot, terms=("a0","a1","a2"), design_kind="estimated")), **L))
attempt("weights no kind", lambda: study().estimate(MSMProjection(MSM.linear(weights=lambda a, fr: np.ones(len(fr)))), **L))
attempt("weights estimated", lambda: study().estimate(MSMProjection(MSM.linear(weights=lambda a, fr: np.ones(len(fr)), weights_kind="estimated")), **L))
g = f.copy(); g["A"] = g["A"].map({0.0: "lo", 1.0: "mid", 2.0: "hi"})
attempt("linear on string labels", lambda: CausalStudy(g, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W", "V"])).estimate(MSMProjection(MSM.linear()), **L))
st = study(strata=["V"]).estimate(MSMProjection(MSM.linear()), **L); print("M7 strata names", list(st)[:6], {st[k].support.label for k in st})
attempt("M6 means on strata (modifier design)", lambda: print(working_model_means(st).to_frame().head()))
try: print("M8 support() on arms MSM:", str(st.diagnostics.support())[:200].replace("\n", " | "))
except Exception as x: print("M8 support()", type(x).__name__, str(x)[:200])
cm = {k: None for k in ()}
for lev in (0.0, 1.0, 2.0):
    rr = study().estimate(cleverly.CounterfactualMean(lev), **L); print("M2 per-arm", lev, {k: round(rr[k].psi, 6) for k in rr})
attempt("M6 modifier design", lambda: working_model_means(study().estimate(MSMProjection(MSM.linear(modifiers=("W",))), **L)))
print("M1 identity label reason:", study().estimate(MSMProjection(MSM.linear()), **L)["msm[a]"].support.reason[:300])
