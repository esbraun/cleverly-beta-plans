"""Which coefficients of an LTMLE/SDR working model does a clipped plan harm?

python plans.py SRC OUT ENGINE BOUND A0 N REPS     ENGINE ltmle|ltmle_cf|sdr|blip ; independent rows, 2 nodes, GLM learners
Models: `dummy` (one dummy per plan, plus W) and `dose` (1, treated visits, W).
"""
import os, sys, warnings
for v in ("OMP", "OPENBLAS"): os.environ[v + "_NUM_THREADS"] = "1"
src, out, eng, bound, a0, n, reps = sys.argv[1:]; a0, n, reps = float(a0), int(n), int(reps)
sys.path.insert(0, src)
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly.longitudinal import LTMLE, SDR
from cleverly.learners import GLM
from cleverly.msm import MSM
NEW = True
GAUSS = bool(os.environ.get('GAUSS'))
P = {"never": (0, 0), "first": (1, 0), "second": (0, 1), "always": (1, 1)}
NAMES = list(P); DOSE = {k: sum(v) for k, v in P.items()}
def law(n, g, plan=None):
    W = g.normal(size=n)
    A1 = (g.random(n) < expit(a0 + .6 * W)).astype(int) if plan is None else np.full(n, plan[0])
    L = (g.random(n) < expit(-.2 + .6 * W + .8 * A1)).astype(int)
    A2 = (g.random(n) < expit(a0 + .6 * W + .6 * L)).astype(int) if plan is None else np.full(n, plan[1])
    p = expit(-.5 + .7 * W + .4 * A1 + .5 * A2 + .6 * L)
    if GAUSS: p = 1 + W + A1 + 1.2 * A2 + .8 * L; Y = p + g.normal(size=n)
    else: Y = (g.random(n) < p).astype(int)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L, A2=A2, Y=Y)), p.mean()
def Xd(l, h, w): m = len(w); return np.column_stack([np.ones(m)] + [np.full(m, float(str(l) == k)) for k in NAMES[1:]] + [w.W])
def Xs(l, h, w): m = len(w); return np.column_stack([np.ones(m), np.full(m, float(DOSE[str(l)])), w.W])
OM = float(os.environ.get("OMEGA", 1)); LINK = os.environ.get("LINK", "identity")
def H(l, h, w): return np.full(len(w), OM if str(l) == "always" else 1.)
M = {"dummy": MSM(design=Xd, terms=("1", *NAMES[1:], "W"), design_kind="known", link=LINK), "dose": MSM(design=Xs, terms=("1", "dose", "W"), design_kind="known", link=LINK, weights=H, weights_kind="known")}
def rules(mf, f):
    """Per coefficient: the largest clipped share of any plan with a nonzero loading, and the loading-weighted share."""
    from cleverly.longitudinal.estimator import _clipped_prefix as CP
    X, h = np.asarray(mf.model.design, float), np.asarray(mf.model.weights, float)
    from cleverly.longitudinal.msm import cell_terms
    L = np.einsum("jk,ick->icj", np.linalg.inv(mf.projection.jacobian), X * h[:, :, None])
    def total(free):
        out = []
        for x in mf.fits:
            v = np.zeros(X.shape[0])
            for t in x.steps:
                k = t.time - 1; ratio = np.where(x.cumulative_unbounded[:, k] > 0, x.cumulative[:, k] / np.maximum(x.cumulative_unbounded[:, k], 1e-12), 1.) if free else 1.
                v = v + np.where(t.clever != 0, t.clever * ratio * (t.pseudo_outcome - t.targeted), 0.)
            out.append(v * f.scaler.range)
        return np.column_stack(out)
    bounded, free = total(False), total(True)
    IC = mf.influence_curves; extra = np.einsum("icj,ic->ij", L, free - bounded)
    rho = (IC + extra).std(0) / IC.std(0)
    S = ((L * free[:, :, None]) ** 2).mean(0) / (IC + extra).var(0); L = np.abs(L); both = np.zeros(X.shape[2])
    lam = L.mean(0); lam = lam / lam.max(0); anyp, wt = np.zeros(X.shape[2]), np.zeros(X.shape[2])
    for c, x in enumerate(mf.fits):
        for nd in x.scored_nodes:
            t = np.asarray(nd.trained_on); clip = np.asarray(CP(x.cumulative_unbounded, x.cumulative, nd.time, nd.trained_on), float); l = L[t, c, :]
            own = (l * clip[:, None]).sum(0) / np.maximum(l.sum(0), 1e-300)
            anyp = np.maximum(anyp, (lam[c] > 1e-9) * clip.mean()); wt = np.maximum(wt, lam[c] * own); both = np.maximum(both, np.maximum(lam[c], np.minimum(S[c], 1)) * own)
    return anyp, both, rho, lam[[c.label for c in mf.model.cells].index("always")]
