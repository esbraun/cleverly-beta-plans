"""C2 invariances for DoseResponseTMLE and the continuous-dose MSM (MSM.linear(doses=...)).

Rewritten 2026-12-15: the first version's cmp(...) lines were truncated into comments and never
ran. Sections:
  A  in-sample invariances (row order, column order, index, covariate order, names, dtypes)
  B  row order under cross-fitting with the fold labels permuted together with the rows
  C  a pure-noise covariate and a duplicated covariate (correctly specified outcome learner)
  D  outcome shift and scale on a continuous outcome, linear fluctuation with q_bounds
Run from this folder: OMP_NUM_THREADS=2 python p02b.py > p02b.out
"""
import time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, ClassifierMixin
from sklearn.linear_model import LinearRegression, LogisticRegression
from common import law, est, vec, CURVE
import cleverly
from cleverly.msm import MSM
from cleverly.learners.crossfit import Folds
import importlib; tmle_mod = importlib.import_module("cleverly.estimators.tmle")

T0 = time.time()
GRID = (0.5, 1.5, 2.5, 3.5, 4.5)


def cmp(name, r1, r2, tol=1e-10, map1=lambda v: v):
    """Max abs difference of (psi, SE) over every pair, after mapping r1's values."""
    d = np.max(np.abs(map1(vec(r1)) - vec(r2)))
    print(f"{name:58s} maxdiff={d:.3g} {'PASS' if d <= tol else 'FAIL'} (tol {tol:g})", flush=True)
    return d


def se_units(name, r1, r2):
    v1, v2 = vec(r1), vec(r2)
    z = np.abs(v1[:, 0] - v2[:, 0]) / v1[:, 1]
    ratio = v2[:, 1] / v1[:, 1]
    print(f"{name:58s} max|dpsi|/SE={z.max():.3f} mean={z.mean():.3f} "
          f"SE ratio [{ratio.min():.4f}, {ratio.max():.4f}]", flush=True)


def run(frame, cov=("W1", "W2"), y="Y", a="A", fitkw=None, **kw):
    return est(**kw).fit(frame, outcome=y, treatment=a, covariates=list(cov), **(fitkw or {}))


# Correctly specified outcome learner for law(cont=True): Y = -0.5 + 0.6 sin(A) + 0.5 W1 - 0.4 W2
# + N(0,1). The engine passes X = [A, covariates...] (checked: column 0 is the dose).
class SinLinear(RegressorMixin, BaseEstimator):
    def _x(self, X):
        X = np.asarray(X, dtype=float)
        return np.column_stack([np.sin(X[:, 0]), X[:, 1:]])
    def fit(self, X, y, sample_weight=None):
        self.m_ = LinearRegression().fit(self._x(X), y, sample_weight=sample_weight); return self
    def predict(self, X):
        return self.m_.predict(self._x(X))


# ---- fold injection: no public explicit-fold input exists on DoseResponseTMLE or the study route
# (DoseResponseTMLE has no split_plan/folds argument; SplitPlan refuses hand-built labels), so the
# probe wraps the engine's TMLE._folds to record the drawn labels and to replay them permuted.
_orig_folds = tmle_mod.TMLE._folds
STATE = {"record": None, "replay": None}
def _folds(self, data, seed=None):
    if STATE["replay"] is not None:
        a = STATE["replay"]; return Folds(np.asarray(a, dtype=np.int64), int(a.max()) + 1)
    out = _orig_folds(self, data, seed)
    STATE["record"] = np.asarray(out.assignment).copy()
    return out
tmle_mod.TMLE._folds = _folds


def replay(assign):
    STATE["replay"] = assign
class _Off:
    def __enter__(self): return self
    def __exit__(self, *a): STATE["replay"] = None


print("== A. in-sample invariances, dose curve (binary Y, n=1500, lbfgs tol 1e-12)")
f = law(1500, 1)
base = run(f, cross_fit=False)
perm = np.random.default_rng(5).permutation(len(f))
cmp("row order (in sample)", base, run(f.iloc[perm], cross_fit=False), 1e-6)
cmp("column order", base, run(f[["Y", "W2", "A", "W1"]], cross_fit=False))
cmp("non-default index", base, run(f.set_index(pd.Index(np.arange(len(f)) * 7 + 3)), cross_fit=False))
cmp("covariate order", base, run(f, cov=("W2", "W1"), cross_fit=False), 1e-6)
g = f.rename(columns={"W1": "w.1", "W2": "w 2", "A": "dose a", "Y": "y.out"})
cmp("dotted / spaced names", base, run(g, cov=("w.1", "w 2"), y="y.out", a="dose a", cross_fit=False))
h = f.copy(); h["W2"] = h["W2"].astype(int); cmp("int covariate", base, run(h, cross_fit=False))
h = f.copy(); h["W2"] = h["W2"].astype(bool); cmp("bool covariate", base, run(h, cross_fit=False))
h = f.copy(); h["Y"] = h["Y"].astype(int); cmp("int outcome", base, run(h, cross_fit=False))
h = f.copy(); h["Y"] = h["Y"].astype("Int64"); cmp("nullable Int64 outcome", base, run(h, cross_fit=False))
h = f.copy(); h["A"] = h["A"].astype(np.float32); cmp("float32 dose (rounding of the dose)", base, run(h, cross_fit=False), 1e-4)

print("\n== B. row order under cross-fitting, folds permuted with the rows (n=1500, 5 folds)")
cf = run(f)                       # records the drawn folds
assign = STATE["record"].copy()
pf = f.iloc[perm]
with _Off():
    replay(assign[perm]); cf_perm = run(pf)
