import sys, time, resource, numpy as np, pandas as pd, cleverly
from cleverly.methods import RieszTMLEMethod
from sklearn.linear_model import LogisticRegression
n=int(sys.argv[1]); d=int(sys.argv[2]); mode=sys.argv[3]
rng=np.random.default_rng(0)
X=rng.normal(size=(n,d)); cols=[f"x{j}" for j in range(d)]
a=rng.binomial(1,1/(1+np.exp(-0.4*X[:,0])))
y=rng.binomial(1,1/(1+np.exp(-(0.5*a+0.3*X[:,1]))))
df=pd.DataFrame(X,columns=cols).assign(a=a,y=y)
st=cleverly.CausalStudy(df,design=cleverly.PointTreatment(outcome="y",treatment="a",adjustment=cols))
eff=st.identify(cleverly.ATE())
m=RieszTMLEMethod().with_overrides(outcome_learner=LogisticRegression(),random_state=0)
t=time.time()
if mode=="plan":
    p=eff.planned_fits(m); print(p)
else:
    try:
        r=eff.estimate(m); print(r.summary())
    except Exception as e: print(type(e).__name__, str(e)[:400])
print("secs",time.time()-t,"maxrss GB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
