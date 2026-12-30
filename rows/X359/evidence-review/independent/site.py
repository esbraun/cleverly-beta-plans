import numpy as np, pandas as pd, warnings
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from tests.studies.drtmle_one_wrong import CubicLeastSquares
warnings.filterwarnings("ignore")
from scipy.special import expit
r=np.random.default_rng(359)
for n in (300,1000):
    count=np.zeros(4,int)
    for i in range(1000):
        w=r.normal(size=n)
        g=r.choice([.49,.50,.51,.80],n,p=[.32,.33,.34,.01])
        a=r.random(n)<g
        y=(r.random(n)<.5).astype(float)
        v=(r.random(n)<.05).astype(int)
        X=np.eye(2)[v]
        H=X*np.where(a,1/g,-1/(1-g))[:,None]
        t=H.T@y
        lo=H.clip(max=0).sum(0)
        hi=H.clip(min=0).sum(0)
        def bad(t): return np.any((t<=lo)|(t>=hi))
        if bad(t):
            count[0]+=1
            continue
        offset=np.log(y.mean()/(1-y.mean()))
        l,u=np.full(2,-50.),np.full(2,50.)
        for j in range(46):
            b=(l+u)/2
            z=H.T@expit(offset+H@b)<t
            l[z]=b[z]
            u[~z]=b[~z]
        R=X*(y-expit(offset+H@b))[:,None]
        for k,d in enumerate((3,1,0),1):
            C=0.
            for m,p,s in [(a,g,1),(~a,1-g,-1)]:
                B=np.vander(p,d+1,increasing=True)
                C+=s*((m-p)/p)@B@np.linalg.lstsq(B[m],R[m],rcond=None)[0]
            count[k]+=bad(t-C)
            if k==1 and n==1000 and count[1]==1: print(lo,t-C,hi)
            if k==1 and n==1000 and count[1]==1:
                from cleverly.fluctuation._score import separated_rows
                h=H@np.array([[1.,0.],[1.,1.]])
                ys=y-H@np.linalg.solve(H.T@H,C)
                print(ys.min(),ys.max(),separated_rows(h,ys,np.ones(n)).sum())
            if k==3 and count[1]==1 and n==1000:
                print(i)
                f=pd.DataFrame(dict(v=v,w=w,a=a*1.,y=y,p=g,q=1-g,s=g))
                for guard in [(),("Q","g")]:
                    fit=DRTMLE(outcome_learner=DummyClassifier(strategy="prior"),
                        reduced_outcome_learner=CubicLeastSquares(),guard=guard,
                        reduced_treatment_learner=LogisticRegression(),
                        reduced_mechanism_residual_learner=CubicLeastSquares(),
                        effect_modification=EffectModification(Linear(["v"]),Modifiers(["v"]),"difference"),
                        cross_fit=False,random_state=1,simultaneous=False).fit(
                        f,outcome="y",treatment="a",covariates=["v","w","s"],
                        treatment_probabilities={0:"q",1:"p"}).single()
                    print(guard,[(round(e.psi,4),e.inference) for e in fit.estimates.values()])
                count[1]+=10000
    count[1]%=10000
    print(n,count)
