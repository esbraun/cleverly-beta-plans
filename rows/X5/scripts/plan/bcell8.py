"""Plan rev 8.1 (review 8 minor 6): paired weighted-vs-pooled check of the static-1 b-cell flags.

Fits run:   PYTHONPATH=<cleverly-tmle> python bcell8.py run OUT LAW CELL N R START JOBS [STREAM]
Summary:    PYTHONPATH=<cleverly-tmle> python bcell8.py read OUT [OUT ...]

Each draw is the static-1 engine pilot's own draw (stream "x5s-pilot", tag "pilot", the same
sample and fit seeds as `mediation_static_pilot.py`), unless STREAM is given (then tag "truth",
as remedy.py). On one cross-fitted fit with the cell's declared learners
(`_mediation_static_law.learners`), it records the shipped pooled targeting ("tmle", the engine
at 875a173) and the per-block weighted targeting of plan 2.3 ("wtd", `remedy.py`'s
`weighted_target`, whose scores equal the shipped ones). The reader prints, per effect, the mean
error over own SD (the pilot's b-cell reading, limit 0 for a consistent cell) for both submodels,
the paired difference with its bootstrap SD, own SD over efficient SD, and the SE ratio and
coverage of each.
"""
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "diag1-review"))
from remedy import pack, weighted_target  # noqa: E402

from cleverly.estimators import _mediation_targeting as T  # noqa: E402
from cleverly.estimators.mediation import MediationTMLE  # noqa: E402
from tests.studies import _mediation_static_law as law  # noqa: E402
from tests.studies import mediation_static as study  # noqa: E402
from tests.studies import mediation_static_pilot as pilot  # noqa: E402


def one(task):
    name, cell, r, n, stream = task
    warnings.simplefilter("ignore")
    m = law.LAWS[name]
    tag = "pilot" if stream == "x5s-pilot" else "truth"
    sample, fit = pilot.seeds(stream, name, tag, r)
    data = law.mediation_data(m, m.draw(n, sample))
    out = {"law": name, "cell": cell, "replicate": r, "n": n, "stream": stream}
    try:
        est = MediationTMLE(functional="interventional" if m.has_z else "natural",
                            n_folds=law.N_FOLDS, g_bounds=law.BOUND,
                            q_bounds=(0.0, 1.0) if m.continuous else None,
                            random_state=fit, **law.learners(m, cell))
        res = est.fit(data)
        y = est._outcome(res.data)
        nu = res.nuisance
        bnd = res.targeting.bound
        tol = min(est.tol, 1e-12)
        al = est.submodel_alpha
        out["tmle"] = pack(res.targeting.psi, res.targeting.influence, n)
        out["wtd"] = pack(*weighted_target(res.data, y, nu, law.BLOCKS, bnd, al, tol), n)
        std = T.target_static(res.data, y, nu, law.BLOCKS, bound=bnd, alpha=al, tol=tol)
        out["std_maxdiff"] = float(np.max(np.abs(std.psi - res.targeting.psi)))
    except Exception as exc:  # recorded, never dropped silently
        out["error"] = repr(exc)[:300]
    return out


def run(argv):
    path, name, cell = argv[0], argv[1], argv[2]
    n, R, start, jobs = (int(x) for x in argv[3:7])
    stream = argv[7] if len(argv) > 7 else "x5s-pilot"
    tasks = [(name, cell, r, n, stream) for r in range(start, start + R)]
    with Pool(jobs) as p, open(path, "a") as h:
        for rec in p.imap_unordered(one, tasks, chunksize=2):
            h.write(json.dumps(rec) + "\n")
            h.flush()


def read(paths):
    rng = np.random.default_rng(81)
    for path in paths:
        recs = [json.loads(x) for x in open(path) if x.strip()]
        bad = [r for r in recs if "error" in r]
        recs = [r for r in recs if "error" not in r]
        name, cell, n = recs[0]["law"], recs[0]["cell"], recs[0]["n"]
        tr = study.truths(name)
        eff = law.effect_names(law.LAWS[name])
        rows = {"theta10": [0, 1, 0.0], eff[0]: [0, 1, -1.0], eff[1]: [1, -1, 0.0],
                eff[2]: [1, 0, -1.0]}
        print(f"{name} {cell} n={n} draws {len(recs)} errors {len(bad)} "
              f"max |std - engine| {max(r['std_maxdiff'] for r in recs):.1e}")

        def get(v, c):
            P = np.array([r[v]["psi"] for r in recs])
            G = np.array([r[v]["gram"] for r in recs])
            c = np.array(c)
            return P @ c, np.sqrt(np.einsum("i,rij,j->r", c, G, c) / (n - 1))

        for lab, c in rows.items():
            e0, s0 = get("tmle", c)
            e1, s1 = get("wtd", c)
            err0, err1 = e0 - tr[lab], e1 - tr[lab]

            def stat(i):
                return (err1[i].mean() / err1[i].std(ddof=1), err0[i].mean() / err0[i].std(ddof=1))

            idx = np.arange(len(e0))
            b1, b0 = stat(idx)
            boot = np.array([stat(rng.integers(0, len(e0), len(e0))) for _ in range(500)])
            dsd = np.std(boot[:, 0] - boot[:, 1])
            cv0 = np.mean(np.abs(err0) <= 1.96 * s0)
            cv1 = np.mean(np.abs(err1) <= 1.96 * s1)
            eff_sd = ""
            key = f"{name}_{lab}"
            if key in study.EFFICIENCY_BOUNDS:
                sd = study.EFFICIENCY_BOUNDS[key]
                eff_sd = f" own/eff {err0.std(ddof=1) * np.sqrt(n) / sd:.3f}->" \
                         f"{err1.std(ddof=1) * np.sqrt(n) / sd:.3f}"
            print(f"  {lab:8s} mean/ownSD pooled {b0:+.3f} weighted {b1:+.3f} "
                  f"paired {b1 - b0:+.3f} ({dsd:.3f}) (MC SE {1 / np.sqrt(len(e0)):.3f}){eff_sd} "
                  f"| SE ratio {s0.mean() / err0.std(ddof=1):.3f}->{s1.mean() / err1.std(ddof=1):.3f} "
                  f"cov {cv0:.3f}->{cv1:.3f}")


if __name__ == "__main__":
    {"run": run, "read": read}[sys.argv[1]](sys.argv[2:])
