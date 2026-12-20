"""Two published sensitivity examples. Fixed inputs and arithmetic checks only."""
import sys
import subprocess
import tempfile
import traceback
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

from cleverly.estimators import TMLE
from cleverly.sensitivity import marginal_sensitivity_bounds, omitted_variable_bounds, sensitivity_elements

SEED = 61907
def fit(f, cols, seed, binary):
    args = dict(random_state=seed, n_jobs=1, min_samples_leaf=10, n_estimators=200, max_features=.5)
    outcome = RandomForestClassifier if binary else RandomForestRegressor
    return TMLE(outcome_learner=outcome(**args), treatment_learner=RandomForestClassifier(**args),
                n_folds=5, cross_fit=True, simultaneous=False, estimands=["ate"],
                random_state=seed).fit(f, treatment="a", outcome="y", covariates=cols).single()


def msm():
    # Dorn, Guo & Kallus 7.1. Both positive signs are INSIDE exp in the printed denominator.
    rng = np.random.default_rng(SEED)
    x = rng.uniform(-1, 1, (1000, 5))
    u, v, w = x[:, :3].T
    e = expit(-u - .5*(v > 0) - .5*v*w)
    p = expit(-.5*u - v - .25*v*w)
    a, y = rng.binomial(1, e), rng.binomial(1, p)
    cols = ["x1","x2","x3","x4","x5"]
    f = pd.DataFrame(x, columns=cols).assign(a=a, y=y)
    model = fit(f, cols, SEED, True)
    nu = model.repeats[0].nuisance
    g = nu.propensity.bounded(model.config.g_bounds)
    gammas = [1.,1.25,1.5,2.,2.1,2.5,3.]
    values = marginal_sensitivity_bounds(model, gamma=gammas, estimand="ate")
    print("DVDS seed n arms mean outcome", SEED, len(f), np.bincount(a), y.mean())
    def upper(i, lam, negate):
        z = (a == i)
        prob = g[:, list(nu.propensity.arms).index(i)]
        q = np.asarray(nu.outcome.arms[float(i)])
        # Maximizing q under dP*/dP in [1/L,L] gives a two-piece linear envelope.
        b = 1-q if negate else q
        out = 1-y if negate else y
        slopes = np.where(b > 1/(1+lam),1/lam,lam)
        m = np.minimum(lam*b, 1-(1-b)/lam)
        val = np.mean(z*out + (~z)*m + z*(1-prob)/prob*slopes*(out-b))
        return 1-val if negate else val
    for row in values.rows:
        t = row.gamma
        lo, hi = [upper(1, t, neg)-upper(0, t, not neg) for neg in (True, False)]
        mutant = upper(1,t,True) - upper(0,t,True)
        print("DVDS", t, "observed",row.lower,row.upper,"independent",lo,hi,
              "max_gap",max(abs(lo-row.lower),abs(hi-row.upper)),
              "same_side_mutant",mutant,"contains_zero",row.lower<=0<=row.upper)


def pension():
    # Public authors' data. Keep rows transient and separate the file reader from the locked estimator.
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)/"pension.rda"
        url = "https://raw.githubusercontent.com/carloscinelli/dml.sensemakr/3738a3a1fe4d75fff00f1ed57e4a8e8b104b621b/data/pension.rda"
        subprocess.run(["curl","-fsS","--max-time","50",url,"-o",str(src)],check=True)
        sha=subprocess.check_output(["git","hash-object",str(src)],text=True).strip()
        assert sha=="560067b247eab8000b3e4f895cc575a047eecafa"
        print("public data blob",sha)
        cmd=("import pyreadr,sys; print('reader',pyreadr.__version__); "
             "pyreadr.read_r(sys.argv[1])['pension'].to_csv(sys.argv[2],index=False)")
        dst=Path(tmp)/"pension.csv"
        subprocess.run(["uv","run","--quiet","--no-project","--python","3.13","--with","pyreadr","--with","pandas",
                        "python","-c",cmd,str(src),str(dst)],cwd=tmp,check=True,timeout=180)
        f=pd.read_csv(dst).rename(columns={"net_tfa":"y","e401":"a"})
    cols = "age inc educ fsize marr twoearn pira hown".split()
    assert not f[cols+["a","y"]].isna().any().any() and set(f.a)=={0,1}
    print("401k n and exposed count",len(f),f.a.sum())
    rows=[]
    for i in range(5):
        model = fit(f, cols, SEED + i, False)
        el = sensitivity_elements(model, "ate", nu2_estimator="doubly_robust")
        for cy,cd in [(0.,.03),(.04,0.),(.04,.03),(.08,.03)]:
            s = omitted_variable_bounds(model, "ate", cf_y=cy, cf_d=cd, nu2_estimator="doubly_robust")
            ref=np.sqrt(el.sigma2*el.nu2*cy*cd/(1-cd))
            print("401k",i,cy,cd,"estimate",s.psi,"bounds",s.lower,s.upper,"radius",s.bias,
                  "independent",ref,"denominator_mutant",ref*np.sqrt(1-cd))
            if cy==.04 and cd==.03:
                rows.append([s.psi,s.bias,s.lower,s.upper,s.ci_lower,s.ci_upper])
    print("401k median psi radius lo hi limits",np.median(rows,axis=0).tolist(),
          "published NPM",[7949,4516,3452,12460,1383,14630])


if __name__=="__main__":
    try:
        {"dvds":msm,"pension":pension}[sys.argv[1]]()
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
