"""Routes other than the static end-of-study LTMLE. Same runner; `route` picks the estimator. See law.py for the notation.

survival laws: baseline W only (S as in law.py), event at each visit with hazard expit(b0 + .7 S - .4 A), censoring .95 per visit.
`held`: one baseline treatment; else a treatment at each visit. Truth by 200-node quadrature over S.
"""
import law, zlib, time, warnings, sys
from law import *
from cleverly.longitudinal import DynamicRegimen, SequentialGComputation, ParametricGFormula
Zq, Wq = np.polynomial.hermite_e.hermegauss(120); Wq = Wq / Wq.sum()
def srisk(c, a):
    s = np.ones_like(Zq)
    for _ in range(c["K"]): s = s * (1 - expit(c.get("b0", -2.) + .7 * Zq - .4 * a))
    return float((Wq * (1 - s)).sum())

def sdraw(c, rng):
    n, p, K = c["n"], c["p"], c["K"]; W = rng.normal(size=(n, p)); S = W.sum(1) / np.sqrt(p)
    f = {f"W{j}": W[:, j] for j in range(p)}; pr = expit(c.get("conf", 0.) * S); a = rng.binomial(1, pr); A, C, Y = [], [], []
    alive = np.ones(n, bool); ev = np.zeros(n, bool)
    if c.get("held"): f["A"] = a; A = "A"
    for t in range(1, K + 1):
        if not c.get("held"):
            a = rng.binomial(1, pr); f[f"A{t}"] = np.where(alive & ~ev, a, np.nan); A.append(f"A{t}")
        cens = alive & ~ev & (rng.random(n) >= c.get("keep", .95)); alive &= ~cens
        f[f"C{t}"] = np.where(ev, np.nan, np.where(alive, 1., 0.)); C.append(f"C{t}")
        ev = ev | (alive & ~ev & (rng.random(n) < expit(c.get("b0", -2.) + .7 * S - .4 * a)))
        f[f"Y{t}"] = np.where(ev, 1., np.where(alive, 0., np.nan)); Y.append(f"Y{t}")
    return pd.DataFrame(f), dict(outcome=Y, treatment=A, baseline=[f"W{j}" for j in range(p)], time_varying=[[] for _ in range(K)], censoring=C)

def one(arg):
    c, i = arg; rng = np.random.default_rng([237, 20261223, 9, zlib.crc32(c["name"].encode()), i]); r = dict(cell=c["name"], i=i); K = c["K"]
    route = c["route"]; g = GLM() if c.get("mech") == "logit" else DummyClassifier(strategy="prior")
    kw = dict(outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=g, censoring_learner=DummyClassifier(strategy="prior"), n_folds=c.get("folds", 1), simultaneous=False, random_state=i)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            if c.get("surv"):
                f, roles = sdraw(c, rng); one_, zero = ((1,) * K, (0,) * K) if not c.get("held") else (1, 0)
                obs = (f[roles["censoring"][-2]] == 1) & (f[roles["outcome"][-2]] == 0); r["m"] = [int(obs.sum())] * 2
                if route.startswith("hazard"): kw.pop("pseudo_learner"); kw.update(survival_model="hazard", targeting="one_step" if route == "hazard1" else "iterative", horizons=[K])
                else: kw.update(horizons=[K])
                if not c.get("held") and not route.startswith("hazard"):
                    r["m"] = [int((obs & (f[roles["treatment"]] == a).all(axis=1)).sum()) for a in (1, 0)]
                if c.get("held") and not route.startswith("hazard"): r["m"] = [int((obs & (f["A"] == a)).sum()) for a in (1, 0)]
                E = {"sdr": SDR}.get(route, LTMLE); res = E({"always": one_, "never": zero}, reference="never", **kw).fit(f, **roles)
                t1, t0 = srisk(c, 1), srisk(c, 0)
            else:
                f, roles = draw(c, rng); A = f[roles["treatment"]].to_numpy(); ok = f["Y"].notna().to_numpy()
                r["m"] = [int((ok & (A == a).all(1)).sum()) for a in (1, 0)]; t1, t0 = risk(K, K), risk(K, 0); reg = {"always": (1,) * K, "never": (0,) * K}
                if route in ("ltmle", "sdr"): res = {"ltmle": LTMLE, "sdr": SDR}[route](reg, reference="never", **kw).fit(f, **roles)
                elif route == "gcomp": kw.pop("n_folds"); res = SequentialGComputation(reg, reference="never", **kw).fit(f, **roles)
                elif route == "ipsi":
                    from cleverly.interventions import OddsTilt
                    res = IPSI({"x2": 2.0}, **{**kw, "treatment_learner": GLM()}).fit(f, **roles) if False else IPSI(2.0, **kw).fit(f, **roles)
                r["names"] = list(res.estimates)
            est = res.estimates; lv = [k for k in est if "always" in k and "vs" not in k]; ct = [k for k in est if "vs" in k]
            for key, nm, t in (("lev", lv[0], t1), ("ate", ct[0], t1 - t0)):
                e = est[nm]; r[key] = [e.psi - t, e.std_error, *[b - t for b in e.ci]]; r["lab"] = e.support.label; r["row"] = e.support.row
        except Exception as x: r["fail"] = f"{type(x).__name__}: {x}"[:300]
    return r
