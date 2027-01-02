import sys,warnings; warnings.simplefilter("ignore")
P="/home/user/plans-x399/rows"; sys.path[:0]=[f"{P}/X428/independent-plan-review"]
import numpy as np,pandas as pd,clus,mar
nm,a,b,cf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]=="1"; R=[]; gap={"par":[0,0],"paf":[0,0]}
for i in range(a,b):
    d,cov,t0,o=clus.draw(nm,i); mk=clus.c.ix if cov==["W"] else clus.LR
    f=clus.c.TMLE(outcome_learner=mk(),treatment_learner=clus.LR(),missingness_learner=mk(),cross_fit=cf,n_folds=5,simultaneous=False,random_state=i,estimands=("ey0","ey_obs","par","paf")).fit(d,outcome="Y",treatment="A",delta="R",covariates=cov,id="Z").single()
    m=int(d.R[(d.A==int(nm!="ref_p2"))&(d.W==1)].sum()) if cov==["W"] else -1
    for k,t in (("par",o-t0),("paf",1-t0/o)):
        e=f[k]; z=d.Z.to_numpy(); w=clus.added(f,k,z,lin=k=="paf"); g=gap[k]; g[0]=max(g[0],abs(w-e._contrast.bound)/(1+w)); g[1]+=w>0
        s=clus.added(f,k,z,lin=True); mult=(e.ci[1]-e.ci[0])/2/e.std_error; V=e.variance
        r1=mult*np.sqrt(V+s); R.append([nm,cf,k,m,e.ci[0]<=t<=e.ci[1],e.psi-r1<=t<=e.psi+r1,np.sqrt(1+e._added/V),np.sqrt(1+s/V)])
print(nm,cf,{k:(f"{g[0]:.0e}",int(g[1])) for k,g in gap.items()})
d=pd.DataFrame(R,columns="law cf k m hit sum w ws".split())
for lab,x in (("all",d),("empty",d[d.m==0])): print(lab,x.groupby("k").agg(n=("hit","size"),hit=("hit","sum"),withnoise=("sum","sum"),w=("w","median"),ws=("ws","median"),w95=("w",lambda v:v.quantile(.95)),ws95=("ws",lambda v:v.quantile(.95))).round(2).to_string().replace("\n"," | "))
