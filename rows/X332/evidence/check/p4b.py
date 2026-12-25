from proto import *
import sys
out=[]
for s in range(40):
    d,g=law(1000,s); r=np.random.default_rng([5,s]); d["w"]=np.exp(r.normal(0,1.0,1000)); d["S"]=(r.random(1000)<.06)*1.
    for tag,kw,wt in (("weights, all rows",dict(weights="w"),d.w.to_numpy()/d.w.mean()),("no weights, 6% stratum",{},None)):
        res=fit(d,g,cv_evaluation=False,n_folds=10,seed=s,**kw); pr=pairs(d,np.asarray(res.repeats[0].nuisance.folds.assignment),wt)
        T,m,nv=transfer(res,d,g,pr,rows=None if wt is not None else d.S.to_numpy()==1,wt=wt)
        out.append((tag,s,C(T,nv/nv.sum()),C(T,m/m.sum()),np.std(m)/np.mean(m)))
o=pd.DataFrame(out,columns="case seed plan right cv".split())
for t,x in o.groupby("case"):
    q=(x.plan/x.right).where(x.right.abs()>1e-9)
    print(t,"CV of fold mass %.2f"%x.cv.mean(),"sum plan/right %.2f"%(x.plan.sum()/x.right.sum()),"clipped %.2f"%(x.plan.clip(lower=0).sum()/x.right.clip(lower=0).sum()),"ratio quantiles",q.quantile([.05,.25,.5,.75,.95]).round(2).tolist(),"sign differs",np.mean(np.sign(x.plan)!=np.sign(x.right)))
# stratum: check the stacked stratum is weighted by the stratum's own fold mass
d["S"]=(np.random.default_rng(1).random(1000)<.06)*1.
e=TMLE(learned_rule=LearnedRule(),outcome_learner=lr(),treatment_learner=lr(),n_folds=5,cv_evaluation=False,random_state=0)
res=e.fit(d,outcome="Y",treatment="A",covariates=["W1","W2","S"],strata=["S"],treatment_probabilities=np.column_stack([1-g,g])).single(); show(res)
at=np.asarray(res.repeats[0].nuisance.folds.assignment); S=d.S.to_numpy()==1
fl=res.repeats[0].fluctuations; k=list(fl)[0]; tq=fl[k].targeted; dv=np.asarray(res.repeats[0].nuisance.regimes.values)[:,1,0]
L=sorted(tq.arms); q=np.where(dv==1,tq.arms[L[1]],tq.arms[L[0]])
fm=np.array([q[S&(at==v)].mean() for v in range(5)]); ns=np.array([(S&(at==v)).sum() for v in range(5)])
print("stratum fold counts",ns,"by own mass %.6f"%(fm@ns/ns.sum()),"by n_v/n %.6f"%fm.mean())
