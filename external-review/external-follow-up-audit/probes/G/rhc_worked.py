"""Fixed RHC comparison, public authors' data. No row-level output."""
import io
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from cleverly.sensitivity.marginal import _binary_side

REV = "26cbbf6e90dcd0648c837c0d58568375291dd522"
BASE = f"https://raw.githubusercontent.com/CausalML/DoublyValidDoublySharpSensitivity/{REV}/Real_data/"
TABS = "Results/Tabs/"


def emit(event, **fields):
    print(json.dumps(dict(event=event, **fields), allow_nan=False), flush=True)


def data(path, sha):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)/"data.csv"
        subprocess.run(["curl","-fsS","--max-time","60",BASE+path,"-o",str(tmp)],check=True)
        assert subprocess.check_output(["git","hash-object",str(tmp)],text=True).strip()==sha
        raw = tmp.read_bytes()
    emit("blob", path=path, sha=sha)
    return pd.read_csv(io.BytesIO(raw))


def combine(table, label, mask, obs):
    sub = table.loc[table.Outcome==label,["boost","svm","forest","lin"]].to_numpy(float)
    assert sub.shape==(5735,4) and np.all((sub>=0)&(sub<=1))
    x = np.column_stack([sub,np.zeros(len(obs)),np.ones(len(obs))])
    y = obs[mask]
    train = x[mask]

    def loss(w):
        if w.sum()==0:
            return np.inf
        z = train @ (w/w.sum())
        q = np.where(y==1,z,1-z)
        if q.min()<=0:
            return np.inf
        return -np.log(q).sum()

    # Reproduce optim's box-constrained finite differences including at zero.
    def deriv(w):
        right = w+np.eye(len(w))*.001
        left = np.maximum(0,w-np.eye(len(w))*.001)
        return np.array([(loss(hi)-loss(lo))/(hi[i]-lo[i]) for i,(hi,lo) in enumerate(zip(right,left))])

    sol = minimize(loss,np.full(6,1/6),method="L-BFGS-B",jac=deriv,bounds=[(0,None)]*6,
                   options=dict(maxcor=5,ftol=1e7*np.finfo(float).eps,gtol=0,maxiter=100))
    w = sol.x/sol.x.sum()
    emit("stack",outcome=label,success=bool(sol.success),status=int(sol.status),iterations=int(sol.nit),
         loss=float(sol.fun),weights=w.tolist())
    return x @ w


def main():
    df = data("rhc.csv","89371c6d38c5986872469fa2cce8d5122f4d8f3c")
    pred = data(TABS+"RHCExploration_predictions.csv","633712f92067b72e0223df9854febbd607da7360")
    target = data(TABS+"sensitivity_results_binary.csv","63b0f9f0ae6bb3ae1b1ff5704f76628269014aa6")
    assert len(df)==5735 and set(df.rhc)==set(df.survival)=={0,1}
    z = df.rhc.to_numpy(float)
    assert z.sum()==2184
    y = 1-df.survival.to_numpy(float)
    e = combine(pred,"Z",z>=0,z)
    mu = [combine(pred,"Y"+str(a),z==a,y) for a in (0,1)]
    assert np.all((e>0)&(e<1))
    ref = target.loc[target.Method=="DVDS"].sort_values("Lambda")
    printcols = ["lower","upper","lower.CI","upper.CI"]
    assert len(ref)>500 and ref.Lambda.min()==1 and ref.Lambda.max()==3
    rows = []
    for gamma in ref.Lambda:
        def side(a,high):
            return _binary_side(y,(z==a).astype(float),e if a else 1-e,mu[a],gamma,high)
        a,b,c,d = side(1,False),side(0,True),side(1,True),side(0,False)
        lo,hi = a.summand-b.summand,c.summand-d.summand
        scale = 1.959963984540054/np.sqrt(len(y))
        v = [lo.mean(),hi.mean(),lo.mean()-scale*lo.std(ddof=1),hi.mean()+scale*hi.std(ddof=1)]
        rows.append(v)
        if round(gamma,6) in (1,1.1,1.23,1.5,2,3):
            emit("bounds",gamma=float(gamma),calculated=v,reference=ref.loc[ref.Lambda==gamma,printcols].iloc[0].tolist(),
                 same_side_upper=c.value-b.value)
    computed = np.array(rows)
    published = ref[printcols].to_numpy(float)
    for kind,m in [("computed",computed),("reference",published)]:
        def cross(i):
            hit = np.where(m[:,i]>=0)[0]
            return float(ref.Lambda.iloc[hit[0]]) if len(hit) else None
        emit("diagnostic",table=kind,first_positive_upper=cross(1),first_positive_limit=cross(3),
             lower_increases=int((np.diff(m[:,0])>1e-10).sum()),upper_decreases=int((np.diff(m[:,1]) < -1e-10).sum()))
    err = abs(computed-published)
    emit("complete",n=len(y),grid=len(rows),max_gaps=err.max(axis=0).tolist(),gaps_over_1bp=(err>1e-4).sum(axis=0).tolist())


if __name__=="__main__":
    main()
