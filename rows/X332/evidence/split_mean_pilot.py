"""X332: the mean over R splits. python split_mean_pilot.py OUT SECONDS LAW R SEED (n=2000, 2 covariates, 10 folds, main)"""
from two_fold_pilot import *
def one(seed, law, R, test, n=2000, V=10, p=2):
    rng = np.random.default_rng([3324, seed]); x = r.covariates(rng, n, p); g = r.g1(x); a = rng.binomial(1, g)*1.; y = rng.binomial(1, r.q0(a, x, law))*1.
    b = r.basis(x, "main"); k = b.shape[1]; d = np.column_stack([b, a[:, None]*b]); rows = np.arange(n); tb = r.q0(1., test[:, 1:], law)-r.q0(0., test[:, 1:], law); q00 = r.q0(0., test[:, 1:], law).mean(); c = (V-1)/(V-2)
    err, cur, vs, Cs = [], [], [], []
    for _ in range(R):
        at = rng.permutation(n) % V; T = np.column_stack([r.fit(d[at != v], y[at != v]) for v in range(V)]); e0 = b@T[:k]; e1 = e0+b@T[k:]; B = expit(e1)-expit(e0); rule = (B[rows, at] > 0)*1.
        psi, cu = r.mean_of(rule, e0[rows, at], e1[rows, at], g, a, y, at, V); q0, q1 = expit(e0[rows, at]), expit(e1[rows, at]); delta = a/g*(y-q1)+q1-(1-a)/(1-g)*(y-q0)-q0; bb = B.mean(1); ev = B-bb[:, None]; own = ev[rows, at]
        M = np.column_stack([np.bincount(at, (rule-(bb+c*(own+ev[:, u]) > 0))*delta)/np.bincount(at) for u in range(V)]); np.fill_diagonal(M, 0)
        err.append(psi-q00-np.mean([np.mean(tb*(test@t[k:] > 0)) for t in T.T])); cur.append(cu); vs.append(np.sum(cu**2)); Cs.append(np.sum(M*M.T)/V**2)
    return dict(err=np.mean(err), vavg=np.sum(np.mean(cur, 0)**2), vmean=np.mean(vs), C=np.mean(Cs), e1=err[0], v1=vs[0], C1=Cs[0])
if __name__ == "__main__":
    f, sec, law, R, s = sys.argv[1], float(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); w = (np.arange(4000)+.5)/2000-1; test = np.concatenate([np.column_stack([1+0*w, w, 0*w+z]) for z in (0, 1)]); t0, q = time.time(), []
    while time.time()-t0 < sec: q.append(one(s, law, R, test)); s += 1
    d = pd.DataFrame(q); d.to_csv(f, index=False); E = d.err**2; m = d.vavg.mean(); C = d.C.clip(lower=0)
    print(law, "R", R, "draws", len(d), f"need {E.mean()/m-1:.2f} C {d.C.mean()/m:.2f}({d.C.std()/m:.2f}) vmean/vavg {d.vmean.mean()/m:.3f} today {np.mean(E<3.8415*d.vavg):.3f} new {np.mean(E<3.8415*(d.vavg+C)):.3f} | one split today {np.mean(d.e1**2<3.8415*d.v1):.3f} new {np.mean(d.e1**2<3.8415*(d.v1+d.C1.clip(lower=0))):.3f}")
