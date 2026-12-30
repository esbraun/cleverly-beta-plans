"""Each part of the trial patch removed in turn, on the fit that needs it. Rule tree only. Usage: mutate.py <cell or centre>. SE over the default fit's SE."""
from screen import *
from unittest.mock import patch
from cleverly.inference import _refit_targeting as rt, replicate as rep
import importlib
pt,lt=(importlib.import_module(m) for m in('cleverly.estimators.tmle','cleverly.longitudinal.estimator'))
run=sys.argv[1]
S=42100
def se(cell,**o):
    x=fit(cell,S,0,**o); e=x['ate' if cell[0]=='p' else [k for k in x.estimates][0]]; return e.std_error if e.supplies_inference else e.inference
def ratio(cell,base,**o):
    v=se(cell,**o); return v if isinstance(v,str) else round(v/base-1,9)
def without(name):
    old=rt.settle
    def f(r):
        keep=getattr(r,name); c=old(r); setattr(r,name,keep); return c
    return f
WITNESS={'stopping':dict(targeting='one_step',stopping='scaled_var'),'tol':dict(targeting='one_step',tol=1e-2),
 'step_bound':dict(step_bound=.002,max_iter=1),'step_size':dict(targeting='one_step',step_size=1e-7),
 'iterate':dict(step_bound=.02,step_search=False,iterate='best',max_iter=30)}
for cell in('p-J','p-R'):
    if cell!=run: continue
    base=se(cell); print(cell,'default SE',base)
    for name,o in WITNESS.items():
        a=ratio(cell,base,**o)
        with patch.object(pt,'settle',without(name)): b=ratio(cell,base,**o)
        print('  ',name,o,'rule',a,'without',b,flush=True)
if run=='centre':
    base=se('p-R')
    orig=rep.refit_estimates
    def nocentre(*a,centre=None,**k): return orig(*a,**k)
    o=dict(targeting='one_step',stopping='scaled_var')
    with patch.object(pt,'refit_estimates',nocentre): print('no centre p-R',ratio('p-R',base,**o))
for cell in('haz-R','haz1-R','l2-R','surv-J'):
    if cell!=run: continue
    base=se(cell)
    for o in ([dict(step_bound=.02,max_iter=2)] if cell!='haz1-R' else [])+[dict(tol=1e-2)]:
        with patch.object(lt,'settle',lambda r:False): b=ratio(cell,base,**o)
        try: print(cell,o,'rule',ratio(cell,base,**o),'no rule at all',b,flush=True)
        except Exception as e: print(cell,o,str(e)[:100])
