"""Exact support checks and iid risks for A, no draws. State order P1,Q1,P2,Q2,S."""
from itertools import product
from math import fsum,log1p,expm1
from fractions import Fraction as F
import numpy as np
import span,inspect
exec("import numpy as np\n"+inspect.getsource(span.decide).replace("width=max(width,hi-lo)","width+=hi-lo"),span.__dict__)
# Table by hand in first-event order, columns T,P,P-Q,late,R,weighted (tenths).
scores=[(1,1,1,1,0),(1,0,1,0,0),(1,-1,1,-1,0),(0,0,1,1,0),(2,2,1,1,0),(10,9,10,9,0)]
coefs=[(0,1,0,1),(0,1,0,0),(0,1,0,-1),(-1,1,-1,1),(1,1,1,1),(0,10,0,9)]
ncheck=0
for x,y in product(range(1,16),range(1,32)):
    if not x&12 or not y&28: continue
    for k,diff in [(k,False) for k in range(6)]+[(k,True) for k in (0,1,3,4)]:
        groups=[]
        changes={0}
        gap=0
        for mask,sign in [(x,1)]+([(y,-1)] if diff else []):
            vals={sign*v for i,v in enumerate(scores[k]) if mask>>i&1}
            if not mask&16 and 0 not in vals and min(vals)*max(vals)>0:
                gap=max(gap,min(map(abs,vals)))
            changes={c+i-j for i,j,c in product(vals,vals,changes)}
            seen=np.array([bool(mask>>i&1) for i in range(4)]).reshape(2,2).T
            groups.append([((not mask&16,seen),i//2,i%2+1,sign*b) for i,b in enumerate(coefs[k])])
        assert span.decide(groups)==(gap>max(changes))
        ncheck+=1
print("path comparisons",ncheck)
logs=[]
for n,h,m in product((100,600,2000),(F(2,10),F(7,10)),(1,3)):
    b=F(2*m,n)
    # masses conditional on no survivor, by WA=00,11,10 and early/later.
    p=[h,1-h-b,h,1-h-b,F(1,10),F(9,10)]
    missing=[{0,1},{2,3},{4,5},{1,3},{1,5}]
    def prob(t):
        a=set().union(*(v for j,v in enumerate(missing) if t>>j&1))
        return (1-float(sum(p[i] for i in a)/(4-2*b)))**n
    r=fsum((-1)**(t.bit_count()+1)*prob(t) for t in range(1,32))
    logs.append(4000*log1p(-r))
    print(n,float(h),m,r)
print("A any invalid", -expm1(fsum(logs)))