def one(s):
    warnings.simplefilter("ignore"); d, _ = law(n, np.random.default_rng([338, 2, s])); r = []
    cls = SDR if eng == "sdr" else LTMLE
    for m, msm in M.items():
        try:
            f = cls(P, reference=None, msm=msm, g_bounds=bound if bound == "auto" else (float(bound), 1.), n_folds=5 if eng in ("sdr", "ltmle_cf") else 1,
                outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=GLM(), simultaneous=False, random_state=1).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
        except Exception as e: r.append(dict(m=m, k="lost", st=type(e).__name__ + str(e)[:200])); continue
        sh = {x.regimen.label: f._max_truncated(x)[0] for x in f.repeats[0].msm_fits[0].fits}
        ra, rw, rho, la = rules(f.repeats[0].msm_fits[0], f)
        for j, (k, e) in enumerate(f.estimates.items()):
            try: se, (lo, hi) = e.std_error, e.ci
            except Exception: se = lo = hi = np.nan
            r.append(dict(ra=ra[j], rw=rw[j], rho=rho[j], la=la[j], s=s, m=m, k=k[12:-1], psi=e.psi, se=se, lo=lo, hi=hi, st=e.inference, lab=e.support.label, **{"sh_" + a: b for a, b in sh.items()}))
    return r
if __name__ == "__main__":
    mu = {k: np.mean([law(1_000_000, np.random.default_rng([9, i]), v)[1] for i in range(2)]) for k, v in P.items()}
    om = np.array([OM if k == "always" else 1. for k in NAMES])
    x = np.array([DOSE[k] for k in NAMES]); y = np.array([mu[k] for k in NAMES])
    T = {("dummy", k): mu[k] - mu["never"] for k in NAMES[1:]} | {("dose", "dose"): np.polyfit(x, y, 1, w=np.sqrt(om))[0]}
    with ProcessPoolExecutor(4) as ex: D = pd.DataFrame([q for z in ex.map(one, range(reps), chunksize=5) for q in z])
    D.to_csv(out, index=False)
    print(eng, bound, "a0", a0, "n", n, "clipped", {k: round(D["sh_" + k].mean(), 2) for k in NAMES} if "sh_never" in D else D.st.unique()[:2])
    for (m, k), g in D.groupby(["m", "k"]):
        if (m, k) not in T:
            continue
        t = T[m, k] if LINK == "identity" else g.dropna(subset=["lo"]).psi.mean(); o = g.dropna(subset=["lo"])
        c = lambda q: ((q.lo<=t)&(q.hi>=t)).mean() if len(q) else np.nan
        print(f"   omega={OM} {LINK} loading of always={g.la.mean():.3f} anyplan>5%: {(g.ra>.05).mean():.2f} rho={g.rho.quantile(.1):.2f}/{g.rho.median():.2f}/{g.rho.quantile(.9):.2f} weighted>5%: {(g.rw>.05).mean():.2f} (mean {g.rw.mean():.3f}) keep-cover any={c(o[o.ra<=.05]):.3f} weighted={c(o[o.rw<=.05]):.3f}")
        print(f"   {m:5s} {k:6s} n={len(g)} shown={len(o)} cover_truth={((o.lo<=t)&(o.hi>=t)).mean():.3f} cover_own={((o.lo<=o.psi.mean())&(o.hi>=o.psi.mean())).mean():.3f} rmsSE/SD={np.sqrt((o.se**2).mean())/o.psi.std():.3f} bias/SD={(o.psi.mean()-t)/o.psi.std():.2f} {g.st.value_counts().to_dict()} {g.lab.value_counts().to_dict()}")
