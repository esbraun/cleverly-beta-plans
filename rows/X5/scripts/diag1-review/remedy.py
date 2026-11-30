"""Paired remedy check: on one cross-fitted fit, the shipped TMLE against three remedies.

PYTHONPATH=<repo> python remedy.py OUT LAW N R START JOBS ARMS [STREAM]

Per fit and block, from the engine's own folds and initial nuisances (result.nuisance):
  tmle      the engine's TMLE (estimate, IC)                                  [shipped]
  std       this script's re-implementation of the shipped targeting (must equal tmle)
  a_untIC   the TMLE estimate with the untargeted IC's SE                       remedy (a)
  wtd       weighted fluctuation: per block, each tilt has an indicator column and the clever
            covariate's magnitude as a regression weight (q: sign(du) column, |H_Z| weight;
            b: 1{A = a'} column, H_Y weight; v: 1{A = a*} column, 1/g weight); the scores are
            the shipped ones, the submodels differ                             remedy (b)
  onestep   untargeted plug-in + mean of the untargeted IC, with that IC       remedy (c)
Each record holds, per variant, the three blocks' estimates and the IC SD / sqrt(n), and the
IC covariance pieces needed for the effects and iie_rr (stored as the block IC Gram matrix).
Streams: x5s-review-n<N> (the review's fresh draws) unless STREAM is given.
"""
import sys, json, warnings
import numpy as np
from multiprocessing import Pool
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static_pilot as pilot
from cleverly.estimators import _mediation_targeting as T
from cleverly.estimators._mediation_nuisance import arm_design, out_of_fold
from cleverly.learners._fitting import fit_learner, predict_mean
from cleverly.utils.bounds import expit, logit, shrink_probabilities
from cleverly.estimators.mediation import MediationTMLE


def kwargs(m, arm):
    kw = law.learners(m, "truth")
    for role in {"orhr": ("h", "r")}.get(arm, ()):
        key = law.ROLE_KEYWORDS[role]
        if key in kw: kw[key] = law.Oracle(m.name, role)
    return kw


def lev(p, z):
    return np.where(np.asarray(z) == 1, p, 1.0 - p)


def weighted_target(data, y, nu, blocks, bound, alpha, tol):
    """Per-block weighted-fluctuation TMLE; returns psi (B,) and IC (n, B)."""
    n = data.n; w = np.asarray(data.weights, float)
    A = np.asarray(data.treatment, float); idx = A.astype(int)
    has_z = data.confounder is not None
    Z = np.asarray(data.confounder, float) if has_z else np.zeros(n)
    X = np.asarray(data.covariates, float)
    view = nu.oof
    g = np.maximum(view.g, bound); h = np.maximum(view.h, bound)
    psi = np.empty(len(blocks)); ic = np.empty((n, len(blocks)))
    rows = np.arange(n)

    def tilt_views(vw, du, k, eq, eb):
        """q~ and b~ of one view for block k at every arm and level."""
        tr, ct = blocks[k]
        q = np.array(vw.q, copy=True)
        if has_z:
            for a in range(data.n_arms):
                shift = eq * (a == tr) * np.sign(du[:, k])
                q[:, a] = expit(logit(shrink_probabilities(vw.q[:, a], alpha)) + shift)
        b = np.empty_like(vw.b)
        for a in range(data.n_arms):
            for zz in range(vw.b.shape[2]):
                b[:, a, zz] = expit(logit(shrink_probabilities(vw.b[:, a, zz], alpha)) + eb * (a == tr))
        return q, b

    def pseudo(q, b, tr):
        return b[:, tr, 0] if not has_z else b[:, tr, 1] * q[:, tr] + b[:, tr, 0] * (1 - q[:, tr])

    for k, (tr, ct) in enumerate(blocks):
        eq = 0.0
        if has_z:
            hz = (A == tr) / g[:, tr] * nu.oof_du[:, k]
            off = logit(shrink_probabilities(view.q[rows, idx], alpha))
            col = ((A == tr) * np.sign(nu.oof_du[:, k]))[:, None]
            s = T.solve_tilt(off, col, Z, w * np.abs(hz), tol=tol); eq = float(s.coefficients[0])
        q1, _ = tilt_views(view, nu.oof_du, k, eq, 0.0)
        ratio = (lev(q1[rows, idx], Z) / np.maximum(lev(view.r[rows, idx], Z), bound)) if has_z else 1.0
        hy = (idx == tr) * ratio * view.h[:, ct] / (h[rows, idx] * g[:, ct])
        b_obs = view.b[rows, idx, Z.astype(int)]
        off = logit(shrink_probabilities(b_obs, alpha))
        s = T.solve_tilt(off, (A == tr).astype(float)[:, None], y, w * hy, tol=tol); eb = float(s.coefficients[0])
        q_t, b_t = tilt_views(view, nu.oof_du, k, eq, eb)
        ytil = pseudo(q_t, b_t, tr)
        at_c = arm_design(data, np.full(n, float(ct)), X); obs = arm_design(data, A, X)
        preds = []
        for fold in range(nu.folds.n_folds):
            train = nu.train_rows(fold)
            qf, bf = tilt_views(nu.views[fold], nu.du[fold], k, eq, eb)
            model = fit_learner(nu.learners.pseudo, obs[train], pseudo(qf, bf, tr)[train], w[train], warn_unweighted=False)
            preds.append(np.clip(predict_mean(model, at_c, "regression"), 0.0, 1.0))
        v0 = shrink_probabilities(out_of_fold(nu.folds, preds), alpha)
        s = T.solve_tilt(logit(v0), (A == ct).astype(float)[:, None], ytil, w / g[:, ct], tol=tol)
        vs = expit(logit(v0) + s.coefficients[0] * 1.0)
        theta = float(np.average(vs, weights=w))
        bt_obs = b_t[rows, idx, Z.astype(int)]
        zterm = (A == tr) / g[:, tr] * nu.oof_du[:, k] * (Z - q_t[:, tr]) if has_z else 0.0
        # IC: the EIF at the targeted nuisances (H_Y read at the tilted q)
        ratio_t = (lev(q_t[rows, idx], Z) / np.maximum(lev(view.r[rows, idx], Z), bound)) if has_z else 1.0
        hy_t = (idx == tr) * ratio_t * view.h[:, ct] / (h[rows, idx] * g[:, ct])
        ic[:, k] = hy_t * (y - bt_obs) + zterm + (A == ct) / g[:, ct] * (ytil - vs) + vs - theta
        psi[k] = theta
    return psi, ic


