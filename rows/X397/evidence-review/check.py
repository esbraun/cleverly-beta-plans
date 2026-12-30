import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
if len(sys.argv)>1: import trial
def show(z,f):
    e=list(fit(z,f,msm=model,fluctuation="linear").estimates.values())[1]
    c=e.deciding[0]
    print(len(f),e.inference,*np.round([e.psi,e.variance,c.deciding_df,c.row_count,c.design.unestimable_shares(c.coefficients)[0]],8),e.stamped_df,np.round(e.ci,6) if e.supplies_inference else "-",flush=True)
r=np.random.default_rng(32025)
f=r.permutation(np.arange(90)%10)
a=r.integers(2,size=90)
show(pd.DataFrame(dict(y=5+a+r.uniform(-1.73,1.73,90),a=a,x=np.arange(90),w=1.)),f)
for m,F,h in [(1,20,0),(2,2,3),(2,4,1),(30,4,1)]:
    f=np.repeat(np.arange(F+h),2*m)
    a=np.arange(len(f))%2
    z=pd.DataFrame(dict(y=5+a+r.uniform(-3**.5,3**.5,len(f)),a=a,x=np.arange(len(f)),w=1.*(f<F)))
    show(z,f)
    if h and sum(f<F)>=10: show(z[f<F],f[f<F])
