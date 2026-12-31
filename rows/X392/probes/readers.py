"""Counterexamples and reader checks after the routing check."""
from routes import *
import routes as t
from cleverly.inference.results import smooth_contrast
from trial import scope
from sklearn.dummy import DummyClassifier
def event():
    rng=np.random.default_rng([392,17,18])
    v=rng.normal(size=200)
    a=rng.integers(2,size=200)
    return pd.DataFrame(dict(S=v,A=a,Y=rng.binomial(1,expit(-2.5+.5*v+a*(.2-.6*v))),p0=.5,p1=.5))
d=sample(5,600)
trial("walk",d,{},dict(targeting="one_step"))
trial("ten",d,{},dict(cross_fit=True,n_folds=10,outcome_by_arm=True))
trial("rare_fold",d.assign(S=(d.index<3).astype(float),V=d.S),{},dict(cross_fit=True,n_folds=5,targeting_scheme="fold"))
trial("zero_cluster",d.assign(C=d.index//10,w=(d.index>=10).astype(float)),dict(weights="w",cluster="C",mechanism_law="target"))
trial("few",d.assign(C=d.index//120),dict(cluster="C"))
trial("repeated_boot",d,{},dict(cross_fit=True,n_folds=5,repeats=2,n_bootstrap=3),routes=(True,))
trial("tiny",d.assign(S=d.S*1e-10),{},dict(outcome_learner=DummyClassifier()))
trial("allzero",d.assign(Y=0))
for t.enabled in [False,True]:
    for proj in (True,False):
        history.clear()
        z=studyfit(event(),proj,{},{} )
        b=rows(z,proj)[-1]
        print("event",t.enabled,proj,b.psi,b.inference,b.support.label,b.deciding[0].silent_share,history)
        try:
            if proj:
                z=loads(dumps(z))
                c=z.contrast(lambda p:p[-1],list(z.estimates))
            else:
                c=smooth_contrast(z.estimates,lambda p:p[-1],list(z.estimates)[-2:],n=200)
            print("derived",c.inference,c.supplies_inference)
        except Exception as e:print(type(e).__name__,str(e)[:100])
    history.clear()
    z=studyfit(d.assign(T=np.sin(d.S)),False,{},dict(cross_fit=True,n_folds=10),compare=True)
    b=rows(z,False)
    r=pickle.loads(pickle.dumps(z))
    assert all(np.array_equal(x.influence_curve,y.influence_curve) for x,y in zip(b,rows(r,False)))
    print("paired",t.enabled,[x.support.label for x in b],max(abs(b[0].influence_curve-b[3].influence_curve-b[-1].influence_curve)),history)
    z=studyfit(d.assign(Y=(d.S>0).astype(int)),True,{},dict(outcome_learner=DummyClassifier(),max_iter=1,tol=1e-14))
    for f in z.fluctuations.values():
        print("unsolved",t.enabled,f.converged,f.failure,f.projection.converged,f.projection.failure,[x.inference for x in z.estimates.values()])
