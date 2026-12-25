from proto import *
# C under plan weights and right weights when clusters differ in size (stacked, weighted), and an empty stratum fold
out=[]
for s in range(40):
    d,g=law(1000,s); r=np.random.default_rng([6,s])
    d["w"]=np.where(r.random(1000)<.03,20.,1.)  # a few heavy rows
    res=fit(d,g,cv_evaluation=False,n_folds=5,seed=s,weights="w"); wt=d.w.to_numpy()/d.w.mean()
    T,m,nv=transfer(res,d,g,pairs(d,np.asarray(res.repeats[0].nuisance.folds.assignment),wt),wt=wt)
    out.append((C(T,nv/nv.sum()),C(T,m/m.sum()),m.std()/m.mean(),res.estimates[list(res.estimates)[0]].variance))
o=np.array(out); print("heavy rows, 5 folds: CV mass %.2f, clipped plan/right %.2f; SE change median and max in one sample"%(o[:,2].mean(),o[:,0].clip(0).sum()/o[:,1].clip(0).sum()), np.round(np.quantile(np.sqrt((o[:,3]+o[:,0].clip(0))/(o[:,3]+o[:,1].clip(0))),[0,.05,.5,.95,1]),3))
# strata of 6%: SE change, no weights
out=[]
for s in range(60):
    d,g=law(1000,s); r=np.random.default_rng([5,s]); d["S"]=(r.random(1000)<.06)*1.
    e=TMLE(learned_rule=LearnedRule(),outcome_learner=lr(),treatment_learner=lr(),n_folds=10,cv_evaluation=False,random_state=s,g_bounds=(.01,.99))
    res=e.fit(d,outcome="Y",treatment="A",covariates=["W1","W2","S"],strata=["S"],treatment_probabilities=np.column_stack([1-g,g])).single()
    T,m,nv=transfer(res,d,g,pairs(d,np.asarray(res.repeats[0].nuisance.folds.assignment),cols=("W1","W2","S")),rows=d.S.to_numpy()==1)
    v=[x.variance for n,x in res.estimates.items() if "S=1" in n][0]; out.append((C(T,nv/nv.sum()),C(T,m/m.sum()),v))
o=np.array(out); q=np.sqrt((o[:,2]+o[:,0].clip(0))/(o[:,2]+o[:,1].clip(0))); print("6%% stratum of 1,000 rows: clipped C plan/right %.2f; SE plan/right quantiles"%(o[:,0].clip(0).sum()/o[:,1].clip(0).sum()),np.round(np.quantile(q,[0,.05,.5,.95,1]),3),"mean variance ratio",round(((o[:,2]+o[:,0].clip(0)).mean()/(o[:,2]+o[:,1].clip(0)).mean()),3))
