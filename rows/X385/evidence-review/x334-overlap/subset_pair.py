"""Fresh draws of subset_pair, restored contrasts only. usage: subset_pair.py FIRST LAST, from the root of plans, with the library on PYTHONPATH."""
import sys; sys.path.insert(0,'rows/X385/evidence/overlap')
import registered as R, numpy as np
from collections import Counter
f,c,E,T=R.f,R.c,R.E,R.T
k='subset_pair'; n=c.SIZES[k]; C=Counter(); side=Counter(); Z=[]
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    d=c._sample(k,n,5*10**7+i)
    if not R.possible(k,d[0]): C['clear']+=1; continue
    e,t=c._fit_point(*d)
    if e.supplies_inference: C['shown']+=1; continue
    E._level_details=lambda *a,**kw:(); T._arms_read_by_code=R.suppress
    try: o,t=c._fit_point(*d)
    finally: E._level_details=R.real; T._arms_read_by_code=R.arms
    if not o.supplies_inference: C[o.inference]+=1; continue
    ok=o.ci[0]<=t<=o.ci[1]; C['cover' if ok else 'miss']+=1
    a=d[0].A.to_numpy(); s=d[0].S.to_numpy()==1; y=d[0].Y.to_numpy()
    m1=(a==0)&s; m2=(a==1)&~s
    Z.append((ok,m1.sum(),y[m1].sum(),m2.sum(),y[m2].sum(),round(o._added/o.variance,2),round(o.psi-t,3),round(o.std_error,3)))
print(dict(C)); 
for z in Z:
    if not z[0]: print(*z[1:])
print('hit sizes',Counter(int(min(z[1],z[3])) for z in Z))
