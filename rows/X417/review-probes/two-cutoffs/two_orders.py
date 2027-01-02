"""Weak links of the earlier readings: the level check's answer for the first term in every order and unit."""
import itertools,numpy as np
from collections import Counter
from cleverly._model_scope import _row_support
rng=np.random.default_rng(8)
for nm,f,d,gap,cnt in(('rare',1,7.5e-10,2,(140,140,275,45,300,300)),('columns',1-1e-10,7.5e-10,2,(140,140,275,45,300,300)),('gap',1,2e-10,.0006,(140,140,275,45,300,300)),('common',1,7.5e-10,2,(150,151,299,299,150,151)),('balanced',1,3e-10,.0007,(1,277,277,46,300,299))):
    x=np.array([[1,0,0,0],[f,d,0,0],[f,-d,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,1-gap]]); ids=np.repeat(np.arange(6),cnt); seen=Counter()
    for q in itertools.permutations(range(4)):
        for un in(np.ones(4),np.array([-2.,7,1e6,.001])):
            r=rng.permutation(len(ids)); o=np.ones((len(ids),1)); g,l,u=_row_support((x[ids][r][:,q]*un)[:,None],o[:,0],o,o)
            seen[len(np.unique(g)),bool(l[ids[r]==3,0,q.index(0)].any())]+=1
    print(nm,"(parts, first term reads the constant rows): orders",dict(seen))