def pack(psi, ic, n):
    icc = ic - ic.mean(axis=0)
    return {"psi": [float(x) for x in psi], "gram": (icc.T @ icc / n).tolist(), "icmean": float(np.max(np.abs(ic.mean(axis=0))))}


def one(task):
    name, r, n, arms, stream = task
    warnings.simplefilter("ignore")
    m = law.LAWS[name]
    sample, fit = pilot.seeds(stream, name, "truth", r)
    data = law.mediation_data(m, m.draw(n, sample))
    out = {"law": name, "replicate": r, "n": n, "arms": {}}
    for arm in arms:
        try:
            est = MediationTMLE(functional="interventional" if m.has_z else "natural", n_folds=law.N_FOLDS,
                                g_bounds=law.BOUND, q_bounds=(0.0, 1.0) if m.continuous else None,
                                random_state=fit, **kwargs(m, arm))
            res = est.fit(data)
            y = est._outcome(res.data); nu = res.nuisance; bnd = res.targeting.bound
            tol = min(est.tol, 1e-12); al = est.submodel_alpha
            rec = {"tmle": pack(res.targeting.psi, res.targeting.influence, n)}
            std = T.target_static(res.data, y, nu, law.BLOCKS, bound=bnd, alpha=al, tol=tol)
            rec["std_maxdiff"] = float(np.max(np.abs(std.psi - res.targeting.psi)))
            un = T.target_static(res.data, y, nu, law.BLOCKS, bound=bnd, alpha=al, tol=tol, targeted=False)
            rec["a_untIC"] = pack(res.targeting.psi, un.influence, n)
            rec["onestep"] = pack(un.psi + un.influence.mean(axis=0), un.influence, n)
            rec["wtd"] = pack(*weighted_target(res.data, y, nu, law.BLOCKS, bnd, al, tol), n)
            out["arms"][arm] = rec
        except Exception as exc:
            out["arms"][arm] = {"error": repr(exc)[:300]}
    return out


if __name__ == "__main__":
    path, name, n, R, start, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    arms = tuple(sys.argv[7].split(","))
    stream = sys.argv[8] if len(sys.argv) > 8 else "x5s-review-n%d" % n
    tasks = [(name, r, n, arms, stream) for r in range(start, start + R)]
    with Pool(jobs) as p, open(path, "a") as h:
        for rec in p.imap_unordered(one, tasks, chunksize=2):
            h.write(json.dumps(rec) + "\n"); h.flush()
