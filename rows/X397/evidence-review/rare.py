import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
if len(sys.argv)>1: import trial
r=np.random.default_rng(39077)
f=np.repeat(np.arange(5),4)
a=np.arange(20)%2
out=np.zeros(4,int)
for j in range(100):
    u=r.uniform(-3**.5,3**.5,20)
    u=(2.5*((r.random(20)<.2)-.2)*(1-2*a)+.03*u)/np.sqrt(1.0009)
    z=pd.DataFrame(dict(y=5+a+u,a=a,w=1.*(f<2),x=np.arange(20)))
    e=list(fit(z,f,msm=model,fluctuation="linear").estimates.values())[1]
    if e.supplies_inference:
        lo,hi=e.ci
        hit=lo<=1<=hi
        err=abs(e.psi-1)
        q=(e.psi-lo if e.psi>1 else hi-e.psi)/np.sqrt(e.variance)
        out+=np.array([1,hit,err<=q*np.sqrt(.5),err<=max(.51,q*np.sqrt(e.variance))],int)
        if not hit and out[0]-out[1]==1:
            print(j,np.round([e.psi,e.variance,e.effective_df,lo,hi],6))
print(out)
