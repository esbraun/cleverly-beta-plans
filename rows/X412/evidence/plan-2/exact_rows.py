"""The prototype's five rows against coverages computed exactly (binomial sums of evidence/review-1/exact.py), on the review's data set whose errors cancel.
The people seen in the group have a higher risk than fitted, also at their lower limit, so there are three rows and not five. Usage: python exact_rows.py DRAWS"""
import sys, numpy as np, pandas as pd
from multiprocessing import Pool
from proto2 import *
EXACT = {"fitted": .934416, "high half": .915675, "high": .849877}
def data():
    r = np.random.default_rng(412); x = np.repeat([.04,.09,.1],[50,12000,8000]); a = np.zeros(len(x),int); y = r.integers(2,size=len(x))
    for p, k in zip([.04,.09,.1],[1,854,76]):
        i = np.flatnonzero(x==p)[:round(p*(x==p).sum())]; a[i] = 1; y[i] = 0; y[i[:k]] = 1
    return pd.DataFrame(dict(X=x,A=a,Y=y.astype(float)))
def part(z): s, D = z; f = plain(("ey1",))(data()); return check(f, "ey1", D, s)
if __name__ == "__main__":
    D = int(sys.argv[1])
    with Pool(4) as p: out = p.map(part, [(7000+j, D//4) for j in range(4)])
    print(out[0][1], out[0][2])
    for w in EXACT: h = sum(o[0][w][3] for o in out); n = sum(o[0][w][2] for o in out); c = h/n; print(f"{w:9s} exact {100*EXACT[w]:.2f}  check {100*c:.2f} from {n} draws, {(c-EXACT[w])/np.sqrt(EXACT[w]*(1-EXACT[w])/n):+.1f} simulation errors")
