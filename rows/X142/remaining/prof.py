import cProfile, pstats, numpy as np
from cleverly.validation._density_checks import coverage_test
rng=np.random.default_rng(0); n,p=100000,100
x=rng.standard_normal((n,p)); u=rng.random(n)
cProfile.run('coverage_test(u,x,[False]*p,np.random.default_rng(1),draws=19)','prof.out')
pstats.Stats('prof.out').sort_stats('tottime').print_stats(8)
