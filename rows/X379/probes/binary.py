from retry import *
from visible import frame,CTMLE,ParametricOutcome
import warnings
warnings.simplefilter("ignore")
for trial in (False,True):
    if trial: install()
    for seed in range(10):
        rescues.clear()
        g=np.random.default_rng(seed)
        x=g.normal(size=4000)
        a=g.binomial(1,expit(x))
        import pandas as pd
        df=pd.DataFrame(dict(X=x,A=a,Y=g.binomial(1,expit(-4+.1*x+.2*a))))
        try:
            r=CTMLE(strategy='oat',outcome_learner=ParametricOutcome(),treatment_learner=M(),
                cross_fit=False,simultaneous=False,estimands=('ey0','ey1','ate','rr','or'),
                random_state=0).fit(df,outcome='Y',treatment='A').single()
            print(trial,seed,len(rescues),r['ate'].inference,[(e,r[e].psi,r[e].ci) for e in ('ate','rr','or')])
        except Exception as err: print(trial,seed,len(rescues),type(err).__name__,str(err)[:75])
g=np.random.default_rng(0)
x=g.normal(size=400)
a=g.binomial(1,expit(x))
for s in (.1,.001):
    z=M().design_matrix(expit(-9+s*x))
    v=z[:,1]
    m=v.mean()
    scale=v.std()
    B=basis(v,m,scale,3)
    b,d=p.logistic_newton(B,a,np.ones(400),label='check')
    P=np.polynomial.Polynomial
    raw=P(b)(P([-m/scale,1/scale])).coef
    print('conversion',s,max(abs(z@raw-B@b)),max(abs(expit(z@raw)-expit(B@b))))