law.one = one
C = []
for rt in ("ltmle", "sdr"):
    for K, n in ((2, 2000), (3, 4000)):
        for r in (.02, .1): C.append(dict(name=f"{rt}-conf-K{K}-r{r}", route=rt, K=K, n=n, q=max(1, round(r * n / 2 ** K / 5)), p=0, conf=.4, mech="logit"))
for c in C: d = round(float(c["name"].split("-r")[1]) * c["n"] / 2 ** c["K"]); c["p"] = max(2, d - c["q"] * (c["K"] - 1))
# The n ladder at the limit, clusters treated by row and whole (covariates by cluster), weights are in weights.py
for K, n, d in ((2, 8000, 40), (2, 32000, 160), (3, 16000, 40), (4, 32000, 40)): C.append(dict(name=f"ladder-K{K}-n{n}", route="ltmle", K=K, n=n, q=d // (2 * (K - 1)), p=d - (K - 1) * (d // (2 * (K - 1))), conf=.3 if K < 4 else 0., mech="logit" if K < 4 else "prior", **({"R": 500} if n == 32000 else {})))
C.append(dict(name="clus-byrow-J100-d20", route="ltmle", K=2, n=4000, cluster=40, p=20)); C.append(dict(name="clus-byrow-J50-d10", route="ltmle", K=2, n=2000, cluster=40, p=10))
C.append(dict(name="clus-whole-J400-d2", route="ltmle", K=2, n=8000, cluster=20, p=2, whole=1)); C.append(dict(name="clus-whole-J200-d2", route="ltmle", K=2, n=4000, cluster=20, p=2, whole=1)); C.append(dict(name="clus-whole-J200-d8", route="ltmle", K=2, n=4000, cluster=20, p=8, whole=1))
for rt in ("ltmle", "sdr", "hazard", "hazard1"):
    for held in (1, 0):
        K = 4 if held else 3; n = 2000 if held else 4000
        if rt == "hazard1" and not held: continue
        frac = .55 if rt.startswith("hazard") else (.27 if held else 1 / 11)
        for r in (.02, .1): C.append(dict(name=f"{rt}-surv-{'held' if held else 'multi'}-r{r}", route=rt, surv=1, held=held, K=K, n=n, p=max(1, round(r * frac * n)), **({"R": 400} if r == .1 and rt == "hazard" and not held else {})))
C.append(dict(name="gcomp-K2-r0.02", route="gcomp", K=2, n=2000, p=10)); C.append(dict(name="gcomp-K2-r0.1", route="gcomp", K=2, n=2000, p=50))
if __name__ == "__main__":
    pick = [c for c in C if len(sys.argv) < 4 or sys.argv[3] in c["name"]]
    run(pick, int(sys.argv[2]), sys.argv[1])
