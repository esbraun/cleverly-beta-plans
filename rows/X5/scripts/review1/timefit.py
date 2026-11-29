import os, time, numpy as np
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.preprocessing import SplineTransformer, PolynomialFeatures
from sklearn.pipeline import make_pipeline
rng=np.random.default_rng(20261129); n=2000
ex=lambda x:1/(1+np.exp(-x))
W1,W2=rng.uniform(-1,1,n),rng.uniform(-1,1,n); W3=rng.binomial(1,.5,n)
A=rng.binomial(1,ex(-.2+.8*W1-.6*W2+.4*W3)); Z=rng.binomial(1,ex(-.4+A+.6*W1+.3*W3))
M1=rng.binomial(1,ex(-.3+.9*A+.8*Z-.5*W2)); M2=rng.normal(.5*A+.6*Z+.4*M1+.3*W1,1)
Y=rng.binomial(1,ex(-.8+.5*A+.6*Z+.5*M1+.4*M2+.3*A*M2+.4*W1-.3*W2+.2*W3))
W=np.c_[W1,W2,W3]
def spl(X):  # additive cubic splines on continuous cols + M1 interactions
    S=SplineTransformer(n_knots=5,degree=3).fit_transform(X[:,[0,1,4]])
    return np.c_[S, X[:,[2,3]], S*X[:,[3]]]
folds=np.arange(n)%10; rng.shuffle(folds)
t=time.perf_counter()
for j in range(10):
    T=folds!=j
    lr=lambda: LogisticRegression(C=1e6,max_iter=500)
    lr().fit(np.c_[W][T],A[T]); lr().fit(np.c_[A,W][T],Z[T]); lr().fit(np.c_[A,Z,M1,M2,A*M2,W][T],Y[T])
    X=np.c_[W1,W2,W3,M1,M2]
    lr().fit(spl(X)[T],A[T])                          # h
    lr().fit(np.c_[spl(X),A][T][A[T]==1],Z[T][A[T]==1]); lr().fit(np.c_[spl(X),A][T][A[T]==0],Z[T][A[T]==0])  # r
    B=SplineTransformer(n_knots=5,degree=3).fit_transform(W[:,:2])
    for k in range(3): LinearRegression().fit(np.c_[B,W3,A,B*A[:,None]][T],rng.random(T.sum()))  # u diffs
    for k in range(3):
        for jj in range(10): LinearRegression().fit(np.c_[B,W3,A,B*A[:,None]][folds!=jj],rng.random(n-(folds==jj).sum()))  # v cross-fitted
el=time.perf_counter()-t
print(f"nuisance fits for one replicate (10 folds, n={n}): {el:.2f} s")
