"""_row_support against exact rational blocks and high-precision loadings (reviewer's own)."""
import numpy as np, time
from fractions import Fraction as F
from cleverly._model_scope import _row_support
def solve_basis(X):
    # greedy exact basis rows, coords C = X B^-1
    p=len(X[0]); basis=[]; red=[]
    for i,x in enumerate(X):
        r=list(x)
        for piv,q in red:
            if r[piv]!=0: f=r[piv]/q[piv]; r=[a-f*b for a,b in zip(r,q)]
        nz=[j for j in range(p) if r[j]!=0]
        if nz: red.append((nz[0],r)); basis.append(i)
        if len(basis)==p: break
    if len(basis)<p: return None
    M=[list(X[i])+[F(int(k==j)) for j in range(p)] for k,i in enumerate(basis)]
    for c in range(p):
        k=next(k for k in range(c,p) if M[k][c]!=0); M[c],M[k]=M[k],M[c]
        M[c]=[a/M[c][c] for a in M[c]]
        for k in range(p):
            if k!=c and M[k][c]!=0: M[k]=[a-M[k][c]*b for a,b in zip(M[k],M[c])]
    inv=[r[p:] for r in M]
    C=[[sum(x[k]*inv[k][j] for k in range(p)) for j in range(p)] for x in X]
    return C,inv
g=np.random.default_rng(7); t0=time.time(); n_ok=bad=0; many=0; shown=[]
while time.time()-t0<70:
    p=int(g.integers(2,6)); n=int(g.integers(p+1,16)); ncell=int(g.integers(1,3))
    v=g.integers(2,size=n); z=g.integers(-3,4,size=n); u=g.integers(2,size=n)
    pool=[np.ones(n),v,z,v*z,u,u*z,v*u,z*z,1-v,(1-v)*z,v*z*z]
    cols=g.choice(len(pool),p,replace=False)
    X=np.stack([np.stack([pool[c]*(1 if k==0 else int(g.integers(2)) or (j%2)) for j,c in enumerate(cols)],1) for k in range(ncell)],1).astype(float)
    w=g.integers(0,4,size=n).astype(float); m=g.integers(0,3,size=(n,ncell)).astype(float)
    shift=g.integers(3); T=np.eye(p)
    if shift: T=T+np.triu(g.integers(-2,3,size=(p,p)),1)       # recode within the column space
    if shift==2: T=T@np.diag(10.**g.integers(-4,5,size=p))
    TX=X@T
    slope=g.choice([.0625,.125,.25,.5,1.],size=(n,ncell))
    live=(w[:,None]>0)&(m>0)&np.any(X!=0,2)
    idx=np.argwhere(live)
    if len(idx)<p: continue
    # exact: float products above are exact small integers except scaling by powers of ten, kept as a separate exact factor
    base=[[F(int(a)) for a in X[i,k]@np.rint(T@np.diag(1/np.abs(np.diag(T)))) ] for i,k in idx] if shift!=2 else None
    if shift==2:
        U=np.rint(T@np.diag(1/np.diag(T))); base=[[F(int(a)) for a in X[i,k]@U] for i,k in idx]
    s=solve_basis(base)
    if s is None: continue
    C,inv=s; par=list(range(p))
    def fnd(a):
        while par[a]!=a: a=par[a]
        return a
    for r in C:
        nz=[j for j in range(p) if r[j]!=0]
        for j in nz[1:]: par[fnd(j)]=fnd(nz[0])
    comp=[fnd(next(j for j in range(p) if r[j]!=0)) for r in C]
    W=[F(w[i])*F(m[i,k])*F(slope[i,k]) for i,k in idx]
    # exact loading: x' (X'WX)^-1 in block coordinates; whole matrix is block diagonal, so one exact solve suffices
    q=[[sum(W[r]*C[r][a]*C[r][b] for r in range(len(C))) for b in range(p)] for a in range(p)]
    aug=[q[a]+[inv[j][a] for j in range(p)] for a in range(p)]
    for c in range(p):
        k=next(k for k in range(c,p) if aug[k][c]!=0); aug[c],aug[k]=aug[k],aug[c]
        aug[c]=[x/aug[c][c] for x in aug[c]]
        for k in range(p):
            if k!=c and aug[k][c]!=0: aug[k]=[x-aug[k][c]*y for x,y in zip(aug[k],aug[c])]
    Z=[r[p:] for r in aug]
    E=np.array([[sum(r[a]*Z[a][j] for a in range(p))!=0 for j in range(p)] for r in C])
    gr,sup,un=_row_support(TX.copy(),w,m,slope)
    got=np.array([sup[i,k] for i,k in idx]); gg=[gr[i,k] for i,k in idx]
    same=len(set(zip(comp,gg)))==len(set(comp))==len(set(gg))
    many+=len(set(comp))>1; n_ok+=1
    if un.any() or not same or (got!=E).any() or sup[~live].any():
        bad+=1; shown.append((cols.tolist(),n,int(shift),bool(un.any()),same,int((got!=E).sum())))
print('designs',n_ok,'with more than one block',many,'disagree',bad); print(shown[:8])
