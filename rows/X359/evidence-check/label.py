"""Finding 6: label and coverage of today's guarded projection on the registered law with a step-function (degree-zero spline) Q_r, one fit's label then draws. python label.py draws n bins"""
import sys,warnings,numpy as np,dataclasses;warnings.filterwarnings("ignore")
from multiprocessing import Pool
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
from cleverly.estimators import DRTMLE
from tests.studies import projection_methods as S,projection_methods_law as P,drtmle_one_wrong as L
G=next(g for g in (S.GROUPS.values() if isinstance(S.GROUPS,dict) else S.GROUPS) if "known" in str(getattr(g,"key",getattr(g,"name",g))))
def fit(f,red,guard=("Q","g")):
    e=S.estimator(G,1,guard=guard)
    e=DRTMLE(**{**{k:getattr(e,k) for k in("outcome_learner","treatment_learner","cross_fit","simultaneous","g_bounds","random_state","effect_modification","reduced_treatment_learner","reduced_mechanism_residual_learner")},"guard":guard,"reduced_outcome_learner":red})
    return list(e.fit(f,outcome="Y",treatment="A",covariates=S.COVARIATES,treatment_probabilities={0.:"p0",1.:"p1"}).single().estimates.values())
sp=lambda k:make_pipeline(SplineTransformer(n_knots=k+1,knots="quantile",extrapolation="continue",degree=0),LinearRegression(fit_intercept=False))
def go(t):
    s,n,k=t;f=P.sample(n,np.random.default_rng([s,n]));return [[(e.psi,e.plugin_std_error) for e in fit(f,r,g)] for r,g in((L.CubicLeastSquares(),()),(L.CubicLeastSquares(),("Q","g")),(sp(k),("Q","g")),(sp(k),("Q",)))]
if __name__=="__main__":
    m,n,k=map(int,sys.argv[1:]);f=P.sample(n,np.random.default_rng([10**6,n]))
    for nm,r in(("cubic",L.CubicLeastSquares()),(f"{k} bins",sp(k))): E=fit(f,r);print(nm,E[0].inference,E[0].support.label,E[0].support.row,E[0].support.reason[:120])
    with Pool(2) as p: X=np.array(p.map(go,[(s,n,k) for s in range(m)],2))
    big=P.sample(4_000_000,np.random.default_rng(5));t=P.qbar0(1.,big.W1.to_numpy(),big.W2.to_numpy())-P.qbar0(0.,big.W1.to_numpy(),big.W2.to_numpy());x=np.c_[np.ones(len(big)),big.W1];b=np.linalg.lstsq(x,t,rcond=None)[0]
    for j,nm in enumerate(("guard ()","cubic Q,g","bins Q,g","bins Q")): q=X[:,j,:,0];s=X[:,j,:,1];print(n,k,nm,"cover",(abs(q-b)<1.96*s).mean(0).round(3),"SE/spread",(s.mean(0)/q.std(0)).round(3))
