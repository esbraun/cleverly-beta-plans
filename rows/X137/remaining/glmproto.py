import numpy as np,time,sys,tracemalloc,warnings
from cleverly.learners.glm import GLM,_gram_schmidt_keep,_expit
n,p,fam=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
r=np.random.default_rng(0); X=r.normal(size=(n,p)); X[:,1::3]=(X[:,1::3]>0); X[:,-1]=X[:,1]+2*X[:,4]  # one aliased
eta=X[:,:5]@np.array([.3,-.2,.4,.1,-.3]); w=r.uniform(.5,2,n)*(r.random(n)<.8)
y=(r.random(n)<1/(1+np.exp(-eta))).astype(int) if fam=="binomial" else eta+r.normal(size=n)
B=16384
def blocks():
    for s in range(0,n,B):
        x=X[s:s+B]; yield s,np.concatenate([np.ones((len(x),1)),x],1)
def tsqr(withy):
    R=np.zeros((0,p+1+withy))
    for s,D in blocks():
        ww=w[s:s+B]; k=ww>0; rt=np.sqrt(ww[k])[:,None]
        M=D[k]*rt
        if withy: M=np.concatenate([M,(y[s:s+B][k][:,None])*rt],1)
        R=np.linalg.qr(np.vstack([R,M]),mode="r")
    return R
def fit():
    g=fam=="gaussian"; R=tsqr(g); D=R[:,:p+1]; keep=_gram_schmidt_keep(D)
    if g:
        return keep,np.linalg.lstsq(D[:,keep],R[:,-1],rcond=np.finfo(float).eps*n)[0],0
    c=np.zeros(keep.sum())
    for it in range(1,101):
        S=np.zeros(len(c)); I=np.zeros((len(c),)*2)
        for s,Dm in blocks():
            Dm=Dm[:,keep]; ww=w[s:s+B]; mu=_expit(Dm@c); S+=Dm.T@(ww*(y[s:s+B]-mu)); rr=Dm*np.sqrt(ww*mu*(1-mu))[:,None]; I+=rr.T@rr
        m=np.linalg.solve(I,S); c=c+m
        if np.max(np.abs(m))<=1e-10*(1+np.max(np.abs(c))): return keep,c,it
def meas(f):
    t=time.perf_counter(); o=f(); t=time.perf_counter()-t
    tracemalloc.start(); f(); pk=tracemalloc.get_traced_memory()[1]; tracemalloc.stop(); return o,t,pk/X.nbytes
o,t1,m1=meas(lambda: GLM(family=fam).fit(X,y,w)); q,t2,m2=meas(fit)
print(f"{fam} n={n} p={p} old {t1:.2f}s {m1:.2f}X new {t2:.2f}s {m2:.2f}X keep_eq={np.array_equal(o.active_,q[0])} iters {o.n_iter_},{q[2]} maxdiff {np.max(np.abs(o.coef_-q[1])):.1e}")
