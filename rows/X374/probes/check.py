import inspect
from contextlib import contextmanager
from unittest.mock import patch
from cleverly.fluctuation import iterative as it
from count import fit, settings, np

@contextmanager
def repaired():
    fn=it._solve_fluctuation_bounded
    source=inspect.getsource(fn)
    marker="if best is not None:\n        reported ="
    assert source.count(marker)==1
    local={}
    replacement=("if best is not None and submodel.free_basis and met:\n"
                 "        reported = iterations\n    elif best is not None:\n        reported =")
    exec("from __future__ import annotations\n"+source.replace(marker,replacement),vars(it),local)
    with patch.object(it,fn.__name__,local[fn.__name__]):
        yield

if __name__=='__main__':
    with repaired():
        f,r,w=fit(937409101)
        print(f.best_iterate,f.n_iter,f.converged,f.rule_ratio,list(r.estimates.values())[-1].ci)

def oracle():
    captured=[]
    original=it._solve_fluctuation_bounded
    def record(y,q,h,w,mask,**kw):
        captured.append((y,h.observed,w,mask))
        return original(y,q,h,w,mask,**kw)
    ratios=[]
    for k in [1,2]:
        with patch.object(it,'_solve_fluctuation_bounded',record):
            g,s,_=fit(937409101,iterate='last',max_iter=k)
        y,h,w,mask=captured[-1]
        assert mask is None or np.all(mask)
        z=h*(w*(y-g.targeted.observed))[:,None]
        m=z.mean(axis=0)
        ratio=np.sqrt(len(y)*(m@np.linalg.solve(np.cov(z.T),m)))*np.log(len(y))
        ratios.append(float(ratio))
        np.testing.assert_allclose(ratio,g.rule_ratio)
    assert ratios[0]>1>=ratios[1] and g.converged
    with repaired():
        f,r,w=fit(937409101)
    assert f.best_iterate==2 and f.converged and not w
    np.testing.assert_array_equal(f.targeted.observed,g.targeted.observed)
    for a,e in r.estimates.items():
        assert (e.psi,e.ci)==(s.estimates[a].psi,s.estimates[a].ci)
    print('oracle',ratios,[(a,e.psi,e.ci) for a,e in r.estimates.items()])

if __name__=='__main__':
    oracle()
