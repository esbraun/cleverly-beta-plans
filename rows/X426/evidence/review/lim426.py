import sys; P="/home/user/plans-x399/rows/X426/independent-plan-review"; sys.path.insert(0,P)
import warnings; warnings.simplefilter("ignore")
import mar,numpy as np
name,a,b,cf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=="1"
lr=lambda: mar.LogisticRegression(C=1e6,max_iter=500)
bad={k:[0,0.,0] for k in mar.KINDS}
for i in range(a,b):
    d,cov,_,m=mar.draw(name,i); o=mar.c.ix if cov==["W"] else lr
    f=mar.c.TMLE(outcome_learner=o(),treatment_learner=lr(),missingness_learner=o(),cross_fit=cf,n_folds=5,simultaneous=False,random_state=i,estimands=("ey0","ey1","ey_obs","ate","rr","or")).fit(d,delta="R",outcome="Y",treatment="A",covariates=cov).single()
    for k in mar.KINDS:
        e=f.ratio("ey0","ey_obs",kind="rr") if k=="nat" else f[k]
        add,gap,ph,_=mar.added(f,k); want=max(0,add[4]); got=e._mar.gross if e._mar else 0.
        r=bad[k]; r[0]+=1
        if k in("ey0","ey1"): r[1]=max(r[1],want-got); r[2]+=got>want+1e-10   # mine has no logit move
        else: r[1]=max(r[1],abs(want-got)/(1+want)); r[2]+=want>0
print(name,cf,{k:(n,f"{x:.1e}",p) for k,(n,x,p) in bad.items()})
