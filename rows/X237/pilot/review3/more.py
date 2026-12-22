import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import warnings; warnings.simplefilter("ignore")
import numpy as np, collections
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
from tests.studies import replicate_weight_tmle as r
for c in ("A15","A31","A63"):
    lab=collections.Counter(); why=None; same=[]
    for i in range(3):
        f=r.draw(r.CELLS[c],i); b=r.build_designs(r.CELLS[c],f,1)
        for t in ("BRR",):
            d=r.causal_data(b,r.CELLS[c].primary); res=r._fit("A",d,0); e=res.estimates["ate"]; lab[(e.support.row,e.support.label)]+=1; why=e.support.reason
            rep=d.replicates; same.append((len(np.unique(rep.groups)),len(np.unique(rep.multipliers,axis=0)),rep.group_source,f.groupby(["st","psu"]).ngroups))
    print(c,dict(lab),"groups / identical-multiplier classes / source / true PSUs",same[0],"|",why[:260])
# identical multipliers when files round combined weights: JKn-like delete-one, weights rounded to 2 decimals
from cleverly.data.replicates import ReplicateDesign, resolve_replicates
rng=np.random.default_rng(0); J=40; psu=np.repeat(np.arange(J),20); w=rng.gamma(4,1,J*20).round(2)+.5
X=np.column_stack([np.where(psu==k,0,w*J/(J-1)).round(2) for k in range(J)])
rw=resolve_replicates(ReplicateDesign(columns=tuple(f"r{k}" for k in range(J)),type="JK1"),X,w,None,None) if 0 else None
m=X/w[:,None]; print("JK1, 40 PSUs, 800 rows, weights published to 2 decimals: identical-multiplier classes",len(np.unique(m,axis=0)),"zero-pattern groups",len(np.unique(m==0,axis=0)))
from tests.studies import canonical_mar_attributable as ma
print("T29.clustered"); fs=[]
for i in range(200):
    f,_=ma.draw_from_seed(ma.CLUSTERED,2000,90000+i); 
    if i==0: print(list(f.columns),len(f))
    idc=[c for c in f.columns if c.lower() in("id","cluster","g","household")][0]; k=np.unique(f[idc],return_inverse=True)[1]; o=f["Delta"].to_numpy()==1 if "Delta" in f else np.ones(len(f),bool); a=f["A"].to_numpy()
    full=gate([a==0,a==1],k,np.bincount(k).astype(float)); ko=np.unique(k[o],return_inverse=True)[1]
    fs.append((full,gate([a[o]==0,a[o]==1],ko,np.bincount(ko).astype(float))))
print("gate fires all rows / observed rows",np.mean(fs,0))
