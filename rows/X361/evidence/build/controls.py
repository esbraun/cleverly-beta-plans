import hashlib,dataclasses as dc,sys,warnings
from pathlib import Path
from collections.abc import Mapping
from routing2 import F,P,K,L,fitcase,DRTMLE,M,np,CausalData
from screen import fit
from grid import Means,Shares
from sklearn.linear_model import LogisticRegression
from cleverly.learners import SuperLearner
import pandas as pd
from scipy.special import expit
from unittest.mock import patch
from functools import wraps
def digest(o):
 h=hashlib.sha256()
 def visit(x):
    if isinstance(x,np.ndarray) and not x.dtype.hasobject:
        h.update(str((x.dtype,x.shape)).encode()); h.update(x.tobytes())
    elif dc.is_dataclass(x) and not isinstance(x,type):
        for f in dc.fields(x):
            if f.name not in ('arm_decision','flexible_estimated'): visit(f.name); visit(getattr(x,f.name))
    elif isinstance(x,Mapping):
        for k,v in x.items(): visit(k); visit(v)
    elif isinstance(x,(tuple,list,np.ndarray)):
        for v in x: visit(v)
    elif isinstance(x,(float,np.floating)): h.update(float(x).hex().encode())
    elif isinstance(x,(str,int,bool,np.integer,type(None))): h.update(repr(x).encode())
    else: h.update(type(x).__name__.encode())
 visit(o)
 return h.hexdigest()
def default(known,cf):
 s=DRTMLE(estimands=('ate',),random_state=0)
 def data(i):
    return CausalData.from_frame(pd.DataFrame(dict(A=i%2,Y=(i//2)%2,W=(i//4)%2,p0=.5,p1=.5)),outcome="Y",treatment="A",covariates=["W"],treatment_probabilities={0:"p0",1:"p1"} if known else None)
 d=data(np.arange(800))
 idx=np.empty(800,int)
 for _,test in s._folds(d,next(iter(s.crossfit_plan(d).seeds()))): idx[test]=np.arange(len(test))
 return DRTMLE(estimands=('ate',),random_state=0,cross_fit=cf).fit(data(idx)).single()
def trial():
 n=500
 r=np.random.default_rng([361777,0,n])
 V,W=r.normal(size=(2,n));r.normal(size=n)
 A=(r.random(n)<.5)*1.;Y=(r.random(n)<expit(.5*V+.5*W+.75*V*W+A*(.5+.5*V+.25*W)))*1.
 return fit(pd.DataFrame(dict(A=A,Y=Y,V=V,W=W)),'linear',False,**dict(zip(M.reduced('linear'),(Means(20),Shares(20),Means(20)))))
f,_=M.draw('two','binary',1000,np.random.default_rng([50100,1000]))
g=P.GROUPS['spline_qr']
jobs={'registered':lambda:F.fit_cleverly(P._draw((('spline_qr',0,0),))[0],g.scenario,g.fits[0][3]),
'known':lambda:K.fit_cleverly(K.law.sample(2000,361136),('Q','g')),
'cubic':lambda:L.fit(L.draw_law_l(4000,361136),'q_wrong_g_known'),
'trial':trial,'declared':lambda:fit(f,'s100',True),'estimated':lambda:fit(f,'s100',False)}
for k in ['qr','pooled','foldwise','repeats','cluster','projection','natural','bi_unused','cubic','estimated_cf']:
 for empty in (False,True):
    jobs[k+('_empty' if empty else '_guard')]=lambda k=k,empty=empty:fitcase(k,() if empty else ('Q','g'))
for cf in (True,False):
 for kn in (True,False): jobs[f'default-{cf}-{kn}']=lambda kn=kn,cf=cf:default(kn,cf)
orig=SuperLearner.fit
@wraps(orig)
def count(*a,**kw):
 global calls
 calls+=1
 return orig(*a,**kw)
for k,job in jobs.items():
 if len(sys.argv)>1 and k not in sys.argv: continue
 np.random.seed(361);calls=0
 with warnings.catch_warnings(record=True) as w,patch.object(SuperLearner,'fit',count):
    warnings.simplefilter('always')
    a=job()
 e=next(iter(a.estimates.values())) if 'ate' not in a.estimates else a.estimates['ate']
 x=a.extra['drtmle']
 print(k,calls,x.guard_in_force,e.psi,e.ci,e.support.label,e.support.row,digest((a.nuisance,a.fluctuations,a.estimates,x,[(m.category.__name__,str(m.message)) for m in w])),len(w),flush=True)
