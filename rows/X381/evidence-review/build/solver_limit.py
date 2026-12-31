# draw 462 of fuzz.py (seed 11, difference): is the pair's own equation left open by the solver, not by the span?
from lib import *
for it in (462,67):
    rng=np.random.default_rng([11,it]); j=int(rng.choice([20,40,80])); h,a,b,r=balanced(j)
    L=rng.choice([0,1,30,1e3,1e5]); slope=rng.choice([1.,1.,1.,-1.,.5]); g=10**rng.uniform(-7,-3)
    s=L+.5*h; base=(L+(1+g)*(s-L)) if slope==1 else slope*s
    delta=10**rng.uniform(-16,-9)*rng.choice([1,max(L,1)]); z=base+delta*b
    wt=np.where(h,1.,10**rng.choice([0,0,3,4])); y=.5+.15*(2*a-1)*b+r*np.where(h,rng.choice([.05,1e-6,0]),.05)
    m=int(rng.integers(0,4))
    if m: y[rng.choice(len(y),m)]+=10**rng.uniform(-16,-3)
    d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=np.arange(len(y))//16,wt=wt))
    kw=dict(cluster='psu',weights='wt',q_bounds=(0.,1.),treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=DummyRegressor(strategy='constant',constant=.5),cross_fit=True,n_folds=5,random_state=1)
    keep=[]; f=ec._target_scores; ec._target_scores=lambda *x,**k: keep.append(f(*x,**k)) or keep[-1]
    print(TREE,it,read(d,**kw)); ec._target_scores=f
    if keep:
        p=keep[0].pooled; gap=s-z; H=(p.weight_t-p.weight_r)
        print('  open equation of the pair',2*np.mean(H*gap*(p.y-np.where(a==1,p.q_t,p.q_r))),'score_norm',p.score_norm,'2*delta*.3/2',.3*delta*2)
