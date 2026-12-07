# Review 2 probe: the per-arm GEMM prototype of smd against the library smd (X177-F4 fix plan, E1 preview).
# Output at 4e57880a: binary about 2-3x faster, three-arm about 5-6x (single timing; varies by run), max rel diff <= 8.5e-16, NaN patterns equal.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
import time, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.datasets import make_multi_arm
from cleverly.sensitivity import _balance_bands as bb
from cleverly.sensitivity import balance as bm
warnings.simplefilter("ignore")

def fast_smd(lay, treatment):
    treatment = np.atleast_2d(treatment)
    B = treatment.shape[0]; K = lay.arms; X = lay.matrix; m = X.shape[1]; base = lay.base
    focals = sorted({c.focal for c in lay.contrasts}, key=lambda f: -1 if f is None else f)
    # per arm: columns [bX (m), bX^2 (m), b, b^2] then per focal [wX (m), w]
    sums = []
    ind = np.empty(treatment.shape)
    for a in range(K):
        cols = [base[:, None] * X, base[:, None] * X**2, base[:, None], (base**2)[:, None]]
        for f in focals:
            if f is None:
                w = base / lay.clipped[:, a]
            elif f == a:
                w = base
            else:
                w = base * lay.clipped[:, f] / lay.clipped[:, a]
            cols += [w[:, None] * X, w[:, None]]
        M = np.hstack(cols)
        np.equal(treatment, a, out=ind, casting="unsafe") if False else np.copyto(ind, treatment == a)
        sums.append(ind @ M)
    out = np.empty((B, lay.rows))
    with np.errstate(divide="ignore", invalid="ignore"):
        var = {}
        for a in range(K):
            S = sums[a]; first = S[:, :m]; second = S[:, m:2*m]; tot = S[:, 2*m]; sq = S[:, 2*m+1]
            mean = first / tot[:, None]; eff = tot - sq / tot
            v = (second - first * mean) / eff[:, None]
            v[~(tot > 0) | ~(eff > 0)] = np.nan
            var[a] = v
        for i, c in enumerate(lay.contrasts):
            j = 2*m + 2 + focals.index(c.focal) * (m + 1)
            gs = sums[c.group][:, j:j+m]; gt = sums[c.group][:, j+m]
            rs = sum(sums[a][:, j:j+m] for a in c.rest); rt = sum(sums[a][:, j+m] for a in c.rest)
            spread = np.sqrt(np.mean([var[a] for a in c.spread], axis=0)); spread[~(spread > 0)] = np.nan
            out[:, i*m:(i+1)*m] = (gs / gt[:, None] - rs / rt[:, None]) / spread
    return out

rng = np.random.default_rng(0)
for label in ("binary", "three-arm"):
    if label == "binary":
        n,p=20000,11; X=rng.normal(size=(n,p)); a=(rng.random(n)<1/(1+np.exp(-X[:,0]))).astype(float)
        f=pd.DataFrame(X,columns=[f"W{i}" for i in range(p)]); f["A"]=a; f["Y"]=a+X[:,0]+rng.normal(size=n)
    else:
        f,_=make_multi_arm(n=20000,seed=1)
    for est in (("ate",),("att",),("atc",)):
        res=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),q_bounds=(-100.,100.),g_bounds=(0.05,0.95),estimands=est,random_state=0).fit(f,outcome="Y",treatment="A").single()
        captured={}
        orig=bb._smd_null_draws
        def spy(lay,draws,r): captured["lay"]=lay; return orig(lay,draws,r)
        bb._smd_null_draws=spy
        try:
            bm.covariate_balance(res, draws=500, random_state=0)
        except Exception as e:
            print(label, est, "ERR", e); bb._smd_null_draws=orig; continue
        bb._smd_null_draws=orig
        lay=captured["lay"]; T=bb._drawn_treatments(np.cumsum(lay.score,1),83,np.random.default_rng(1))
        t0=time.perf_counter(); s0=bb.smd(lay,T); t1=time.perf_counter(); s1=fast_smd(lay,T); t2=time.perf_counter()
        d=np.nanmax(np.abs(s0-s1)/np.maximum(1,np.abs(s0)))
        print(f"{label} {est} rows={lay.rows} K={lay.arms} old {t1-t0:.3f}s new {t2-t1:.3f}s max rel diff {d:.1e} nan-pattern equal {np.array_equal(np.isnan(s0),np.isnan(s1))}")
