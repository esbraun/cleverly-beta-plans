# Shared helpers for the rev-3 prototypes. Loads the rev-2 helpers (quadrature grid, laws, B-spline
# and cosine dictionaries, A.2 coordinate descent) and adds: the default theorem tuning with the
# rev-3 c1 grid chosen by 5-fold inner CV on the held-out Riesz loss (warm start along the grid),
# the rev-1 additive dictionary, samplers for laws DL and NA, and the declared FLEX learner with a
# vanishing penalty (summed loss plus (lam/2)||beta||^2, lam = 1e-3, i.e. 5e-4/n per observation) and
# the rev-3 knot rule k(m) = max(0, floor(m^(1/5)) - 3) on the training size m.
import os, numpy as np
from scipy.stats import norm
from scipy.optimize import minimize
os.chdir('/home/user/cleverly-beta-plans/rows/R1/proto/rev2')
exec(open('cosine.py').read().split("for law in")[0])
GRID=(1.25,1.0,0.75,0.5,0.375,0.25)
ell=lambda n: max(1.0,np.log(np.log(n))/np.log(np.log(1000)))
def _scale(B):
    s=np.sqrt(np.mean(B**2,0)); s[s==0]=1; return s
def path(B,Bstar,grid=GRID):
    """Scalar-penalty fits along the grid (largest penalty first, warm started); returns {c1: coef} in
    the unscaled coordinates."""
    s=_scale(B); Bt=B/s; Bst=Bstar/s; n,p=Bt.shape; G=Bt.T@Bt/n; M=Bst.mean(0)
    base=ell(n)*norm.ppf(1-0.1/(2*p))/np.sqrt(n); rho=np.zeros(p); out={}
    for c1 in sorted(grid,reverse=True):
        rho=lasso(G,M,np.full(p,c1*base),rho); out[c1]=rho/s
    return out
def cv_fit(B,Bstar,rng,grid=GRID,K=5):
    """Default tuning: c1 by K-fold inner CV of the held-out Riesz loss mean[(b'rho)^2 - 2 b*'rho];
    returns (selected c1, {c1: coef on the full training rows})."""
    n=len(B); f=rng.permutation(n)%K; loss={c:0.0 for c in grid}
    for u in range(K):
        tr=f!=u; ho=~tr; fits=path(B[tr],Bstar[tr],grid)
        for c,rho in fits.items():
            loss[c]+=np.sum((B[ho]@rho)**2-2*Bstar[ho]@rho)
    sel=min(loss,key=loss.get); return sel,path(B,Bstar,grid)
def add_dict(X,ref,k=8):
    a1=ecdf(ref[:,0],X[:,0]); a2=ecdf(ref[:,1],X[:,1]); w3=X[:,2]
    return np.column_stack([np.ones(len(X)),a1,a2,w3,bs(a1,k)[:,1:],bs(a2,k)[:,1:],a1*a2,a1*w3,a2*w3])
def gfun(W,law):
    w1,w2,w3=W[:,0],W[:,1],W[:,2]
    if law=="DL": return ex(0.3+0.9*w1-0.7*w2+0.8*w1*w2+0.3*w3+0.6*np.sin(np.pi*w1))
    return ex(0.2+0.5*w1-0.4*w2+1.6*w1*w2*(2*w3-1))
def qlin(W,A,law):
    w1,w2,w3=W[:,0],W[:,1],W[:,2]
    if law=="DL": return -0.4+0.8*A+0.7*w1+0.9*w2**2-0.7*A*w2+0.4*w3+0.6*w1*w2
    s=2*w3-1; return -0.3+0.7*A+0.5*w1+0.4*w2+1.4*w1*w2*s-0.8*A*w1*w2*s
def sample(m,law,rng):
    W=np.column_stack([rng.uniform(-1,1,m),rng.uniform(-1,1,m),rng.binomial(1,.5,m)])
    A=rng.binomial(1,gfun(W,law)); Y=rng.binomial(1,ex(qlin(W,A,law))).astype(float); return W,A,Y
Wq=np.column_stack([W1,W2,W3])
def relerr(ah,pa):   # relative L2 error of an arm representer in the weighted norm E[1(A=a)(.)^2]
    return np.sqrt(np.sum(pw*pa*(ah-1/pa)**2)/np.sum(pw/pa))
def flex_k_rev2(n): return max(3,int(n**0.2)+1)          # rev-2 knot rule (B-2 evidence only)
def flex_k(m):                                             # rev-3 rule on the training size m: 0, 1, 2 at m < 1,024, < 3,125, < 7,776
    k=int(round(m**0.2)); k=k-1 if k**5>m else k; return max(0,k-3)
def flex_basis(X,ref,k):
    a1=ecdf(ref[:,0],X[:,0]); a2=ecdf(ref[:,1],X[:,1])
    T=np.einsum('ni,nj->nij',bs(a1,k),bs(a2,k)).reshape(len(X),-1)
    return np.column_stack([T*(X[:,2]==0)[:,None],T*(X[:,2]==1)[:,None]])
def ridge_logit(B,y,w=None,lam=1e-3,iters=100):
    """argmin sum_i w_i loss_i + (lam/2)||beta||^2 by Newton (w = 1: the summed loss)."""
    w=np.ones(len(y)) if w is None else w; beta=np.zeros(B.shape[1])
    for _ in range(iters):
        p=ex(B@beta); H=(B*(w*p*(1-p))[:,None]).T@B+lam*np.eye(B.shape[1])
        st=np.linalg.solve(H,B.T@(w*(y-p))-lam*beta); beta+=st
        if np.max(np.abs(st))<1e-9: break
    return beta
def main_terms_limit(law):
    """Population limit of the main-terms logistic Q on the quadrature grid, per arm."""
    lg,lq=LAWS[law]; g1=ex(lg()); Q=lambda A: ex(lq(A))
    X=lambda A: np.column_stack([np.ones_like(W1),np.full_like(W1,A),W1,W2,W3])
    def nll(beta):
        s=0
        for A,pa in ((1,g1),(0,1-g1)):
            p=ex(X(A)@beta); y=Q(A); s-=np.sum(pw*pa*(y*np.log(p)+(1-y)*np.log(1-p)))
        return s
    beta=minimize(nll,np.zeros(5),method='BFGS').x; return {1:ex(X(1)@beta),0:ex(X(0)@beta)}
def variances(law):
    lg,lq=LAWS[law]; g1=ex(lg()); Q1,Q0=ex(lq(1)),ex(lq(0)); ate=np.sum(pw*(Q1-Q0))
    V=np.sum(pw*((Q1-Q0-ate)**2+Q1*(1-Q1)/g1+Q0*(1-Q0)/(1-g1)))
    V1=np.sum(pw*((Q1-np.sum(pw*Q1))**2+Q1*(1-Q1)/g1)); V0=np.sum(pw*((Q0-np.sum(pw*Q0))**2+Q0*(1-Q0)/(1-g1)))
    return {'ey1':V1,'ey0':V0,'ate':V}
