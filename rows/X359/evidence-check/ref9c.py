"""Finding 9. The same gap as ref9b.py a when the prototype starts from the library's own initial outcome fit."""
import fixed as F,measure as M,numpy as np,warnings
from scipy.special import logit
warnings.simplefilter("ignore")
for law in ("trial","strata","score","two","strong"):
    w=[]
    for s in range(5):
        f,_=M.draw(law,"binary",1000,np.random.default_rng([s,1000]));A,y,span,phi,q,g0,T=F.prep(f,law,"binary")
        r=M.fit(f,"binary",law,guard=());nu=r.nuisance;q=[logit(np.asarray(nu.outcome.arms[a])) for a in (0.,1.)]
        b,D=F.fits(A,y,span,phi,q,g0,T,"cubic",("tmle",))["tmle"];e=list(r.estimates.values());w.append((abs(np.array([x.psi for x in e])-b)/np.array([x.plugin_std_error for x in e])).max())
    print(law,"binary 1000, largest gap, SE",f"{max(w):.1e}")
