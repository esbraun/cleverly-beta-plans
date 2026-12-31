"One run each of the routes the first prototype never ran: DR-TMLE, three arms with a ratio, a declared design with repeats."
import warnings; warnings.filterwarnings("ignore")
import time
from proto2 import *
from sklearn.linear_model import LogisticRegression as LR, LinearRegression as O
from cleverly.estimators import DRTMLE
L = lambda: LR(C=1e6, max_iter=500); r = np.random.default_rng(5)
n = 400; x = r.normal(size=n); a = r.binomial(1, 1/(1+np.exp(-.5*x))); y = r.binomial(1, 1/(1+np.exp(1-.5*x))).astype(float); d = pd.DataFrame(dict(X=x, A=a, Y=y))
a3 = r.choice(3, n, p=(.5,.3,.2)); d3 = d.assign(A=a3)
def show(lab, f, nm, D=40):
    s = time.time(); o, G, E = check(f, nm, D, 3); print(lab, {k: f"{100*v[3]/max(v[2],1):.0f}% of {v[2]}, truth {v[0]:.3f}, failed {v[1]}" for k, v in o.items()}, G, E, f"{time.time()-s:.0f}s", flush=True)
A = dict(outcome="Y", treatment="A", covariates=["X"])
show("DR-TMLE, 5 folds", DRTMLE(estimands=("ate",), outcome_learner=L(), treatment_learner=L(), random_state=1, cross_fit=True, n_folds=5, reduced_outcome_learner=O(), reduced_mechanism_residual_learner=O()).fit(d, **A).single(), "ate")
f = TMLE(estimands=("rr",), outcome_learner=L(), treatment_learner=L(), random_state=1, cross_fit=False).fit(d3, **A).single(); nm = list(f.estimates)[0]; print(list(f.estimates)); TARGET[nm] = ("rr", 1, 0); show("three arms, risk ratio 1 vs 0", f, nm)
f = TMLE(estimands=("ate",), outcome_learner=L(), random_state=1, cross_fit=True, n_folds=5, repeats=3).fit(d, treatment_probabilities=np.full(n, .5), **A).single(); show("declared 1:1, 5 folds, 3 repeats", f, "ate", 25)
