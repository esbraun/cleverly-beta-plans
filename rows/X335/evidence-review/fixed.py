"""The plan's zero witness: one known rule and constant regressions, mechanism refitted for each pair."""
import numpy as np, regimen_copy as R, run_copy as C, package_prototype as P
from cleverly.learners.crossfit import Folds
L=R.L; R.set_law(**C.LAWS["null"]); x=L.draw(2000,335)
P.LTMLE(P.LearnedRegimen(),n_folds=5,random_state=1,outcome_learner=L.outcome_learner(),pseudo_learner=L.declared_node1(),treatment_learner=L.nuisance_learner(),censoring_learner=L.nuisance_learner()).fit(x,**L.COLUMNS)
data,plan,mech,rules,k,out=P.HOLD["fit"]; a=np.asarray(rules.folds.assignment); _,base,_=P.HOLD["learn"]
fixed=base.with_assignment(np.ones((2000,2))); y=P.LR.seed_carried(data,k["scaler"],horizon=2); q={1:np.full(2000,.5),2:np.full(2000,.5)}
def mfit(train): return P.fit_mechanism(data,[fixed],treatment_learner=L.nuisance_learner(),censoring_learner=L.nuisance_learner(),folds=Folds.single(2000),fit_rows=train)
own=np.zeros(2000)
for v in range(5): own[a==v]=P.curve(data,fixed,mfit(a!=v),k["g_bounds"],q,y)[a==v]
for form in ("mechanism refitted for the pair","fold's mechanism kept"):
    T=np.zeros((5,5))
    for v in range(5):
        for u in range(5):
            if u!=v:
                m=mfit((a!=v)&(a!=u)) if form[0]=="m" else mfit(a!=v)
                T[v,u]=(own-P.curve(data,fixed,m,k["g_bounds"],q,y))[a==v].sum()/2000
    print(form,"C =",np.sum(T*T.T),"sum of squares",np.sum(T*T))
