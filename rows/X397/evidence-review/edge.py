import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
if len(sys.argv)>1: import trial
for k in (2,3,4):
    out=np.zeros(4,int)
    for j in range(100):
        r=np.random.default_rng(7300+j)
        f=np.r_[np.repeat(np.arange(20),2),np.zeros(k,int)]
        a=np.arange(len(f))%2
        y=5+a+2*(r.random(len(f))<.2)+r.uniform(-.001,.001,len(f))
        z=pd.DataFrame(dict(a=a,y=y,w=1.,x=np.arange(len(f))))
        e=list(fit(z,f,msm=model,fluctuation="linear").estimates.values())[1]
        if e.supplies_inference:
            hit=e.ci[0]<=1<=e.ci[1]
            out+=np.array([1,hit,abs(e.psi-1)<=1.96*np.sqrt(.64*sum((np.bincount(f)/len(f))**2*(1/(np.bincount(f)//2)+1/((np.bincount(f)+1)//2)))),e.variance<.04],int)
    print(k,out,flush=True)
