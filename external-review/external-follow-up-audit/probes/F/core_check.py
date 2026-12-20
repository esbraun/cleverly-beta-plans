"""Fixed records. Independent score, influence and wrong-term controls. No study draws."""
import traceback

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
from cleverly.survival import _chunked as C, _targeting as T

SEED = 6419


def check(label, got, want, tol=1e-10):
    error = float(np.max(np.abs(np.asarray(got) - want)))
    print(label, "max error", error, "expected <=", tol, "ok", error <= tol)


def control(label, mutation, tol=1e-10):
    diff = float(np.max(np.abs(mutation)))
    print("CONTROL", label, "change", diff, "expected >", tol, "detected", diff > tol)


def point():
    rows = []
    # 1000 per stratum, overlap and arm-by-stratum interaction.
    for x in (0, 1):
        p = (.30, .70)[x]
        for a in (0, 1):
            n = int(round(1000 * (p if a else 1 - p)))
            y = ((.30, .70), (.50, .40))[x][a]
            rows.extend((x, a, int(i < round(n * y)), 1 + 1.5*x, p, 1-p) for i in range(n))
    f = pd.DataFrame(rows, columns="x a y w p1 p0".split())
    # Contiguous groups get different sizes, influence sums and weight shares.
    h = f["h"] = (90 * (np.arange(len(f)) / len(f))**.8).astype(int)
    fit = TMLE(outcome_learner=LogisticRegression(max_iter=500), cross_fit=False,
               estimands=("ey0", "ey1", "ate", "rr"), random_state=SEED,
               simultaneous=False).fit(
        f, outcome="y", treatment="a", covariates=["x"], weights="w", id="h",
        treatment_probabilities={0.: "p0", 1.: "p1"}, mechanism_law="target").single()
    fl = fit.fluctuations["mean"]
    w = f.w.to_numpy() / f.w.mean()
    y = f.y.to_numpy()
    arms, ic = [], []
    control("point untargeted score", fl.score_initial)
    for a in (0, 1):
        q = fl.targeted.arms[float(a)]
        H = (f.a.to_numpy() == a) / f[f"p{a}"].to_numpy()
        m = (w*q).mean()
        arms.append(m)
        score = w*H*(y-q)
        d = score + w*(q-m)
        ic.append(d)
        check(f"arm {a} score / scale", score.mean() / (w*H).mean(), 0.)
        control(f"arm {a} missing weight on standardization", (w-1)*(q-m))
        control(f"arm {a} missing weight on residual", (w-1)*H*(y-q))
    for name, target, d in (("ate", arms[1]-arms[0], ic[1]-ic[0]),
                            ("rr", arms[1]/arms[0], ic[1]/arms[1]-ic[0]/arms[0])):
        e = fit[name]
        print(name, e.support.label, "observed, expected", e.psi, target)
        check(name+" point", e.psi, target)
        check(name+" EIF", e.influence_curve, d)
        control(name+" reverse reference", 2*ic[0] / (arms[0] if name == "rr" else 1.))
        # Delete a whole group in the linearized ratio, centering at the full ratio.
        ids = np.unique(h)
        leave = np.array([d[h != j].sum() / w[h != j].sum() for j in ids])
        v = (1 - 1/len(ids))*np.sum((leave - d.sum()/w.sum())**2)
        print(name, "variance observed, expected", e.variance, v)
        check(name+" CV3", e.variance, v)
        control(name+" equal shares", len(ids)*np.var(np.bincount(h, weights=d),
                                                        ddof=1)/len(w)**2 - v)


def panel():
    # Fixed two-visit records. Retention precedes the next history and terminal response.
    rng = np.random.default_rng(SEED)
    n = 2000
    w = rng.integers(2, size=n)
    g1, r1 = .4 + .2*w, .9 - .15*w
    a = rng.binomial(1, g1)
    c = rng.binomial(1, r1)
    l = rng.binomial(1, .25+.25*a+.15*w)
    g2, r2 = .35 + .3*l, .7 + .2*l
    b = rng.binomial(1, g2)
    k = rng.binomial(1, r2)
    y = rng.binomial(1, .12+.2*l+.15*b+.2*w+.12*a*b)
    f = pd.DataFrame(dict(W=w, A=a, C=c, L=l, B=b, R=k, Y=y), dtype=float)
    f.loc[c == 0, ["L", "B", "R"]] = np.nan
    f.loc[c*k == 0, "Y"] = np.nan
    pg = np.column_stack([g1, g2])
    pr = np.column_stack([r1, r2])
    pg[c == 0, 1] = pr[c == 0, 1] = np.nan
    def estimate(frame):
        return LTMLE({"always": 1, "never": 0}, n_folds=2, random_state=SEED,
                     outcome_learner=LogisticRegression(max_iter=500),
                     pseudo_learner=LinearRegression(), simultaneous=False).fit(
            frame, outcome="Y", treatment=["A","B"], baseline=["W"], time_varying=[[],["L"]],
            censoring=["C","R"], treatment_probabilities=pg, censoring_probabilities=pr)
    fit = estimate(f)
    for label, z in (("always", 1), ("never", 0)):
        s, t = fit.fits[label].steps
        p1, p2 = (g1, g2) if z else (1-g1, 1-g2)
        h = (a == z)*c/(p1*r1)
        j = h*(b == z)*k/(p2*r2)
        q, v = s.targeted, t.targeted
        e = fit[f"ey_regimen[{label}]"]
        d = q-q.mean() + h*(v-q) + j*(y-v)
        print(label, e.support.label, "observed, expected", e.psi, q.mean())
        check(label+" plug-in", e.psi, q.mean())
        check(label+" EIF", e.influence_curve, d)
        control(label+" baseline term", q-q.mean())
        control(label+" omit retention denominator", j*(1-r1*r2)*(y-v))
        control(label+" omit prior adherence", (a != z)*c*(b == z)*k*(y-v)/(p1*p2*r1*r2))
        control(label+" ignore last censoring", h*(b == z)*(1-k)*(y-v)/(p2*r2))
        for i, (node, m, outcome, pred) in enumerate(((s,h,v,q),(t,j,y,v)),1):
            tag = f"{label} t={i}"
            check(tag+" H", node.clever, m)
            check(tag+" relative score", np.sum(m*(outcome-pred))/m.sum(), 0.)
            control(tag+" reversed residual", 2*m*(outcome-pred))
            control(tag+" initial score", np.sum(m*(outcome-node.initial))/m.sum())
    for train, held in fit.folds:
        flipped = f.copy()
        flipped.loc[held,"Y"] = 1 - flipped.loc[held,"Y"]
        alternative = estimate(flipped)
        for label in ("always","never"):
            for i, node in enumerate(fit.fits[label].steps):
                shift = node.initial - alternative.fits[label].steps[i].initial
                check(f"{label} held initial t={i+1}", shift[held], 0.)
                control(f"{label} exposed initial t={i+1}", shift[train])


