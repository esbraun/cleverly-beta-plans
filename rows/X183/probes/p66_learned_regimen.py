"""p66: learned_regimen_truth independent check (group C).
Fit the tutorial's LearnedRegimen LTMLE, rebuild each fold's rule pair with my own sklearn refit (checked
against the stored fold_rules), then value each fold pair by (a) Monte Carlo of the intervened law applying
the fitted models to fresh patients and (b) adaptive quadrature; compare the fold-size-weighted value."""
import time, numpy as np
from scipy.stats import norm
from scipy.integrate import quad
from sklearn.base import clone
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.datasets import make_two_decision_rules, learned_regimen_truth, TWO_DECISION_COLUMNS
from cleverly.longitudinal import LTMLE, LearnedRegimen
ex = lambda x: 1/(1+np.exp(-x))
def Q(a1, a2, s, w, al): return ex(-0.2 + 0.6*w - 0.2*al + 0.3*s + a2*(-0.1 + 1.2*s - 0.6*a1) + a1*(0.3 + 1.2*w))
out = []
def P(*a):
    t = " ".join(str(x) for x in a); print(t, flush=True); out.append(t)
for SEED, NF in ((7, 10), (3, 5)):
    frame, truth = make_two_decision_rules(n=2000, seed=SEED)
    t0 = time.time()
    fit = LTMLE(regimens=LearnedRegimen(), outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
                pseudo_learner=make_pipeline(PolynomialFeatures(3, include_bias=False), LinearRegression()),
                treatment_learner=LogisticRegression(C=1e6, max_iter=1000), censoring_learner=LogisticRegression(C=1e6, max_iter=1000),
                n_folds=NF, random_state=11).fit(frame, **TWO_DECISION_COLUMNS)
    lib = learned_regimen_truth(fit, frame)
    P(f"== seed={SEED} folds={NF}: fit {time.time()-t0:.1f}s; learned_regimen_truth={lib:.6f}; ey_best_rules={truth['ey_best_rules']:.6f}")
    n = len(frame); a1 = frame.navigation.to_numpy(float); a2 = np.nan_to_num(frame.telemonitoring.to_numpy(float))
    fol = (frame.tracked_14 == 1).to_numpy(); comp = fol & (frame.tracked_30 == 1).to_numpy()
    x1 = frame[["readiness", "lives_alone"]].to_numpy(float); x2 = np.nan_to_num(frame[["readiness", "lives_alone", "self_care_14"]].to_numpy(float))
    y = np.nan_to_num(frame.home_30.to_numpy(float)); stored = np.asarray(fit.learned_regimen.fold_rules).astype(int)
    rng = np.random.default_rng(999); M = 2_000_000
    W = rng.uniform(-1, 1, M); AL = (rng.random(M) < 0.5).astype(float); Z = rng.standard_normal(M)
    mc_vals, q_vals, sizes, mism = [], [], [], 0
    for fold, (train, test) in enumerate(fit.folds):
        rows = np.zeros(n, bool); rows[np.asarray(train)] = True
        sec = {}; fst = {}
        for arm in (0.0, 1.0):
            pr = []
            for later in (0.0, 1.0):
                m = clone(LogisticRegression(C=1e6, max_iter=1000)).fit(x2[rows & comp & (a1 == arm) & (a2 == later)], y[rows & comp & (a1 == arm) & (a2 == later)])
                sec[arm, later] = m; pr.append(np.clip(m.predict_proba(x2)[:, 1], 0, 1))
            tgt = np.where(pr[1]-pr[0] > 0, pr[1], pr[0])
            fst[arm] = clone(make_pipeline(PolynomialFeatures(3, include_bias=False), LinearRegression())).fit(x1[rows & fol & (a1 == arm)], tgt[rows & fol & (a1 == arm)])
        # check reconstruction vs stored
        b = np.column_stack([np.clip(fst[k].predict(x1), 0, 1) for k in (0.0, 1.0)]); r1 = (b[:, 1]-b[:, 0] > 0).astype(int)
        bl = np.where(r1 == 1, sec[1.0, 1.0].predict_proba(x2)[:, 1]-sec[1.0, 0.0].predict_proba(x2)[:, 1], sec[0.0, 1.0].predict_proba(x2)[:, 1]-sec[0.0, 0.0].predict_proba(x2)[:, 1])
        r2 = ((bl > 0) & fol).astype(int)
        mism += int(np.sum(np.any(np.column_stack([r1, r2]) != stored[fold], 1)))
        # (a) MC: apply the rules to fresh patients of the intervened law
        X1 = np.column_stack([W, AL]); B = np.column_stack([np.clip(fst[k].predict(X1), 0, 1) for k in (0.0, 1.0)])
        D1 = (B[:, 1]-B[:, 0] > 0).astype(float); S = 0.5*W + 0.2*AL - 0.8*D1 + Z; X2 = np.column_stack([W, AL, S])
        D2 = np.zeros(M)
        for arm in (0.0, 1.0):
            idx = D1 == arm
            D2[idx] = (sec[arm, 1.0].predict_proba(X2[idx])[:, 1] - sec[arm, 0.0].predict_proba(X2[idx])[:, 1] > 0)
        q = Q(D1, D2, S, W, AL); mc_vals.append((q.mean(), q.std()/np.sqrt(M)))
        # (b) adaptive quadrature over readiness (split at rule switches) and self_care (split at cutoff)
        def cond(w, al):
            d1 = float(np.clip(fst[1.0].predict([[w, al]]), 0, 1)[0] - np.clip(fst[0.0].predict([[w, al]]), 0, 1)[0] > 0)
            t, c = sec[d1, 1.0], sec[d1, 0.0]; co = t.coef_.ravel()-c.coef_.ravel(); ic = t.intercept_[0]-c.intercept_[0]
            mu = 0.5*w + 0.2*al - 0.8*d1; off = ic + co[0]*w + co[1]*al; sl = co[2]
            cut = -off/sl - mu
            f0 = lambda z: Q(d1, 0, mu+z, w, al)*norm.pdf(z); f1 = lambda z: Q(d1, 1, mu+z, w, al)*norm.pdf(z)
            lo, hi = (f0, f1) if sl > 0 else (f1, f0)
            cut = float(np.clip(cut, -12, 12))
            return quad(lo, -12, cut, epsabs=1e-12)[0] + quad(hi, cut, 12, epsabs=1e-12)[0]
        tot = 0.0
        for al in (0.0, 1.0):
            g = np.linspace(-1, 1, 20001); dd = np.clip(fst[1.0].predict(np.column_stack([g, np.full(g.size, al)])), 0, 1) - np.clip(fst[0.0].predict(np.column_stack([g, np.full(g.size, al)])), 0, 1) > 0
            br = [-1.0] + list(g[1:][np.diff(dd.astype(int)) != 0]) + [1.0]
            tot += 0.25*sum(quad(lambda w: cond(w, al), a, b_, epsabs=1e-10, limit=100)[0] for a, b_ in zip(br[:-1], br[1:]))
        q_vals.append(tot); sizes.append(len(test))
        P(f"  fold {fold}: mc={mc_vals[-1][0]:.6f}±{mc_vals[-1][1]:.6f} quad={tot:.6f}")
    wts = np.asarray(sizes)/n
    mc = float(np.dot(wts, [v for v, _ in mc_vals])); qv = float(np.dot(wts, q_vals)); se = float(np.dot(wts, [s for _, s in mc_vals]))  # conservative (same draws)
    P(f"  reconstructed rules mismatching stored fold_rules: {mism} rows")
    P(f"  learned_regimen_truth={lib:.6f}  MC={mc:.6f} (SE<={se:.6f}) gap/SE={(mc-lib)/se:.2f}  quad={qv:.6f} gap={lib-qv:.2e}")
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p66_learned_regimen.txt", "w").write("\n".join(out) + "\n")