cmp("dose curve: rows + folds permuted together (pairs psi, SE)", cf, cf_perm, 1e-6)
d_band = abs(cf.band.critical_value - cf_perm.band.critical_value) if hasattr(cf.band, "critical_value") else None
print(f"{'  band critical value (multipliers attach to rows: MC-level)':58s} {d_band}")
cf_redraw = run(pf)               # folds redrawn on the permuted frame: a different split
se_units("dose curve: rows permuted, folds redrawn (fold noise)", cf, cf_redraw)
# continuous MSM
fc = law(1500, 3, cont=True)
QB = (float(fc.Y.min()) - 1.0, float(fc.Y.max()) + 1.0)
def msm(frame, cov=("W1", "W2"), y="Y", ql=None, qb=QB, **kw):
    st = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(
        outcome=y, treatment="A", adjustment=list(cov), treatment_kind="continuous"))
    return st.estimate(cleverly.MSMProjection(MSM.linear(doses=GRID)),
                       outcome_learner=ql if ql is not None else SinLinear(),
                       treatment_learner=LogisticRegression(max_iter=20000, tol=1e-12),
                       density_bins=10, random_state=0, n_folds=5, q_bounds=qb, fluctuation="linear", **kw)
m0 = msm(fc); massign = STATE["record"].copy()
permc = np.random.default_rng(6).permutation(len(fc))
with _Off():
    replay(massign[permc]); m_perm = msm(fc.iloc[permc])
cmp("continuous MSM: rows + folds permuted together", m0, m_perm, 1e-6)
se_units("continuous MSM: rows permuted, folds redrawn (fold noise)", m0, msm(fc.iloc[permc]))

print("\n== C. pure-noise and duplicated covariate (continuous Y, correctly specified Q)")
rng = np.random.default_rng(11)
fn = fc.copy(); fn["N"] = rng.normal(size=len(fc))
fd = fc.copy(); fd["D"] = fc["W1"]
CQ = dict(outcome_learner=SinLinear(), fluctuation="linear", q_bounds=QB)
cbase = run(fc, **CQ)
se_units("dose curve: + noise covariate N(0,1) (Q and density read it)", cbase, run(fn, cov=("W1", "W2", "N"), **CQ))
se_units("dose curve: + duplicate of W1", cbase, run(fd, cov=("W1", "W2", "D"), **CQ))
cmp("dose curve: + duplicate of W1 (exact?)", cbase, run(fd, cov=("W1", "W2", "D"), **CQ), 1e-6)
se_units("continuous MSM: + noise covariate", m0, msm(fn, cov=("W1", "W2", "N")))
se_units("continuous MSM: + duplicate of W1", m0, msm(fd, cov=("W1", "W2", "D")))
cmp("continuous MSM: + duplicate of W1 (exact?)", m0, msm(fd, cov=("W1", "W2", "D")), 1e-6)

print("\n== D. outcome shift and scale, linear fluctuation with q_bounds (expect psi' = c + s psi, SE' = |s| SE)")
def affine(c, s):
    return lambda v: np.column_stack([c + s * v[:, 0], abs(s) * v[:, 1]])
for c, s in ((10.0, 1.0), (0.0, 1000.0), (-3.0, 0.01), (5.0, -2.0)):
    fy = fc.copy(); fy["Y"] = c + s * fc["Y"]
    qb = tuple(sorted((c + s * QB[0], c + s * QB[1])))
    r = run(fy, outcome_learner=SinLinear(), fluctuation="linear", q_bounds=qb)
    rel = np.max(np.abs(affine(c, s)(vec(cbase)) - vec(r)) / (abs(s) * vec(cbase)[:, 1:2]))
    print(f"{'dose curve: Y -> ' + f'{c:g} + {s:g} Y':58s} max|diff|/(|s| SE)={rel:.3g} {'PASS' if rel < 1e-6 else 'FAIL'}", flush=True)
    m = msm(fy, qb=qb)
    # the MSM coefficients: the intercept maps to c + s b0 and the slope to s b1
    v0, v1 = vec(m0), vec(m)
    exp = np.column_stack([np.array([c + s * v0[0, 0], s * v0[1, 0]]), abs(s) * v0[:, 1]])
    rel = np.max(np.abs(exp - v1) / (abs(s) * v0[:, 1:2]))
    print(f"{'continuous MSM: Y -> ' + f'{c:g} + {s:g} Y (b0 -> c+s b0, b1 -> s b1)':58s} max|diff|/(|s| SE)={rel:.3g} {'PASS' if rel < 1e-6 else 'FAIL'}", flush=True)
# without q_bounds, in sample (bounds read from the data, which move with the outcome)
cin = run(fc, outcome_learner=SinLinear(), fluctuation="linear", cross_fit=False)
fy = fc.copy(); fy["Y"] = 7.0 + 3.0 * fc["Y"]
rin = run(fy, outcome_learner=SinLinear(), fluctuation="linear", cross_fit=False)
rel = np.max(np.abs(affine(7.0, 3.0)(vec(cin)) - vec(rin)) / (3.0 * vec(cin)[:, 1:2]))
print(f"{'dose curve, in sample, no q_bounds: Y -> 7 + 3 Y':58s} max|diff|/(|s| SE)={rel:.3g} {'PASS' if rel < 1e-6 else 'FAIL'}")
tmle_mod.TMLE._folds = _orig_folds
print("elapsed", round(time.time() - T0, 1))
