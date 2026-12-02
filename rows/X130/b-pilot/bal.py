import numpy as np, warnings, sys
from scipy.stats import norm
from d1 import d1
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from sklearn.linear_model import LogisticRegression, LinearRegression
warnings.simplefilter("ignore")

def std(x): return (x-x.mean())/x.std()
def balance(r, a, d, W):
    # moments 1, A, A^2, W_j, A W_j ; h evaluated at (a) times r minus at (d)
    As, sd = (a-a.mean())/a.std(), a.std()
    ds = (d-a.mean())/sd
    Ws = np.column_stack([std(W[:,j]) for j in range(W.shape[1])])
    H = lambda x: np.column_stack([np.ones_like(x), x, x**2, Ws, x[:,None]*Ws])
    phi = r[:,None]*H(As) - H(ds)
    z = phi.mean(0)/(phi.std(0, ddof=1)/np.sqrt(len(a)))
    m = phi.shape[1]
    return np.nanmax(np.abs(z[1:] if False else z)) > norm.ppf(1-0.025/m), z

if __name__=="__main__":
    reps=int(sys.argv[1]); which=sys.argv[2]; route=sys.argv[3]
    cov = ["W1","W2","W3","W4","B1","W3B1"]
    rej={"full":0,"mech":0}
    for s in range(reps):
        f,mu = d1(1000, 5000+s); f["W3B1"]=f["W3"]*f["B1"]
        tc = ["W1","W3","W4","B1","W3B1"] if which=="mis" else None
        data = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=cov, treatment_kind="continuous", treatment_covariates=tc)
        res = TMLE(policies=[Shift(0.5, cap=None)], outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1e4, max_iter=5000), ratio=route, cross_fit=True, n_folds=5, random_state=s, q_bounds=(-40.0,40.0)).fit(data).single()
        P = res.nuisance.policies
        r = P.ratio[:,0]; d = P.shifted[:,0]; a = f["A"].to_numpy()
        W = f[cov].to_numpy()
        fl_full,_ = balance(r,a,d,W)
        mech = [0,2,3,4,5] if which=="mis" else list(range(6))
        fl_mech,z = balance(r,a,d,W[:,mech])
        rej["full"]+=fl_full; rej["mech"]+=fl_mech
        if s==0: print("comp_rows", P.component_rows, "mean r", r.mean(), flush=True)
    print(which, route, reps, rej, flush=True)
