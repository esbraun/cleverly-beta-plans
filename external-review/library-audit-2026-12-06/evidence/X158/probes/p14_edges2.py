"""C3 edge cases, second pass (2026-12-15): DoseResponseTMLE and the finite-arm MSM.

Each case prints FIT (with labels, estimates and the witness where one exists), or the refusal
type and message, with the learner fits made before it. Run from this folder:
OMP_NUM_THREADS=2 python p14_edges2.py > p14_edges2.out
"""
import time, warnings, importlib
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.integrate import quad
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from common import law, CURVE
import cleverly
from cleverly import CausalStudy, MSMProjection, PointTreatment
from cleverly.msm import MSM
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
from cleverly.learners.crossfit import Folds
tmle_mod = importlib.import_module("cleverly.estimators.tmle")

T0 = time.time()
FITS = [0]


class PolyLogit(ClassifierMixin, BaseEstimator):
    """Cubic logistic outcome learner that honours sample_weight (counted)."""
    def __init__(self, degree=3, C=1e4): self.degree, self.C = degree, C
    def fit(self, X, y, sample_weight=None):
        FITS[0] += 1
        self.p_ = PolynomialFeatures(self.degree).fit(np.asarray(X, float))
        self.m_ = LogisticRegression(C=self.C, max_iter=20000, tol=1e-12).fit(
            self.p_.transform(np.asarray(X, float)), y, sample_weight=sample_weight)
        self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(self.p_.transform(np.asarray(X, float)))


class Logit(ClassifierMixin, BaseEstimator):
    def __init__(self, C=1e4): self.C = C
    def fit(self, X, y, sample_weight=None):
        FITS[0] += 1
        self.m_ = LogisticRegression(C=self.C, max_iter=20000, tol=1e-10).fit(np.asarray(X, float), y, sample_weight=sample_weight)
        self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(np.asarray(X, float))


def show(r, k=4):
    labs = sorted({r[x].support.label for x in r})
    ps = [(round(r[x].psi, 4), round(r[x].std_error, 4)) for x in list(r)[:k]]
    return f"labels={labs} (psi, SE)={ps}"


def attempt(label, frame, curve=CURVE, cov=("W1", "W2"), y="Y", a="A", fitkw=None, witness=None, **kw):
    FITS[0] = 0
    base = dict(outcome_learner=PolyLogit(), treatment_learner=Logit(), density_bins=10, random_state=0, n_folds=3)
    base.update(kw)
    f0 = frame.copy()
    t = time.time()
    try:
        r = DoseResponseTMLE(curve, **base).fit(frame, outcome=y, treatment=a, covariates=list(cov), **(fitkw or {}))
        out = "FIT " + show(r)
        if r.warnings: out += f" warnings={[w[:70] for w in r.warnings]}"
        if witness: out += " | " + witness(r)
    except Exception as x:
        r = None
        out = f"{type(x).__name__}[{getattr(x, 'reason', None)}] after {FITS[0]} learner fits: {str(x)[:300]}"
    mut = "" if frame.equals(f0) else " FRAME MUTATED"
    print(f"- {label}: {out}{mut} ({time.time() - t:.0f}s)", flush=True)
    return r


def nonfinite(r):
    v = np.array([[r[k].psi, r[k].std_error] for k in r])
    return "all finite" if np.isfinite(v).all() else f"NON-FINITE {v.tolist()}"


f = law(1000, 2)
print("== dose curve (n=1000, 3 folds, cubic logistic Q, logistic hazard density)")
base = attempt("baseline", f)

# collinear covariates
g = f.copy(); g["W3"] = g["W1"] + 2.0 * g["W2"]
attempt("exactly collinear W3 = W1 + 2 W2", g, cov=("W1", "W2", "W3"),
        witness=lambda r: f"max|dpsi|/SE vs baseline={max(abs(r[k].psi - base[k].psi) / base[k].std_error for k in r):.3f}")
g = f.copy(); g["W3"] = g["W1"] + 1e-9 * np.random.default_rng(0).normal(size=len(g))
attempt("near-collinear W3 = W1 + 1e-9 noise", g, cov=("W1", "W2", "W3"),
        witness=lambda r: f"max|dpsi|/SE vs baseline={max(abs(r[k].psi - base[k].psi) / base[k].std_error for k in r):.3f}")

