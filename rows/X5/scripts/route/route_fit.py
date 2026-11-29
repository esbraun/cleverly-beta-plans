"""Route check fits: law S at n = 8000 and S_cont at n = 2000, spline h/r against correctly
specified h/r, on the weighted per-block engine (cleverly-tmle 3dbe7311b; engine identical to
5c94c6990, the commit of ../plan/calib_correct_hr.py, except a docstring).

Usage: PYTHONPATH=<cleverly-tmle worktree>:../plan python route_fit.py OUT LAW N R START JOBS STREAM

Reuses calib_correct_hr.py's per-draw fit (`one`: arms "study" = declared spline h/r, "param" =
logistic regression on the true logit, which contains the truth), with the sample size and the
seed stream as arguments. Streams used for route.md:
- S, n = 8000: "x5s-route-n8000", replicates 0-999 (fresh, disjoint from every earlier stream);
- S_cont, n = 2000: "x5s-calib-correct-hr", replicates 1000-1999 (continues the 1,000 draws
  of calib_correct_hr.txt, disjoint from them).
"""
import json
import sys
import warnings
from multiprocessing import Pool

import calib_correct_hr as cc
from cleverly.estimators.mediation import MediationTMLE
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static_pilot as pilot


def one(task):
    name, r, n, stream = task
    warnings.simplefilter("ignore")
    m = law.LAWS[name]
    sample, fit = pilot.seeds(stream, name, "truth", r)
    data = law.mediation_data(m, m.draw(n, sample))
    out = {"law": name, "replicate": r, "n": n, "stream": stream, "arms": {}}
    for arm in ("study", "param"):
        try:
            est = MediationTMLE(functional="interventional" if m.has_z else "natural",
                                n_folds=law.N_FOLDS, g_bounds=law.BOUND,
                                q_bounds=(0.0, 1.0) if m.continuous else None,
                                random_state=fit, **cc.kwargs(m, arm))
            res = est.fit(data)
            out["arms"][arm] = cc.pack(res.targeting.psi, res.targeting.influence, n)
        except Exception as exc:
            out["arms"][arm] = {"error": repr(exc)[:300]}
    return out


if __name__ == "__main__":
    path, name, n, R, start, jobs, stream = sys.argv[1:8]
    n, R, start, jobs = int(n), int(R), int(start), int(jobs)
    with Pool(jobs) as p, open(path, "a") as h:
        for rec in p.imap_unordered(one, [(name, r, n, stream) for r in range(start, start + R)],
                                    chunksize=2):
            h.write(json.dumps(rec) + "\n")
            h.flush()
