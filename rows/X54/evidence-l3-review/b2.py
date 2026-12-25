from b1 import *
from tests.studies import few_cluster_longitudinal_msm as wm
import math
def dec(d,f):
    n=len(f);T=d.nodes;L=d.levels;tp=np.empty((n,T,L));cp=np.empty((n,T))
    for t in range(1,T+1):
        l=f[f"L{t}"].fillna(0).to_numpy(float) if t>1 else np.zeros(n)
        tp[:,t-1]=law.treatment_probabilities(d,f["W2"],l); cp[:,t-1]=1-law.censoring_probability(f["W1"].to_numpy(),l)
    k={"treatment_probabilities":tp}
    if d.censoring=="censored":k["censoring_probabilities"]=cp
    return k
if __name__=="__main__":
  tot=0;worst=0
  for dn,J in(("k1_l2_none_end",10),("k1_l3_censored_end",10),("k2_l2_censored_end",10),("k2_l3_censored_end",30),("k3_l2_censored_end",20),("k3_l3_censored_end",39),("k2_l2_censored_survival",20),("k2_l2_censored_competing",39),("k3_l3_censored_survival",39)):
    d=law.DESIGNS_BY_NAME[dn]
    for fam in ds.FAMILIES:
      for link in("identity","logit"):
        w=[0,0,0,0];fl=set();fk=set();n=0;err=0;amb=0
        for s in range(6):
            f=law.draw(d,J,"equal40" if s%2 else "unequal40",100+s);c=law.columns(d);y=c.pop("outcome")
            rs=[]
            for k in({},dec(d,f)):
                try:rs.append(wm.subject(d,J,f"{fam}_known_{link}").fit(f,outcome=y,id=law.ID,**c,**k))
                except Exception as e:rs.append(type(e).__name__+":"+str(e)[:150])
            if any(isinstance(r,str) for r in rs):
                err+=1; same=all(isinstance(r,str) for r in rs)
                if not same:print("MISMATCH",dn,fam,link,s,[r if isinstance(r,str) else "ok" for r in rs])
                continue
            a,b=rs
            for m in b.estimates:
                p,q=a[m],b[m];n+=1
                fl.add((p.estimand_floor,p.floor_reason));fk.add((q.estimand_floor,q.floor_reason))
                g=lambda e:e.ci if e.inference in("influence_curve","few_cluster_estimand_plugin","unmeasured_estimand_plugin") else (0,0)
                try:x,z=np.array(p.ci),np.array(q.ci)
                except Exception:x=z=np.zeros(2)
                w=[max(w[0],abs(p.psi-q.psi)),max(w[1],abs(p.std_error/q.std_error-1)),max(w[2],abs((p.reference_df or 0)-(q.reference_df or 0))),max(w[3],np.abs(x-z).max())]
        print(dn,fam,link,"n",n,"lost",err,"max diff psi,relSE,df,ci",["%.1e"%v for v in w],"learner floors",sorted(fl,key=str),"declared floors",sorted(fk,key=str),flush=True)