# p > n
rng = np.random.default_rng(3); n, p = 300, 400
fp = law(n, 4)
extra = pd.DataFrame(rng.normal(size=(n, p - 2)), columns=[f"X{j}" for j in range(p - 2)])
fp = pd.concat([fp, extra], axis=1)
attempt("p > n: n=300, p=400, L2 logistic (C=0.05) for Q and density", fp, cov=["W1", "W2", *extra.columns],
        outcome_learner=Logit(C=0.05), treatment_learner=Logit(C=0.05), witness=lambda r: nonfinite(r))

# extreme weights
def wit_heavy(heavy):
    sub = f[heavy].reset_index(drop=True)
    r2 = DoseResponseTMLE(CURVE, outcome_learner=PolyLogit(), treatment_learner=Logit(), density_bins=10, random_state=0, n_folds=3)
    def w(r):
        try:
            rh = r2.fit(sub, outcome="Y", treatment="A", covariates=["W1", "W2"])
            return ("heavy-rows-only fit (different folds) max|dpsi|/SE="
                    f"{max(abs(r[k].psi - rh[k].psi) / rh[k].std_error for k in r):.3f}; " + nonfinite(r))
        except Exception as x:
            return f"heavy-rows-only fit failed {type(x).__name__}"
    return w
g = f.copy(); heavy = np.random.default_rng(7).random(len(g)) < 0.5; g["wt"] = np.where(heavy, 1e6, 1.0)
attempt("weights 1e6 on a random half, 1 elsewhere", g, fitkw=dict(weights="wt"), witness=wit_heavy(heavy))
g = f.copy(); g["wt"] = 1.0; g.loc[0, "wt"] = 1e6
attempt("one row weighted 1e6, the rest 1", g, fitkw=dict(weights="wt"), witness=nonfinite)
g = f.copy(); g["wt"] = 1e-6; g.loc[:4, "wt"] = 1.0
attempt("five rows weight 1, the rest 1e-6", g, fitkw=dict(weights="wt"), witness=nonfinite)

# weight k == row duplicated k times (in sample; deterministic learners honour sample_weight)
k = np.random.default_rng(8).integers(1, 4, len(f))
g = f.copy(); g["wt"] = k.astype(float)
dup = f.loc[f.index.repeat(k)].reset_index(drop=True)
rd = attempt("in sample, duplicated rows (reference for the next line)", dup, cross_fit=False)
attempt("in sample, integer weights 1-3 == duplicated rows", g, fitkw=dict(weights="wt"), cross_fit=False,
        witness=lambda r: f"max|dpsi| vs duplicated={max(abs(r[x].psi - rd[x].psi) for x in r):.2e}")
# The density bin edges are unweighted quantiles of the dose (learners/density.py bin_edges), so a
# duplicated frame gets other edges. Hold the edges to one dose vector in both fits (probe patch).
dens_mod = importlib.import_module("cleverly.learners.density")
dr_mod = importlib.import_module("cleverly.estimators.dose_response")
_be = dens_mod.bin_edges
HOLD = {"values": None}
def held(values, n_bins, *, name=None):
    return _be(HOLD["values"] if HOLD["values"] is not None else values, n_bins, name=name)
dens_mod.bin_edges = held; dr_mod.bin_edges = held
HOLD["values"] = f["A"].to_numpy(float)
rd2 = attempt("in sample, duplicated rows, edges held to the original doses (reference)", dup, cross_fit=False)
attempt("in sample, integer weights 1-3 == duplicated rows, edges held", g, fitkw=dict(weights="wt"), cross_fit=False,
        witness=lambda r: f"max|dpsi| vs duplicated={max(abs(r[x].psi - rd2[x].psi) for x in r):.2e}")
heavy = np.random.default_rng(7).random(len(f)) < 0.5
sub = f[heavy].reset_index(drop=True); HOLD["values"] = sub["A"].to_numpy(float)
rh = attempt("in sample, heavy half only, edges held to its doses (reference)", sub, cross_fit=False)
# sklearn does not normalise sample_weight, so 1e6 weights also weaken the learners' L2 penalty
# 1e6-fold; the 1 / 1e-6 scaling keeps the penalty where the heavy-only fit has it.
for hi, lo in ((1e6, 1.0), (1.0, 1e-6)):
    g = f.copy(); g["wt"] = np.where(heavy, hi, lo)
    attempt(f"in sample, weights {hi:g} on that half and {lo:g} elsewhere, edges held", g, fitkw=dict(weights="wt"), cross_fit=False,
            witness=lambda r: "per pair |dpsi|/SE vs heavy half only=" + str([round(abs(r[x].psi - rh[x].psi) / rh[x].std_error, 4) for x in r])
                              + " below_floor=" + str([s.below_floor for s in r.pair_support]) + " vs " + str([s.below_floor for s in rh.pair_support])
                              + " capped_rows=" + str([s.capped_rows for s in r.pair_support]) + " vs " + str([s.capped_rows for s in rh.pair_support]))
