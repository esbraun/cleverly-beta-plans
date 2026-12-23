import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import warnings; warnings.simplefilter("ignore")
import numpy as np
from cleverly._support import nuisance_class, _outcome_condition
from tests.studies import replicate_weight_tmle as r, canonical_mar_attributable as ma
f=r.draw(r.CELLS["A31"],0); b=r.build_designs(r.CELLS["A31"],f,1); d=r.causal_data(b,r.CELLS["A31"].primary)
est=r.estimator("A",0); est.estimands=("ate",)
e=est.fit(d).single()["ate"]; print("A31 ate:",e.support.row,e.support.label,e.inference,e.support.reason[:600])
f,_=ma.draw_from_seed(ma.CLUSTERED,2000,90000); print(f["W"].unique(),f["W"].dtype)
res=ma.fit_cleverly(f,ma.CLUSTERED); print("T29.clustered:",[(k,v.support.row,v.support.label) for k,v in res.estimates.items()][:4]); q=res.estimator.outcome_learner; print(type(q).__name__,nuisance_class(q),"design columns",res.data.covariates.shape if hasattr(res.data,"covariates") else None)
k=f["cluster"]; o=f[f.Delta==1].groupby("cluster").size().to_numpy(float); print("observed-row cluster Kish",(o.sum()**2/(o**2).sum()).round(2),"2/m",(2/(o.sum()**2/(o**2).sum())).round(4))
