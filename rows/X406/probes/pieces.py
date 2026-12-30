"""Fit with fold targeting, and compute each candidate variance beside the library's. One JSON line an estimate.

python pieces.py LAW N V EVAL(0/1) SEED0 REPS OUT [fold|pooled] [estimands, colon separated]

R   the residual part of the reported variance, from the residuals of the fold updates
F   raw variance - R + R_pooled, where R_pooled reads the residuals of ONE update over all folds,
    each fold at the weight its own update gives its rows, times the shipped leverage factor
D   the same with R times the closed factor of the fold leverages (equal error variance in an arm)
G   the shipped form: the variance of the fold-centred curve times a share-weighted factor of each arm, where the factor is
    (1 + B) rho / kappa, and never less than main's. kappa is the share of the residual variance that the fold updates leave,
    rho the spread of the weights that they give the rows. t with at most kappa * count df
"""
import json, sys, warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE

def law(name, n, s):
    """frame, truth of the ATE, estimator options. Truths by 80-point Gauss-Hermite quadrature."""
    r = np.random.default_rng(s); x = r.normal(size=n)
    q, wq = np.polynomial.hermite_e.hermegauss(80); wq = wq / wq.sum()
    if name == 'ate':     # the scope's law: exactly balanced arms, linear, normal errors
        a = r.permutation(np.arange(n) % 2); y = .5*x + a + r.normal(size=n)
        return dict(x=x,a=a,y=y), 1., dict(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), q_bounds=(-12.,12.))
    if name == 'conf':    # confounded, fitted propensity, linear outcome
        a = (r.random(n) < expit(.7*x))*1; y = .5*x + a + r.normal(size=n)
        return dict(x=x,a=a,y=y), 1., dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), q_bounds=(-12.,12.))
    if name == 'wrong':   # outcome regression omits a strong covariate, unequal errors by arm
        a = (r.random(n) < expit(.7*x))*1; y = np.sin(2*x) + x + a + (.5+a)*r.normal(size=n)
        return dict(x=x,a=a,y=y), 1., dict(outcome_learner=DummyRegressor(), treatment_learner=LogisticRegression(), q_bounds=(-15.,15.))
    if name == 'weights':  # known weights unrelated to the outcome, so the truth is unchanged
        a = (r.random(n) < .5)*1; y = .5*x + a + r.normal(size=n); w = r.choice([.4, 1., 2.5], n)
        return dict(x=x,a=a,y=y,w=w), 1., dict(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), q_bounds=(-12.,12.))
    if name == 'tree':    # initial fits that differ from fold to fold
        a = (r.random(n) < expit(.4*x))*1; y = np.sin(2*x) + a + r.normal(size=n)
        return dict(x=x,a=a,y=y), 1., dict(outcome_learner=DecisionTreeRegressor(max_leaf_nodes=6, random_state=0), treatment_learner=LogisticRegression(), q_bounds=(-12.,12.))
    if name == 'cluster': # clusters of 3 with a shared error; treatment by cluster
        J = n//3; i = np.repeat(np.arange(J), 3); x = np.repeat(r.normal(size=J), 3); a = np.repeat((r.random(J) < .5)*1, 3)
        y = .5*x + a + np.repeat(r.normal(size=J), 3)*.6 + r.normal(size=n)*.8
        return dict(x=x,a=a,y=y,id=i), 1., dict(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), q_bounds=(-12.,12.))
    if name in ('skew', 'heavy'):  # one outcome in five is a cost of 5; lognormal errors
        a = (r.random(n) < .5)*1; u = 5.*(r.random(n) < .2) - 1 if name == 'skew' else np.exp(1.2*r.normal(size=n)) - np.exp(.72)
        return dict(x=x,a=a,y=a+u+.05*r.normal(size=n)), 1., dict(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), q_bounds=(-10.,60.))
    if name == 'gwt':     # the weighted form of the update
        z, t, o = law('conf', n, s); return z, t, dict(o, target_weights=True)
    if name == 'hetero':  # effect varies, skewed errors
        a = (r.random(n) < .5)*1; y = .5*x + a*(1+x) + r.exponential(size=n) - 1
        return dict(x=x,a=a,y=y), 1., dict(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), q_bounds=(-15.,25.))
    if name in ('bin','binrare'):
        lo = -.3 if name == 'bin' else -1.2
        a = (r.random(n) < expit(.4*x))*1; y = (r.random(n) < expit(lo+.6*a+.5*x))*1.
        t = float(wq @ (expit(lo+.6+.5*q)-expit(lo+.5*q)))
        return dict(x=x,a=a,y=y), t, dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression())
    raise ValueError(name)

