"""Approximate replay flag rates: R's arrays approximated by L1Logistic / sklearn GLM."""
import sys, math, time, warnings, json
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.exceptions import PositivityWarning
from cleverly.learners._l1_logistic import penalty_path, default_penalty_grid
from cleverly.estimators import PropensityArrays
from cleverly.utils.parallel import map_parallel
from tests.canonical.ctmle_sequence_witness import harness
from tests.studies import canonical_ctmle_sequences as study

def one(scenario, rep):
    warnings.simplefilter("ignore")
    frame, truth = study.draw_scenario(scenario, study.PRIMARY_N, rep)
    frame = frame.reset_index(drop=True)
    x = frame[list(study.COVARIATES)].to_numpy(float); a = frame["A"].to_numpy(); y = frame["Y"].to_numpy(float)
    # package fit (for package_selected)
    if scenario == "binary_learners":
        rng = np.random.default_rng(rep); split = rng.permutation(np.arange(len(frame)) % 5) + 1
    else:
        split = None
    res = study.estimator(scenario, frame, split).fit(frame, outcome="Y", treatment="A", covariates=list(study.COVARIATES)).single()
    sel = res.extra["ctmle"]; pkg_sel = int(sel.selected)
    q = LogisticRegression(C=1e6, max_iter=5000, tol=1e-12).fit(np.column_stack([a, x]), y)
    qcoef = (float(q.intercept_[0]), *map(float, q.coef_[0]))
    kw = dict(covariates=study.COVARIATES, split=np.arange(len(frame)) % 5, outcome_learner=harness.FixedLogit(qcoef))
    out = {"scenario": scenario, "rep": rep, "pkg_sel": pkg_sel + 1}
    if scenario == "binary_lasso":
        lam = list(study.study_lambdas(scenario))
        lmax = default_penalty_grid(x, a)[0]
        fits = penalty_path(x, a, None, lam + [lmax * 1e-4])
        cols = np.column_stack([f.predict_proba(x)[:, 1] for f in fits])
        chooser = harness.selector(frame, **kw)
        path = harness.indexed_path(chooser, cols)
        out["accepted"] = list(map(int, path.accepted))
        out["path_margin"] = harness.smallest_margin(path)
        opts = []
        om = math.inf
        if pkg_sel < 20:
            rem = lam[pkg_sel + 1:] + [0.0] if pkg_sel + 1 < 20 else [0.0]
            rem = [l for l in lam + [0.0] if l < (lam + [0.0])[pkg_sel]]
            ff = penalty_path(x, a, None, rem)
            fcols = np.column_stack([f.predict_proba(x)[:, 1] for f in ff])
            idx, cand, scored = harness.final_options(chooser, path, cols, fcols, pkg_sel)
            opts = scored; om = harness.option_margin(scored); out["final_idx"] = idx + 1
            out["option_losses_sorted_gap"] = om
        out["option_margin"] = om
        out["clip"] = int(not harness.interior(path, opts))
    else:
        lam = study.learner_lambdas()
        fits = [penalty_path(x, a, None, [l])[0] for l in lam]
        cols = np.column_stack([f.predict_proba(x)[:, 1] for f in fits])
        g = LogisticRegression(C=1e6, max_iter=5000, tol=1e-12).fit(x, a)
        gcoef = (float(g.intercept_[0]), *map(float, g.coef_[0]))
        pairs = [PropensityArrays(full=c, cv=c) for c in cols.T]
        selection, chooser, path = harness.public_fit(frame, treatment_candidates=pairs, treatment_learner=harness.FixedLogit(gcoef), **kw)
        out["accepted"] = list(map(int, path.accepted))
        out["path_margin"] = harness.smallest_margin(path)
        out["option_margin"] = math.inf
        out["clip"] = int(not harness.interior(path, []))
    out["near_tie"] = int(min(out["path_margin"], out["option_margin"]) < harness.MARGIN)
    # the minimum Q over the path
    lo = min(min(float(np.min(v)) for v in (c.targeted.observed, *c.targeted.arms.values())) for c in path.candidates)
    hi = max(max(float(np.max(v)) for v in (c.targeted.observed, *c.targeted.arms.values())) for c in path.candidates)
    out["qmin"], out["qmax"] = lo, hi
    # rows at the low clip value on any candidate
    lowv = 1.0 - 0.995
    out["n_low_clip"] = int(sum(int(np.sum(v <= lowv)) for c in path.candidates for v in (c.targeted.observed, *c.targeted.arms.values())))
    out["n_high_clip"] = int(sum(int(np.sum(v >= 0.995)) for c in path.candidates for v in (c.targeted.observed, *c.targeted.arms.values())))
    # unclipped rerun of the path: the R-style candidate estimate
    from unittest import mock
    from cleverly.estimators import ctmle as cm
    from cleverly.fluctuation.iterative import InitialFit, check_matching_arms
    from cleverly.utils.bounds import logit, expit as ex
    def noclip(fit, submodel, epsilon, alpha):
        return InitialFit(ex(logit(fit.observed) + submodel.observed @ epsilon),
            {l: ex(logit(v) + submodel.arms[l] @ epsilon) for l, v in fit.arms.items()})
    est_c = path.estimates
    with mock.patch.object(cm, "apply_logistic", noclip):
        if scenario == "binary_lasso":
            ch2 = harness.selector(frame, **kw); p2 = harness.indexed_path(ch2, cols)
        else:
            _, ch2, p2 = harness.public_fit(frame, treatment_candidates=pairs, treatment_learner=harness.FixedLogit(gcoef), **kw)
    out["unclip_gap"] = float(np.max(np.abs(p2.estimates - est_c)))
    out["unclip_loss_gap"] = float(np.max(np.abs(p2.likelihoods(y) - path.likelihoods(y)) / np.abs(p2.likelihoods(y))))
    out["unclip_accept_same"] = int(tuple(p2.accepted) == tuple(path.accepted))
    return out

def main(scen, R, jobs):
    t = time.time()
    rows = map_parallel(one, [(scen, r) for r in range(R)], n_jobs=jobs)
    print("secs", time.time() - t)
    for r in rows: print(json.dumps(r))
