"""X157 E6, D7-D9, E10, E11: known mechanism, Stochastic, RiskRatioTilt, Randomizer."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
from _common import *
from cleverly.interventions import Static, Stochastic, RiskRatioTilt, Randomizer, ModifiedPolicy

f, g, Q = point_law(3000, seed=3)
f["p0"], f["p1"] = g[:, 0], g[:, 1]
LR = dict(outcome_learner=LogisticRegression(C=1e6, max_iter=1000), treatment_learner=LogisticRegression(C=1e6, max_iter=1000), cross_fit=False, random_state=0)
def S(design_extra=None):
    return cv.CausalStudy(f, design=cv.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), **(design_extra or {})))
def run(label, fn):
    try:
        v = fn(); print(f"OK     {label}: {v}"); return v
    except Exception as x:
        print(f"RAISES {label}: {type(x).__name__}: {str(x)[:220]}")

known = S({"treatment_probabilities": {0: "p0", 1: "p1"}})
inc = run("known-g IncrementalMean x2", lambda: {k: (round(float(v.psi), 10), round(float(v.std_error), 10), v.support.label, v.support.row) for k, v in known.estimate(cv.IncrementalMean([Incremental(1.0), Incremental(2.0)]), **LR).estimates.items()})
def qdelta(frame, d=2.0):
    p1 = frame["p1"].to_numpy(); q1 = d * p1 / (d * p1 + 1 - p1)
    return np.column_stack([1 - q1, q1])
# Stochastic at q_delta(g0) -- density_fn receives the covariate frame; p1 is not an adjustment column, so close over it
qd = qdelta(f)
stoch = Stochastic(lambda W: qd, "qdelta", density_kind="known")
reg = run("known-g RegimeMean Stochastic(q_delta(g0))", lambda: {k: (round(float(v.psi), 10), round(float(v.std_error), 10), v.support.label) for k, v in known.estimate(cv.RegimeMean([stoch]), **LR).estimates.items()})
if inc and reg:
    a = inc["ey_ipsi[odds x2]"]; b = list(reg.values())[0]
    print(f"E6 psi diff {a[0]-b[0]:.3e}  se diff {a[1]-b[1]:.3e}  -> {'pass' if abs(a[0]-b[0])<1e-8 and abs(a[1]-b[1])<1e-8 else 'FAIL'}")

# Stochastic one-hot equals Static(1)
onehot = Stochastic(lambda W: np.column_stack([np.zeros(len(W)), np.ones(len(W))]), "all1", density_kind="known")
r = run("RegimeMean Static(1) and one-hot Stochastic", lambda: {k: round(float(v.psi), 10) for k, v in S().estimate(cv.RegimeMean([Static(1), onehot]), **LR).estimates.items()})
# Refusals
run("Stochastic density_kind None", lambda: Stochastic(lambda W: qd, "x"))
run("Stochastic density_kind estimated", lambda: Stochastic(lambda W: qd, "x", density_kind="estimated"))
run("Stochastic density_kind bogus", lambda: Stochastic(lambda W: qd, "x", density_kind="maybe"))
bad = Stochastic(lambda W: np.column_stack([np.full(len(W), 0.5), np.full(len(W), 0.6)]), "bad", density_kind="known")
run("Stochastic rows sum 1.1", lambda: S().estimate(cv.RegimeMean([bad]), **LR).estimates)
neg = Stochastic(lambda W: np.column_stack([np.full(len(W), -0.1), np.full(len(W), 1.1)]), "neg", density_kind="known")
run("Stochastic negative prob", lambda: S().estimate(cv.RegimeMean([neg]), **LR).estimates)
nan = Stochastic(lambda W: np.column_stack([np.full(len(W), np.nan), np.full(len(W), 1.0)]), "nan", density_kind="known")
run("Stochastic NaN prob", lambda: S().estimate(cv.RegimeMean([nan]), **LR).estimates)
shape = Stochastic(lambda W: np.ones((len(W), 3)) / 3, "shape", density_kind="known")
run("Stochastic wrong K", lambda: S().estimate(cv.RegimeMean([shape]), **LR).estimates)
df_cols = Stochastic(lambda W: pd.DataFrame({1: np.full(len(W), 0.7), 0: np.full(len(W), 0.3)}), "dfcols", density_kind="known")
run("Stochastic dataframe with columns swapped (point)", lambda: {k: round(float(v.psi), 6) for k, v in S().estimate(cv.RegimeMean([df_cols]), **LR).estimates.items()})
arr = Stochastic(lambda W: np.column_stack([np.full(len(W), 0.3), np.full(len(W), 0.7)]), "arr", density_kind="known")
run("Stochastic array 0.3/0.7 (reference for swapped df)", lambda: {k: round(float(v.psi), 6) for k, v in S().estimate(cv.RegimeMean([arr]), **LR).estimates.items()})

# Randomizer
for args in (((1, 2), (0.5, 0.6)), ((1, 1), (0.5, 0.5)), ((1, 2), (0.0, 1.0)), ((1,), (1.0,)), ((1, 2), (np.nan, 1.0)), ((), ())):
    run(f"Randomizer{args}", lambda args=args: Randomizer(*args))
keep = lambda a, h, e=None: a
flip = lambda a, h, e=None: 1 - np.asarray(a)
try:
    pol_rand = ModifiedPolicy("keep twice", apply=lambda a, h, e: a, randomizer=Randomizer(("x", "y"), (0.3, 0.7)), policy_kind="known")
    pol = ModifiedPolicy("keep", apply=lambda a, h: a, policy_kind="known")
    run("E11 randomized identical branches vs plain (ModifiedTreatmentPolicy, binary)", lambda: {k: round(float(v.psi), 10) for k, v in S().estimate(cv.ModifiedTreatmentPolicy([pol, pol_rand]), **LR).estimates.items()})
    half = ModifiedPolicy("flip 30%", apply=lambda a, h, e: (1 - np.asarray(a)) if e == "f" else a, randomizer=Randomizer(("f", "k"), (0.3, 0.7)), policy_kind="known")
    flipall = ModifiedPolicy("flip", apply=lambda a, h: 1 - np.asarray(a), policy_kind="known")
    run("Randomized flip 30%, plain flip, keep", lambda: {k: round(float(v.psi), 6) for k, v in S().estimate(cv.ModifiedTreatmentPolicy([pol, flipall, half]), **LR).estimates.items()})
except Exception as x:
    print("randomizer block raised", type(x).__name__, x)

# RiskRatioTilt
def rr(frame, tilts, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return TMLE(policies=tilts, estimands="all", **{**LR, **kw}).fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3"]).single()
v = run("RiskRatioTilt 1, 0.5, 2", lambda: {k: (round(float(e.psi), 6), e.support.label) for k, e in rr(f, [RiskRatioTilt(1.0), RiskRatioTilt(0.5), RiskRatioTilt(2.0)]).estimates.items()})
print("mean(Y)", f.Y.mean())
# truths: delta<1: q1 = delta g1; delta>1: q0 = g0/delta
def rrtruth(d):
    g1 = g[:, 1]
    q1 = d * g1 if d <= 1 else 1 - (1 - g1) / d
    return float(((1 - q1) * Q[:, 0] + q1 * Q[:, 1]).mean())
print("sample-covariate truths rr0.5, rr2:", rrtruth(0.5), rrtruth(2.0))
run("RiskRatioTilt in typed study", lambda: cv.ModifiedTreatmentPolicy([RiskRatioTilt(0.5)]))
run("RiskRatioTilt in IncrementalMean", lambda: S().estimate(cv.IncrementalMean([RiskRatioTilt(0.5)]), **LR).estimates)
fb = f.copy(); fb["A"] = np.where(f.A == 1, "yes", "no")
run("RiskRatioTilt on string labels", lambda: {k: round(float(e.psi), 6) for k, e in rr(fb, [RiskRatioTilt(0.5)]).estimates.items()})
fb2 = f.copy(); fb2["A"] = f.A.astype(bool)
run("RiskRatioTilt on bool", lambda: {k: round(float(e.psi), 6) for k, e in rr(fb2, [RiskRatioTilt(0.5)]).estimates.items()})
fb3 = f.copy(); fb3["A"] = f.A + 1
run("RiskRatioTilt on 1/2 coding", lambda: {k: round(float(e.psi), 6) for k, e in rr(fb3, [RiskRatioTilt(0.5)]).estimates.items()})
run("RiskRatioTilt(0)", lambda: RiskRatioTilt(0.0))
run("RiskRatioTilt(-1)", lambda: RiskRatioTilt(-1.0))
run("RiskRatioTilt(nan)", lambda: RiskRatioTilt(float('nan')))
# mixing Incremental and policies
run("TMLE(incremental=, policies=)", lambda: TMLE(incremental=[Incremental(2.0)], policies=[RiskRatioTilt(0.5)], **LR).fit(f, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single().estimates)
run("RegimeMean with Incremental", lambda: S().identify(cv.RegimeMean([Incremental(2.0)])))
