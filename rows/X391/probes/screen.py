"""Block predicate and design attack. Use exact ratios of stored binary64 values."""
from fractions import Fraction as F
from math import isfinite

def permits(m,v,r=1,matched=False):
    if m<2:return False
    r=F(r)
    if matched and r==1:return True
    return 40000*r*m*m*(m-1)>=8649*(4*r*m+v*(r-1)**2)*(r+m-1)**2

def block(values,tests,clusters=None,matched=False):
    mass=[F(float(w)) for w in values]
    if clusters is not None:
        agg={}
        for i,c in enumerate(clusters):agg[c]=agg.get(c,0)+mass[i]
        pos=[s for s in agg.values() if s]
        counts=[len({clusters[i] for i in j if mass[i]}) for j in tests]
    else:
        pos=[s for s in mass if s]
        counts=[sum(bool(mass[i]) for i in j) for j in tests]
    m=min(counts)
    r=max(pos)/min(pos) if pos else 1
    return m,round(float(r),5),permits(m,len(tests),r,matched and clusters is not None)

if __name__=='__main__':
    for v in [2,5,10,50]:
        for r in [1,F(11,10),2,4,10]:
            print(v,float(r),next(i for i in range(2,2000) if permits(i,v,r)))
    for n in (7,8,9):
        for scale in [2**-500,1,2**500]:
            w=[scale]*n*2+[0]*10
            j=[range(n),range(n,len(w))]
            assert block(w,j)[2]==(n>=8)
    for q in [1,2,4,8]:
        c=[i//3 for i in range(6*q)]
        j=[range(3*q),range(3*q,6*q)]
        print('clusters',q,block([1]*len(c),j,c,True),block([1]*len(c),j,c))
    for m in (8,16,20,50,80):
        k=8
        print('flat local',m,k,'arm1',4*k*(k-1)/m**2,'ate',4*(m-2)/m**2/(1/k+1/(m-k)) if m>k else None)

