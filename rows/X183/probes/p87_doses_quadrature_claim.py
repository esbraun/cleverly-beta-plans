"""Group D: own high-resolution quadrature for navigation_doses_truth, to test the docstring's
'doubling every node count moves no value by more than 1e-9' claim (12-node GH in W).
Independent implementation (no library helpers)."""
import numpy as np
from cleverly.datasets import navigation_doses_truth, DOSE_PLANS
def expit(x): return 1/(1+np.exp(-x))
def ps(w0,w1,w2,H,M):
    h=H-4; m=(M-40)/10
    return expit(-0.2-0.6*w0+0.3*w1-0.3*w2+0.3*h+0.25*m+0.35*h*m-0.1*h**2)
def resid_rule(kink,nodes):
    x,v=np.polynomial.legendre.leggauss(nodes); out=[]
    k=np.clip(kink,-10,10)
    for a,b in ((-10.0,k),(k,10.0)):
        pts=a+(b-a)/2*(x+1); wts=(b-a)/2*v*np.exp(-pts**2/2)/np.sqrt(2*np.pi); out.append((pts,wts))
    return np.concatenate([out[0][0],out[1][0]]),np.concatenate([out[0][1],out[1][1]])
def plan_mean(plan,gh,nl):
    z,wz=np.polynomial.hermite_e.hermegauss(gh); wz=wz/wz.sum(); tot=0.0
    hs=plan.get("navigator_hours"); ms=plan.get("pharmacist_minutes")
    for i in range(gh):
        for j in range(gh):
            for k in range(gh):
                w0,w1,w2=z[i],z[j],z[k]; mh=4+0.5*w0-0.3*w1; mm=40+4*w0+3*w2
                kh=(hs[1]-hs[0]-mh) if hs else 0.0; km=((ms[1]-ms[0]-mm)/10) if ms else 0.0
                eh,vh=resid_rule(kh,nl); em,vm=resid_rule(km,nl)
                H=mh+eh; M=mm+10*em
                if hs: H=np.where(H+hs[0]<=hs[1],H+hs[0],H)
                if ms: M=np.where(M+ms[0]<=ms[1],M+ms[0],M)
                tot+=wz[i]*wz[j]*wz[k]*(vh@ps(w0,w1,w2,H[:,None],M[None,:])@vm)
    return tot
lib=navigation_doses_truth()
for gh,nl in ((12,32),(24,64),(40,64)):
    print(f"GH={gh} GL={nl} per side:")
    vals={nm:plan_mean(pl,gh,nl) for nm,pl in DOSE_PLANS.items()}
    for nm,v in vals.items(): print(f"   ey_policy[{nm}]: own={v:.12f} lib={lib[f'ey_policy[{nm}]']:.12f} diff={lib[f'ey_policy[{nm}]']-v:.2e}")
