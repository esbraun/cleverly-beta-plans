"""T6 degenerate rules: always/never treat equals Static(1)/Static(0) exactly on the same folds;
always-treat value near E[Y(1)]; rule that never fires in some folds; constant blip zero (ties)."""
import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly import LearnedRuleContrast
from cleverly.interventions import Static, LearnedRule
from sklearn.linear_model import LinearRegression, LogisticRegression
rng = np.random.default_rng(0)
def law(n, blip_const, seed):
    r = np.random.default_rng(seed); W1, W2 = r.normal(size=n), r.normal(size=n)
    A = r.binomial(1, expit(0.3*W1)).astype(float)
    q = lambda a: expit(-0.3 + 0.6*W2 + blip_const*a)
    Y = r.binomial(1, q(A)).astype(float)
    return pd.DataFrame(dict(W1=W1, W2=W2, A=A, Y=Y)), q(1).mean(), q(0).mean()
lr = lambda: LogisticRegression(max_iter=1000)
for bc, against in ((2.0, Static(1)), (-2.0, Static(0))):
    df, ey1, ey0 = law(3000, bc, 1)
    for fe in (True, False):
        for name, rule in (("plug_in", LearnedRule()), ("blip", LearnedRule(loss="blip", learner=LinearRegression()))):
            r = sstudy(df).estimate(LearnedRuleContrast(against=(against,), rule=rule), method=smethod(n_folds=5, fold_evaluation=fe, q=lr()))
            ks = list(r.keys()); L, K, C = (r[k] for k in ks)
            shares = [s for s in r.extra["learned_rule"].splits[0].arm_shares]
            print(f"blip={bc:+} FE={fe} {name:7s}: L={L.psi:.6f} K={K.psi:.6f} diff={C.psi:.2e} seC={C.std_error:.2e} ciC={tuple(round(x,6) for x in C.ci)} truth={'%.4f'%(ey1 if bc>0 else ey0)} L.ci={tuple(round(x,4) for x in L.ci)} shares0={shares[0]} lab={C.support.label}")
# zero blip: everyone tied with a stub? use a learner with no treatment interaction -> blip sign constant per fold;
# exact tie: outcome learner ignoring A gives blip exactly 0 -> rule assigns lower arm (control) everywhere
from sklearn.dummy import DummyClassifier
df, ey1, ey0 = law(2000, 0.0, 2)
for fe in (True, False):
    r = sstudy(df).estimate(LearnedRuleContrast(against=(Static(0),)), method=smethod(n_folds=5, fold_evaluation=fe, q=DummyClassifier(strategy="prior")))
    ks = list(r.keys()); L, K, C = (r[k] for k in ks)
    print(f"tie FE={fe}: shares {r.extra['learned_rule'].splits[0].arm_shares[0]} L={L.psi:.6f} K(always0)={K.psi:.6f} diff={C.psi:.2e}")