dens_mod.bin_edges = _be; dr_mod.bin_edges = _be; HOLD["values"] = None

# category level only in one held-out fold (folds recorded through the engine's _folds)
orig = tmle_mod.TMLE._folds
seen = {}
def rec(self, data, seed=None):
    out = orig(self, data, seed); seen["a"] = np.asarray(out.assignment).copy(); return out
tmle_mod.TMLE._folds = rec
DoseResponseTMLE(CURVE, outcome_learner=PolyLogit(), treatment_learner=Logit(), density_bins=10, random_state=0,
                 n_folds=3)._planned_fits(f, outcome="Y", treatment="A", covariates=["W1", "W2"])
tmle_mod.TMLE._folds = orig
fold0 = np.flatnonzero(seen["a"] == 0)
g = f.copy(); g["C"] = "common"; g.loc[fold0[:25], "C"] = "only_fold0"
attempt("string level on 25 rows, all in held-out fold 0", g, cov=("W1", "W2", "C"), witness=nonfinite)
g = f.copy(); g["C"] = pd.Categorical(["common"] * len(g), categories=["common", "only_fold0"]); g.loc[fold0[:25], "C"] = "only_fold0"
attempt("categorical level on 25 rows, all in held-out fold 0", g, cov=("W1", "W2", "C"), witness=nonfinite)
g = f.copy(); g["C"] = pd.Categorical(["common"] * len(g), categories=["common", "never"])
attempt("categorical with an unused category", g, cov=("W1", "W2", "C"), witness=nonfinite)

# nullable dtypes
g = f.copy(); g["W2"] = g["W2"].astype(bool).astype("boolean")
attempt("nullable boolean covariate", g, witness=lambda r: f"max|dpsi| vs baseline={max(abs(r[x].psi - base[x].psi) for x in r):.2e}")
g = f.copy(); g["W2"] = g["W2"].astype("Int64")
attempt("nullable Int64 covariate", g, witness=lambda r: f"max|dpsi| vs baseline={max(abs(r[x].psi - base[x].psi) for x in r):.2e}")
g = f.copy(); g["Y"] = g["Y"].astype(bool).astype("boolean")
attempt("nullable boolean outcome", g, witness=lambda r: f"max|dpsi| vs baseline={max(abs(r[x].psi - base[x].psi) for x in r):.2e}")
g = f.copy(); g["A"] = g["A"].astype("Float64")
attempt("nullable Float64 dose", g, witness=lambda r: f"max|dpsi| vs baseline={max(abs(r[x].psi - base[x].psi) for x in r):.2e}")

# integer column names (X147-F5 covers integer names; behaviour recorded only)
g = f.copy(); g.columns = [0, 1, 2, 3]
attempt("integer column names (0,1 covariates, 2 dose, 3 outcome)", g, cov=(0, 1), y=3, a=2)

# perfect separation
g = f.copy(); g["Y"] = (g["W1"] > 0).astype(float)
attempt("Y = 1(W1 > 0): separated by a covariate (truth: P(W1>0), dose-free)", g,
        witness=lambda r: f"sample mean Y={g.Y.mean():.4f}; max|psi - mean|/SE={max(abs(r[x].psi - g.Y.mean()) / r[x].std_error for x in r):.2f}; " + nonfinite(r))
g = f.copy(); g["Y"] = (g["A"] > 2.5).astype(float)
def truth_step(r):
    rows = []
    for s in r.pair_support:
        t = quad(lambda a: float(CURVE.weight(s.bandwidth, s.dose, np.array([a]))[0]) * (a > 2.5), *CURVE.support, points=[2.5, s.dose], limit=200)[0]
        rows.append((s.name, round(r[s.name].psi, 4), round(t, 4), round(abs(r[s.name].psi - t) / max(r[s.name].std_error, 1e-12), 2)))
    return f"(name, psi, truth, |err|/SE)={rows}"
attempt("Y = 1(A > 2.5): separated by the dose (truth: kernel mass above 2.5)", g, witness=truth_step)

