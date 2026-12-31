from pathlib import Path
import numpy as np
from itertools import product
for t in ("before","tmle"):
    doc=(Path(t)/"docs/technical-reference/inference.md").read_text()
    print(t,"variance differs from the jackknife" in doc,
          "errors of the folds are then tied" in doc)
rng=np.random.default_rng(369)
w,a=rng.permutation(list(product((-1,0,1),(0,1)))).T
s=(a-.5)[:,None]*np.column_stack((np.ones(len(w)),w))
phi=2*a*(w*w-2/3)
proj=s@np.linalg.lstsq(s,phi,rcond=None)[0]
print(np.round([phi.var(),(phi-proj).var()],8))
u,v,x,y=rng.permutation(list(product((-1,1),repeat=4))).T
e,f=v*x,u*y
print([int(((e==i)&(f==j)).sum()) for i,j in product((-1,1),repeat=2)])
