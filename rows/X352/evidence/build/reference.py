"""Generate deterministic record witnesses using rev 12's independent sums."""
from pathlib import Path
import sys
import numpy as np
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ratio_hidden import hidden
from tests.unit.test_correlated_contrast_interval import _paths, _record
from tests.unit.test_separable_contrast_variance import _trial_records
from dataclasses import replace

def pair(seed):
    rng=np.random.default_rng(seed)
    n=60
    y=rng.binomial(1,.1,n).astype(float)
    y[:4]=1
    def node():
        a=rng.binomial(1,.5,n)
        raw=rng.choice([.001,.02,.3,.9],n)
        g=np.clip(raw,.05,.95)
        q=rng.choice([.1,.3,.5],n)
        return [_record(a,y,rng.choice([0.,.1,.5,.7,1.],n),q=q,g=g,residual=rng.normal(0,.03,n),raw=np.column_stack([1-raw,raw])) for _ in range(2)]
    def join(x,z):
        last=replace(z.population.nodes[0],active=np.arange(n)>=4)
        return replace(x,population=replace(x.population,nodes=x.population.nodes+(last,)),chances=x.chances+z.chances,residuals=x.residuals+z.residuals,predictions=x.predictions+z.predictions)
    return tuple(join(x,z) for x,z in zip(node(),node(),strict=True))

for i in range(12):
    r=pair(i)
    print(i,*[hidden(*r,3.,-1.,**kw) for kw in ({},{'credit':False},{'nodes':False},{'pooled':False},{'last_levels':False},{'swap':True})])
print('factors',hidden(*_trial_records()[:2],3.,-1.))
print('paths',hidden(_paths((.8,.2)),_paths((.4,.4)),3.,-1.))