print("\n== finite-arm MSM (MSMProjection(MSM.linear()), n=1500)")
L = dict(outcome_learner=LogisticRegression(C=1e6, max_iter=5000), treatment_learner=LogisticRegression(C=1e6, max_iter=5000),
         random_state=0, n_folds=3)
def arms(levels, n=1500, seed=5):
    rng = np.random.default_rng(seed); w = rng.normal(size=n)
    k = len(levels); logits = np.column_stack([0.3 * j * w for j in range(k)])
    pr = np.exp(logits); pr /= pr.sum(1, keepdims=True)
    idx = np.array([rng.choice(k, p=pi) for pi in pr]); a = np.asarray(levels, float)[idx]
    y = rng.binomial(1, 1 / (1 + np.exp(-(-0.3 + 0.4 * a + 0.4 * w)))).astype(float)
    return pd.DataFrame({"W": w, "A": a, "Y": y})
def msm_fit(frame, model=None, **kw):
    st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W"]))
    return st.estimate(MSMProjection(model or MSM.linear()), **{**L, **kw})
def arm_means(frame):
    lev = sorted(frame.A.unique()); mu = []
    st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=["W"]))
    for v in lev:
        rr = st.estimate(cleverly.CounterfactualMean(v), **L); mu.append(rr[list(rr)[0]].psi)
    X = np.column_stack([np.ones(len(lev)), lev]); return np.linalg.lstsq(X, np.array(mu), rcond=None)[0], lev
def mattempt(label, fn):
    t = time.time()
    try:
        out = fn()
    except Exception as x:
        out = f"{type(x).__name__}[{getattr(x, 'reason', None)}]: {str(x)[:300]}"
    print(f"- {label}: {out} ({time.time() - t:.0f}s)", flush=True)
def coefs(r): return {k: (round(r[k].psi, 4), round(r[k].std_error, 4), r[k].support.label) for k in r}

fa = arms((0.0, 0.5, 3.0))
ra = msm_fit(fa)
mattempt("levels {0, 0.5, 3} (unequal spacing)", lambda: str(coefs(ra)))
def proj():
    b, lev = arm_means(fa); z = [abs(ra[k].psi - bb) / ra[k].std_error for k, bb in zip(ra, b)]
    return f"OLS of per-arm CounterfactualMean on (1, a) over arms {lev}: {np.round(b, 4).tolist()}; |diff|/SE={np.round(z, 3).tolist()}"
mattempt("  witness: uniform-arm projection of per-arm TMLE means", proj)
fs = fa.sort_values("A", ascending=False, kind="stable").reset_index(drop=True)
mattempt("levels {0, 0.5, 3}, rows sorted so 3 appears first (same folds? no: rows move)",
         lambda: f"max|dpsi|/SE vs unsorted={max(abs(msm_fit(fs)[k].psi - ra[k].psi) / ra[k].std_error for k in ra):.3f}")
fn_ = fa.copy(); fn_["A"] = fn_["A"].map({0.0: 3.0, 0.5: -1.0, 3.0: 0.25})
mattempt("unordered numeric labels {3, -1, 0.25} (relabelled arms)", lambda: str(coefs(msm_fit(fn_))))
def proj2():
    r = msm_fit(fn_); b, lev = arm_means(fn_); z = [abs(r[k].psi - bb) / r[k].std_error for k, bb in zip(r, b)]
    return f"projection witness over arms {lev}: {np.round(b, 4).tolist()}; |diff|/SE={np.round(z, 3).tolist()}"
mattempt("  witness for the relabelled arms", proj2)
g = fa.copy(); g.loc[0, "A"] = 7.0
mattempt("an arm (a=7) with one row", lambda: str(coefs(msm_fit(g))))
g = fa.copy(); g.loc[:2, "A"] = 7.0
mattempt("an arm (a=7) with three rows, 3 folds (absent from some training folds)", lambda: str(coefs(msm_fit(g))))
g = fa.copy(); g.loc[:9, "A"] = 7.0
mattempt("an arm (a=7) with ten rows", lambda: str(coefs(msm_fit(g))))
g = fa.copy(); g["A"] = g["A"].astype("Float64")
mattempt("nullable Float64 arm labels", lambda: f"max|dpsi| vs float={max(abs(msm_fit(g)[k].psi - ra[k].psi) for k in ra):.2e}")
g = fa.copy(); g["A"] = (g["A"] * 2).astype("Int64")
mattempt("nullable Int64 arm labels {0, 1, 6}", lambda: str(coefs(msm_fit(g))))
print("elapsed", round(time.time() - T0, 1))
