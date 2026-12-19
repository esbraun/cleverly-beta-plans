"""One seeded panel, no Monte Carlo inference. Run with python -B absorbing_b4.py [1500|50000]."""
import os
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import sys
import warnings
import ctypes
from pathlib import Path
from tempfile import TemporaryDirectory
if sys.platform == "win32":
    mem = (ctypes.c_ulonglong*8)(64)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(mem)
    print("Free GiB", round(mem[2]/2**30, 2))
    assert mem[2] > 4*2**30
import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.longitudinal import DynamicRegimen
from cleverly.msm import MSM
from sklearn.linear_model import LogisticRegression, LinearRegression
import matplotlib
matplotlib.use("Agg")
from cleverly import plotting
import matplotlib.pyplot as plt


def check(label, fn):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            result = fn()
            print(label, str(result)[:1300], flush=True)
            return result
        except Exception as err:
            print(label, type(err).__name__, str(err)[:600], flush=True)
        finally:
            if ws:
                print("warnings", len(ws), sorted(set(str(w.message)[:150] for w in ws))[:4])


def risk_line(plan, time, covariates):
    return np.tile([1., float(plan=="always")], (len(covariates), 1))


def rule(i):
    return lambda h: h[f"l{i}"].astype(float).fillna(0).astype(int)


def panel(n):
    rng = np.random.default_rng(419)
    x = rng.binomial(1, .5, n)
    control = rng.normal(size=n)
    u = rng.normal(size=n)
    frame = pd.DataFrame(dict(x=x), index=rng.permutation(n)+17)
    live = np.ones(n, bool)
    dead = np.zeros(n, bool)
    prev = np.zeros(n)
    for i in range(1,7):
        l = rng.binomial(1, .25+.25*x+.2*prev)
        a = rng.binomial(1, 1/(1+np.exp(.4-.8*l-(1.8*u if i==6 else 0))))
        c = rng.binomial(1, .97-.02*l)
        y = rng.binomial(1, .065+.05*l-.04*a)
        for name, z in zip("lac", (l,a,c)):
            frame[f"{name}{i}"] = np.where(live,z,np.nan)
        if i == 6:
            last = live.copy()
        dead |= live & (c==1) & (y==1)
        frame[f"y{i}"] = np.where(dead,1,np.where(live & (c==1),0,np.nan))
        live &= (c==1) & ~dead
        prev = a
    print("people, died, lost, reached A6", n, dead.sum(), (~live & ~dead).sum(), last.sum())
    return frame, control, u, last


def risk(plan):
    mass = {(x,0):.5 for x in (0,1)}
    for i in range(6):
        out = {}
        for (x,prev),p in mass.items():
            q = .25+.25*x+.2*prev
            for l,w in enumerate((1-q,q)):
                a = {"always":1,"never":0,"dynamic":l}[plan]
                out[x,a] = out.get((x,a),0.) + p*w*(1-.065-.05*l+.04*a)
        mass = out
    return 1-sum(mass.values())


def ref(fit, key, test, **opts):
    args = dict(estimand=key, tests=(test,), n_replicates=2, random_state=41, **opts)
    check("plan "+test, lambda: fit.diagnostics.planned_refits(**args))
    def run():
        report = fit.diagnostics.refute(**args)
        return [(t.name, t.passed, t.values, t.detail) for t in report.tests]
    check(key+" "+test+" expect descriptive or named refusal",run)


def main(n):
    f, control, planted, last = panel(n)
    untouched = f.copy(deep=True)
    cols = lambda name: tuple(f"{name}{i}" for i in range(1,7))
    d = cl.LongitudinalTreatment(outcome=cols("y"), baseline=("x",), treatment=cols("a"),
        censoring=cols("c"), time_varying=tuple((k,) for k in cols("l")))
    study = cl.CausalStudy(f,design=d)
    regimes = dict(never=0,always=1,dynamic=DynamicRegimen("dynamic",tuple(rule(i) for i in range(1,7)),rule_kind="known"))
    target = cl.RegimeContrast(regimes,reference="never", horizons=(6,))
    expected = {k:risk(k)-risk("never") for k in ("always","dynamic")}
    print("True risk differences vs never",expected)
    lr = LogisticRegression(max_iter=500)
    opts = dict(outcome_learner=lr, pseudo_learner=LinearRegression(), treatment_learner=lr,
                censoring_learner=lr,n_folds=2,n_jobs=1,random_state=419)
    check("1 KiB expect refusal",lambda: study.estimate(target,max_memory_bytes=1024,**opts))
    ka,kd = [f"ate_regimen[{k} vs never @ t=6]" for k in ("always","dynamic")]
    for method in ("tmle","sdr"):
        fit = check(method, lambda: study.identify(target).estimate(method=method,**opts))
        if fit is None:
            continue
        check("table",lambda: fit.to_frame().to_string(index=False))
        check("summary",fit.summary)
        check("support",fit.diagnostics.support)
        check("assess",lambda: fit.assess().summary())
        check("sensitivity",lambda: fit.sensitivity.evalue().summary())
        check("plot",lambda: plotting.notes(plotting.curve(fit)))
        plt.close("all")
        def roundtrip():
            with TemporaryDirectory() as td:
                path = Path(td)/"r.joblib"
                fit.save(path)
                replay = cl.load(path)
                return fit.to_frame().equals(replay.to_frame()),str(fit.summary())==str(replay.summary())
        check("restore expect True True",roundtrip)
        ref(fit,kd,"placebo")
        if method=="tmle":
            for label,values in [("independent",control),("planted shared cause",planted),("history copy must refuse",f.l6.to_numpy())]:
                print(label, "expected risk set",last.sum())
                ref(fit,ka,"future_treatment",future_treatment_node=5,future_treatment_control=np.where(last,values,np.nan))
            for test in ("subset","random_common_cause","placebo"):
                ref(fit,ka,test)
            ref(fit,ka,"placebo",placebo_mode="permute")
    line = MSM(design=risk_line,terms=("intercept","always"),design_kind="known")
    msm = cl.MSMProjection(line,regimens={"never":0,"always":1},horizons=(6,))
    fit = check("MSM expect always slope same target as static",lambda: study.estimate(msm,**opts))
    if fit is not None:
        check("coefficients",lambda: fit.coefficients().to_string(index=False))
        ref(fit,"msm_regimen[always]","placebo")
    print("unchanged expect True",f.equals(untouched))


if __name__=="__main__":
    main(int(sys.argv[1]) if len(sys.argv)>1 else 1500)
