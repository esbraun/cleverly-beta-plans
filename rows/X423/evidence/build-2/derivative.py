"""Collaborative derivative route with a fixed pair of propensity arrays."""
from routes import CTMLE, LogisticRegression, pd, np, Clock, provenance,dumps,digest,warnings
provenance.datetime=Clock
r=np.random.default_rng([77,1])
w=r.normal(size=240)
a=r.binomial(1,1/(1+np.exp(-1.2*w)))
y=r.binomial(1,1/(1+np.exp(-.5+a*.6+w+.8*a*w*w)))
d=pd.DataFrame(dict(Y=y,A=a,W=w,wt=1.0))
def estimate(x,rule):
    g=1/(1+np.exp(-.6*x.W.to_numpy()))
    lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-10)
    return CTMLE(strategy="derivative",cross_fit=False,stopping=rule,random_state=7,
        treatment_candidates=[g,.5+.8*(g-.5)],outcome_learner=lr,treatment_learner=lr,
        simultaneous=False,estimands=("ate",)).fit(x,outcome="Y",treatment="A",covariates=["W"],weights="wt").single()
for rule in ("scaled_var","sample_size"):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter('always')
        f=estimate(d,rule)
    print(rule,digest(dumps(f)),digest(repr([(w.category.__name__,str(w.message)) for w in seen]).encode()))
    for extra in (d.iloc[:60],d.nlargest(60,'W')):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            other=estimate(pd.concat([d,extra.assign(wt=0.)],ignore_index=True),rule)
        e=f.estimates["ate"]
        print("ATE",abs(other.estimates["ate"].psi-e.psi)/e.std_error,"SE")
