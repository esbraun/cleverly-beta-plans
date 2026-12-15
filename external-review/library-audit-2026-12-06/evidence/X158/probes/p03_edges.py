"""C3/C4 edge cases and refusals for DoseResponseTMLE; counts learner fits before each refusal."""
import warnings, traceback, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin, clone
from sklearn.linear_model import LogisticRegression, LinearRegression
from common import law, CURVE
from cleverly.dose_response import DoseResponse
from cleverly.estimators import DoseResponseTMLE
import cleverly
FITS = [0]
class CountC(ClassifierMixin, BaseEstimator):
    def __init__(self): pass
    def fit(self, X, y, sample_weight=None):
        FITS[0] += 1; self.m_ = LogisticRegression(max_iter=2000).fit(X, y, sample_weight=sample_weight); self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(X)
    def predict(self, X): return self.m_.predict(X)
class CountR(RegressorMixin, BaseEstimator):
    def __init__(self): pass
    def fit(self, X, y, sample_weight=None):
        FITS[0] += 1; self.m_ = LinearRegression().fit(X, y, sample_weight=sample_weight); return self
    def predict(self, X): return self.m_.predict(X)
def attempt(label, frame, curve=CURVE, cov=("W1","W2"), fitkw=None, binary=True, **kw):
    FITS[0] = 0
    base = dict(outcome_learner=CountC() if binary else CountR(), treatment_learner=CountC(), density_bins=10, random_state=0)
    base.update(kw)
    f0 = frame.copy()
    try:
        e = DoseResponseTMLE(curve, **base)
        pf = None
        try:
            pf = e._planned_fits(frame, outcome="Y", treatment="A", covariates=list(cov), **(fitkw or {}))
        except Exception as x:
            pf = f"REFUSED {type(x).__name__}"
        FITS[0] = 0
        r = e.fit(frame, outcome="Y", treatment="A", covariates=list(cov), **(fitkw or {}))
        labs = sorted({r[k].support.label for k in r}); ps = [round(r[k].psi, 3) for k in r]
        out = f"FIT labels={labs} band={r.band.support.label} psi={ps[:4]} warn={[w[:60] for w in r.warnings]}"
    except Exception as x:
        reason = getattr(x, "reason", None)
        out = f"{type(x).__name__}[{reason}] after {FITS[0]} learner fits: {str(x)[:230]}"
    mut = "" if frame.equals(f0) else " FRAME MUTATED"
    print(f"- {label}: {out} | planned_fits: {pf if isinstance(pf,str) else getattr(pf,'fits',pf)}{mut}")
f = law(1200, 2)
attempt("baseline", f)
g = f.copy(); g.loc[3, "A"] = np.nan; attempt("NaN dose", g)
g = f.copy(); g.loc[3, "Y"] = np.nan; attempt("NaN outcome", g)
g = f.copy(); g.loc[3, "W1"] = np.nan; attempt("NaN covariate", g)
g = f.copy(); g.loc[3, "W1"] = np.inf; attempt("inf covariate", g)
g = f.copy(); g.loc[3, "A"] = np.inf; attempt("inf dose", g)
g = f.copy(); g["W1"] = g["W1"].astype("Float64"); g.loc[3, "W1"] = pd.NA; attempt("pd.NA covariate", g)
g = f.copy(); g["C"] = np.where(f.W1 > 0, "hi", "lo"); attempt("string covariate", g, cov=("W1","W2","C"))
g = f.copy(); g["C"] = pd.Categorical(np.where(f.W1 > 0, "hi", "lo")); attempt("categorical covariate", g, cov=("W1","W2","C"))
g = f.copy(); g["C"] = pd.Series(np.random.default_rng(0).integers(0, 1000, len(f))).astype(str); attempt("1000-level categorical", g, cov=("W1","W2","C"))
g = f.copy(); g["C"] = "lo"; g.loc[5, "C"] = "rare"; attempt("category seen once", g, cov=("W1","W2","C"))
g = f.copy(); g["K"] = 1.0; attempt("constant covariate", g, cov=("W1","W2","K"))
g = f.copy(); g["D"] = g["W1"]; attempt("duplicated covariate", g, cov=("W1","W2","D"))
g = f.copy(); g["Y"] = 0.0; attempt("all-zero outcome", g)
g = f.copy(); g["Y"] = 1.0; attempt("all-one outcome", g)
g = f.copy(); g["Y"] = g["Y"].astype(bool); attempt("bool outcome", g)
g = f.copy(); g["A"] = np.round(g["A"]); attempt("dose with few distinct values", g)
g = f.copy(); g["A"] = np.round(g["A"], 1); attempt("dose rounded to 0.1 (~60 values)", g)
g = f.copy(); g["A"] = g["A"].astype(str); attempt("string dose", g)
g = f.iloc[:8].copy(); attempt("n=8 below folds", g)
g = f.iloc[:60].copy(); attempt("n=60", g)
attempt("support outside observed range", f, curve=DoseResponse(doses=[1.0, 4.0], bandwidths=[0.8], support=(-5.0, 10.0)))
attempt("tiny bandwidth 0.01", f, curve=DoseResponse(doses=[1.0, 2.5], bandwidths=[0.01], support=(0.5, 4.5)))
attempt("huge bandwidth 10", f, curve=DoseResponse(doses=[1.0, 2.5], bandwidths=[10.0], support=(0.5, 4.5)))
attempt("dose at support edge", f, curve=DoseResponse(doses=[0.5, 4.5], bandwidths=[0.8], support=(0.5, 4.5)))
for bad in [dict(doses=[2.5, 1.0], bandwidths=[0.8], support=(0.5,4.5)), dict(doses=[1.0,1.0], bandwidths=[0.8], support=(0.5,4.5)),
            dict(doses=[6.0], bandwidths=[0.8], support=(0.5,4.5)), dict(doses=[1.0], bandwidths=[-1.0], support=(0.5,4.5)),
            dict(doses=[1.0], bandwidths=[0.8, 0.8], support=(0.5,4.5)), dict(doses=[1.0], bandwidths=[0.8], support=(4.5,0.5)),
            dict(doses=[np.nan], bandwidths=[0.8], support=(0.5,4.5)), dict(doses=[1.0], bandwidths=[0.8], support=(0.5,4.5), kernel="gaussian"),
            dict(doses=[], bandwidths=[0.8], support=(0.5,4.5)), dict(doses=[1.0], bandwidths=[0.8], support=(0.5, np.inf))]:
    try: c = DoseResponse(**bad); print(f"- DoseResponse({bad}): accepted, doses={c.doses} bandwidths={c.bandwidths}")
    except Exception as x: print(f"- DoseResponse({bad}): {type(x).__name__}: {str(x)[:150]}")
