import sys; sys.argv=["x","none","none"]
src=open("diff.py").read(); exec(src[:src.index('if __name__')])
# under-refusal: in fold 0 only training rows are sent to level 2, and no training row of fold 0 has level 2
from cleverly.longitudinal import estimator
rg=np.random.default_rng(1); m=800; own=np.repeat([0,1],m//2)
def mk(under):
    A1=rg.integers(0,2,m); W=rg.integers(0,2,m); Z=np.where(own==1,(rg.uniform(size=m)<.3),0).astype(int)
    A2=rg.integers(0,2,m); A2[(own==0)&(rg.uniform(size=m)<.2)]=2
    d=pd.DataFrame(dict(W=W,Z=Z,A1=A1,A2=A2)); d["Y"]=d.A2+rg.normal(size=m); return d
estimator._SequentialEstimator._folds=lambda self,data,seed=None: L.sequential.Folds(assignment=own,n_folds=2) if hasattr(L,"sequential") else None
from cleverly.learners.crossfit import Folds
estimator._SequentialEstimator._folds=lambda self,data,seed=None: Folds(assignment=own,n_folds=2)
toZ=ModifiedPolicy("toZ",apply=lambda a,h:np.where(np.asarray(h["Z"])==1,2,np.minimum(a,1)),policy_kind="known")
low=ModifiedPolicy("low",apply=lambda a,h:np.minimum(np.asarray(a),1),policy_kind="known")
two=ModifiedPolicy("two",apply=lambda a,h:np.full(len(a),2.),policy_kind="known")
for nm,pols in (("under: fold 1 trains on rows sent to a level none of them has",(toZ,low)),("over: only fold 2 uses level 2, and its training rows have it",(low,two))):
    d=mk(1)
    for E in (L.LTMLE,L.SDR):
        try:
            r=E([L.DynamicRegimen("q",(keep,fp(pols)))],outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),n_folds=2,q_bounds=(-5.,8.),random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W","Z"],treatment_probabilities={"A1":{a:np.full(m,.5) for a in (0,1)},"A2":{a:np.full(m,1/3) for a in range(3)}})
            print(nm,"|",E.__name__,"RAN",[round(e.psi,4) for e in r.estimates.values()],"fold means",np.round(np.array(next(iter(r.fits.values())).fold_estimates)*13-5,3))
        except Exception as e: print(nm,"|",E.__name__,type(e).__name__,str(e)[:230])
