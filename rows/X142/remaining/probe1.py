import sys, time, tracemalloc, numpy as np
from cleverly.learners.library import DoseSecondOrder
from cleverly.validation._density_checks import coverage_test, basis_form
what=sys.argv[1]; n=int(sys.argv[2]); p=int(sys.argv[3])
rng=np.random.default_rng(0)
x=rng.standard_normal((n,p)); design=x.nbytes
if what=='dso':
    y=(rng.random(n)<0.5).astype(int)
    tracemalloc.start(); t=time.perf_counter()
    m=DoseSecondOrder(dose_columns=(0,),C=1.0).fit(x,y)
    el=time.perf_counter()-t; pk=tracemalloc.get_traced_memory()[1]
    print('dso',n,p,'peak/design',round(pk/design,2),'secs',round(el,1))
else:
    u=rng.random(n); flags=[False]*p
    print('basis',basis_form(x,flags))
    tracemalloc.start(); t=time.perf_counter()
    r=coverage_test(u,x,flags,np.random.default_rng(1),draws=int(sys.argv[4]))
    el=time.perf_counter()-t; pk=tracemalloc.get_traced_memory()[1]
    print('cov',n,p,'draws',sys.argv[4],'peak/design',round(pk/design,2),'peak GB',round(pk/1e9,2),'secs',round(el,1))
