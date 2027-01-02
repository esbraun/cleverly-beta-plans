import sys,os,warnings; warnings.simplefilter("ignore")
P="/home/user/plans-x399/rows"; sys.path[:0]=["/tmp/x399/r3",f"{P}/X426/independent-plan-review",f"{P}/X424/independent-plan-review",f"{P}/X399/independent-plan-review"]
import numpy as np,pandas as pd,mar
mine=len(sys.argv)>5
if mine:
    import targeted_par as T; T.MODE[0]="targ"
from cleverly.sensitivity.missingness import missingness_tilt
name,a,b,cf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=="1"
lr=lambda: mar.LogisticRegression(C=1e6,max_iter=500); R=[]
L={"small12":(.012,.5,.9,.02),"small20":(.02,.5,.6,.01)}
from scipy.special import expit,logit
for i in range(a,b):
    d,cov,_,m=mar.draw(name,i); o=mar.c.ix if cov==["W"] else lr
    f=mar.c.TMLE(outcome_learner=o(),treatment_learner=lr(),missingness_learner=o(),cross_fit=cf,n_folds=5,simultaneous=False,random_state=i,estimands=("par","paf")).fit(d,delta="R",outcome="Y",treatment="A",covariates=cov).single()
    F=missingness_tilt(f,[-1.,2.]).to_frame()
    for z in F.itertuples():
        tr=np.nan
        if name in L:
            p,g,q,r=L[name]; M=lambda q,r:r*q+(1-r)*expit(logit(q)+z.gamma)
            B=M(.05,.9); E=(1-p)*B+p*M(q,r); O=(1-g)*B+g*E; tr=O-B if z.estimand=="par" else 1-B/O
        R.append([name,cf,i,z.gamma,z.estimand,m,z.psi,z.ci_lower,z.ci_upper,tr])
pd.DataFrame(R,columns="law cf i g k m psi lo hi tr".split()).to_csv(f"p399-{name}-{int(cf)}-{'mine' if mine else 'lib'}.csv",index=False)
