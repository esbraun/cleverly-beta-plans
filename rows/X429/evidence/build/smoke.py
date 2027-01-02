from types import SimpleNamespace
from scipy.optimize import brentq
from scipy.special import logit,expit
from norm import ip,norm,np,raw
from check import run

def root(a,g,h,w,*,bounds):
    x=h[:,0]
    def at(e): return np.clip(expit(logit(g)+e*x),*bounds)
    def score(e): return w@((a-at(e))*x)
    t=1/max(abs(x))
    while score(-t)*score(t)>0: t*=2
    e=brentq(score,-t,t,xtol=t*1e-15,maxiter=200)
    return SimpleNamespace(propensity=at(e),epsilon=np.array([e]),failure=None)
import time
start=time.process_time()
actual=ip._iptw_tilt
def bracket(a,g,h,w,scale,*,bounds):
    result=root(a,g,h,w,bounds=bounds)
    return result.propensity,result.epsilon,None
for c in (1e-4,1.,1e6):
    gaps=[]
    for i in range(20):
        ip._iptw_tilt=actual
        f,e,w=run(i,c)
        assert not w and f.extra["adaptive_iptw"].stop=="tolerance"
        ip._iptw_tilt=bracket
        b,z,v=run(i,c)
        assert not v and b.extra["adaptive_iptw"].stop=="tolerance"
        gaps.append(abs(e.psi-z.psi)/z.std_error)
    print(c,len(gaps),max(gaps))
ip._iptw_tilt=actual
print("CPU seconds",time.process_time()-start)
