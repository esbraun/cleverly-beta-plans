"""In-memory experiment on complete declared draws only. Projection uses supplied P(A|W)."""
from ordinary import *
import inspect
import cleverly.effect_curves as ec
import cleverly.inference.influence as inf
import cleverly.targets.base as tb
from scipy.linalg import eigvalsh
history=[]
mode="raw"
g=.5
def trial(B,phi,e,w,total):
    A=phi.T@((w*total*e*(1-e))[:,None]*phi)/w.sum()
    A=(A+A.T)/2
    if mode=="truth":
        A=phi.T@((w*.5*e*(1-e))[:,None]*phi)/w.sum()
    m=eigvalsh(A,(B+B.T)/2)[0]
    floor=np.linalg.norm(w)/w.sum()
    k=1.
    if mode!="raw":
        while 1-k+k*m < floor and k>1e-15: k/=2
    history.append((m,k,np.sum((total<0)&(w>0))))
    return k*A+(1-k)*B if mode!="base" else B

def install():
    src=inspect.getsource(ec.score_assessment).replace("            calibration = -np.linalg.solve","            jacobian = trial(jacobian,phi,e,w,d_t+d_r)\n            calibration = -np.linalg.solve")
    exec("from __future__ import annotations\n"+src,ec.__dict__|dict(trial=trial),ns:={})
    ec.score_assessment=ns["score_assessment"]
    src=inspect.getsource(inf.effect_modification_coefficients)
    start=src.index("    lu, pivots")
    src=src[:start]+"""    J = fit.jacobian
    if not difference:
        J=trial(J,phi,e,w,predictions[:,t]+predictions[:,r]+residual/getg())
"""+src[start:].replace("fit.jacobian","J")
    exec("from __future__ import annotations\n"+src,inf.__dict__|dict(trial=trial,getg=lambda:g),ns:={})
    tb.effect_modification_coefficients=ns["effect_modification_coefficients"]

def scope(seed,n):
    rng=np.random.default_rng(seed)
    i=rng.integers(6,size=n)
    a=rng.integers(2,size=n)
    return pd.DataFrame(dict(S=s[i],A=a,Y=rng.binomial(1,q[i,a]),p0=.5,p1=.5))

if __name__=="__main__":
    warnings.simplefilter("ignore")
    install()
    for proj in (False,True):
        for n in (60,24000):
            try:
                z=fit(scope(392,n),True,proj,Fixed())
                b=slope(z,proj)
                print(proj,n,b.psi,b.std_error,b.ci,b.support.label,history[-1])
            except Exception as err: print(type(err).__name__,str(err)[:220])
