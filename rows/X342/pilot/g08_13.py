import sys,warnings; sys.path.insert(0,'.'); warnings.simplefilter('ignore')
import numpy as np
from joblib import Parallel,delayed
from cleverly.longitudinal import LTMLE
from tests import discrete_law_longitudinal_multivalue as L, longitudinal_policies as P, discrete_law_longitudinal_policy as pol
from tests.studies import categorical_longitudinal_common as C, canonical_stochastic_categorical_ltmle as S, band_t_reference_properties as B
from tests.studies.evidence.simultaneous import t_band_rows
def fit(f,regs,ref,learners,folds=1,ref_band="normal"):
    o,p,t=learners
    return LTMLE(regs,reference=ref,outcome_learner=o,pseudo_learner=p,treatment_learner=t,n_folds=folds,learner_folds=2,g_bounds=C.G_BOUNDS,simultaneous=True,band_reference=ref_band,max_iter=100,tol=1e-10,random_state=0).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]])
st=dict(C.REGIMENS); extra={k:v for k,v in P.regimens(("low","mix","taper")).items() if k!="low"}
allr={**st,**extra}
def truth():
    t=dict(L.TRUTH); s=pol.TRUTH
    out=dict(t)
    for k in extra:
        out[f"ey_regimen[{k}]"]=s[f"ey_regimen[{k}]"]; out[f"ate_regimen[{k} vs {C.REFERENCE}]"]=s[f"ate_regimen[{k} vs {C.REFERENCE}]"]
    return out
import time
T=truth()
def one(s):
    warnings.simplefilter('ignore')
    f=L.sample(L.PROBS,2000,[342,9,s+1]); x=fit(f,allr,C.REFERENCE,C._learners("primary"))
    names=tuple(x.estimates)
    rows,rec=t_band_rows(x,{k:T[k] for k in names},names,label="x",replicate=s,n=2000,requested=1,pointwise_critical=1.959964,constant_cells=(),cells=B.covariate_cells(f))
    return {r["cell"]:float(r["covered"]) for r in rows}|{"min_df":rec["min_df"]}
def easy(s):
    warnings.simplefilter('ignore')
    f=L.sample(L.PROBS,2000,[342,9,s+1]); x=S.fit(f,simultaneous=True); names=tuple(x.estimates)
    rows,rec=t_band_rows(x,S.TRUTH,names,label="x",replicate=s,n=2000,requested=1,pointwise_critical=1.959964,constant_cells=(),cells=B.covariate_cells(f))
    return {r["cell"]:float(r["covered"]) for r in rows}|{"min_df":rec["min_df"]}
def stat(s):
    warnings.simplefilter('ignore')
    f=L.sample(L.PROBS,2000,[342,9,s+1]); x=C.fit(f,cross_fit=False,configuration="primary",simultaneous=True); names=tuple(x.estimates)
    rows,rec=t_band_rows(x,{k:T[k] for k in names},names,label="x",replicate=s,n=2000,requested=1,pointwise_critical=1.959964,constant_cells=(),cells=B.covariate_cells(f))
    return {"min_df":rec["min_df"]}
for nm,fn,R in (("S1 fit",easy,150),("static study fit",stat,150),("static+stochastic, 13 members",one,2000)):
    t=time.time(); o=Parallel(3)(delayed(fn)(s) for s in range(R))
    print(nm,R,{k:round(float(np.mean([q[k] for q in o])),4) for k in o[0] if R>200 or k=="min_df"},"median min_df",round(float(np.median([q["min_df"] for q in o])),1),round(time.time()-t),flush=True)
