import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly import ATE
from sklearn.linear_model import LogisticRegression
d, _ = synth(n=800, seed=4)
for n in (12, 20, 40):
    dd = d.iloc[:n]
    m = smethod(n_folds=5, fold_evaluation=True, q=LogisticRegression(max_iter=2000))
    r = sstudy(dd).estimate(LearnedRuleValue(), method=m); e = r[list(r.keys())[0]]
    print(n, "rule", round(e.psi,4), round(e.std_error,4), e.support.label, "|", e.support.reason[:200], "| Ymean", dd.Y.mean())
    print("   fold sizes", r.extra["learned_rule"].splits[0].fold_sizes, "fold est", np.round(r.extra["learned_rule"].splits[0].fold_estimates,4))
    try:
        a = sstudy(dd).estimate(ATE(), method=m); print("   ate", {k: round(a[k].psi,4) for k in a.keys()})
    except Exception as ex: print("   ate", type(ex).__name__, str(ex)[:150])
