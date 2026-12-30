import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
import trial
r=np.random.default_rng(20712)
for m,F,h in [(2,2,3),(2,4,1),(3,3,2),(30,4,1)]:
    f=np.repeat(np.arange(F+h),2*m)
    n=len(f); k=2*m*F
    a=np.arange(n)%2
    y=5+a+r.uniform(-3**.5,3**.5,n)
    z=pd.DataFrame(dict(y=y,a=a,x=np.arange(n),w=1.*(f<F)))
    u=y[:k].reshape(F,m,2)
    d=np.diff(u.mean(1)).ravel()
    R=u-u.mean(1,keepdims=True)
    var=n/(n-1)*(4*(R**2).sum()/(1-1/m)+2*m*sum((d-d.mean())**2)/(1-1/k))/k**2
    for t in ([n,k] if k>=10 else [n]):
        e=list(fit(z[:t],f[:t],msm=model,fluctuation="linear").estimates.values())[1]
        print(t,k,e.inference,np.round([d.mean(),e.psi,var,e.variance,e.effective_df,
              e.deciding[0].row_count,(e.ci[1]-e.psi)/e.variance**.5],6),flush=True)
