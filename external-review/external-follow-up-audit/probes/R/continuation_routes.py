"""Small deterministic regression probes. Run with the pinned editable environment and -B."""
import os
import subprocess
import sys
import warnings
from pathlib import Path
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS",
            "LOKY_MAX_CPU_COUNT", "PYTHONDONTWRITEBYTECODE"):
    os.environ[key] = "1"
import psutil
src = Path(sys.argv[1]).resolve()
assert subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip() == "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
assert psutil.virtual_memory().available > 3 * 2**30
sys.path.insert(0, str(src))
sys.path.insert(0, str(src / "src"))
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly as cv
assert src in Path(cv.__file__).resolve().parents
np.random.seed(19)

def check(name, expected, f, *args):
    assert psutil.virtual_memory().available > 2600 * 2**20
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            actual = f(*args)
        except Exception as exc:
            actual = type(exc).__name__ + " " + str(exc).replace("\n", " ")[:360]
    print(name, *args, "| expect", expected, "| observed", actual,
          "| warnings", sorted(set(w.category.__name__ for w in ws)), flush=True)

from cleverly.datasets import make_binary_outcome
from cleverly.longitudinal import LTMLE
from cleverly.interventions import RiskRatioTilt

def keep(route, cross):
    df, _ = make_binary_outcome(n=1600, seed=3)
    kwargs = {}
    if route.startswith("phase"):
        df["pi"] = np.where(df.Y == 1, .8, .3)
        df["C"] = (np.random.default_rng(3).random(len(df)) < df.pi).astype(float)
        df.loc[df.C == 0, "W3"] = np.nan
        design = dict(phase_two="C", phase_one=("W1","W2","Y","A"))
        kwargs["phase_one_learner"] = Lin()
        if route == "phase":
            design["sampling_probability"] = "pi"
        else:
            kwargs["sampling_learner"] = Log()
    elif route == "cc":
        design = dict(case_control=cv.CaseControl(prevalence=.3))
    else:
        k = int(route)
        df["psu"] = np.arange(len(df)) % k
        df["w"] = np.random.default_rng(4).uniform(.5, 2., len(df))
        cols = [f"rep{i}" for i in range(k)]
        for i, col in enumerate(cols):
            df[col] = df.w * np.where(df.psu == i, 0., k/(k-1))
        design = dict(cluster="psu", weights="w", replicates=cv.ReplicateDesign(columns=tuple(cols), type="JK1"))
        kwargs["replicate_variance"] = "refit"
    study = cv.CausalStudy(df, design=cv.PointTreatment(outcome="Y", treatment="A",
                           adjustment=("W1","W2","W3"), **design))
    pair = []
    for flag in (False, True):
        r = study.estimate(cv.ATE(), outcome_learner=Log(), treatment_learner=Log(),
                           cross_fit=cross, random_state=2, n_jobs=1, keep_learners=flag, **kwargs)
        a = r["ate"]
        pair.append((float(a.psi), float(a.std_error), a.support.label))
        assert (r.fitted_learners is not None) == flag
    return pair[0], pair[1] == pair[0], np.isfinite(pair[1][1]).item()

def benchmark(binary, weighted):
    rng = np.random.default_rng(11)
    w, z = rng.normal(size=(2, 1200))
    s = rng.binomial(1,.4,len(w))
    a = rng.binomial(1,1/(1+np.exp(-.6*w+.4*s)))
    y = a*(1+.5*s)+w+.5*z+s+rng.normal(size=len(w))
    df = pd.DataFrame(dict(W1=w, W2=z, S=s, A=a, Y=(y>1).astype(int) if binary else y,
                           wt=1+.4*(z>0)))
    def fit(cols):
        design = cv.PointTreatment(outcome="Y", treatment="A", adjustment=cols, strata=("S",),
                                   **({"weights":"wt"} if weighted else {}))
        return cv.CausalStudy(df, design=design).estimate(cv.ATE(), outcome_learner=Log() if binary else Lin(),
                    treatment_learner=Log(), cross_fit=False, random_state=0, n_jobs=1)
    long, short = fit(("W1","W2","S")), fit(("W2","S"))
    k = "ate[S=1]"
    b = long.sensitivity.benchmark(estimand=k, covariates=("W1",), random_state=0)
    e = short.sensitivity.elements(estimand=k)
    return (b.estimand, np.allclose([b.psi_short,b.nu2_short,b.sigma2_short],
            [short[k].psi,e.nu2,e.sigma2],rtol=1e-11,atol=1e-12),
            round(float(b.psi_short-short["ate"].psi),7))

def risk(d):
    rng = np.random.default_rng(33)
    w,l,h = rng.normal(size=(3,1000))
    a,b,y = [rng.binomial(1,1/(1+np.exp(-x))) for x in (.2*w,.1*l,.1*h)]
    frame = pd.DataFrame(dict(W=w,L0=l,L1=h,A0=a,A1=b,Y=y))
    fit = LTMLE({"natural":RiskRatioTilt(1.),"rr":RiskRatioTilt(d)}, n_folds=1,
          treatment_learner=Log(),outcome_learner=Log(),pseudo_learner=Lin(),random_state=2,n_jobs=1)
    r = fit.fit(frame,outcome="Y",treatment=["A0","A1"],baseline=["W"],time_varying=[["L0"],["L1"]])
    s = r.estimates["ey_regimen[rr]"].support
    return s.label, s.row, str(s.reason)[:155]

for d in (.25, .249, .5, 1.001, 2.):
    check("X157-F10","G10.rr_tilt" if .25 <= d <= 1 else "experimental",risk,d)
for b,w in [(False,False),(True,False),(False,True)]:
    check("X175-F1","ate[S=1], matches independent short fit, gap vs marginal !=0",benchmark,b,w)
for route,cross in [("phase",False),("phase",True),("phase_est",True),("cc",True),("cc",False),
                    ("32",False),("16",False)]:
    check("X151-F11","off (psi, SE, support), on equal=True, finite=True, store toggles",keep,route,cross)
