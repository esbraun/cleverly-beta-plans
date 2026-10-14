import warnings, numpy as np, sys, time
warnings.filterwarnings("ignore")
from concurrent.futures import ProcessPoolExecutor
def one(seed):
    warnings.filterwarnings("ignore")
    from sklearn.dummy import DummyRegressor
    from sklearn.linear_model import LogisticRegression
    from cleverly.estimators import TMLE
    from tests.studies import ctmle_sequence_properties as P, bounded_cv_laws as B
    cell=[c for c in P.cells() if c.cell=="lasso_treatment_correct" and c.property=="double_robustness"][0]
    f,_=cell.dgp.sample(cell.n,seed=seed,backend="pandas")
    r=TMLE(outcome_learner=DummyRegressor(),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=True,n_folds=5,estimands=("ate",),g_bounds=(0.025,0.975),q_bounds=B.Q_BOUNDS,random_state=0).fit(f,outcome="Y",treatment="A",covariates=list(cell.dgp.covariate_names)).single()["ate"]
    return r.psi, r.std_error
if __name__=="__main__":
    from tests.studies import ctmle_sequence_properties as P
    cell=[c for c in P.cells() if c.cell=="lasso_treatment_correct" and c.property=="double_robustness"][0]
    truth=cell.dgp.truth()["ate"]; print(cell.dgp.name, cell.n, truth)
    t=time.time()
    with ProcessPoolExecutor(4) as ex: res=np.array(list(ex.map(one, range(5000,5000+int(sys.argv[1])))))
    e=res[:,0]-truth; sd=e.std(ddof=1)
    print("reps",len(e),"std bias %.3f +- %.3f"%(e.mean()/sd, 1/np.sqrt(len(e))),"se ratio %.3f"%(res[:,1].mean()/sd),"%.0fs"%(time.time()-t))
