import sys, tracemalloc, numpy as np
from cleverly.validation import _density_checks as d
n=int(sys.argv[1]);p=int(sys.argv[2])
rng=np.random.default_rng(0); x=rng.standard_normal((n,p))
tracemalloc.start()
pr,form,tr=d._design_projection(x,[False]*p,None,'u')
pk=tracemalloc.get_traced_memory(); print('projection build peak/design',round(pk[1]/x.nbytes,2),'held',round(pk[0]/x.nbytes,2), form, pr.columns)
tracemalloc.reset_peak(); d.default_points(x); print('default_points extra peak',round((tracemalloc.get_traced_memory()[1]-pk[0])/x.nbytes,2))
