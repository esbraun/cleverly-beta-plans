# Review 4: which FLEX defects does the rev-4 outcome-limit check (rate check + fitted-representer
# statistic) see on kinked DL-point? Each mutation changes the population limit Q-bar; the rate
# check reads its limit error at k = 0, 1, 2 (m = 900, 1800, 3600) and the statistic uses R draws
# of the default representer per rung (0.9 n training fold), shared across mutations.
# usage: mut.py R
import sys
src=open('/home/user/cleverly-beta-plans/rows/R1/proto/rev4/kink.py').read().split('CANDS=')[0]
exec(src)
R=int(sys.argv[1]) if len(sys.argv)>1 else 40
f=lambda w1,w2: 1.6*np.maximum(0,w1-0.2)
setgrid(0.2,None); g1=ex(lg()); PA={1:g1,0:1-g1}; Q0={a:ex(lq(a)+f(W1,W2)) for a in (1,0)}
ate=np.sum(pw*(Q0[1]-Q0[0])); V=np.sum(pw*((Q0[1]-Q0[0]-ate)**2+Q0[1]*(1-Q0[1])/g1+Q0[0]*(1-Q0[0])/(1-g1)))
def T(k): return np.einsum('ni,nj->nij',bs_q(u1,k,False),bs_q(u2,k,False)).reshape(len(u1),-1)
MUT={
 "declared":            lambda k,m: (popdense(k),1e-3/m),
 "total penalty x100":  lambda k,m: (popdense(k),1e-1/m),
 "total penalty x1000": lambda k,m: (popdense(k),1.0/m),
 "W3 dropped":          lambda k,m: (T(k),1e-3/m),
 "W3 main effect only": lambda k,m: (np.column_stack([T(k),W3]),1e-3/m),
 "rev-2 knots k+4":     lambda k,m: (popdense(k+4),1e-3/m),
 "knots frozen k=0":    lambda k,m: (popdense(0),1e-3/m),
}
rungs=((1000,900,0),(2000,1800,1),(3600,3600,2))
rungs=((1000,900,0),(2000,1800,1),(4000,3600,2))
QB={}
for name,mk in MUT.items():
    errs=[]
    for n,m,k in rungs:
        D,lam=mk(k,m); qb={a:ex(D@ridge_logit(D,Q0[a],pw*PA[a],lam)) for a in (1,0)}; QB[name,n]=qb
        errs.append([np.sqrt(np.sum(pw*PA[a]*(qb[a]-Q0[a])**2)) for a in (1,0)])
    e=np.array(errs); ok=all(e[i,j]>e[i+1,j]>0 for i in (0,1) for j in (0,1))
    print(f"{name:22s} limit error (treated/control) "+" ".join(f"{x[0]:.4f}/{x[1]:.4f}" for x in errs)+f"; rate check {'passes' if ok else 'fails'}")
rng=np.random.default_rng(55)
for n,m,k in rungs:
    J=max(4,int(m**0.2)); sd=np.sqrt(V/n); S={name:[] for name in MUT}
    for r in range(R):
        W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)]); A=rng.binomial(1,gfun(W,"DL"))
        Bs=cos_dense(W,W,J); Bq=cos_dense(Wq,W,J); d={}
        for a in (1,0):
            sel,fits=cv_fit(Bs*(A==a)[:,None],Bs,rng); d[a]=Bq@fits[sel]-1/PA[a]
        for name in MUT:
            qb=QB[name,n]; S[name].append(sum((1 if a else -1)*np.sum(pw*PA[a]*d[a]*(Q0[a]-qb[a])) for a in (1,0))/sd)
    print(f"n={n}: statistic (SD) "+"; ".join(f"{nm} {np.mean(v):+.4f} ({np.std(v)/np.sqrt(R):.4f})" for nm,v in S.items()))
