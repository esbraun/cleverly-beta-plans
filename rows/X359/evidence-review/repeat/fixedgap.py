from form import *
import sys,warnings
sys.path.append('plans/rows/X359/evidence')
import measure as m
from sklearn.dummy import DummyRegressor
warnings.simplefilter('ignore')
rng=np.random.default_rng(359)
def one(i,n=1000):
    p=rng.uniform(.45,.8,n);rare=rng.random(n)<.04;p[rare]=.05
    a=rng.binomial(1,p); y=.5+.6*(.6-p)+rng.uniform(-.1,.1,n)
    g=np.c_[1-p,p];x=np.c_[np.ones(n),rng.normal(size=n)]
    c=np.linalg.lstsq(np.c_[x,a],y,rcond=None)[0]
    q=np.full_like(g,.5)
    b,t,d,u,_,Q=fit(x,a,y,g,q,np.ones(n))
    _,r,_,v,*_=fit(x,a,y,g,Q,np.ones(n),nearest=False,solve=False)
    z=[not a[rare].any(),b[0],t[0],r[0],*np.array([d,u,v])[:,:,0].std(1)/np.sqrt(n)]
    if i<12:
        f=m.pd.DataFrame(dict(a=a,v=x[:,1],y=y,p=p,b=1-p))
        for gd in [(),('Q','g')]:
            est=m.DRTMLE(outcome_learner=DummyRegressor(strategy='constant',constant=.5),guard=gd,**m.reduced('linear'),cross_fit=False,simultaneous=False,random_state=359,q_bounds=(0.,1.),effect_modification=m.EffectModification(m.Linear(['v']),m.Modifiers(['v']),'difference'))
            res=est.fit(f,outcome='y',treatment='a',covariates=['v'],treatment_probabilities={0:'b',1:'p'}).single()
            e=next(iter(res.estimates.values()))
            z.extend([e.psi,e.plugin_std_error])
            if i==0:print(gd,e.support.label,e.inference,flush=True)
    return z
z=np.array([one(i) for i in range(12)])
print('ordinary error',abs(z[:,1]-z[:,7]).max())
for f in (z,z[z[:,0]>0]):
    b=f[:,[7,9,2,3]];s=f[:,[8,10,5,6]]
    print(len(f),'ordinary shipped nearest raw',np.mean(abs(b)<1.96*s,0),np.sqrt((b*b).mean(0)),flush=True)
z=np.vstack([z[:,:7],[one(i) for i in range(12,2000)]])
for f in (z,z[z[:,0]>0]):
    b=f[:,1:4];s=f[:,4:]
    print(len(f),'ordinary nearest raw',np.mean(abs(b)<1.96*s,0),np.sqrt((b*b).mean(0)),b.mean(0))
