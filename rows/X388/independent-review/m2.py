"""M1 in public: the placebo test of msm[V] in units 1 and 1e12, and M1b the longitudinal twin."""
import warnings; warnings.simplefilter('ignore')
import re,sys
src=open(__file__.replace('m2.py','m1.py')).read().split('for m,s in')[0]; exec(src)
from cleverly.validation.refute import refute
for s in (1,1e12):
    x=go(0,s,1); rep=refute(x,estimand='msm[V]',tests=('placebo',),n_replicates=20,random_state=1)
    t=rep["placebo"]; print(s,{k:v for k,v in vars(t).items() if k in ("reference","truth","null","detail","summary_text","computed","note")},[k for k in vars(t)],flush=True)
