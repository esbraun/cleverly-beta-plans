import numpy as np
from cleverly.learners.density import ConditionalDensity
# 6 bins, all occupied; rows 0-4 have bin 3 floored (1e-12) -> bin 3's neighbours isolated? no:
# make bin 2 a one-bin segment on rows 0..4 by flooring bins 1 and 3; rows 5..9 ordinary.
n=10; e=np.arange(7.0)
p=np.full((n,6),1/6)
p[:5,[1,3]]=1e-12; p/=p.sum(1,keepdims=True)
d=ConditionalDensity(p,e,np.ones(6,bool))
a=np.full(n,2.3); s=a+0.1
print("full rows, flat share:", d.flat_fraction(s,a))   # rows 0..4 flat => 0.5
# vector caller passes only changed rows, say rows 5..9 (ordinary rows) -> should be 0
print("rows 5..9 passed as subset:", d.flat_fraction(s[5:],a[5:]), "(expected 0.0)")
print("rows 0..4 passed:", d.flat_fraction(s[:5],a[:5]), "(expected 1.0)")
