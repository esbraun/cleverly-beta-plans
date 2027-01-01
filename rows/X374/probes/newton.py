from check import it,repaired,np
from cleverly.fluctuation._score import StopContext
from cleverly.fluctuation.submodel import Submodel
from cleverly.utils.bounds import OutcomeFloor
for i in [0]:
    rng=np.random.default_rng(637439100+i)
    n=30
    x=rng.normal(size=(n,3))
    q=rng.uniform(.01,.99,n)
    y=rng.binomial(1,.4,n).astype(float)
    def solve(k,span,mode='last'):
        return it.solve_fluctuation(y,it.InitialFit(q,{1.:q}),
            Submodel(x,{1.:x},tuple('abc'),'msm',free_basis=False),np.ones(n),
            floor=OutcomeFloor.fixed(.85),warn=False,max_iter=k,
            stopping='sample_size',stop=StopContext(None,span),iterate=mode)
    a=solve(1,1e6).score
    b=solve(2,1e6).score
    x=x@np.linalg.solve(np.stack([a,b,np.cross(a,b)]),
                        [[1,0,0],[.8,.8,0],[0,0,.0001]])
    span=1/(.9*n)
    f=solve(2,span,'best')
    with repaired():
        g=solve(2,span)
        assert solve(2,span,'best').best_iterate==1
    print(f.score,g.score,f.rule_ratio,g.rule_ratio,f.best_iterate,g.best_iterate)
    assert not f.converged and g.converged
