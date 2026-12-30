"""Exact finite law, declared g, a wrong Q-bar and a wrong fixed Q_r. The test of section 4 asks: point = truth and curve = derivative of the estimator.
Which mutations of C does it see? shared = the mutation is in the one array that the point and the curve both read."""
import itertools,numpy as np
ex=lambda x:1/(1+np.exp(-x))
r=np.random.default_rng(3);W=np.arange(4);pw=np.array([.1,.2,.3,.4]);g=np.array([.3,.5,.6,.8]);m=np.array([[.2,.4,.3,.7],[.6,.5,.8,.4]])
O=np.array(list(itertools.product(W,(0,1),(0,1))));w,a,y=O.T
p0=pw[w]*np.where(a==1,g[w],1-g[w])*np.where(y==1,m[a,w],1-m[a,w])
phi=np.c_[np.ones(4),[0.,1.,1.,2.]];q=r.normal(size=(2,4));Qr=r.normal(size=(2,4,2))*.3;G=np.array([1-g,g]);s=[-1,1]
def C(mut):
    k={"sign of an arm":[1,1],"scale":[-3,3],"none left":[0,0]}.get(mut,s)
    return sum(k[b]*Qr[b][w]/G[b][w][:,None]*((a==b)-G[b][w])[:,None] for b in(0,1))
def T(p,cp,curve=None):
    H=np.array(s)[a][:,None]*phi[w]/G[a,w][:,None];e=np.zeros(2)
    for _ in range(60):
        Q=ex(q[a,w]+H@e);e+=np.linalg.solve((H*(p*Q*(1-Q))[:,None]).T@H,H.T@(p*(y-Q)))
    Qs=[ex(q[b][w]+s[b]*(phi/G[b][:,None]@e)[w]) for b in(0,1)];t=Qs[1]-Qs[0];Mi=np.linalg.inv((phi[w]*p[:,None]).T@phi[w])
    b=Mi@(phi[w].T@(p*t))-Mi@(cp.T@p)
    if curve is None: return b
    return b,(phi[w]*(t-phi[w]@b)[:,None]+H*(y-ex(q[a,w]+H@e))[:,None]-curve)@Mi.T
tr=np.linalg.solve((phi*pw[:,None]).T@phi,phi.T@(pw*(m[1]-m[0])))
for name,cp,cc in(("right",C(""),C("")),("C left out of the curve",C(""),C("none left")),("C left out of the point",C("none left"),C("")),("both left out",C("none left"),C("none left")),("sign of an arm, shared",C("sign of an arm"),C("sign of an arm")),("scale, shared",C("scale"),C("scale")),("sign of an arm, curve only",C(""),C("sign of an arm"))):
    b,E=T(p0,cp,cc);h=1e-5;d=np.array([(T((1-h)*p0+h*(np.arange(len(p0))==i),cp)-T((1+h)*p0-h*(np.arange(len(p0))==i),cp))/(2*h) for i in range(len(p0))])
    print(f"{name:28s} |point - truth| {abs(b-tr).max():.0e}  |curve - derivative| {abs(E-d).max():.0e}")
