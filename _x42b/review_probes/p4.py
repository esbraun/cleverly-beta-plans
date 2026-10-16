import sys, time; sys.path.insert(0, sys.argv[1])
from law import *
n=int(sys.argv[2]); seed=int(sys.argv[3])
def naive(f, with_L, label, outcome="Y"):
    cc = f.dropna(subset=[outcome])
    cols = ["W1"] + ([f"L{t}" for t in range(1,TAU+1)] if with_L else []) + [f"A{t}" for t in range(1,TAU+1)]
    X = cc[cols].copy()
    m = LogisticRegression(max_iter=2000, C=1e6).fit(X, cc[outcome]) if outcome=="Y" else LinearRegression().fit(X, cc[outcome])
    Xd = X.copy()
    for t in range(1,TAU+1):
        Xd[f"A{t}"] = P.MAPS[label](X[f"A{t}"].to_numpy(), cc[f"L{t}"].to_numpy())
    pr = (lambda Z: m.predict_proba(Z)[:,1]) if outcome=="Y" else m.predict
    return float(np.mean(pr(Xd) - pr(X)))
for cens in (False, True):
    f = sample_c(n, seed, cens=cens)
    for lab in ("price_up","price_down"):
        out = [naive(f, True, lab), naive(f, False, lab)]
        print(f"cens={cens} {lab}: truth {P.truth(3, f'ate[{lab}]'):.4f}  adj-L {out[0]:.4f}  omit-L {out[1]:.4f}")
    if cens:
        cc=f.dropna(subset=["Y"]); print("complete-case mean Y", cc.Y.mean().round(4), "full-law natural truth", P.truth(3,"ey[natural_prices]"))
        print("censored share", 1-f[f"C{TAU}"].mean())
# binding shares
f = sample_c(n, seed, cens=False)
for t in range(1,TAU+1):
    a=f[f"A{t}"].to_numpy(); l=f[f"L{t}"].to_numpy()
    print(t, "up binds", np.mean(a>=P.upper(l)/P.UP).round(3), "down holds", np.mean(a<P.lower(l)/P.DOWN).round(3), "engaged", l.mean().round(3))
