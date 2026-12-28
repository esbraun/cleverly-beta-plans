"""Rows of weight 0 in the iterated mean at a limit: does a weight-0 outcome bring an interval back?"""
from support import *
from sklearn.linear_model import LogisticRegression
def one(v, other, learner):
    y = np.zeros(400); y[n[::5]] = 1; y[f] = v; wt = np.ones(400); wt[f[:20]] = 0; y[f[:20]] = other
    return pd.DataFrame(dict(W=W, A=A, wt=wt, Y1=y))
for lname, L in (("one half", Const()), ("logistic", LogisticRegression())):
    for v in (0, 1):
        for tag, d in (("kept", one(v, 1 - v, L)), ("removed", None)):
            if d is None: d = one(v, 1 - v, L); d = d[d.wt > 0].reset_index(drop=True)
            for m in ("iterated_mean", "hazard"):
                kw = dict(survival_model=m, targeting="iterative" if m == "hazard" else None)
                if m != "hazard": kw["pseudo_learner"] = LinearRegression()
                r = ltmle({"rule": rule, "ctl": 0}, "ctl", [1], learner=L, **kw).fit(d.assign(Y2=d.Y1), outcome=["Y1", "Y2"], treatment="A", baseline=["W"], weights="wt")
                k = [k for k in table(r) if "[rule @" in k][0]; x = table(r)[k]; print(lname, "limit", v, tag, m, x)
