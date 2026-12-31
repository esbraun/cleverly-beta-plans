import warnings,time,sys; warnings.simplefilter('ignore')
from tests.studies import x334_fits as f
import cleverly.longitudinal.estimator as E, importlib
T=importlib.import_module("cleverly.estimators.tmle")
hits=[0]; rl=E._level_details; ra=T._arms_read_by_code
def a(*x,**k):
    v=rl(*x,**k); hits[0]+=bool(v); return v
def b(*x,**k):
    v=ra(*x,**k); h=k.get('hits'); hits[0]+=bool(h); return v
E._level_details=a; T._arms_read_by_code=b
t0=time.time()
for s in (f.h.STUDY.slug,f.m.STUDY.slug):
  for c in f.cells(s):
    if c.n>7000 or c.family in('double_robustness','iterated_mean_difference'): continue
    t=time.time(); n=k=0
    while n<40 and time.time()-t<22:
        hits[0]=0
        try: f.fit_one((c,n),c.seed(n))
        except Exception as x: print('ERR',type(x).__name__,str(x)[:90])
        k+=hits[0]>0; n+=1
    print(c.study[:10],c.family,c.label,c.n,'draws',n,'with a flagged fit',k,flush=True)
