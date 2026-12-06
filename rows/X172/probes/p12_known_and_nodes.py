"""P12: placebo on a known-mechanism fit keeps a known mechanism at the arm shares (P13, exact);
missing treatment keeps its NaN pattern (P12); noise_nodes on a longitudinal fit (P17)."""
import warnings, importlib, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, LongitudinalTreatment, RegimeContrast
from cleverly.validation import refute
rmod = importlib.import_module("cleverly.validation.refute")
rng = np.random.default_rng(0); n = 800
W = rng.normal(size=(n, 2)); p = 1 / (1 + np.exp(-0.6 * W[:, 0])); A = rng.binomial(1, p)
df = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "A": A, "Y": A + W[:, 0] + rng.normal(size=n), "p1": p, "p0": 1 - p})
fit = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), treatment_probabilities={0: "p0", 1: "p1"})).estimate(
    ATE(), outcome_learner=LinearRegression(), cross_fit=False, random_state=1)
seen = []
orig = rmod._placebo_data
def spy(*a, **k):
    out = orig(*a, **k); seen.append(out); return out
rmod._placebo_data = spy
r = refute(fit, tests=("placebo",), n_replicates=3, random_state=2)
rmod._placebo_data = orig
d = seen[0]; kt = d.known_treatment
vals = np.asarray(getattr(kt, "values", kt))
print("known mechanism kept:", kt is not None, "| constant rows:", np.allclose(vals, vals[0]), "| shares", vals[0], "vs", [round(float(np.mean(A == a)), 4) for a in (0, 1)])
print("placebo:", r["placebo"].rung, r["placebo"].statistic, "|", r["placebo"].detail[-120:])

# Missing treatment keeps its NaN pattern.
dm = df.assign(A=np.where(rng.random(n) < 0.1, np.nan, df.A), R=lambda x: x.A.notna().astype(int))
try:
    fm = CausalStudy(dm, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), treatment_missingness="R")).estimate(
        ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), missingness_learner=LogisticRegression(), cross_fit=False, random_state=1)
    captured = []
    po = rmod._permuted_treatment
    rmod._permuted_treatment = lambda data, g: captured.append((data, po(data, g))) or captured[-1][1]
    rr = refute(fm, tests=("placebo",), n_replicates=3, random_state=2)
    rmod._permuted_treatment = po
    data, new = captured[0]; old = np.asarray(data.treatment, dtype=float)
    print("missing treatment: NaN pattern kept:", np.array_equal(np.isnan(old), np.isnan(new)), "| recorded multiset kept:", sorted(old[~np.isnan(old)]) == sorted(new[~np.isnan(new)]), "|", rr["placebo"].statistic)
except Exception as e:
    print("missing treatment:", type(e).__name__, str(e)[:200])

# noise_nodes on a longitudinal fit.
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
lf, _ = make_longitudinal(n=600, seed=0, censoring=False)
lt = CausalStudy(lf, design=LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])).estimate(
    RegimeContrast({"always": 1, "never": 0}, reference="never"), outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(), n_folds=3, random_state=1)
key = list(lt.to_frame()["estimand"])[0]
for nn in (False, True):
    rr = refute(lt, estimand=key, tests=("random_common_cause",), n_replicates=3, noise_nodes=nn, random_state=2)
    print(f"noise_nodes={nn}:", rr.tests[0].statistic, rr.tests[0].values)
