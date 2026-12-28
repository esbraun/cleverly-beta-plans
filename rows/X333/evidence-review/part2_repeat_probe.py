import sys; sys.path.insert(0,"CHECKOUT/tests/unit"); sys.path.insert(0,"CHECKOUT")
from test_projection_fold_rank import *
from test_projection_fold_rank import _beside_a_continuous_modifier as both
from cleverly.estimators._projection_rank import dependent_columns
from sklearn.dummy import DummyRegressor
from scipy.special import expit
from scipy.optimize import root
import warnings; warnings.simplefilter("ignore")
i = FOLDS[0]; z = np.random.default_rng(3).normal(size=N)
def go(eps, tol=None):
  for s in (0,1):
    d = frame(np.concatenate([t[:30] for t in FOLDS])).assign(U=z+s)
    d.loc[i,"U"] = s + ((1+eps*z[i])-1)
    a, v = d.A.values[i], d.V.values[i]
    b = np.c_[np.ones(len(i)), a, v, a*v]
    u = z[i]-b@np.linalg.lstsq(b,z[i],rcond=None)[0]
    d.loc[i,"Y"] = d.Y.drop(i).mean()+.03*u*(2*a-1)
    r = fit(d, targeting_scheme="fold", outcome_learner=DummyRegressor(), **(both("log_ratio")|({} if tol is None else {"tol":tol}))).single()
    f = next(iter(r.fluctuations.values())); x = r.nuisance.effect_modification.design[i]
    X = np.c_[np.ones(len(i)), v, (x[:,-1]-s)/eps]
    q0,q1 = [f.targeted.arms[j][i] for j in (0,1)]; h=lambda c: expit(X@c)
    c = root(lambda c: X.T@((q0+q1)*h(c)-q1), np.zeros(3)).x
    p = r.nuisance.propensity.arm(1.)[i]; res = d.Y.values[i]/20-f.targeted.observed[i]
    sc = X[:,-1]*(h(c)-a)*res/np.where(a,p,1-p)
    e=list(r.estimates.values())[-1]
    print(eps,s,dependent_columns(x),repr(e.psi),e.plugin_std_error,f.converged,f.projection.folds[0].converged,f.projection.folds[0].trace[-1],"%.2e"%sc.mean())
for eps in (1e-9,1e-8,1e-7,1e-6,1e-4,1e-2): go(eps)
