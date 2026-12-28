"""One visit, 2 to 4 strata as in unequal.py: the miss rate of the reach under several orders of the cuts. Bands: cuts only
where the weight falls to a new power of f below the largest one."""
exec(open('/tmp/x353/unequal.py').read().split("import sys")[0])
def law4(seed,st,D=300):
    r=np.random.default_rng([seed,st]); J=r.integers(2,5); p=r.dirichlet(np.ones(J)); q=np.ones(J) if st else np.exp(r.uniform(np.log(.003),0,J)); g=np.exp(r.uniform(np.log(.003),np.log(.5),J)); d=np.exp(r.uniform(np.log(.003),np.log(.9),J)); N=r.choice([500,2000,8000])
    pe=float(np.exp(-(N*p*g*d).sum())); err=(p*q*d).sum()
    if pe<.002: return None
    m=r.poisson(N*p*g*(1-d),(D,J)); out=[]; ki=[]
    def cut(mm,key):
        R=0
        for c in np.unique(key):
            s=key>=c; R=max(R,h(mm[s].sum())*max((p*q)[s].sum(),(mm*q/g)[s].sum()/N))
        return R
    W=q/g; keys=[np.ones(J),q,W]+[np.floor(np.log(W/W.max())/np.log(f)+1e-9) for f in (1.5,2,3)]
    for mm in m: out.append([cut(mm,k) for k in keys]); C=np.repeat(q/g,mm); ki.append(C.sum()**2/(C**2).sum() if len(C) else 0)
    X=np.array(out); b=err>X*(1+1e-9); K=(np.array(ki)>=20)[:,None]
    return np.r_[st,pe*b.mean(0),pe*(b&K).mean(0),np.median(X/X[:,:1],0)]
R=np.array([x for x in Parallel(4)(delayed(law4)(s,st) for st in (0,1) for s in range(3000)) if x is not None])
for st in (0,1):
    S=R[R[:,0]==st]; print("static" if st else "policy",len(S))
    for i,nm in enumerate(["one limit","share","weight","weight, bands 1.5","weight, bands 2","weight, bands 3"]): a,k,l=S[:,1+i],S[:,7+i],S[:,13+i]; print(f"{nm:18s} all: worst {a.max():.3f} >.03 {(a>.03).sum()} >.05 {(a>.05).sum()} | Kish 20: worst {k.max():.3f} >.03 {(k>.03).sum()} | length median {np.median(l):.2f} 95% {np.quantile(l,.95):.2f}")
