import warnings,sys
warnings.simplefilter('ignore')
sys.path.append('plans/rows/X359/evidence')
import measure as m
from sklearn.dummy import DummyClassifier
from form import *
rng=np.random.default_rng(359)
def one(n,lib):
    z=rng.choice([-1,1],n); v=rng.normal(size=n); rich=rng.random(n)<.1
    w=np.where(rich,9.,1.); p=.5+.1*z; a=rng.binomial(1,p)
    y=rng.binomial(1,.5+.48*z*(~rich))
    x=np.c_[np.ones(n),v];g=np.c_[1-p,p];q=np.full_like(g,.5)
    if lib:
        f=m.pd.DataFrame(dict(a=a,v=v,y=y,p=p,b=1-p,w=w))
        for gd in [(),('Q','g')]:
            est=m.DRTMLE(outcome_learner=DummyClassifier(strategy="prior"),guard=gd,**m.reduced('linear'),cross_fit=False,simultaneous=False,random_state=359,effect_modification=m.EffectModification(m.Linear(['v']),m.Modifiers(['v']),'difference'))
            r=est.fit(f,outcome='y',treatment='a',covariates=['v'],weights='w',mechanism_law='target',treatment_probabilities={0:'b',1:'p'}).single()
            e=next(iter(r.estimates.values()))
            print(gd,e.psi,e.plugin_std_error,e.support.label,flush=True)
            if not gd:
                t=next(iter(r.fluctuations.values())).targeted
                q=np.column_stack([t.arms[k] for k in range(2)])
    b,r,d,u,*_=fit(x,a,y,g,q,w,solve=not lib)
    return [b[0],r[0],d[:,0].std()/np.sqrt(n),u[:,0].std()/np.sqrt(n)]
print('library Q',one(10000,True))
b,r,s,t=np.array([one(2000,False) for _ in range(500)]).T
print('sd ratio, mean se ratio',r.std()/b.std(),t.mean()/s.mean())
print('limit',np.sqrt(1+(.24**2-2*.24*.048)/.25))
