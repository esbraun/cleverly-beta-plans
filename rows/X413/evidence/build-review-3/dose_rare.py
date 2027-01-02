"""Dose windows with a rare yes/no outcome: does the interval cover, and which reading would fire? python dose_rare.py DRAWS"""
import os,sys,warnings; os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
import numpy as np,pandas as pd
from multiprocessing import Pool
from dataclasses import replace
from scipy.special import expit
from sklearn.linear_model import LogisticRegression as LR
from cleverly.estimators.dose_response import DoseResponse,DoseResponseTMLE
from cleverly.inference._readings import design
def m(a,w,c): return expit(c+.3*w+.1*a)
def truth(a0,c):
    x,g=np.polynomial.hermite_e.hermegauss(40); g=g/g.sum(); u,v=np.polynomial.legendre.leggauss(40)
    return float(sum(vi*.75*(1-ui*ui)*(g@m(a0+ui,x,c)) for ui,vi in zip(u,v)))
def one(z):
    n,c,i=z; r=np.random.default_rng([413,77,n,int(-10*c),i]); w=r.normal(size=n); a=r.normal(2.5+.4*w,1.2); y=r.binomial(1,m(a,w,c))
    try: R=DoseResponseTMLE(DoseResponse(doses=(2.,2.5,3.5),bandwidths=(1.,),support=(.5,4.5)),outcome_learner=LR(max_iter=1000),treatment_learner=LR(max_iter=1000),random_state=0,n_folds=5).fit(pd.DataFrame(dict(Y=y,A=a,W=w)),outcome="Y",treatment="A",covariates=["W"])
    except Exception as e: return [(n,c,type(e).__name__,None,None,None,None)]
    out=[]
    for a0,(k,e) in zip((2.,2.5,3.5),R.estimates.items()):
        t=truth(a0,c); tail=[q.count for q in design(replace(e,cautions=()),None,False).cautions if q.code=="heavy_tail"]
        out.append((n,c,a0,bool(e.ci[0]<=t<=e.ci[1]) if e.supplies_inference else None,bool(tail),",".join(sorted({q.code for q in e.cautions})),y[abs(a-a0)<1].sum()))
    return out
if __name__=="__main__":
    k=int(sys.argv[1])
    with Pool(4) as p: d=pd.DataFrame([x for y in p.imap_unordered(one,[(n,c,i) for n,c in((1000,-4.6),(1000,-5.3),(3000,-5.3),(600,-3.5)) for i in range(k)],chunksize=4) for x in y],columns="n c dose cover heavy codes events".split())
    for z,g in d.groupby(["n","c","dose"]):
        s=g[g["cover"].notna()]
        if not len(s): print(z,len(g)); continue
        cv=lambda q:"%.3f of %d"%(q["cover"].astype(float).mean(),len(q)) if len(q) else "-"
        print(z,"events in window",g.events.median(),"shown",len(s),"cover",cv(s),"| heavy reading fires",cv(s[s.heavy==True]) ,"| silent without it",cv(s[s.codes==""]),"| silent with it",cv(s[(s.codes=="")&(s.heavy==False)]))