# weights
g = f.copy(); g["wt"] = 1.0; attempt("unit weights", g, fitkw=dict(weights="wt"))
g = f.copy(); g["wt"] = 2.0; attempt("constant weight 2", g, fitkw=dict(weights="wt"))
g = f.copy(); g["wt"] = np.random.default_rng(1).uniform(0.5, 2, len(g)); g.loc[0,"wt"] = 0.0; attempt("a zero weight", g, fitkw=dict(weights="wt"))
g = f.copy(); g["wt"] = 1.0; g.loc[0,"wt"] = -1.0; attempt("a negative weight", g, fitkw=dict(weights="wt"))
g = f.copy(); g["wt"] = 1.0; g.loc[0,"wt"] = np.nan; attempt("a NaN weight", g, fitkw=dict(weights="wt"))
g = f.copy(); g["cl"] = np.arange(len(g)) // 3; attempt("clusters (refused X95 b)", g, fitkw=dict(id="cl"))
attempt("strata W2", f, fitkw=dict(strata=["W2"]))
g = f.copy(); g["S"] = np.where(np.arange(len(g)) < 3, "tiny", "big"); attempt("strata with a 3-row level", g, cov=("W1","W2","S"), fitkw=dict(strata=["S"]))
attempt("strata not a covariate", f, cov=("W1",), fitkw=dict(strata=["W2"]))
attempt("in-sample", f, cross_fit=False)
attempt("continuous outcome no q_bounds", law(1200, 2, cont=True), binary=False, fluctuation="linear")
fc = law(1200, 2, cont=True); attempt("continuous outcome q_bounds", fc, binary=False, fluctuation="linear", q_bounds=(fc.Y.min()-1, fc.Y.max()+1))
attempt("continuous outcome logistic fl", fc, binary=False, q_bounds=(fc.Y.min()-1, fc.Y.max()+1))
attempt("q_bounds narrower than data", fc, binary=False, fluctuation="linear", q_bounds=(-0.5, 0.5))
attempt("binary outcome linear fl", f, fluctuation="linear")
attempt("n_replicates=100", f, n_replicates=100)
attempt("multiplier rademacher", f, multiplier_kind="rademacher")
attempt("band_reference t", f, band_reference="t")
attempt("bad multiplier", f, multiplier_kind="nope")
attempt("alpha=1.5", f, alpha=1.5)
attempt("n_folds=1", f, n_folds=1)
attempt("density_bins=1", f, density_bins=1)
attempt("density_bins=0", f, density_bins=0)
attempt("n_replicates=0", f, n_replicates=0)
attempt("default learners (None)", f.iloc[:400].copy(), outcome_learner=None, treatment_learner=None)
