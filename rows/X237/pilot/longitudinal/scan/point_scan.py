"""Events per column of one replicate of each registered in-sample point primary."""
import os,sys
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import importlib, warnings, json, signal
import numpy as np
from cleverly._support import registered_rows
from tests.studies.evidence.registry import registered
import cleverly._design_width as D
rows=[r for r in registered_rows() if r.key.kind=="point" and "in_sample" in r.key.splitting]
named={}
for r in rows:
    for s in r.evidence: named.setdefault(s,[]).append(r.id)
studies=[s for s in registered() if s.slug in named]
i=int(sys.argv[1])
if i>=len(studies): print(len(studies)); sys.exit()
s=studies[i]; log={}
orig=D._read_width
def spy(est,data,row,*,learned):
    w=orig(est,data,row,learned=learned)
    y=np.asarray(data.outcome,float); m=np.asarray(data.observed,bool)&np.asarray(data.treatment_recorded,bool); wt=np.asarray(data.weights,float)
    m&=wt>0; y=y[m]; wt=wt[m]; by=bool(getattr(est,"outcome_by_arm",False))
    if y.size and set(np.unique(y))<={0.,1.}:
        ks=wt.sum()/(wt**2).sum(); groups=[np.ones(y.size,bool)]
        c,t=D._input_columns(data,by_arm=by); d=D.design_columns(est.outcome_learner,c,t,indicators=bool(data.has_arms)); col=d.total
        if by: groups=[np.asarray(data.treatment)[m]==a for a in data.arm_codes]
        E=min(min((wt*y*g).sum(),(wt*(1-y)*g).sum()) for g in groups)*ks
        q=[round(float(col/max(4*E,1e-9)),4),int(col),round(float(E),1),int(y.size),w.past]
        k=str(row)
        if k not in log or q[0]>log[k][0]: log[k]=q
    return w
D._read_width=spy
signal.alarm(300); warnings.simplefilter("ignore")
try: importlib.import_module(s.runner_module).draw_and_fit(replicates=1,n=s.n,n_jobs=1); err=""
except BaseException as e: err=f"{type(e).__name__}: {e}"[:150]
print(json.dumps(dict(slug=s.slug,n=s.n,ev=log,err=err)))
