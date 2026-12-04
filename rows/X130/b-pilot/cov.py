import numpy as np, warnings, time, sys
from d1 import d1
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import SplineTransformer
warnings.simplefilter("ignore")
ALPHAS = np.arange(1,10)/10

def basis(X, binary):
    cols=[np.ones((X.shape[0],1))]
    for j in range(X.shape[1]):
        if binary[j]: cols.append(X[:,[j]])
        else: cols.append(SplineTransformer(n_knots=3, degree=3, include_bias=False).fit_transform(X[:,[j]]))
    return np.hstack(cols)

def S_of(Q, u):
    Z = (u[:,None] < ALPHAS[None,:]).astype(float)
    R = Q @ (Q.T @ Z)
    return np.mean((R-ALPHAS)**2)

def ctest(B, u, rng, M=199):
    Q,_ = np.linalg.qr(B)
    s = S_of(Q,u)
    null = np.array([S_of(Q, rng.random(len(u))) for _ in range(M)])
    return (1+np.sum(null>=s))/(M+1)

if __name__=="__main__":
    reps=int(sys.argv[1]); which=sys.argv[2]
    cov = ["W1","W2","W3","W4","B1"]
    rej = {"full":0,"mech":0,"icpt":0}
    for s in range(reps):
        f,mu = d1(1000, 1000+s)
        tc = ["W1","W3","W4","B1"] if which=="drop" else None
        data = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=cov, treatment_kind="continuous", treatment_covariates=tc)
        res = TMLE(policies=[Shift(0.5, cap=None)], outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=3000), ratio="density", cross_fit=True, n_folds=5, random_state=s, q_bounds=(-40.0,40.0)).fit(data).single()
        dens = res.nuisance.density
        u = dens.mass_between(np.full(1000, dens.edges[0]), f["A"].to_numpy())
        X = f[cov].to_numpy(); rng=np.random.default_rng(s)
        p_full = ctest(basis(X,[0,0,0,0,1]), u, rng)
        mech = [0,2,3,4] if which=="drop" else [0,1,2,3,4]
        p_mech = ctest(basis(X[:,mech],[c==4 for c in mech]), u, rng)
        p_i = ctest(np.ones((1000,1)), u, rng)
        rej["full"]+=p_full<=0.05; rej["mech"]+=p_mech<=0.05; rej["icpt"]+=p_i<=0.05
        if s==0: print("nbins", dens.n_bins, "u range", u.min(), u.max(), flush=True)
    print(which, reps, rej, flush=True)
