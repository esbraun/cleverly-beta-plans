import numpy as np, time
from scipy.stats import norm
import cleverly.learners.density as dm
from cleverly.learners.density import bin_edges, bin_occupancy, _knots
rng=np.random.default_rng(0)
def run(scale, loc, n=20000, sd_cov=1.0, label=""):
    w=rng.normal(size=n)
    a=loc+scale*(w*sd_cov+rng.normal(size=n))
    e=bin_edges(a,dm.default_density_bins(n))
    mu=loc+scale*w*sd_cov
    cdf=norm.cdf((e[None,:]-mu[:,None])/scale)
    p=np.diff(cdf,axis=1); p=np.clip(p,1e-300,None); p/=p.sum(1,keepdims=True)
    occ=bin_occupancy(a,e)
    out={}
    for tol in (1e-10,1e-12,1e-13,1e-14):
        dm._KNOT_TOLERANCE=tol
        t=time.perf_counter(); k=dm._knots_by_block(p,e,occ,None,None); dt=time.perf_counter()-t
        out[tol]=(k.passes,k.capped,round(dt,2))
    dm._KNOT_TOLERANCE=1e-12
    # error vs truth at observed a
    d=dm.ConditionalDensity(p,e,occ)
    err=np.max(np.abs(np.log(d.density_at(a)/ (norm.pdf((a-mu)/scale)/scale))))
    print(label, "B=",e.size-1, out, "max|log err| at A:", round(err,4), flush=True)
for scale,loc,lab in [(1,0,"unit"),(1e-6,0,"micro"),(1e6,0,"mega"),(1e6,1e9,"mega-offset"),(1e-3,1e3,"milli-offset"),(1,0,"unit-strongcov")]:
    run(scale,loc,label=lab, sd_cov=4.0 if lab=="unit-strongcov" else 1.0)
