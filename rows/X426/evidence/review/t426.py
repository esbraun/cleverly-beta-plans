import sys,os; P="/home/user/plans-x399/rows/X426/independent-plan-review"; sys.path.insert(0,P)
import warnings; warnings.simplefilter("ignore")
import mar,pandas as pd
name,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=[]
VS=sys.argv[4].split(",")
lr=lambda: mar.LogisticRegression(C=1e6,max_iter=500)
for i in range(a,b):
    d,cov,(t1,t0,to),m=mar.draw(name,i)
    o=mar.c.ix if cov==["W"] else lr
    for V in VS:
        os.environ["VV"]="" if V=="off" else V; mar.H._mar_mode=(lambda: "off") if V=="off" else (lambda:"all")
        f=mar.c.TMLE(outcome_learner=o(),treatment_learner=lr(),missingness_learner=o(),cross_fit=False,simultaneous=False,random_state=i,estimands=("ey1","ey0","ate")).fit(d,delta="R",outcome="Y",treatment="A",covariates=cov).single()
        for k,t in (("ey1",t1),("ate",t1-t0)):
            e=f[k]; R.append([name,i,V,k,m,e.ci[0]<=t<=e.ci[1],e.ci[1]-e.ci[0]])
pd.DataFrame(R).to_csv(f"t426-{name}-{a}.csv",index=False)
