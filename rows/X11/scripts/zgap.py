import numpy as np
from scipy.special import expit
from scipy.stats import norm
w1=np.linspace(-1,1,40001)
def g1(w1,w2): return expit(0.3*w1-0.2*w2)
def q1(a,w1): return expit(0.2+0.6*a-1.2*w1)
def Q(a,z,w1,w2): return expit(0.2+0.5*w1-0.3*w2+0.3*z+a*(0.1+w1-0.6*z))
def E(f): return sum(0.5*np.trapezoid(f(w2),w1)/2 for w2 in (0,1))
n=2000
for z in (0.0,1.0):
    qz=lambda a: q1(a,w1) if z==1 else 1-q1(a,w1)
    dopt=lambda w2:(Q(1,z,w1,w2)>Q(0,z,w1,w2))
    tot=lambda a,w2: q1(a,w1)*Q(a,1,w1,w2)+(1-q1(a,w1))*Q(a,0,w1,w2)
    dbl=lambda w2:(tot(1,w2)>tot(0,w2))
    v=lambda d: E(lambda w2: np.where(d(w2),Q(1,z,w1,w2),Q(0,z,w1,w2)))
    vo,vb=v(dopt),v(dbl)
    def var(d):
        psi=v(d)
        def f(w2):
            dd=d(w2); q=np.where(dd,Q(1,z,w1,w2),Q(0,z,w1,w2))
            g=np.where(dd,g1(w1,w2),1-g1(w1,w2)); qq=np.where(dd,qz(1),qz(0))
            return q*(1-q)/(g*qq)+(q-psi)**2
        return E(f)
    sd=np.sqrt(var(dopt)); se=sd/np.sqrt(n); gap=vo-vb
    share=E(lambda w2:(dopt(w2)!=dbl(w2)).astype(float))
    miss=norm.cdf(-1.96+gap/se)+norm.cdf(-1.96-gap/se)
    print(f"z={z:g} Psi_opt={vo:.5f} Psi_blind={vb:.5f} gap={gap:.5f} disagree={share:.3f} SE={se:.4f} gap/SE={gap/se:.2f} per-draw miss={miss:.3f}")
print("other-level rule:")
for z in (0.0,1.0):
    zo=1-z
    v=lambda d: E(lambda w2: np.where(d(w2),Q(1,z,w1,w2),Q(0,z,w1,w2)))
    dopt=lambda w2:(Q(1,z,w1,w2)>Q(0,z,w1,w2)); doth=lambda w2:(Q(1,zo,w1,w2)>Q(0,zo,w1,w2))
    gap=v(dopt)-v(doth)
    qz=lambda a: q1(a,w1) if z==1 else 1-q1(a,w1)
    psi=v(dopt)
    def f(w2):
        dd=dopt(w2); q=np.where(dd,Q(1,z,w1,w2),Q(0,z,w1,w2))
        g=np.where(dd,g1(w1,w2),1-g1(w1,w2)); qq=np.where(dd,qz(1),qz(0))
        return q*(1-q)/(g*qq)+(q-psi)**2
    se=np.sqrt(E(f)/n)
    print(f"z={z:g} gap={gap:.5f} gap/SE={gap/se:.2f}")
