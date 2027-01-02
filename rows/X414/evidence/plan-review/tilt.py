"""Ordinary fits with missing outcomes, and plain bounds: readings with 'supported' against 'no caution'. python tilt.py"""
import os,sys,warnings,json,collections as C
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from unittest.mock import patch
from multiprocessing import Pool
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators import TMLE
from cleverly.sensitivity import missingness as M, omitted_variable as O
from cleverly.validation import _interpretation as I
ex=lambda z:1/(1+np.exp(-z))
S=[(n,b,y0,cf,miss,w,s) for n in(1200,3000,6000) for b in(.3,1.,2.) for y0 in(0.,-2.5) for cf in(False,True) for miss in(False,True) for w in(False,True) for s in(0,1)]
def one(z):
    n,b,y0,cf,miss,w,s=z; r=np.random.default_rng([8,n,int(10*b),int(-10*y0),cf,miss,w,s]); x=r.normal(size=(n,2)); a=r.binomial(1,ex(b*x[:,0])); y=r.binomial(1,ex(y0+.5*x[:,0]+.5*a)).astype(float)
    if miss: y[r.random(n)>ex(1.5+.5*x[:,1])]=np.nan
    D=pd.DataFrame(x,columns=["U","V"]).assign(A=a,Y=y,w=r.uniform(.5,1.5,n)); kw=dict(outcome_learner=LR(),treatment_learner=LR(),random_state=1,simultaneous=False,cross_fit=cf)
    if miss: D["R"]=D.Y.notna().astype(int); kw["missingness_learner"]=LR()
    try: R=TMLE(estimands=("ate","ey1","rr","att"),**kw).fit(D,outcome="Y",treatment="A",covariates=["U","V"],**({"weights":"w"} if w else {}),**({"delta":"R"} if miss else {})).single()
    except Exception as e: return [("error",str(e)[:60])]
    out=[]; T=M._tilt_targets(R) if miss else {}
    for k,e in R.estimates.items():
        ok=not e.cautions
        if k in T:
            ev=M._tilt_evidence(R,T[k],directed=False); now=ev.reading(.26,.95).licensed
            with patch.object(I,"_reads_supported",lambda s:True): top=ev.reading(.26,.95).licensed
            out.append(("tilt",top,now,top and ok,e.support.label,tuple(c.code for c in e.cautions),z if top and now!=ok else None))
        old=I.read_limits; seen=[]
        def spy(*p,**q):
            v=old(*p,**q); u=old(*p,**{**q,"supported":True}); seen.append((u.licensed,v.licensed)); return v
        if not miss:
            with patch.object(I,"read_limits",spy): O._limit_reading(R,k,(),"riesz",.05,.95)
            u,v=seen[0]; out.append(("bound",u,v,u and ok,e.support.label,tuple(c.code for c in e.cautions),z if u and v!=ok else None))
    return out
if __name__=="__main__":
    with Pool(4) as p: o=[x for y in p.map(one,S) for x in y]
    print("errors",C.Counter(x for x in o if x[0]=="error").most_common(3))
    for k in("tilt","bound"):
        q=[x for x in o if x[0]==k]; print(k,"readings",len(q),"row covers",sum(x[1] for x in q),"licensed now",sum(x[2] for x in q),"caution rule",sum(x[3] for x in q)); print("  moves",C.Counter((x[2],x[3],x[4],x[5]) for x in q if x[1] and x[2]!=x[3]))
