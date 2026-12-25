"""X332: a blip rule learner (T39.blip): least squares of the inner cross-fitted pseudo-outcome on a quadratic basis.
python blip_pilot.py OUT SECONDS N LAW FOLDS SEED. Leave-two-folds-out fits, known mechanism."""
from two_fold_pilot import *
def one(seed, n, law, V, test):
    rng = np.random.default_rng([3325, seed, n]); x = r.covariates(rng, n, 2); g = r.g1(x); a = rng.binomial(1, g)*1.; y = rng.binomial(1, r.q0(a, x, law))*1.; at = rng.permutation(n) % V
    b = r.basis(x, "main"); k = 3; d = np.column_stack([b, a[:, None]*b]); quad = lambda z: np.column_stack([z, z[:, 1]**2, z[:, 1]*z[:, 2]]); Z = quad(b)
    def rulefit(m):
        i = np.flatnonzero(m); f = rng.permutation(len(i)) % 5; D = np.empty(len(i))
        for j in range(5):
            tr, te = i[f != j], i[f == j]; t = r.fit(d[tr], y[tr]); q0 = expit(b[te]@t[:k]); q1 = expit(b[te]@(t[:k]+t[k:])); q = np.where(a[te] == 1, q1, q0)
            D[f == j] = np.where(a[te] == 1, 1/g[te], -1/(1-g[te]))*(y[te]-q)+q1-q0
        return np.linalg.lstsq(Z[i], D, rcond=None)[0]
    T = np.column_stack([r.fit(d[at != v], y[at != v]) for v in range(V)]); G = np.column_stack([rulefit(at != v) for v in range(V)]); rows = np.arange(n)
    e0 = (b@T[:k])[rows, at]; e1 = e0+(b@T[k:])[rows, at]; rule = ((Z@G)[rows, at] > 0)*1.
    parts = [r.mean_of(q, e0, e1, g, a, y, at, V) for q in (rule, 0*rule, 0*rule+1)]; q0, q1 = expit(e0), expit(e1); delta = a/g*(y-q1)+q1-(1-a)/(1-g)*(y-q0)-q0; M = np.zeros((V, V)); size = np.bincount(at)
    for u in range(V):
        for v in range(u+1, V):
            dz = (Z@rulefit((at != u) & (at != v)) > 0)*1.; s = np.bincount(at, (rule-dz)*delta)/size; M[v, u] = s[v]; M[u, v] = s[u]
    tb = r.q0(1., test[:, 1:], law)-r.q0(0., test[:, 1:], law); val = np.mean([np.mean(tb*(quad(test)@c > 0)) for c in G.T]); q00 = r.q0(0., test[:, 1:], law).mean()
    o = dict(law=law, learner="blip", folds=V, n=n, p=2, U=np.nan, raw=np.sum(M*M.T)/V**2, sbound=0.)
    for j, (nm, t) in enumerate((("value", q00+val), ("none", val), ("all", val-tb.mean()))):
        o[nm+"_err"] = parts[0][0]-(parts[j][0] if j else 0)-t; o[nm+"_var"] = np.sum((parts[0][1]-(parts[j][1] if j else 0))**2)
    return o
if __name__ == "__main__":
    f, sec, n, law, V, s = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); w = (np.arange(4000)+.5)/2000-1; test = np.concatenate([np.column_stack([1+0*w, w, 0*w+z]) for z in (0, 1)]); t0, q = time.time(), []
    while time.time()-t0 < sec: q.append(one(s, n, law, V, test)); s += 1
    pd.DataFrame(q).to_csv(f, index=False)
