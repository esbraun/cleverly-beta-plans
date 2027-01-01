from check import *
from inspect import getsource

class Bound:
    _whitened = h._TermRule._whitened
    _statistic = h._TermRule._statistic

def guard(state, inputs, horizons, combination, score, scale, tol):
    raw = h.relative_score(score.ravel(),scale.ravel())
    if combination is None or not raw <= tol:
        return raw
    b = Bound()
    b._combination = combination
    return max(raw,b._statistic(state,inputs,horizons,score.ravel()))

src = getsource(h.walk_curve)
expr = "guard(state,inputs,horizons,combination,score,scale,tol)"
src = src.replace("relative_score(score.reshape(-1), scale.reshape(-1))",expr)
ns = dict(vars(h),guard=guard)
exec("from __future__ import annotations\n"+src,ns)
fixed = ns["walk_curve"]

def ordinary(i):
    d = L.frame(300, seed=[372889013,89,i,11,7])
    d.W = (d.W > .7).astype(float)
    return d

if __name__ == "__main__":
    for walk in (h.walk_curve,fixed):
        with patch.object(h,"walk_curve",walk):
            for s in (0,1):
                _,e,f,w = run(ordinary(0),s,step_size=.02,max_iter=28)
                print(s,f.n_iter,f.converged,f.relative_score,f.trace[-1],e.psi,e.ci,w)
