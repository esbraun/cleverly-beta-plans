"""True number of independent directions (50-digit arithmetic) against _score_directions, log-ratio and difference."""
from lib import *
import decimal as mp
mp.getcontext().prec=60
from collections import Counter
rng=np.random.default_rng(11)
def rank(cols):
                  # list of columns as rows
    U=[[mp.Decimal(x) for x in col] for col in cols]
    r=0
    for c in range(len(cols[0])):
        p=max(range(r,len(U)),key=lambda i:abs(U[i][c]),default=None)
        if p is None or abs(U[p][c])<mp.Decimal(10)**-35: continue
        U[r],U[p]=U[p],U[r]
        for i in range(r+1,len(U)):
            f=U[i][c]/U[r][c]
            U[i]=[a-f*b for a,b in zip(U[i],U[r])]
        r+=1
        if r==len(U):break
    return r
def true(s,z,scale):
    s=[mp.Decimal(float(x)) for x in s]; z=[mp.Decimal(float(x)) for x in z]
    if scale=='difference': return rank([[1]*len(s),s,z])
    l0=lambda v:[mp.getcontext().ln(1+mp.getcontext().exp(-x)) for x in v]; l1=lambda v:[mp.getcontext().ln(1+mp.getcontext().exp(x)) for x in v]
    n=len(s); cols=[[1]*n+[0]*n,[0]*n+[1]*n]
    betas={}
    for v in (s,z):
        cols.append(l0(v)+l1(v))
    # calibration line: any fixed line of each score; for a linear pair the projection is the same line
    b=(mp.Decimal('0.13'),mp.Decimal('0.37')); 
    lin=rank([[1]*n,s,z])==2
    for v in (s,z):
        eta=[b[0]+b[1]*x for x in s] if lin or v is s else [mp.Decimal('-.21')+mp.Decimal('.29')*x for x in v]
        e=[mp.getcontext().exp(x)/(1+mp.getcontext().exp(x)) for x in eta]
        cols.append([x-1 for x in e]+e); cols.append([(x-1)*y for x,y in zip(e,v)]+[x*y for x,y in zip(e,v)])
    return rank(cols)
seen=Counter()
for k in [2,3,4,5,6,7,20]:
  for rep in range(12):
    for kind in ('minus','offset','affine','free','coarse'):
        s=rng.choice(np.arange(-16,17),k,replace=False)/8.
        z={'minus':-s,'offset':s+.25,'affine':-2*s+.5,'free':rng.choice(np.arange(-16,17),k,replace=False)/8.,'coarse':np.where(np.arange(k)<max(1,k//2),.5,-.25)}[kind]
        if k==2 and kind in('free','coarse'): continue
        for scale in SCALES:
            axes=[ec._axis('x',v,np.ones(k)) for v in (s,z)]
            got=ec._score_directions(axes,scale,np.ones(k,bool)); tr=true(s,z,scale)
            seen[(scale,'linear' if kind in('minus','offset','affine') else kind,k,'count %s'%got,'true %d'%tr,'TOO LOW' if got<tr else 'too high' if got>tr else 'equal')]+=1
for k,v in sorted(seen.items(),key=str): print(*k,v)

