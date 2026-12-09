"""T6: rule-fold separation (exact). Refit each fold's outcome model by hand on its training rows;
flip fold v's validation outcomes and check fold v's rule does not move; repeat for blip/wc/ep and stacked."""
import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly.interventions import LearnedRule
from cleverly.interventions.learned import fold_rules
from cleverly.bases import Modifiers
from sklearn.linear_model import LinearRegression, LogisticRegression
df, _ = synth(n=1000, seed=11)
def fit(d, rule=None, fe=True):
    est = LearnedRuleValue() if rule is None else LearnedRuleValue(rule=rule)
    return sstudy(d).estimate(est, method=smethod(n_folds=5, fold_evaluation=fe, seed=5))
r = fit(df)
nu = r.nuisance
folds = nu.folds
print("folds type", type(folds), [a for a in dir(folds) if not a.startswith("_")][:20])
FR = fold_rules(nu)
print("fold_rules shape", FR.shape)
# fold index of each row
val = [np.asarray(ix) for ix in (folds.validation if hasattr(folds, "validation") else [f[1] for f in folds])]
fid = np.empty(len(df), int)
for v, ix in enumerate(val): fid[ix] = v
assert np.all(np.diff(np.sort(np.concatenate(val))) == 1) and len(np.concatenate(val)) == len(df), "folds not a partition"
# 1. hand refit
X = df[["A", "W1", "W2"]].to_numpy(); Y = df.Y.to_numpy()
mism = 0
for v in range(len(val)):
    tr = fid != v
    m = oq().fit(X[tr], Y[tr])
    X1 = X.copy(); X1[:, 0] = 1; X0 = X.copy(); X0[:, 0] = 0
    blip = m.predict_proba(X1)[:, 1] - m.predict_proba(X0)[:, 1]
    hand = (blip > 0).astype(int)
    d = hand != FR[:, v]
    mism += d.sum()
    print(f"fold {v}: hand vs stored fold rule disagree on {d.sum()} rows (min |blip| there {np.abs(blip[d]).min() if d.any() else 0:.2e})")
realized = r.nuisance.regimes.values[:, 1, 0]
print("realized == own-fold rule:", np.array_equal(realized.astype(int), FR[np.arange(len(df)), fid]))
# 2. flip validation outcomes of fold 0 for each loss and scheme
dom = {"W1": (-6, 6), "W2": (-6, 6)}
rules = {"plug_in": None, "blip": LearnedRule(loss="blip", learner=LinearRegression()),
         "wc": LearnedRule(loss="weighted_classification", learner=LogisticRegression()),
         "ep": LearnedRule(loss="ep", modifiers=Modifiers(["W1", "W2"], domains=dom))}
for fe in (True, False):
    for name, rule in rules.items():
        a = fit(df, rule, fe); FRa = fold_rules(a.nuisance)
        d2 = df.copy(); d2.loc[fid == 0, "Y"] = 1 - d2.loc[fid == 0, "Y"]
        b = fit(d2, rule, fe); FRb = fold_rules(b.nuisance)
        same_folds = all(np.array_equal(np.asarray(x), np.asarray(y)) for x, y in zip([f for f in (a.nuisance.folds.validation if hasattr(a.nuisance.folds,'validation') else [q[1] for q in a.nuisance.folds])], [f for f in (b.nuisance.folds.validation if hasattr(b.nuisance.folds,'validation') else [q[1] for q in b.nuisance.folds])]))
        print(f"FE={fe} {name:8s}: same folds {same_folds}; fold0 rule moved on {(FRa[:,0]!=FRb[:,0]).sum()} rows; other folds moved on {(FRa[:,1:]!=FRb[:,1:]).sum()} cells")
