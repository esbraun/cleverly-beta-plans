"""The plan's own problem cases for every rule: true outcome model with a wrong propensity (bias), and overfitting learners with the right one (stability)."""
import sys, numpy as np
from rules import *
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
mode = sys.argv[1]
def pos(m, X): return m.predict_proba(X)[:, list(m.classes_).index(1.)] if 1. in m.classes_ else np.zeros(len(X))
if mode == "bias":
    w0 = np.clip(np.random.default_rng(3).normal(size=4 * 10**6), -3, 3)
    def cost(q, n, B, k, zero=False):
        w = np.clip(q.normal(size=n), -3, 3); a = (q.random(n) < expit(w)) * 1.; m = lambda a: np.exp(6.5 + 1.2 * w + .4 * a) / B
        y = m(a) * q.gamma(k, 1 / k, n); y = y * (q.random(n) < .5) * 2 if zero else y
        return a, np.minimum(y, 1), np.c_[m(0.), m(1.)]
    def rare(q, n, lo, hi):
        w = (q.random(n) < .7) * 1.; a = (q.random(n) < expit(2 * w - 1)) * 1.; p = np.where(w > 0, lo, hi); return a, (q.random(n) < p) * 1., np.c_[p, p]
    def twoarm(q, n, p0, p1):
        x = np.clip(q.normal(size=n), -3, 3); a = (q.random(n) < expit(x)) * 1.; Q = np.c_[np.minimum(p0 * np.exp(.9 * x - .4), .9), np.minimum(p1 * np.exp(.9 * x - .4), .9)]
        return a, (q.random(n) < Q[np.arange(n), a.astype(int)]) * 1., Q
    c = lambda B: [np.exp(6.5 + 1.2 * w0 + .4 * a).mean() / B for a in (0, 1)]
    t = lambda *p: [np.minimum(v * np.exp(.9 * w0 - .4), .9).mean() for v in p]
    for nm, f, T, n, R in (("cost to 1e6", lambda q, n: cost(q, n, 1e6, 2), c(1e6), 5000, 200), ("cost to 1e6", lambda q, n: cost(q, n, 1e6, 2), c(1e6), 50000, 60),
        ("cost to 1e8", lambda q, n: cost(q, n, 1e8, 2), c(1e8), 5000, 100), ("low-noise cost to 1e6", lambda q, n: cost(q, n, 1e6, 50), c(1e6), 50000, 60), ("half zeros to 1e6", lambda q, n: cost(q, n, 1e6, 2, True), c(1e6), 50000, 60),
        ("binary 1e-4 / .02", lambda q, n: rare(q, n, 1e-4, .02), [.7e-4 + .006] * 2, 20000, 150), ("binary 1e-5 / .2", lambda q, n: rare(q, n, 1e-5, .2), [.7e-5 + .06] * 2, 50000, 60),
        ("arms .0002 / .02", lambda q, n: twoarm(q, n, .0002, .02), t(.0002, .02), 50000, 100)):
        Z = []
        for s in range(R):
            q = np.random.default_rng(s); a, y, Q = f(q, n); Z.append([fit(y, a, Q, np.full(n, .5), k) for k in RULES])
        print(f"{nm} n={n} R={R}"); table(Z, T + [T[1] - T[0]])
elif mode == "stab":
    p1, p0, n, R = (float(v) for v in sys.argv[2:6]); n, R = int(n), int(R); kinds = sys.argv[6].split(",")
    q = np.random.default_rng(5); x0 = np.clip(q.normal(size=4 * 10**6), -3, 3); T = [np.minimum(p * np.exp(.9 * x0 - .4), .9).mean() for p in (p0, p1)]; T.append(T[1] - T[0]); Z = {k: [] for k in kinds}; ends = {k: [] for k in kinds}
    for s in range(R):
        q = np.random.default_rng(1000 + s); W = q.normal(size=(n, 3)); x = np.clip(W[:, 0], -3, 3); e = expit(x); a = (q.random(n) < e) * 1.
        m = np.c_[np.minimum(p0 * np.exp(.9 * x - .4), .9), np.minimum(p1 * np.exp(.9 * x - .4), .9)]; y = (q.random(n) < m[np.arange(n), a.astype(int)]) * 1.; f = q.permutation(n) % 2; X = np.c_[3 * a, W]; P = {k: np.zeros((n, 2)) for k in ("nn", "tree", "forest", "hgb", "glm")}
        for k in (0, 1):
            t, v = f != k, f == k
            for nm, mk in dict(nn=KNeighborsClassifier(1), tree=DecisionTreeClassifier(random_state=s), forest=RandomForestClassifier(100, random_state=s), hgb=HistGradientBoostingClassifier(max_iter=300, learning_rate=.3, random_state=s), glm=LogisticRegression(C=1e6)).items():
                if not any(nm in z for z in kinds): continue
                mk.fit(X[t], y[t])
                for b in (0, 1): P[nm][v, b] = pos(mk, np.c_[np.full(v.sum(), 3 * b), W[v]])
        for kind in kinds:
            Q = P[kind] if "+" not in kind else .999 * P[kind.split("+")[0]] + .001 * P["glm"]
            Z[kind].append([fit(y, a, Q, np.clip(e, .02, .98), k) for k in RULES]); ends[kind].append([((Q <= 0) | (Q >= 1)).mean(), ((Q > 0) & (Q < 5e-4)).mean()])
    for k in kinds: print(f"{k} risks arm1 {p1:g} arm0 {p0:g} n={n} R={R}; share exactly 0 or 1 {np.mean(ends[k],0)[0]:.2f}, inside but under .0005 {np.mean(ends[k],0)[1]:.2f}"); table(Z[k], T)

if mode == "common":
    # a common outcome that the covariate nearly determines, overfitting learners, right propensity; "in" fits and predicts on the same rows
    n, R = int(sys.argv[2]), int(sys.argv[3]); q = np.random.default_rng(5); w = q.normal(size=4 * 10**6); T = [expit(12 * w + .3 * b).mean() for b in (0, 1)]; T.append(T[1] - T[0])
    names = ("nn", "nn+glm", "tree", "tree in", "hgb"); Z = {k: [] for k in names}
    for s in range(R):
        q = np.random.default_rng(s); W = q.normal(size=(n, 2)); w = W[:, 0]; e = expit(w); a = (q.random(n) < e) * 1.; y = (q.random(n) < expit(12 * w + .3 * a)) * 1.; X = np.c_[a, W]; f = q.permutation(n) % 2
        def go(mk, ins=False):
            Q = np.zeros((n, 2))
            for k in (0, 1):
                t, v = (f == f, f == f) if ins else (f != k, f == k); mk.fit(X[t], y[t])
                for b in (0, 1): Q[v, b] = pos(mk, np.c_[np.full(v.sum(), b), W[v]])
            return Q
        nn, gl = go(KNeighborsClassifier(1)), go(LogisticRegression(C=1e6, max_iter=500))
        P = {"nn": nn, "nn+glm": .999 * nn + .001 * gl, "tree": go(DecisionTreeClassifier(random_state=s)), "tree in": go(DecisionTreeClassifier(random_state=s, min_samples_leaf=3), True), "hgb": go(HistGradientBoostingClassifier(random_state=s))}
        for k in names: Z[k].append([fit(y, a, P[k], np.clip(e, .02, .98), r_) for r_ in RULES])
    for k in names: print(f"common outcome, {k} n={n} R={R}"); table(Z[k], T)
