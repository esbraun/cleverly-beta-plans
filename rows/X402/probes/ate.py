"""Ordinary ATE calls: fold against pooled targeting, folds drawn by the library."""
import sys; from lib import *
from sklearn.linear_model import LinearRegression
n,V,scheme,s0,R=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
st=collections.Counter();c=[];p=[];v=[]
for s in range(s0,s0+R):
    r=np.random.default_rng(s);x=r.normal(size=n);a=r.permutation(np.arange(n)%2);y=.5*x+a+r.normal(size=n)
    z=pd.DataFrame(dict(x=x,a=a,y=y))
    try: b=TMLE(n_folds=V,targeting_scheme=scheme,estimands=('ate',),outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),random_state=s,simultaneous=False,q_bounds=(-12.,12.)).fit(z,outcome='y',treatment='a',covariates=['x'])
    except Exception as e: st[type(e).__name__+str(e)[:80]]+=1; continue
    b=b.single() if hasattr(b,'single') else b; e=list(b.estimates.values())[0]
    st[e.inference+'|'+e.support.label]+=1;p.append(e.psi)
    if e.supplies_inference:c.append(e.ci[0]<=1<=e.ci[1]);v.append(e.variance)
print('ate',n,V,scheme,dict(st),'simvar %.5f meanvar %.5f cover %.3f of %d'%(np.var(p),np.mean(v),np.mean(c),len(c)))
