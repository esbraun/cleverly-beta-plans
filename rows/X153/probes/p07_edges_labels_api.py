"""P07: C3 input edges, C5 support labels and C7 API for C-TMLE (greedy, ordered, oat, derivative)
and DR-TMLE. Each case fits or refuses; a crash with a raw NumPy/sklearn/Python error is flagged
RAW. Then labels, summary/to_frame/repr/save-load, and global state (NumPy RNG, warning filters,
open figures)."""
import sys, os, io, tempfile, warnings; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, pandas as pd, polars as pl, pyarrow as pa
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, CrossFitting, DRTMLEMethod
from cleverly.exceptions import CleverlyError
from _common import dr_method
warnings.simplefilter("ignore")
IN = CrossFitting(enabled=False)
LB = dict(outcome_learner=LogisticRegression(max_iter=2000), treatment_learner=LogisticRegression(max_iter=2000))
LC = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=2000))

def law(n=800, seed=0, p=4, treat=None):
    rng = np.random.default_rng(seed); W = rng.normal(size=(n, p))
    a = rng.binomial(1, expit(0.5 * W[:, 0] + 0.5 * W[:, 1])) if treat is None else treat(W, rng)
    y = rng.binomial(1, expit(a + W[:, 0] + W[:, 2] - 0.5)).astype(float)
    f = pd.DataFrame(W, columns=[f"W{j+1}" for j in range(p)]); f["A"] = a; f["Y"] = y
    return f

METHODS = {
    "greedy": lambda: CollaborativeTMLEMethod(),
    "greedy_in": lambda: CollaborativeTMLEMethod(cross_fitting=IN),
    "ordered": lambda: CollaborativeTMLEMethod(strategy="ordered"),
    "oat": lambda: CollaborativeTMLEMethod(strategy="oat"),
    "derivative": lambda: CollaborativeTMLEMethod(strategy="derivative"),
    "drtmle": lambda: dr_method(),
}
def run(tag, frame, adj, methods=METHODS, learners=LB, design_kw=None, estimand=None):
    for name, mk in methods.items():
        try:
            st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj, **(design_kw or {})))
            r = st.estimate(estimand or ATE(), method=mk(), random_state=0, **learners)
            e = r[r.estimand_names[0]] if hasattr(r, "estimand_names") else r["ate"]
            print(f"{tag} | {name}: OK psi={e.psi:.4f} support={getattr(e, 'support', '?')}")
        except CleverlyError as ex:
            print(f"{tag} | {name}: {type(ex).__name__}: {str(ex)[:160]}")
        except Exception as ex:
            print(f"{tag} | {name}: RAW {type(ex).__name__}: {str(ex)[:200]}")

ADJ = ("W1", "W2", "W3", "W4")
print("== C3 input edges")
run("n=8 below folds", law(n=8), ADJ)
run("1% treated", law(n=2000, treat=lambda W, r: r.binomial(1, 0.01, size=len(W))), ADJ)
f = law(); f["W4"] = (f.A * 2.0 - 1) + 0.0  # perfect separation
run("separating covariate", f, ADJ)
f = law(); f["W4"] = 1.0
run("constant covariate", f, ADJ)
f = law(); f["W4"] = f["W1"]
run("duplicated covariate", f, ADJ)
f = law(); f.loc[3, "W2"] = np.nan
run("NaN covariate", f, ADJ)
f = law(); f.loc[3, "W2"] = np.inf
run("inf covariate", f, ADJ)
f = law(); f["C"] = pd.Categorical(np.random.default_rng(1).choice(list("abc"), len(f)))
run("category covariate", f, ADJ + ("C",))
f = law(); f["C"] = np.random.default_rng(1).choice(list("abc"), len(f))
run("string covariate", f, ADJ + ("C",))
f = law(); f["C"] = np.random.default_rng(1).choice(list("abc"), len(f)); f.loc[:5, "C"] = "z"
run("rare level (6 rows)", f, ADJ + ("C",))
f = law(); f["B"] = f.W1 > 0
run("bool covariate", f, ADJ + ("B",))
f = law(); f["A"] = np.where(f.A == 1, "treated", "control")
run("string treatment", f, ADJ)
f = law(); f["A"] = f.A.astype(bool)
run("bool treatment", f, ADJ)
f = law(); f["Y"] = 0.0
run("constant outcome", f, ADJ)
f = law(n=60, p=80)
run("p > n (60 x 80)", f, tuple(f"W{j+1}" for j in range(80)), methods={k: METHODS[k] for k in ("greedy_in", "ordered", "drtmle")})
f = law(); 
run("polars", pl.from_pandas(f), ADJ, methods={k: METHODS[k] for k in ("greedy_in", "drtmle")})
run("pyarrow", pa.Table.from_pandas(f), ADJ, methods={k: METHODS[k] for k in ("greedy_in", "drtmle")})
f = law(); f.columns = [c if c in ("A", "Y") else f"x.{c}" for c in f.columns]
run("dotted names", f, ("x.W1", "x.W2", "x.W3", "x.W4"), methods={k: METHODS[k] for k in ("greedy_in", "ordered", "drtmle")})
f = law(); f["w"] = np.r_[np.zeros(10), np.ones(len(f) - 10)]
run("zero weights", f, ADJ, design_kw={"weights": "w"})
f = law(); f["w"] = -1.0
run("negative weights", f, ADJ, design_kw={"weights": "w"}, methods={k: METHODS[k] for k in ("greedy_in", "drtmle")})

print("\n== C5 labels and C7 API")
before_rng = np.random.get_state()[1][:5].copy(); before_filters = list(warnings.filters)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
figs0 = plt.get_fignums()
f = law(n=1000)
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
for name, mk in METHODS.items():
    try:
        r = st.estimate(ATE(), method=mk(), random_state=0, **LB)
    except Exception as ex:
        print(name, "fit", type(ex).__name__, str(ex)[:160]); continue
    e = r["ate"]
    print(f"{name}: support={e.support} reason={str(getattr(e, 'support_reason', ''))[:140]}")
    for what, fn in (("summary", lambda: r.summary()), ("to_frame", lambda: r.to_frame()), ("repr", lambda: repr(r)),
                     ("plot", lambda: r.plot()), ("ci", lambda: e.ci), ("std_error", lambda: e.std_error)):
        try:
            out = fn(); s = str(out)
            print(f"   {what}: ok ({len(s)} chars)")
        except CleverlyError as ex:
            print(f"   {what}: {type(ex).__name__}: {str(ex)[:120]}")
        except Exception as ex:
            print(f"   {what}: RAW {type(ex).__name__}: {str(ex)[:160]}")
    try:
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.cleverly"); r.save(p); r2 = cleverly.load(p)
            print(f"   save/load: psi equal {r2['ate'].psi == e.psi}; summary equal {str(r2.summary()) == str(r.summary())}")
    except Exception as ex:
        print(f"   save/load: {type(ex).__name__}: {str(ex)[:160]}")
    plt.close("all")
print("global RNG unchanged:", np.array_equal(before_rng, np.random.get_state()[1][:5]))
print("warning filters unchanged:", list(warnings.filters) == before_filters)
