"""Activation check on the first 200 of each supported rank stream."""
from collections import Counter
import guard as G
import supported as S
def monitor(pieces,jacobian,n,**kw):
    y=G.REAL(pieces,jacobian,n,**kw)
    x=G.L.first_order_curve(pieces,jacobian,n,kw.get('fixed'))
    alpha=G.stats(y,x,kw)[3]
    weights.append(alpha)
    return G.apply(y,x,kw,alpha)
G.install(monitor)
for case in S.rank.CASES[3:]:
    counts=Counter()
    for i in range(50000,50200):
        weights=[]
        r=S.fit(case,i)
        assert weights and not isinstance(r,str)
        counts['active']+=int(min(weights)<1)
        counts['supported']+=sum(t[1] for t in r[0])
        counts['fits']+=1
    print(case[0],counts,flush=True)
