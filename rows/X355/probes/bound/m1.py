from cov import *
def dec(x,k): return x[:,1:1+k]
c.DEC=dec; nc=lambda k:k+1
Tr.PI=.1
for n,p,s0 in ((2000,.01,0),(5000,.005,0)):
    s=s0
    while True:
        s+=1; d=s1(s,n,p,.1,.4)
        if not ((d.A1==0)&(d.A2==1)).any() and (d.A1==0).sum()>2: break
    for gb in ("auto",.05,.1):
        for od in (1.,2.): compare(f"chance-empty truth-learner n={n} g={gb} odds {od}",d,DynamicRegimen("q",(half,Incremental(od))),Tr(),nc,g_bounds=gb,outcome="Y",treatment=["A1","A2"],baseline=["W"])
# level taken but all censored, with a bound
g=np.random.default_rng(1); n=3000; w=np.arange(n)%2; a=(g.random(n)<.96).astype(int); b=(g.random(n)<np.where(a==0,.3,.5)).astype(int); c2=np.where((a==0)&(b==1),0,(g.random(n)<.9)*1)
d=pd.DataFrame(dict(W=w,A1=a,C1=1,A2=b,C2=c2,Y=np.where(c2==1,(g.random(n)<.3)*1.,np.nan)))
for gb in ("auto",.15):
    for od in (1.,.5): compare(f"all holders censored g={gb} odds {od}",d,DynamicRegimen("q",(half,Incremental(od))),lr(),nc,g_bounds=gb,outcome="Y",treatment=["A1","A2"],baseline=["W"],censoring=["C1","C2"])
# working-model form on positive terms
z.KNOWN={2}; r=one(d,DynamicRegimen("q",(half,Incremental(2.))),lr(),outcome="Y",treatment=["A1","A2"],baseline=["W"],censoring=["C1","C2"]); f=next(iter(r.fits.values())); C_=z.cells_steps(z.CAP["data"],z.CAP["plans"]["q"],f); l=np.random.default_rng(0).normal(size=n)
print("positive terms:",z.shift(C_,np.ones(n),l),np.mean(abs(l)*sum(s for *_,s in C_)))
