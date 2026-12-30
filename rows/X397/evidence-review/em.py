import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,np,pd,DummyRegressor
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from scipy.stats import t
if len(sys.argv)>1: import trial
for n in (20,):
    out=np.zeros(4,int)
    for j in range(100):
        r=np.random.default_rng(45000+j)
        x=r.normal(size=n)
        a=np.arange(n)%2
        y=5+a+r.normal(size=n)
        z=pd.DataFrame(dict(x=x,y=y,a=a,w=1.))
        b=fit(z,np.arange(n)//2,fluctuation="linear",
              outcome_learner=DummyRegressor(strategy="constant",constant=.275),
              effect_modification=EffectModification(Linear(["x"]),Modifiers(["x"])))
        e=list(b.estimates.values())[0]
        X=np.column_stack([np.ones(n),x])
        V=np.linalg.inv(X.T@X)
        u=2*(2*a-1)*(y-5.5)
        beta=V@X.T@u
        h=t.ppf(.975,n-2)*np.sqrt(V[0,0]*sum((u-X@beta)**2)/(n-2))
        out+=np.array([e.supplies_inference,e.supplies_inference and e.ci[0]<=1<=e.ci[1],
                       abs(beta[0]-e.psi)<1e-7,abs(beta[0]-1)<=h],int)
        if j==0: print(e.psi,beta[0],e.inference,h,flush=True)
    print(n,out,flush=True)
