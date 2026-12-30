"""Small in-memory trial on static two-visit fits. Run from the probe directory or by path."""
import inspect
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE, SDR
from cleverly.longitudinal import sequential as seq, sdr
from cleverly import msm as model

def sample(seed):
    rng = np.random.default_rng(seed)
    n = 600
    W, A = rng.integers(0,2,(2,n))
    wt = (rng.random(n) >= .2).astype(float)
    y = rng.random(n) < .2
    last = y | (rng.random(n) < np.where(A,.01,.20))
    return pd.DataFrame(dict(W=W,A=A,wt=wt,Y1=y.astype(float),Y2=last.astype(float)))

def design(label,horizon,frame):
    return np.column_stack((np.ones(len(frame)), np.full(len(frame),float(label=="a"))))

def fit(x, cls, msm=False, **kw):
    args = dict(n_folds=1, random_state=0, outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(), pseudo_learner=LinearRegression(),
                horizons=[2], simultaneous=False)
    if msm:
        args.update(msm=model.MSM(design=design,terms=("intercept","a"),design_kind="known"))
    args.update(kw)
    return cls({"a":1,"b":0},reference=None if msm else "b",**args).fit(
        x,outcome=["Y1","Y2"],treatment="A",baseline=["W"],weights="wt")

def patch():
    # Only the paths exercised here. Preserve the score mask passed to the solver.
    for mod in (seq,sdr,model_impl):
        mod.constant_target = masked
    for fn in (seq._fluctuate_node,seq._fluctuate_node_ruled,seq._fluctuate_node_bounded):
        src = inspect.getsource(fn).replace("[fitted_on] == constant",
                                            "[fitted_on & (current > 0)] == constant")
        exec("from __future__ import annotations\n"+src,vars(seq))

original = seq.constant_target
from cleverly.longitudinal import msm as model_impl

def masked(target,rows):
    assert len(rows)==len(current)
    return original(target, rows & (current > 0))

def run(x,cls,msm=False,**kw):
    global current
    current = seq.current = x.wt.to_numpy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = fit(x,cls,msm,**kw)
        return [(k,e.psi,e.inference,e.plugin_std_error,e.support.label)
                for k,e in r.estimates.items()]

if __name__ == "__main__":
    exec(Path(__file__).with_name("partial_node.py").read_text().split("for cls")[0])
    for phase in ("base","trial"):
        if phase=="trial":
            patch()
        for cls in (LTMLE,SDR):
            for x in (d,d[d.wt>0].reset_index(drop=True)):
                print(phase,cls.__name__,len(x),run(x,cls)[0],flush=True)
