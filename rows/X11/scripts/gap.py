import numpy as np
from scipy.special import expit
from scipy.stats import norm
w1=np.linspace(-1,1,40001)
def Q(a,w1,w2): return expit(0.2+0.5*w1-0.3*w2+a*(0.1+w1))
def g1(w1,w2): return expit(0.3*w1-0.2*w2)
def val(weight):
    num=den=0;var_terms=[]
    for w2 in (0,1):
        d=(Q(1,w1,w2)>Q(0,w1,w2)).astype(float)
        q=np.where(d==1,Q(1,w1,w2),Q(0,w1,w2))
        wt=weight(w1)
        num+=0.5*np.trapezoid(wt*q,w1)/2; den+=0.5*np.trapezoid(wt,w1)/2
    return num/den
def eic_sd(weight):
    psi=val(weight); Ew=0
    for w2 in (0,1): Ew+=0.5*np.trapezoid(weight(w1),w1)/2
    v=0
    for w2 in (0,1):
        d=(Q(1,w1,w2)>Q(0,w1,w2))
        q=np.where(d,Q(1,w1,w2),Q(0,w1,w2)); g=np.where(d,g1(w1,w2),1-g1(w1,w2))
        wt=weight(w1)/Ew
        v+=0.5*np.trapezoid(wt**2*(q*(1-q)/g+(q-psi)**2),w1)/2
    return np.sqrt(v)
one=lambda x:np.ones_like(x); wf=lambda x:1+1.5*(x>0)
p0=val(one); pw=val(wf); sd=eic_sd(wf)
print("Psi_d0=%.5f Psi_w=%.5f gap=%.5f sqrt(n)SD_w=%.4f"%(p0,pw,pw-p0,sd))
for n in (2000,):
    se=sd/np.sqrt(n); z=(pw-p0)/se
    pw_fail=norm.cdf(-1.96+z)+norm.cdf(-1.96-z)  # per-draw non-coverage prob
    print("n=%d SE=%.4f gap/SE=%.2f per-draw miss prob vs unweighted truth=%.3f"%(n,se,z,pw_fail))