def step(h, w, cl=None):
    """The shipped factor (1 + B) / (1 - 2A + B) of one update with covariate h, and 1 - 2A + B.

    With cl the shares are totals over the clusters, as in the library."""
    S, T = (w*h*h).sum(), (w*w*h*h).sum()
    if not S > 0: return 1., 1.
    l, q = w*h*h/S, (w*h)**2/T
    if cl is not None: l, q = np.bincount(cl, weights=l), np.bincount(cl, weights=q)
    k = 1 - 2*(l*q).sum() + (l*l).sum()
    if k < .5: return 3., k          # the shipped hold at a count of 2
    return (1 + (l*l).sum())/k, k

def columns(kind, A, g, mu, on1):
    """(covariate H, what the plug-in moves by per unit of the update k, gradient, group) of each update."""
    mean = [((A == a)/g[:, a], 1/g[:, a]) for a in (0, 1)]
    if kind == 'ey1': return [(*mean[1], 1., 'mean')]
    if kind == 'ate': return [(*mean[1], 1., 'mean'), (*mean[0], -1., 'mean')]
    if kind == 'rr': return [(*mean[1], 1/mu[1], 'mean'), (*mean[0], -1/mu[0], 'mean')]
    if kind == 'att': return [(on1 - (1-on1)*g[:, 1]/g[:, 0], on1*(1+g[:, 1]/g[:, 0]), 1., 'att')]

def candidates(b, e, kind, ev):
    rep = b.repeats[0]; nu, d = rep.nuisance, b.data
    f = np.asarray(nu.folds.assignment if hasattr(nu.folds, 'assignment') else nu.folds.labels); V = f.max()+1
    w = np.asarray(d.weights, float); A = np.asarray(d.treatment, float); on1 = (A == 1)*1.
    cols = [nu.propensity.column_for(a) for a in (0., 1.)]
    bounds = b.config.g_bounds_conditional if kind == 'att' else b.config.g_bounds
    g = np.asarray(nu.bounded_propensity(bounds))[:, cols]; span = nu.scaler.range
    y = np.asarray(nu.scaler.scale(d.outcome), float); init = np.asarray(nu.outcome.observed, float)
    mass = w*on1 if kind == 'att' else w                      # what the estimate averages over
    den = mass.sum(); mv = np.bincount(f, weights=mass, minlength=V)
    c = (den/(V*np.maximum(mv, 1e-300)))[f] if ev else np.ones(len(w))
    unit = np.arange(len(w)) if d.cluster is None else np.unique(np.asarray(d.cluster), return_inverse=True)[1]
    fits = rep.fluctuations; mean = fits['mean'].targeted if 'mean' in fits else None
    mu = [float((w*nu.scaler.unscale_levels(np.asarray(mean.arms[float(a)]))).sum()/w.sum()) for a in (0, 1)] if kind == 'rr' else None
    raw = e.variance/(e.leverage.multiplier if e.leverage is not None else 1.)
    R = F = D = 0.; fac = []; part = []; dfs = []; kept = []; gone = 0.; least = 10**9
    for H, k, grad, group in columns(kind, A, g, mu, on1):
        star = np.asarray(fits[group].targeted.observed, float); z = w*H
        eps = (z*(y-init)*c).sum()/(z*H*c).sum(); pooled = y - init - eps*H
        Sv = np.bincount(f, weights=z*H, minlength=V); kv = np.bincount(f, weights=w*k, minlength=V)
        r = np.where(Sv > 0, kv/np.where(Sv > 0, Sv, 1), 0.)[f]
        scale = (grad*span/den)**2; on = H != 0
        T = ((z*c)**2)[on]; keepv = np.array([step(H[on & (f == v)], w[on & (f == v)], unit[on & (f == v)])[1] if (on & (f == v)).any() else 1. for v in range(V)])
        keep = (T*keepv[f[on]]).sum()/T.sum(); kept.append(keep)
        gone += float((mass*c*(Sv[f] == 0)).sum()/den); least = min(least, int(np.bincount(f[on], minlength=V).min()))
        m, _ = step((H*c)[on], w[on], unit[on]); own = scale*((z*c*(y-star))**2).sum()
        R += own; F += scale*m*((r*z*c*pooled)**2).sum()
        lost_mass = float((mass*c*(Sv[f] == 0)).sum()/den)
        q = (z*z)[on]/(z*z)[on].sum(); l = (z*H)[on]/(z*H)[on].sum(); q, l = np.bincount(unit[on], weights=q), np.bincount(unit[on], weights=l); rho = (T*r[on]**2).sum()/T.sum()/(1-lost_mass)**2
        fac.append((1+(l*l).sum())*rho/max(keep, 1e-9)); part.append(own); dfs.append(keep/(q*q).sum())
        D += own*m*(T*r[on]**2).sum()/T.sum()/max(keep, 1e-9)
    sh = np.array(part)/sum(part) if sum(part) > 0 else np.ones(len(part))/len(part)
    # the fold-centred curve: a stacked curve holds part of the lost noise between its folds
    u = np.asarray(e.influence_curve, float); u = u - u.mean(); within = u - (np.bincount(f, weights=u, minlength=V)/np.maximum(np.bincount(f, minlength=V), 1))[f]
    base = ((np.bincount(unit, weights=within))**2).sum()/len(u)**2      # second moment of the units' totals
    G = max(base*(1 + sh @ (np.array(fac)-1)), e.variance)
    return dict(G=float(G), dfG=float(min(dfs)), raw=float(raw), R=float(R), F=float(raw-R+F), D=float(raw-R+D), kept=min(kept), gone=gone, least=least)

