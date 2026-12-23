import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import warnings; warnings.simplefilter("ignore")
import numpy as np, collections
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
K=lambda w:w.sum()**2/(w**2).sum()
def g(a,c):
    _,c=np.unique(c,return_inverse=True); return gate([a==0,a==1],c,np.bincount(c).astype(float))
R=400
from tests.studies import clustered_few_cluster_properties as p
print("T11.in_sample licensing cells (3 columns: A,W1,W2)")
for s in ("equal10","unequal_informative"):
    for J in (10,20,30):
        o=[]; lab=collections.Counter()
        for i in range(R):
            f=p.draw(s,J,700000+i); z=f.groupby("cluster").size().to_numpy(float); fire=g(f["A"].to_numpy(),f["cluster"].to_numpy())
            m=K(z) if fire else len(f); o.append((fire,3/m,3/len(f)))
            if i<20:
                try: e=p.fit_estimate("tmle_in_sample",f,J); lab[(e.support.row,e.support.label)]+=1
                except Exception as q: lab[type(q).__name__]+=1
        o=np.array(o); print(s,J,"gate",o[:,0].mean(),"share d/m>.02:",(o[:,1]>.02).mean(),"on rows alone:",(o[:,2]>.02).mean(),dict(lab))
from tests.studies import clustered_in_sample_tmle as s
print("clustered-in-sample-tmle, 3 columns")
for law in s.LAWS:
    for J in (40,60,100):
        o=[]
        for i in range(R):
            f=s.draw(law,J,10000+i); z=f.groupby("cluster").size().to_numpy(float); fire=g(f["A"].to_numpy(),f["cluster"].to_numpy()); kz=K(z)
            m=kz if fire else len(f); o.append((fire,3/m>.02, fire and not (kz>=40-1e-9) and 3/m>.02, kz))
        o=np.array(o,float); print(law,J,"gate",o[:,0].mean(),"d/m>.02",o[:,1].mean(),"past .02 and outside the 3-on-40 pair",o[:,2].mean(),"kish min/mean",o[:,3].min().round(1),o[:,3].mean().round(1))
from tests.studies import replicate_weight_tmle as r
print("replicate-weight-tmle in-sample; PSU as cluster, d=4 per arm")
for c in ("A15","A31","A63","A31m"):
    o=[]
    for i in range(300):
        f=r.draw(r.CELLS[c],i); w=f["wt"].to_numpy(float); a=f["A"].to_numpy(int); P=f["psu"].to_numpy()
        if "stratum" in f: P=f["stratum"].astype(str)+"_"+f["psu"].astype(str)
        fire=g(a,P); P=np.unique(P,return_inverse=True)[1]
        ka=[K(w[a==k]) for k in (0,1)]; kc=[K(np.bincount(P[a==k],w[a==k])[np.bincount(P[a==k])>0]) for k in (0,1)]
        o.append((fire,min(ka),min(kc),P.max()+1))
    o=np.array(o,float); print(c,"n",len(f),"PSUs",o[:,3].mean(),"gate",o[:,0].mean(),"arm rows Kish min/mean",o[:,1].min().round(1),o[:,1].mean().round(1),"share below 142:",(o[:,1]<142).mean().round(3),"arm PSU Kish min/mean",o[:,2].min().round(1),o[:,2].mean().round(1), "4/m rows max",(4/o[:,1]).max().round(3))
