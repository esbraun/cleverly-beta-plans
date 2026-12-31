"""X385's withheld contrasts in the cells of correlated-contrast-interval, read with the rule off.
usage: study_cells.py CELL FIRST LAST (PYTHONPATH=src:. in a checkout of the merge)"""
import sys, warnings; warnings.simplefilter('ignore')
from tests.studies import x334_fits as f
from tests.studies.mtp_boundary_pilot import pilot_seed
import cleverly.longitudinal.estimator as E; import importlib; T=importlib.import_module("cleverly.estimators.tmle")
c=f.c; real=E._level_details; arms=T._arms_read_by_code
def noarms(*a,**k):
    v=arms(*a,**k); h=k.get('hits')
    if h is not None: h.clear()
    return v
k,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); n=c.SIZES[k]
E._level_details=lambda *a,**kw:(); held=cov=low=0; W=[]
for i in range(a,b):
    if k in f.LAWS: d=f.sample(k,10**7+i); go=lambda: f.fitted(*d)
    else: d=c._sample(k,n,10**7+i); go=lambda: (c._fit_longitudinal if k in f.MULTI else c._fit_point)(*d)
    E._level_details=real; T._arms_read_by_code=arms; e,t=go()
    if e.supplies_inference: continue
    E._level_details=lambda *a,**kw:(); T._arms_read_by_code=noarms; o,t=go()
    if not o.supplies_inference: W.append(o.inference); continue
    held+=1; ok=o.ci[0]<=t<=o.ci[1]; cov+=ok; low+=t<o.ci[0]; W.append((o._added>0, o.support.label))
import collections
print(k,'draws',b-a,'withheld',held,'cover',cov,'truth below',low,collections.Counter(W),flush=True)
