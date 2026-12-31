"""Independent enumeration and hand reaches for one non-shared cut."""
import numpy as np
from statistics import NormalDist
from cleverly.inference._hidden import Node,Population,PolicyRecord,hidden_variance
from itertools import product
for levels in [2,3]:
    j=np.arange(4*levels)
    a=j%levels
    s=j<2*levels
    g=np.full((len(j),levels),1/levels)
    y=np.where(s&(a==levels-1),0.,(j//levels)%2)
    q=np.full_like(g,.5)
    q[s,-1]=0.
    node=Node(a,g,g,np.ones_like(s))
    p=Population(j,np.ones(len(j)),y,(1,None),(node,))
    def rec(ch):
        u=np.zeros_like(g)
        u[:,0]=1-ch
        u[:,-1]=ch
        return PolicyRecord(p,(u,),(q,),(y-q[j,a],))
    mix=rec(s*1.)
    for label,r,mass in [('never',rec(s*0.),.5),('shared',rec(.4*s),.3),('cancel',rec(np.ones_like(y)),0.)]:
        expected=((1-.025**.5)*mass/NormalDist().inv_cdf(.975))**2
        for u,v in [(mix,r),(r,mix)]:
            assert u.compatible(v) and not u.identical(v)
            assert abs(hidden_variance(u,v,.05)-expected)<1e-15
        print(levels,label,expected)
for k in [1,2,3]:
    for p in [.24,.009,.105]:
        for ref in (0,1):
            gap=0.
            for s in [0,1]:
                for path in product([0,1],repeat=k):
                    for sign,rule in [(1,s),(-1,ref)]:
                        gap+=sign*.5*(path==(1,)*(k-1)+(rule,))*p*(1+.25*path[-1])
            assert abs(gap-p*.125*(1-2*ref))<1e-15
            assert abs((.08+.92*(p+gap))-(.08+.92*p)-.92*gap)<1e-15
    for u in [[.75,.65,.7][:k],[.25,.35,.3][:k]]:
        assert np.isclose(sum(np.prod(np.where(path,u,1-np.array(u))) for path in product([0,1],repeat=k)),1.)
print('enumerated contrasts and stochastic mass OK')
