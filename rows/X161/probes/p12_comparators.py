"""G2/G3: T58 (stochastic, natural course, combined) and T57 optimal compositions; identities; natural-course refusals."""
import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly import LearnedRuleContrast, OptimalRuleValue, OptimalRuleContrast
from cleverly.interventions import Static, Stochastic
try: from cleverly.interventions import NaturalCourse
except ImportError: from cleverly import NaturalCourse
from sklearn.linear_model import LogisticRegression
df, _ = synth(n=1500, seed=41)
df["g1"] = expit(0.4*df.W1 - 0.3*df.W2); df["g0"] = 1 - df.g1; df["S"] = (df.W2 > 0.3).astype(int); df["Z"] = (df.W2 > 0).astype(float); df["wt"] = 1 + (df.W1 > 0)
half = Stochastic(lambda w: np.column_stack([np.full(len(w), 0.5), np.full(len(w), 0.5)]), name="coin", density_kind="known")
def show(lab, r): print(f"{lab:34s}", {k: (round(r[k].psi, 5), r[k].support.label, r[k].support.row) for k in r.keys()})
for fe in (True, False):
    m = smethod(n_folds=5, fold_evaluation=fe)
    tag = "FE" if fe else "stacked"
    a = sstudy(df).estimate(LearnedRuleContrast(against=(half,)), method=m); show(f"stochastic {tag}", a)
    b = sstudy(df).estimate(LearnedRuleContrast(against=(NaturalCourse(),)), method=m); show(f"natural course {tag}", b)
    c = sstudy(df).estimate(LearnedRuleContrast(against=(half, NaturalCourse())), method=m); show(f"combined {tag}", c)
    print("   identity combined vs stochastic-only:", {k: c[k].psi - a[k].psi for k in a.keys()})
    print("   ey_natural_course - mean(Y):", [b[k].psi - df.Y.mean() for k in b.keys() if "natural" in k and k.startswith("ey")])
tp = {"treatment_probabilities": {0.0: "g0", 1.0: "g1"}}
m = smethod(n_folds=5)
for lab, st, est, mm in [
    ("T57 strata", sstudy(df, adj=("W1","W2","S"), strata=("S",), **tp), OptimalRuleValue(), m),
    ("T57 in-sample", sstudy(df, **tp), OptimalRuleValue(), smethod(enabled=False)),
    ("T57 intermediate z=1", sstudy(df, intermediate="Z", **tp), OptimalRuleValue(intermediate=1.0), m),
    ("T57 weighted target", sstudy(df, weights="wt", mechanism_law="target", **tp), OptimalRuleValue(), m),
]:
    try: show(lab, st.estimate(est, method=mm))
    except Exception as ex: print(lab, type(ex).__name__, str(ex)[:200])
for lab, f in [("natural course + intermediate", lambda: sstudy(df, intermediate="Z").estimate(LearnedRuleContrast(against=(NaturalCourse(),), intermediate=1.0), method=m)),
               ("two natural courses", lambda: sstudy(df).estimate(LearnedRuleContrast(against=(NaturalCourse(), NaturalCourse())), method=m))]:
    try: f(); print(lab, "NO REFUSAL")
    except Exception as ex: print(lab, type(ex).__name__, str(ex)[:200])
