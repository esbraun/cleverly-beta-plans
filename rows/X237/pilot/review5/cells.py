"""Effective units and columns of the T33, full-refit bootstrap and T49/T50 bootstrap cells, with main's label by kind."""
import warnings; warnings.simplefilter("ignore")
import os,sys,collections; sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np
import cleverly._support as S
from tests.studies import projection_compositions as m, canonical_vector_mtp as v, vector_mtp_common as c, vector_mtp_properties as vp, full_refit_bootstrap_properties as b, canonical_full_refit_bootstrap as cb
def labels(e): 
    return e.support.row, {k:getattr(x,"label",x) for k,x in (("point",getattr(e,"point_support",None)),("wald",e.support),("boot",getattr(getattr(e,"bootstrap",None),"support",None))) if x is not None}
# record what the outcome learner is really handed, and the width it fits
seen=[]
def spy(cls,width):
    o=cls.fit
    def fit(self,X,y,sample_weight=None):
        w=np.ones(len(np.asarray(y))) if sample_weight is None else np.asarray(sample_weight,float)
        seen.append((cls.__name__,np.asarray(X).shape,width(self,np.asarray(X,float)),round(w.sum()**2/(w**2).sum()))); return o(self,X,y,sample_weight=sample_weight)
    cls.fit=fit
rank=lambda D: np.linalg.matrix_rank(np.column_stack([np.ones(len(D)),D]))-1
spy(c.SquaredLogistic,lambda s,X:(s._design(X).shape[1],rank(s._design(X))))
for cell,(law,plan,est,ratio) in vp.CELLS.items():
    if est!="point": continue
    for i in range(3):
        seen.clear(); f=vp.calibration_fit(cell,c.SAMPLERS[law](vp.CALIBRATION_N,900+i))
        r=collections.Counter(str(labels(e)) for e in f.estimates.values()); print(cell,vp.CALIBRATION_N,seen[:2],dict(r))
spy(v.QuasiBinomialGLM,lambda s,X:(X.shape[1],rank(X)))
for sc in v.STUDY.scenarios:
    if not sc.startswith("point"): continue
    for i in range(2):
        seen.clear(); fr,_=v.draw_from_seed(sc,v.PRIMARY_N,900+i); f=v.fit(fr,sc)
        print(sc,seen[:2],"smallest arm",fr.groupby(["A1","A2"]).size().min() if "A1" in fr else None,dict(collections.Counter(str(labels(e)) for e in f.estimates.values())))
spec=next(dict(x) for x in cb.CELLS if x["label"]=="boot_ate_point_tmle"); spec["bootstrap"]=200
for i in range(3):
    fr=b._sample("boot_point_tmle",spec,i); f=b._fit("boot_point_tmle",spec,i,fr); print("boot_ate_point_tmle n",len(fr),"distinct (A,W) cells",len(fr[["A","W"]].drop_duplicates()),labels(f.estimates["ate"]))
e=f.estimates["ate"]; print([a for a in dir(e) if "support" in a], [a for a in dir(e.bootstrap) if not a.startswith("_")])
G={g.label:g for g in m.GROUPS}; 
for k in ("insample_2k","insample_crr_2k"):
    for i in range(1):
        fr,_=m.draw_from_seed(k,2000,5000+i); f=m._fit(G[k],fr,i); a=fr.A.value_counts().min()
        print(k,"arm",a,"18/arm=%.4f"%(18/a),[labels(x) for x in f.estimates.values()][:1])
