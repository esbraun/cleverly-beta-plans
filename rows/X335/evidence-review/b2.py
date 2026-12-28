"""Uncentred term against the covariance it estimates: the constructed law, then random laws of the plan's enumeration."""
import itertools, contextlib, io, numpy as np
for V in (3,5,10):
    m=[]
    for z in itertools.product((-1,1),repeat=V):
        d=lambda s:(1+np.prod(s))/2
        m.append((d(z[1:])-d(z[2:]))*(d(z[:1]+z[2:])-d(z[2:])))
    print("parity rule: folds",V,"covariance 0, mean raw C",round(np.mean(m)*(1-1/V),4))
with contextlib.redirect_stdout(io.StringIO()): import enumerate_identity as E
A1=np.array([[E.ALL[(i,j)] for j in range(16)] for i in range(16)]); A0=np.array([E.ALL[(i,)] for i in range(16)])
def law(q,pl):
    b=E.b; return np.array([b(E.G1,a)*b(pl[a],l)*b(E.G2[l],c)*b(q[a,l,c],y) for a,l,c,y in E.ROWS])
def terms(P):
    M1=A1@P; M0=A0@P; I=np.arange(16)
    # u,v,w: trained without v is (u,w); without u is (v,w); without both (w,)
    X=A1.transpose(0,2,1)                                   # X[u,v,w] = D(train u,w) at v
    Fv=X-M1[:,None,:]; Tv=(X-A0.T[None])-(M1[:,None,:]-M0[None,None])
    raw=X-A0.T[None]
    w=P[:,None,None]*P[None,:,None]*P[None,None]
    s=lambda T:(w*T*T.transpose(1,0,2)).sum()
    return s(Fv),s(Tv),s(raw),(w*Fv**2).sum()
q0=np.array([[[E.QY(a,l,c) for c in (0,1)] for l in (0,1)] for a in (0,1)])
print("plan's law",terms(law(q0,E.PL)))
g=np.random.default_rng(335); R=[]
for _ in range(20000):
    base,scale=g.uniform(.1,.9),g.uniform(0,.5)
    q=np.clip(base+scale*g.uniform(-1,1,(2,2,2)),.01,.99); R.append(terms(law(q,g.uniform(.1,.9,2))))
R=np.array(R); d=(R[:,2]-R[:,0])/R[:,3]
print("identity max error",abs(R[:,0]-R[:,1]).max())
print("(raw - covariance)/Var(F): min, 1%, median, 99%, max",np.quantile(d,[0,.01,.5,.99,1]).round(4),"share below 0",(d<0).mean())
