import numpy as np, sys
from scipy.stats import norm
from cov import basis, S_of, ALPHAS
rng0=np.random.default_rng(7)
def std(x): return (x-x.mean())/x.std()
def bal_z(r,a,d,W,cl=None):
    sd=a.std(); As=(a-a.mean())/sd; ds=(d-a.mean())/sd
    Ws=np.column_stack([std(W[:,j]) for j in range(W.shape[1])])
    H=lambda x: np.column_stack([np.ones_like(x),x,x**2,Ws,x[:,None]*Ws])
    phi=r[:,None]*H(As)-H(ds); n=len(a)
    if cl is None:
        se=phi.std(0,ddof=1)/np.sqrt(n)
    else:
        G=cl.max()+1; sums=np.zeros((G,phi.shape[1])); np.add.at(sums,cl,phi-phi.mean(0))
        se=np.sqrt((sums**2).sum(0)*G/(G-1))/n
    m=phi.shape[1]; return np.max(np.abs(phi.mean(0)/se))>norm.ppf(1-0.025/m)
def gen(n, clustered, r):
    if clustered:
        G=n//5; cl=np.repeat(np.arange(G),5)
        W5=r.standard_normal(G)[cl]; ug=r.normal(0,0.5,G)[cl]
    else:
        cl=None; W5=np.zeros(n); ug=0
    W=r.standard_normal((n,4)); B=r.integers(0,2,n).astype(float)
    mu=0.6*W[:,0]-0.5*W[:,1]+0.4*B+0.5*W[:,2]*B+0.4*W5
    v=1.25 if clustered else 1.0
    A=mu+ug+r.standard_normal(n)
    X=np.column_stack([W,B]+([W5] if clustered else []))
    return X,A,mu,v,cl
if __name__!="__main__": pass
reps=int(sys.argv[1]) if __name__=="__main__" else 0; clustered=(sys.argv[2]=="c") if __name__=="__main__" else False
cnt={"cov_all":0,"cov_one":0,"bal_row":0,"bal_cl":0}
for s in range(reps):
    r=np.random.default_rng(100+s)
    X,A,mu,v,cl=gen(1000,clustered,r)
    u=norm.cdf((A-mu)/np.sqrt(v)); d=A+0.5
    ratio=np.exp(0.5*(A-mu)/v-0.125/v)
    binary=[0,0,0,0,1]+([0] if clustered else [])
    Q,_=np.linalg.qr(basis(X,binary)); s0=S_of(Q,u)
    null=np.array([S_of(Q,r.random(1000)) for _ in range(199)])
    cnt["cov_all"]+=(1+np.sum(null>=s0))/200<=0.05
    cnt["bal_row"]+=bal_z(ratio,A,d,X)
    if clustered:
        pick=np.array([r.choice(np.flatnonzero(cl==g)) for g in range(cl.max()+1)])
        Q1,_=np.linalg.qr(basis(X[pick],binary)); s1=S_of(Q1,u[pick])
        null1=np.array([S_of(Q1,r.random(len(pick))) for _ in range(199)])
        cnt["cov_one"]+=(1+np.sum(null1>=s1))/200<=0.05
        cnt["bal_cl"]+=bal_z(ratio,A,d,X,cl)
if __name__=="__main__": print(sys.argv[2], reps, cnt, flush=True)
