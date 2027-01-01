from repair import repair
from check import sample, fit, gaps
import numpy as np
from cleverly.learners.density import bin_edges, default_density_bins

for i in range(16):
    n,k,f = (500,20,.25) if i<8 else (980,None,.5)
    d,e = sample(i,n)
    a,_ = fit(d,k,f)
    with repair():
        b,_ = fit(e,k,f)
    edge = lambda x: bin_edges(x,k or default_density_bins(len(x)))
    assert np.array_equal(edge(d.A),edge(e.A[e.wt>0]))
    assert not np.array_equal(edge(d.A),edge(e.A))
    print(i,*gaps(a,b),sum(x.inference!=y.inference for x,y in zip(a,b)))
