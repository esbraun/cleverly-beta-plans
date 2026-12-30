import sys
sys.path.append('plans/rows/X359/evidence')
import measure as m, numpy as np,inspect
print(inspect.signature(m.DRTMLE.fit))
f,_=m.draw('two','binary',1000,np.random.default_rng(359))
r=m.fit(f,'binary','two',guard=())
print(vars(r).keys(),vars(r.nuisance).keys())
print(vars(next(iter(r.fluctuations.values()))).keys())
print(vars(next(iter(r.estimates.values()))).keys())
