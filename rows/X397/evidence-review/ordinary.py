import sys,warnings
warnings.simplefilter("ignore")
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
for n in (90,100):
    count=np.zeros(6,int)
    for j in range(500):
        r=np.random.default_rng(32000+j)
        f=r.permutation(np.arange(n)%10)
        a=r.integers(2,size=n)
        m=np.bincount(2*f+a,minlength=20)
        if min(m)!=1 or sum(m==1)!=1: continue
        count[0]+=1
        z=pd.DataFrame(dict(y=5+a+r.uniform(-1.73,1.73,n),a=a,x=np.arange(n),w=1.))
        e=list(fit(z,f,msm=model,fluctuation="linear").estimates.values())[1]
        c=e.deciding[0]; d=c.design; b=c.coefficients
        v=d.units.quadratic(b[None]).sum()
        lost=max(b@l@b for l in d.lost)
        # arm-specific outcome variance contributions proportional to 1/g^2
        g=(a.sum()-m[1::2])/(n-n//10)
        u=np.where(a,1/g[f],1/(1-g[f]))**2
        frac=u[m[2*f+a]==1].sum()/u.sum()
        old=lost/v
        new=old/(1-20/n*(1-old/frac))
        if not e.supplies_inference: continue
        hit=e.ci[0]<=1<=e.ci[1]
        count[1:]+=np.array([1,hit,new>.01,hit and new>.01,old>.01],int)
        if new>.01 and count[3]==1: print(n,j,m.tolist(),old,new,e.ci)
    print(n,count,flush=True)
