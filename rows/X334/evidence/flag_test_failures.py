"""Where the variance of the contrast sits at the laws of `test` with over 7% unflagged misses: flag_test_failures.py TEST.csv

Reads the csv that `flag_search.py test` writes. For each cell (covariate and treatment path) it takes the expected rows and
the cell's share of `n E D^2` from the last regression, and prints the cells that hold most of it. A description only."""
import sys;import numpy as np,pandas as pd
import flag_search as fs
d=pd.read_csv(sys.argv[1]);d=d[(d["u1.3"]-d["c1.3"])/d.fits>.07]
for r in d.itertuples():
    if r.family=="cov":
        n,l,g1,g2,p1,p0,q=fs.cov_law(r.s,r.seed,r.kind,r.flip);nc=fs.nc;pr=lambda p:nc.pr(p[0],nc.A1)*nc.pr(np.asarray(l)[nc.A1],nc.L)*nc.pr(np.asarray(p[1])[nc.L],nc.A2);G,W1,W0=pr((g1,g2)),pr(p1),pr(p0)
    else:
        n,g,p1,p0,q=fs.path_law(r.K,r.s,r.seed,r.kind,r.flip);K,P,_,prod=fs.ns.setup(g,p1,p0);G,W1,W0=(prod(x,0,K) for x in(g,p1,p0))
    v=(W1-W0)**2/G*q*(1-q);v=v/v.sum();o=np.argsort(-v)[:4]
    print(r.family,r.K,r.s,r.kind,"rows",n,"| expected rows, risk, share of the variance:","; ".join(f"{n*G[i]:.1f}, {q[i]:.3f}, {v[i]:.2f}" for i in o))
