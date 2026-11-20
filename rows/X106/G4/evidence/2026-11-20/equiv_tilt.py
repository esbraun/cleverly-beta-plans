"""Run tilt/tipping cases in one arm; print sha256 of pickled outputs."""
import hashlib, pickle, sys, time, warnings, os
sys.path.insert(0, "/tmp/claude-0/g4")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly
from cleverly.estimators import TMLE
from cleverly import sensitivity as sens
arm = sys.argv[1]; assert cleverly.__file__.startswith(arm), cleverly.__file__
n = int(sys.argv[2])

def data(n, k=2, cont=False, seed=4715):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 2))
    if k == 2:
        a = rng.binomial(1, expit(0.3*w[:,0]-0.2*w[:,1]))
    else:
        a = rng.integers(0, 3, size=n)
    y = (0.4*a + 0.3*w[:,0] + rng.normal(size=n)) if cont else rng.binomial(1, expit(-0.5+0.4*a+0.3*w[:,0]))
    f = pd.DataFrame(dict(Y=y.astype(float), A=a, W0=w[:,0], W1=w[:,1]))
    d = rng.binomial(1, expit(0.7+0.15*a+0.2*w[:,1])); f["delta"]=d; f.loc[d==0,"Y"]=np.nan
    return f

def est(cont=False, **kw):
    base = dict(outcome_learner=LinearRegression() if cont else LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200), missingness_learner=LogisticRegression(max_iter=200), n_folds=5, simultaneous=False, random_state=4715)
    base.update(kw); return TMLE(**base)

def h(obj): return hashlib.sha256(pickle.dumps(obj)).hexdigest()[:16]
def frame_digest(fr):
    fr = fr.to_pandas() if hasattr(fr, "to_pandas") else fr
    return h({c: np.asarray(fr[c]).tobytes() if np.asarray(fr[c]).dtype != object else list(fr[c]) for c in fr.columns})

cases = {
 "bin-cf": (data(n), est(cross_fit=True)),
 "bin-cf-att": (data(n), est(cross_fit=True, estimands=["ate","att","atc","rr","or","ey_obs","par","paf"])),
 "cont-nocf": (data(n, cont=True), est(cont=True, cross_fit=False)),
 "three-arm": (data(n, k=3), est(cross_fit=True)),
 "cv-eval": (data(n), est(cross_fit=True, cv_evaluation=True, estimands=["ate","att"])),
 "repeats": (data(n), est(cross_fit=True, repeats=3)),
 "weighted-cluster": (data(n).assign(sw=np.random.default_rng(5).uniform(0.3, 2.5, n), cl=np.arange(n)//4), est(cross_fit=True)),
 "strata": (data(n).assign(S=lambda f: (f["W1"] > 0).astype(int)), est(cross_fit=True, estimands=["ey1","ey0","ate"])),
 "bound-warning": (__import__("cleverly.datasets", fromlist=["x"]).make_missing_outcome_binary(n=n, seed=83)[0], est(cross_fit=True, nuisance_bound=0.45, estimands=["ey1","ey0","ate"])),
}
fit_options = {"strata": dict(strata=["S"], covariates=["W0","W1","S"]), "bound-warning": dict(covariates=["W1","W2","W3"], delta="Delta"), "weighted-cluster": dict(weights="sw", id="cl"), "strata-cv-eval": dict(strata=["S"], covariates=["W0","W1","S"])}
only = sys.argv[3].split(',') if len(sys.argv) > 3 else None
for name, (f, e) in cases.items():
    if only and name not in only: continue
    try:
        opts = dict(covariates=["W0","W1"], delta="delta"); opts.update(fit_options.get(name, {}))
        r = e.fit(f, outcome="Y", treatment="A", **opts).single()
    except Exception as exc:
        print(name, "FIT-ERR", type(exc).__name__, str(exc)[:600]); continue
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        t=time.perf_counter(); tilt = sens.missingness_tilt(r, [-2.0, 0.0, 0.5, 2.0] if name == "bound-warning" else None); tt=time.perf_counter()-t
        out = {"tilt": frame_digest(tilt.to_frame())}
        es = "ate" if name != "three-arm" else [k for k in r.estimates if k.startswith("ate[")][0]
        t=time.perf_counter(); out["tip"] = sens.tipping_gamma(r, estimand=es); tp=time.perf_counter()-t
        if name in ("bin-cf", "three-arm"):
            levels = list(r.data.treatment_levels)
            ag = {lv: (1.0 if i == 0 else -0.5) for i, lv in enumerate(levels)}
            out["tip-arm"] = sens.tipping_gamma(r, estimand=es, arm_gamma=ag)
            out["tilt-arm"] = frame_digest(sens.missingness_tilt(r, arm_gamma=ag).to_frame())
            out["tip-null"] = sens.tipping_gamma(r, estimand=es, null_hypothesis=0.1)
        if name == "bin-cf-att":
            for es in ("att","rr","par","ey_obs"):
                out["tip-"+es] = sens.tipping_gamma(r, estimand=es, null_hypothesis=0.05 if es!="rr" else 1.1)
        try: out["tip-ci"] = sens.tipping_gamma(r, estimand=es, use_ci=True)
        except Exception as exc: out["tip-ci"] = type(exc).__name__
    out["warnings"] = [(w.category.__name__, str(w.message), w.filename.split("/src/")[-1]) for w in wl]  # line numbers move with the edited source
    if os.environ.get("G4_WARN_DUMP"):
        import json; json.dump(out["warnings"], open(f"warn-{name}-{os.path.basename(arm)}.json","w"))
    print(name, f"tilt={tt:.2f}s tip={tp:.2f}s", h(out), {k: v for k, v in out.items() if k != "warnings"}, len(out["warnings"]), flush=True)
