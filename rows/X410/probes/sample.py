from ordinary import *
from repro import CellMeans
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng([10410017, 8173])
for j in range(40):
    d = data(1.)
    d.W = rng.integers(0,2,len(d))
    d.wt = np.where(d.B==0, .1+.2, .3) if j%2 else 1.
    for m in models:
        es = [fit(d,m,i,LogisticRegression if j%4<2 else CellMeans)[0]
              for i in (None,1041004)]
        print(j,m,int(abs(es[0].std_error-es[1].std_error)>1e-6),
              *(round(e.std_error,8) for e in es),flush=True)