def one(name, n, V, ev, s, scheme='fold', kinds=('ate',)):
    z, t, o = law(name, n, s)
    b = TMLE(n_folds=V, targeting_scheme=scheme, cv_evaluation=bool(ev), estimands=tuple(kinds), random_state=s, simultaneous=False, **o).fit(pd.DataFrame(z), outcome='y', treatment='a', covariates=['x'], **(dict(weights='w') if 'w' in z else {}), **(dict(id='id') if 'id' in z else {}))
    b = b.single() if hasattr(b, 'single') else b; out = []
    for kind, (key, e) in zip([k for k in kinds], [(k, next(x for q, x in b.estimates.items() if q.split('[')[0] == k or q == k)) for k in kinds]):
        d = dict(law=name, n=n, V=V, ev=ev, s=s, kind=kind, scheme=scheme, t=truth(name, kind, t), psi=float(e.log_psi if kind == 'rr' else e.psi), shown=bool(e.supplies_inference), label=e.support.label, status=e.inference)
        if d['shown']:
            lo, hi = e.ci
            if kind == 'rr': lo, hi = np.log(lo), np.log(hi)
            d.update(lo=float(lo), hi=float(hi), var=float(e.variance), df=float(e.leverage.df) if e.leverage else 1e6)
            if scheme == 'fold': d.update(candidates(b, e, kind, ev))
        out.append(d)
    return out

def truth(name, kind, ate):
    if kind == 'ate': return ate
    if kind == 'ey1': return 1. if not name.startswith('bin') else BIN(name)[1]
    if kind == 'rr': return float(np.log(BIN(name)[1]/BIN(name)[0]))
    if kind == 'att': return 1. if not name.startswith('bin') else BIN(name)[2]

def BIN(name):
    q, wq = np.polynomial.hermite_e.hermegauss(80); wq = wq/wq.sum(); lo = -.3 if name == 'bin' else -1.2
    p1, p0, g = expit(lo+.6+.5*q), expit(lo+.5*q), expit(.4*q)
    return float(wq@p0), float(wq@p1), float(wq@(g*(p1-p0))/(wq@g))

if __name__ == '__main__':
    name, n, V, ev, s0, R, out = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
    scheme = sys.argv[8] if len(sys.argv) > 8 else 'fold'; kinds = sys.argv[9].split(':') if len(sys.argv) > 9 else ['ate']
    with open(out, 'a') as fh:
        for s in range(s0, s0+R):
            try: ds = one(name, n, V, ev, s, scheme, kinds)
            except Exception as x: ds = [dict(law=name, n=n, V=V, ev=ev, s=s, kind=k, scheme=scheme, error=f'{type(x).__name__}: {x}'[:200]) for k in kinds]
            for d in ds: fh.write(json.dumps(d)+'\n')
            fh.flush()
