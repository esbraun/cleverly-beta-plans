# Rate-gate check on DL-point: relative L2 error of alpha-hat (default scalar learner, fixed c1)
# for the default cosine tensor (D-sieve) and the rev-1 additive dictionary (R-additive), both arms,
# at n = 1000, 2000, 4000 (training fold 0.9 n); slope of log mean error against log n.
import sys, numpy as np
P='/home/user/cleverly-beta-plans/rows/R1/proto/rev2/'
import os; os.chdir(P)
src=open('cosine.py').read().split("for law in")[0]; exec(src)
from scipy.stats import norm
c1=float(sys.argv[1]) if len(sys.argv)>1 else 0.5
law=sys.argv[2] if len(sys.argv)>2 else "DL"
R=int(sys.argv[3]) if len(sys.argv)>3 else 12
def fit_scalar(B,Bstar,c1,ell):
    s=np.sqrt(np.mean(B**2,0)); s[s==0]=1; B=B/s; Bstar=Bstar/s
    n,p=B.shape; G=B.T@B/n; M=Bstar.mean(0)
    r=ell*c1/np.sqrt(n)*norm.ppf(1-0.1/(2*p)); return lasso(G,M,np.full(p,r),np.zeros(p))/s
ell=lambda n: max(1.0,np.log(np.log(n))/np.log(np.log(1000)))
def add_dict(W,ref,k=8):
    a1=ecdf(ref[:,0],W[:,0]); a2=ecdf(ref[:,1],W[:,1]); w3=W[:,2]
    return np.column_stack([np.ones(len(W)),a1,a2,w3,bs(a1,k)[:,1:],bs(a2,k)[:,1:],a1*a2,a1*w3,a2*w3])
lg=LAWS[law][0]; g1=ex(lg()); Wq=np.column_stack([W1,W2,W3]); rng=np.random.default_rng(5)
def gfun(W):
    w1,w2,w3=W[:,0],W[:,1],W[:,2]
    if law=="DL": return ex(0.3+0.9*w1-0.7*w2+0.8*w1*w2+0.3*w3+0.6*np.sin(np.pi*w1))
    if law=="NA": return ex(0.2+0.5*w1-0.4*w2+1.6*w1*w2*(2*w3-1))
res={}
for n in (1000,2000,4000):
    m=int(0.9*n); J=max(4,int(m**0.2))
    for rep in range(R):
        W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)]); A=rng.binomial(1,gfun(W))
        for dname,mk in (("sieve",lambda X: cos_dense(X,W,J)),("additive",lambda X: add_dict(X,W))):
            Bs=mk(W); Bq=mk(Wq)
            for arm,pa in ((1,g1),(0,1-g1)):
                ah=Bq@fit_scalar(Bs*(A==arm)[:,None],Bs,c1,ell(m))
                e=np.sqrt(np.sum(pw*pa*(ah-1/pa)**2)/np.sum(pw/pa)); res.setdefault((dname,arm,n),[]).append(e)
for dname in ("sieve","additive"):
    for arm in (1,0):
        e=[np.mean(res[(dname,arm,n)]) for n in (1000,2000,4000)]
        sl=np.polyfit(np.log([1000,2000,4000]),np.log(e),1)[0]
        sd=[np.std(res[(dname,arm,n)])/np.sqrt(R) for n in (1000,2000,4000)]
        print(f"{law} c1={c1} {dname:8s} arm={arm} err={[round(x,3) for x in e]} mcse={[round(x,3) for x in sd]} slope={sl:+.3f}")
