from routes import *
from tests.unit import _capability_sweep_support as s
warnings.simplefilter('ignore')
run('ipsi',lambda: TMLE(**s.linear_in_sample(incremental=[s.Incremental(.5),s.Incremental(2.)],
    estimands=('ey_ipsi','ate_ipsi'))).fit(s._linear_frame(),outcome='Y',treatment='A').single())
r=loads(dumps(one(1,n_folds=5,repeats=3)))
for i in range(3):
    a,w,b=replay(r,i)
    print('split',i,r.estimates['ate'].psi,r.repeats[i].psi['ate'],a['ate'].psi,b['ate'].ci,b['ate'].leverage.label_count)
for g in (.01,.2):
    r=one(1,cross_fit=False)
    q=one(1,cross_fit=False,g_bounds=(g,1-g))
    a,w,b=replay(r,g_bounds=(g,1-g),g_bounds_conditional=(g,1-g))
    print('bound',g,q.estimates['ate'].ci,b['ate'].ci)
rng=np.random.default_rng([427190731,82,51,73])
x=rng.normal(size=300)
d=pd.DataFrame(dict(X=x,A=rng.binomial(1,.14,300),Y=x+rng.normal(size=300),W=np.arange(300)%4))
from sklearn.linear_model import LinearRegression
for mode in ('weighted','reversed','units','tail','constant'):
    h=d.copy()
    if mode=='reversed': h=h.iloc[::-1].reset_index(drop=True)
    if mode=='units': h.Y=100*h.Y+7
    if mode=='tail': h.loc[1,'Y']=1e5
    if mode=='constant': h.Y=1.
    def fit():
        return TMLE(estimands=('ate',),cross_fit=False,simultaneous=False,random_state=427190731,
            outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
                h,outcome='Y',treatment='A',covariates=['X'],weights='W').single()
    run(mode,fit)
    if mode=='weighted':
        v=fit()
        run('refit',lambda:v.estimator.refit(v.data))
r=s.fit_missing()
n=r.nuisance
p=np.full_like(n.missingness,.9)
p[::6]=.12
a,_,b=replay(r,missingness=p,nuisance_bound=.15,alpha_sig=.1)
q=replace(r,repeats=(replace(r.repeats[0],nuisance=replace(n,missingness=p)),))
_,_,v=replay(q,nuisance_bound=.15,alpha_sig=.1)
print('override',a['ate'].ci,b['ate'].ci,v['ate'].ci)
