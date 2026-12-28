"""Finding 4: what the parity test compares."""
from part_b_common import *
import dataclasses
from contextlib import nullcontext
import cleverly.learners._settled as s
from unittest.mock import patch
r=fit(RandomForestRegressor(5,random_state=np.random.RandomState(4)))
def rep(): return refute(r,estimand="ate",n_replicates=3,random_state=2)
a=rep()
with patch.object(s,"already_settled",lambda m:nullcontext()): b=rep()
print([f.name for f in dataclasses.fields(a.tests[0])])
print(str(a)); print("n tests",len(a.tests))
def diff(p,q):
    out=[]
    for x,y in zip(p.tests,q.tests):
        for f in dataclasses.fields(x):
            u,v=getattr(x,f.name),getattr(y,f.name)
            if repr(u)!=repr(v): out.append((x.name,f.name,repr(u)[:100],repr(v)[:100]))
    return out
print("shared vs each, by fields:",diff(a,b)); 
c=dataclasses.replace(a,tests=(dataclasses.replace(a.tests[0],values=tuple(v+1 for v in a.tests[0].values)),*a.tests[1:]))
print("shifted by 1: str equal",str(a)==str(c),"; tests equal",a.tests==c.tests,"; a.tests==b.tests",a.tests==b.tests)
print(repr(a.tests[0])[:300])
