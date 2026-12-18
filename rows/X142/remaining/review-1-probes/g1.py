import numpy as np
from cleverly.validation._density_checks import default_points
def base_picks(m):
    sd=m.std(0); s=(m-m.mean(0))/np.where(sd>0,sd,1.0); _,_,vt=np.linalg.svd(s,full_matrices=False); sc=s@vt[0]
    return sc,[int(np.argmin(np.abs(sc-np.quantile(sc,q)))) for q in (0.1,0.5,0.9)]
def new_picks(m):
    mu=m.mean(0); sd=m.std(0); sd=np.where(sd>0,sd,1.0); s=(m-mu)/sd
    G=s.T@s; w,v=np.linalg.eigh(G); l=v[:,-1]; l=l*np.sign(l[np.argmax(abs(l))]); sc=s@l
    return sc,[int(np.argmin(np.abs(sc-np.quantile(sc,q)))) for q in (0.1,0.5,0.9)]
mis=0;tot=0;worst=0
for seed in range(40):
    r=np.random.default_rng(seed)
    for n,p in [(50,3),(2000,30),(2000,1),(20000,3)]:
        x=r.standard_normal((n,p))
        if seed%2: x=np.round(x,1)  # ties
        a,pa=base_picks(x); b,pb=new_picks(x); sgn=np.sign(a@b)
        rel=np.max(abs(a-sgn*b))/np.max(abs(a)); worst=max(worst,rel)
        tot+=1
        if set(pa)!=set(pb):
            mis+=1; same_vals=np.array_equal(np.sort(x[pa],0),np.sort(x[pb],0))
            if mis<6: print('mismatch',seed,n,p,pa,pb,'sign',sgn,'same values',same_vals)
print('mismatch',mis,'of',tot,'worst score rel diff',worst)
