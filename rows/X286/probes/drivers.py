import numpy as np
from scipy.special import expit, logit
from tests.studies import missingness_tilt_law as L
x,w=np.polynomial.hermite_e.hermegauss(80); w=w/np.sqrt(2*np.pi)
def curves(gamma,weighted):
    """unnormalized pieces at each atom: residual block R by arm, m1,m0,g, prob"""
    out=[]
    for w2 in(0.,1.):
        v=np.full_like(x,w2);m={a:L.tilted_arm(a,gamma,x,v) for a in(0,1)};g1=L.propensity(x,v)
        om=L.weight(x,v) if weighted else np.ones_like(x)
        for a in(1,0):
            g=g1 if a else 1-g1;q=L.outcome(a,x,v);p=L.response(a,x,v);h=expit(logit(q)+gamma)
            k=p+(1-p)*h*(1-h)/(q*(1-q))
            for d,y,pr in((0,0,1-p),(1,1,p*q),(1,0,p*(1-q))):
                out.append((np.full_like(x,a),d*k*(y-q)/p+(q-h)*(d-p),m[1],m[0],g1,om,.5*w*g*pr))
    return [np.concatenate(z) for z in zip(*out)]
def shapes(gamma,weighted=False):
    A,R,m1,m0,g,om,P=curves(gamma,weighted);om=om/(P@om);t=L.truths(gamma,weighted=weighted)
    D1=m1-t["ey1"]+A/g*R;D0=m0-t["ey0"]+(1-A)/(1-g)*R
    ps=P@(om*g);DO=np.where(A==1,m1,m0)-t["ey_obs"]+R
    att=(A*(m1-m0-t["att"])+g*(A*R/g-(1-A)*R/(1-g)))/ps
    C={"ey1":D1,"ey0":D0,"ate":D1-D0,"att":att,"rr":D1/t["ey1"]-D0/t["ey0"],"ey_obs":DO,"par":DO-D0}
    r={}
    for n,c in C.items():
        c=om*c; assert abs(P@c)<1e-9,(n,P@c)
        s=np.sqrt(P@c**2);r[n]=(P@c**3/s**3,P@c**4/s**4-3)
    return r
if __name__=="__main__":
    grid=np.round(np.arange(-1,2.0001,.05),2)
    for W in(False,True):
        S={g:shapes(g,W) for g in [*grid,-2.,-1.5,3.,5.]}
        for n in S[1.0]:
            for i,l in((0,"|skew|"),(1,"exkurt")):
                f=lambda g:abs(S[g][n][i])
                a=max(f(g) for g in(-1.,1.,2.));m=max(grid,key=f)
                print("wt" if W else "  ",f"{n:6} {l}: anchors max {a:.3f}; range max {f(m):.3f} at {m}; -2 {f(-2.):.3f} -1.5 {f(-1.5):.3f} 3 {f(3.):.3f} 5 {f(5.):.3f}", "" if f(m)<=a+1e-9 else "<-- interior exceeds")
