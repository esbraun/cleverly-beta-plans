"""TMLE against the one-step on the same fit, under learner arms, on fresh draws of law S.

PYTHONPATH=<repo> python onestep.py OUT LAW N R START JOBS ARMS
Arms: study (the study's learners), orhr (oracle h and r), orall (oracle g, q, h, r and b;
the study's pseudo-regressions).  For each fit it records, per label, the TMLE estimate and
SE, the engine-reported SE against sd(IC)/sqrt(n) recomputed from the result's IC, the one-step
estimate (untargeted plug-in plus the mean of the untargeted IC) and its SE, and the largest
single-row share of the b-tilt's information for block (1, 0) (its leverage).
Own streams: x5s-review-n<N>.
"""
import sys, json, warnings
import numpy as np
from multiprocessing import Pool
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static_pilot as pilot
from cleverly.estimators import _mediation_targeting as T
from cleverly.estimators.mediation import MediationTMLE

def kwargs(m, arm):
    kw = law.learners(m, "truth")
    roles = {"orhr": ("h", "r"), "orall": ("g", "q", "h", "r", "b")}.get(arm, ())
    for role in roles:
        key = law.ROLE_KEYWORDS[role]
        if key in kw: kw[key] = law.Oracle(m.name, role)
    return kw

def one(task):
    name, r, n, arms = task
    warnings.simplefilter("ignore")
    m = law.LAWS[name]
    sample, fit = pilot.seeds("x5s-review-n%d" % n, name, "truth", r)
    data = law.mediation_data(m, m.draw(n, sample))
    out = {"law": name, "replicate": r, "n": n, "arms": {}}
    blocks = law.block_names(); eff = law.effect_names(m)
    for arm in arms:
        try:
            est = MediationTMLE(functional="interventional" if m.has_z else "natural", n_folds=law.N_FOLDS,
                                g_bounds=law.BOUND, q_bounds=None, random_state=fit, **kwargs(m, arm))
            res = est.fit(data)
            ic = res.influence_curves
            un = T.target_static(res.data, est._outcome(res.data), res.nuisance, law.BLOCKS,
                                 bound=res.targeting.bound, alpha=est.submodel_alpha,
                                 tol=min(est.tol, 1e-12), targeted=False)
            os_psi = un.psi + un.influence.mean(axis=0)
            os_ic = un.influence - un.influence.mean(axis=0)
            rec = {}
            labs = {"theta11": (0, None), "theta10": (1, None), "theta00": (2, None),
                    eff[0]: (1, 2), eff[1]: (0, 1), eff[2]: (0, 2)}
            for lab, (i, j) in labs.items():
                engine = blocks[i] if j is None else eff[[(1, 2), (0, 1), (0, 2)].index((i, j))]
                e = res[engine]
                d = ic[engine]
                if j is None:
                    p, q = os_psi[i], os_ic[:, i]
                else:
                    p, q = os_psi[i] - os_psi[j], os_ic[:, i] - os_ic[:, j]
                rec[lab] = [float(e.psi), float(e.std_error), float(np.std(d) / np.sqrt(n)),
                            float(p), float(np.std(q) / np.sqrt(n))]
            # leverage of the b tilt column of block (1, 0)
            nu = res.nuisance
            cols = T._Columns(nu.oof, nu.oof_du, law.BLOCKS, res.targeting.bound, m.has_z)
            tr = np.asarray(res.data.treatment, float)
            z = np.asarray(res.data.confounder, float) if m.has_z else np.zeros(n)
            hy = cols.observed_outcome_columns(tr, z, nu.oof.q)[:, 1]
            bo = nu.oof.b[np.arange(n), tr.astype(int), z.astype(int)]
            info = hy ** 2 * bo * (1 - bo)
            rec["lev10"] = float(info.max() / info.sum())
            out["arms"][arm] = rec
        except Exception as exc:
            out["arms"][arm] = {"error": repr(exc)[:300]}
    return out

if __name__ == "__main__":
    path, name, n, R, start, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    arms = tuple(sys.argv[7].split(","))
    tasks = [(name, r, n, arms) for r in range(start, start + R)]
    with Pool(jobs) as p, open(path, "a") as h:
        for rec in p.imap_unordered(one, tasks, chunksize=2):
            h.write(json.dumps(rec) + "\n"); h.flush()
