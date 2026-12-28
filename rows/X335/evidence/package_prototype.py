"""The term computed with the package's own regressions, for any learner and node count.

``fit(...)`` runs the shipped LTMLE fit, then learns the rules without each pair of folds and runs
their recursion on the same rows, with the fold's own mechanism (form ``exact``) and with the
mechanism refitted on those rows too (form ``exactg``, the shipped one). Arguments: learner, law, folds, rows, seconds,
seed offset, folder. Learners: declared, boost, forest.
"""
import os, sys, time, json, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import regimen_copy as R
from cleverly.longitudinal import LTMLE, LearnedRegimen, estimator as M, learned as LR
from cleverly.longitudinal.sequential import fit_mechanism, untargeted_recursion
from cleverly.learners.crossfit import Folds
L = R.L
HOLD = {}
_learn, _fit = M.learn_fold_rules, M.fit_learned_regimen


def _cap_learn(data, plan, **k):
    HOLD["learn"] = (data, plan, k)
    return _learn(data, plan, **k)


def _cap_fit(data, plan, mechanism, rules, **k):
    out = _fit(data, plan, mechanism, rules, **k)
    HOLD["fit"] = (data, plan, mechanism, rules, k, out)
    return out


M.learn_fold_rules, M.fit_learned_regimen = _cap_learn, _cap_fit


def OBS_C(mechanism, t):
    c = np.asarray(mechanism.censoring_observed[t - 1])
    return c if c.ndim == 1 else c[:, -1]


def curve(data, plan, mechanism, g_bounds, initial, y):
    """The uncentred curve of ``plan`` at untargeted regressions, on the unit scale.

    The mechanism is read at the observed arms, which a follower of ``plan`` took:
    ``Mechanism.cumulative`` looks a plan up by its label, and the pair plans share the fit's.
    """
    rows, running, cum = np.arange(data.n), np.ones(data.n), []
    for t in range(1, data.n_times + 1):
        arm = np.nan_to_num(np.asarray(data.node_codes(t), dtype=float)).astype(int)
        running = running * np.asarray(mechanism.treatment_observed[t - 1])[rows, arm] * OBS_C(mechanism, t)
        cum.append(np.clip(running, *g_bounds))
    cum = np.column_stack(cum)
    masks = plan.masks(data)
    out, K = initial[1].copy(), data.n_times
    for t in range(1, K + 1):
        f = masks.following(t)
        nxt = y if t == K else initial[t + 1]
        out[f] += (nxt[f] - initial[t][f]) / cum[f, t - 1]
    return out


def term():
    data, plan, mech, rules, k, out = HOLD["fit"]
    _, base_plan, lk = HOLD["learn"]
    folds, V = rules.folds, rules.folds.n_folds
    a = np.asarray(folds.assignment)
    y = LR.seed_carried(data, k["scaler"], horizon=data.n_times)
    own = curve(data, plan, mech, k["g_bounds"], {s.time: np.asarray(s.initial) for s in out.steps}, y)
    T, TG = np.zeros((V, V)), np.zeros((V, V))
    for u in range(V):
        for v in range(u + 1, V):
            train = (a != u) & (a != v)
            codes, _, _ = LR._learn_in_fold(data, base_plan, scaler=lk["scaler"], outcome_learner=lk["outcome_learner"],
                pseudo_learner=lk["pseudo_learner"], train=train, fold=None, bounds=lk["bounds"])
            pair = base_plan.with_assignment(codes)
            nodes = untargeted_recursion(data, pair, masks=pair.masks(data), horizon=data.n_times, scaler=k["scaler"],
                cause=None, outcome_learner=k["outcome_learner"], pseudo_learner=k["pseudo_learner"], fit_rows=train,
                bounds=k["node_bounds"])
            initial = {data.n_times - i: np.asarray(node.initial) for i, node in enumerate(nodes)}
            refit = fit_mechanism(data, [pair], treatment_learner=L.nuisance_learner(),
                censoring_learner=L.nuisance_learner(), folds=Folds.single(data.n), fit_rows=train)
            for into, m in ((T, mech), (TG, refit)):
                moved = own - curve(data, pair, m, k["g_bounds"], initial, y)
                into[v, u] = moved[a == v].sum() / data.n; into[u, v] = moved[a == u].sum() / data.n
    return tuple(float(np.sum(x)) for x in (T * T.T, T * T, TG * TG.T, TG * TG))


def learners(name):
    if name == "declared":
        return L.outcome_learner(), L.declared_node1()
    if name == "boost":
        from sklearn.ensemble import GradientBoostingClassifier as C, GradientBoostingRegressor as G
        kw = dict(n_estimators=50, max_depth=2, learning_rate=0.1, random_state=0)
        return C(**kw), G(**kw)
    from sklearn.ensemble import RandomForestClassifier as C, RandomForestRegressor as G
    kw = dict(n_estimators=50, min_samples_leaf=20, random_state=0)
    return C(**kw), G(**kw)


if __name__ == "__main__":
    from run_copy import LAWS, summary
    import run_copy
    name, law, V, n, secs, off, folder = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    assert law == "null", "the truth below is that of the law without effects"
    R.set_law(**LAWS[law]); t0, rows, i = time.time(), [], off
    truth = L.rule_value(L.RulePair({w: np.zeros(101) for w in (0., 1.)}, {w: {0.: 0., 1.: 0.} for w in (0., 1.)},
                                    {w: {0.: np.ones(101), 1.: np.ones(101)} for w in (0., 1.)}))[0]
    while time.time() - t0 < secs:
        o, p = learners(name)
        r = LTMLE(LearnedRegimen(), n_folds=V, random_state=i, outcome_learner=o, pseudo_learner=p,
                  treatment_learner=L.nuisance_learner(), censoring_learner=L.nuisance_learner()).fit(L.draw(n, i), **L.COLUMNS)
        e = r.estimates[L.ESTIMAND]; c, sq, cg, sqg = term()
        rows.append(dict(psi=e.psi, var=e.std_error**2, truth=truth, exact=c, exact_sq=sq, exactg=cg, exactg_sq=sqg)); i += 1
    d = pd.DataFrame(rows); d.to_csv(f"{folder}/pkg_{name}_{V}_{n}_{off}.csv", index=False)
    print(len(d), (time.time() - t0) / len(d))
