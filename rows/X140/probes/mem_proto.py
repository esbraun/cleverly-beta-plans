"""Peak memory with the point parts of the X140 plan patched in: argv n p strategy parts(e.g. 123 or 0)."""
import sys,json,time,warnings,tracemalloc
import numpy as np
warnings.filterwarnings("ignore")
from dataclasses import replace
from prof_point_common import make,L0
from sklearn.linear_model import LogisticRegression
import cleverly.estimators.ctmle as M
from cleverly.data import CausalData
from cleverly.estimators import CTMLE
n,p,strat,parts=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
S=M._Selector
if "1" in parts:   # lasso: score, keep the pass's best, rebuild on yield
    def it(self,rows,train,tag):
        count,fl=self._indexed_fluctuator(rows,train,tag); cur=self.base.outcome; best=np.inf; start=0; acc=0; tries=[]
        def slim(c): return replace(c,submodel=None,targeted=None)
        def back(c,cur):
            s=self.submodel(c.propensity); return replace(c,submodel=s,targeted=self.apply(cur,s,c.epsilon))
        while start<count:
            tries=[]; top=None; ts=np.inf; choice=0
            for i in range(start,count):
                c=fl(i,cur,acc+1); r=c.risk if np.isfinite(c.risk) else np.inf
                if top is None or r<ts: top,ts,choice=c,r,i-start
                tries.append(slim(c))
            if ts>best: break
            best=ts
            for c in tries[:choice]: yield back(c,cur)
            yield top
            cur=top.targeted; start+=choice+1; acc+=1; tries=[]
        for c in tries: yield back(c,cur)
    S._indexed_candidates_iter=it
if "3" in parts:
    o=S._selection_base
    def sb(self,*a):
        k=CausalData.counterfactual_design; CausalData.counterfactual_design=CausalData.counterfactual_rows
        try: return o(self,*a)
        finally: CausalData.counterfactual_design=k
    S._selection_base=sb
    if hasattr(CausalData,"observed_rows"): pass
if "2" in parts:
    def cv(self,path):
        data=self.data; folds=self.est._selection_partition(data,self.seed); L=self._len; d=len(self.target_names)
        loss=np.zeros(L); s0=np.zeros(L); s1=np.zeros((L,d)); s2=np.zeros((L,d))
        for f,(train,test) in enumerate(folds):
            fs=self._fold_selector(train); self.fold_work.append(fs.work)
            for i,c in enumerate(fs.iter_path(train=train,tag=f"cv{f}")):
                loss[i]+=fs.loss(c.targeted,test); u=np.asarray(fs.influence(c.targeted,c.submodel,test),float).reshape(test.size,d)
                m=u.mean(0); q=((u-m)**2).sum(0); dl=m-s1[i]; t=s0[i]+test.size
                s2[i]+=q+dl**2*s0[i]*test.size/t; s1[i]+=dl*test.size/t; s0[i]=t
        pen=(s2/(s0-1)[:,None]).sum(1)+s0*(s1**2).sum(1)
        return loss+pen,folds
    S.cross_validate=cv
    ob=S.build_path
    def bp(self,train,tag):
        self._len=len(self.lambdas) if strat=="lasso" else p+1
        self._cv=cv(self,None); sel=int(np.argmin(self._cv[0])); out=[]; self._cvdone=True
        zero=np.zeros((0,2))
        for i,c in enumerate(self.iter_path(None,"full")):
            keep=i==sel
            if keep or strat=="lasso": out.append(c if keep else replace(c,submodel=None,targeted=None))
            else: out.append(replace(c,submodel=None,targeted=None,propensity=None,recipe=None))
            if strat!="lasso":
                for k in [k for k in self._cache if len(k[1])<len(c.covariates)]: self._cache.pop(k)
        return out
    S.build_path=bp
    S.cross_validate=lambda self,path:self._cv
    def fs(self,path,selected):
        if selected>=len(path)-1: return None
        pr,cv_,lb=self._indexed; st=path[selected]; best=None
        for i in range(selected+1,len(path)):
            c=self._fluctuate(cv_[i],pr[i],st.targeted,self.all_rows,st.n_steps+1,lb[i])
            if best is None or c.loss<best[1].loss: best=(i,c)
        return best
    S.final_step=fs
data=make(n,p); kw=dict(ordering=[f"w{i}" for i in range(p)]) if strat=="ordered" else {}
if strat=="lasso": kw=dict(lambdas=np.geomspace(0.1,0.001,int(sys.argv[5])))
e=CTMLE(strategy=strat,outcome_learner=LogisticRegression(),treatment_learner=L0(),random_state=0,estimands=["ate"],**kw)
tracemalloc.start(); b=tracemalloc.get_traced_memory()[0]; t=time.time(); r=e.fit(data); pk=tracemalloc.get_traced_memory()[1]-b
c=(getattr(r,"extra",None) or {}).get("ctmle"); fr=r.to_frame()
print(json.dumps(dict(n=n,p=p,strat=strat,parts=parts,wall=round(time.time()-t,1),nvec=round(pk/(8*n),1),est=repr(float(fr.select_dtypes("number").iloc[0,0])),sel=None if c is None else c.selected)),flush=True)