def survival():
    # Four distinct times, two causes, censorings tied with failures, different follow-up.
    n = 240
    a = np.arange(n) % 2
    x = (np.arange(n)//2) % 2
    g = .35+.30*x
    t = np.arange(4)
    end = (np.arange(n)//4) % 5
    cause = (np.arange(n)//20) % 3
    risk = t <= end[:,None]
    events = np.array([(t == end[:,None]) & (cause[:,None] == j) for j in [1,2]])
    G = (.90-.06*x[:,None])**t
    wt = np.array([1/((1-g)[:,None]*G),1/(g[:,None]*G)])
    base = np.array([[.09,.14],[.18,.08]])[:,:,None,None]
    jumps = base + .008*t + .025*x[:,None]
    omega = np.eye(4)[[1,3]]
    data = T.Problem(a,risk,events,wt,omega)
    cut = 1/(np.sqrt(n)*np.log(n))

    class Blocks(C.DensePlan):
        @property
        def bounds(self):
            return [(0,53),(53,141),(141,n)]

        def problem(self,k):
            r = slice(*self.bounds[k])
            return T.Problem(a[r], risk[r], events[:,r], wt[:,r], omega)

        def initial(self,k):
            return jumps[:,:,slice(*self.bounds[k])].copy()

    dense = T.walk(data,jumps.copy(),cutoff=cut)
    replay = C.run_walk(Blocks(data,jumps), cutoff=cut, resident=1)
    print("steps, replayed expected positive", dense.steps, replay.replayed)
    for key in ["psi","score","influence"]:
        check("replay "+key, getattr(replay.result.evaluation,key), getattr(dense.evaluation,key))
    control("unchanged block", dense.initial.influence[141:] - dense.evaluation.influence[141:])
    for tag, lam, ev in [("initial",jumps,dense.initial),("final",dense.dlam,dense.evaluation)]:
        cols, means, wrong, off, late = [], [], [], [], []
        for arm in [0,1]:
            S = np.cumprod(1-lam[arm].sum(axis=0),axis=1)
            pre = np.column_stack([np.ones(n), S[:,:-1]])
            residual = events-risk*lam[arm]
            M = residual*wt[arm]*(a[:,None] == arm)
            for j in [0,1]:
                F = np.cumsum(pre*lam[arm,j],axis=1)
                for last in [1,3]:
                    tail = (F[:,[last]]-F)/S*(t <= last)
                    own = (t <= last)-tail
                    terms = own*M[j]-tail*M[1-j]
                    cols.append(F[:,last]-F[:,last].mean()+terms.sum(axis=1))
                    means.append(F[:,last].mean())
                    wrong.append((tail*M[1-j]).sum(axis=1))
                    off.append((tail*M.sum(axis=0)*(1-S/pre)).sum(axis=1))
                    late.append((terms*(1/(.9-.06*x[:,None])-1)).sum(axis=1))
        D = np.column_stack(cols)
        check(tag+" incidence", ev.psi, np.array(means))
        check(tag+" EIF", ev.influence, D)
        check(tag+" score", ev.score, D.mean(axis=0))
        ratio = np.max(np.abs(D.mean(axis=0)) / np.sqrt((D**2).mean(axis=0)))
        print(tag,"standardized score",ratio,"cutoff",cut,"inside",ratio <= cut)
        control(tag+" omit other cause", wrong)
        control(tag+" use pre-jump survival in tail", off)
        control(tag+" use next censor probability", late)
    print("both expected converged",dense.converged,replay.result.converged)


for run in [point,panel,survival]:
    print("BEGIN",run.__name__)
    try:
        run()
    except Exception:
        traceback.print_exc()
