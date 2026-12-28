"""The policy arm of weight 0 on an outcome that is not survival, and with a covariate after baseline."""
from policy_arm import *
from sklearn.linear_model import LinearRegression as LR
d = frame_(1. * (A2 == 0))
for a, w in ((.9, d.wt), (.9, np.ones(N))):
    d["wt"] = np.asarray(w, float); d["Y"] = d.Y1; d["L"] = np.where(d.Y1 == 1, np.nan, np.arange(N) % 3)
    for tag, kw, fx in (("mean outcome", dict(survival_model=None, targeting=None, pseudo_learner=LR()), dict(outcome="Y")),
                        ("covariate after baseline", dict(targeting="one_step", pseudo_learner=LR()), dict(outcome=["Y1", "Y2"], time_varying=[[], ["L"]]))):
        try:
            r = ltmle({"q": pol(a)}, "q", None if tag[0] == "m" else [1, 2], **kw).fit(d, treatment="A", baseline=["W"], weights="wt", **fx)
            print(tag, "| arm 1 weight", d.wt[1], {k: (round(v[0], 4), v[2], v[3]) for k, v in table(r).items()})
        except Exception as x: print(tag, "| arm 1 weight", d.wt[1], type(x).__name__, str(x)[:150])
