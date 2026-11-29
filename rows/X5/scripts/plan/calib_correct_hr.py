"""Calibration rows with correctly specified parametric h and r against the study's spline h/r.

Fits:    PYTHONPATH=<cleverly-tmle at 5c94c6990> python calib_correct_hr.py run OUT LAW R START JOBS
Summary: PYTHONPATH=... python calib_correct_hr.py read OUT [OUT ...]
Ready:   python calib_correct_hr.py ready [sims]   (reads calib_correct_hr_state.json)

The engine at cleverly-tmle 5c94c6990 (the per-block weighted static tilts of plan 2.3). Fresh
draws: stream "x5s-calib-correct-hr", tag "truth", n = 2000, `mediation_static_pilot.seeds`. On
each draw two fits, same data and fit seed:
- "study": the declared calibration learners (`_mediation_static_law.learners(law, "truth")`:
  ridge C = 1 additive spline h and r);
- "param": h and r replaced by a correctly specified parametric logistic model, the family
  {expit(a + b * logit h_true)} (and the same for r), fitted by unpenalized maximum likelihood:
  it contains the truth (a = 0, b = 1), as the correct GLMs of g, q and b contain theirs. This is
  diag1's "GLM on the true logit" arm (`scripts/diag1/arms.py`, `TrueLogit`).
Each record keeps the three block estimates and the block IC Gram matrix (remedy.py's `pack`).
The reader prints, per calibration row (blocks, effects, and on S the three log ratios) and arm:
SE ratio (bootstrap SD), coverage (binomial SD), SD / efficient SD (bootstrap SD), SE / eff, and
writes calib_correct_hr_state.json (per arm: SE ratio, bootstrap SD scaled to 4,000 draws,
coverage) for the ready() prediction. "ready" runs ready_predict8.py's simulation of the screen
under the pre-route rule (every confirmed departure refuses, all 27 rows at n = 2000) with each
arm's measured rows as the truth state ("central") and halfway to nominal ("half").
"""
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np
from scipy.special import logit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression

from cleverly.estimators.mediation import MediationTMLE
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
from tests.studies import mediation_static_pilot as pilot

STREAM = "x5s-calib-correct-hr"


class TrueLogit(ClassifierMixin, BaseEstimator):
    """Logistic regression on the true logit: expit(a + b * logit p_true); contains the truth."""

    def __init__(self, name="S", role="h"):
        self.name = name
        self.role = role

    def _f(self, X):
        p = np.clip(law.Oracle(self.name, self.role).probability(X), 1e-12, 1 - 1e-12)
        return logit(p)[:, None]

    def fit(self, X, y, sample_weight=None):
        self.m_ = LogisticRegression(penalty=None, max_iter=1000, tol=1e-10).fit(
            self._f(X), np.asarray(y).astype(int), sample_weight=sample_weight)
        self.classes_ = self.m_.classes_
        return self

    def predict_proba(self, X):
        return self.m_.predict_proba(self._f(X))

    def predict(self, X):
        return self.m_.predict(self._f(X))


def kwargs(m, arm):
    kw = law.learners(m, "truth")
    if arm == "param":
        for role in ("h", "r"):
            key = law.ROLE_KEYWORDS[role]
            if key in kw:
                kw[key] = TrueLogit(m.name, role)
    return kw


def pack(psi, ic, n):
    icc = ic - ic.mean(axis=0)
    return {"psi": [float(x) for x in psi], "gram": (icc.T @ icc / n).tolist()}


def one(task):
    name, r, n = task
    warnings.simplefilter("ignore")
    m = law.LAWS[name]
    sample, fit = pilot.seeds(STREAM, name, "truth", r)
    data = law.mediation_data(m, m.draw(n, sample))
    out = {"law": name, "replicate": r, "n": n, "arms": {}}
    for arm in ("study", "param"):
        try:
            est = MediationTMLE(functional="interventional" if m.has_z else "natural",
                                n_folds=law.N_FOLDS, g_bounds=law.BOUND,
                                q_bounds=(0.0, 1.0) if m.continuous else None,
                                random_state=fit, **kwargs(m, arm))
            res = est.fit(data)
            out["arms"][arm] = pack(res.targeting.psi, res.targeting.influence, n)
        except Exception as exc:  # recorded as a refused fit
            out["arms"][arm] = {"error": repr(exc)[:300]}
    return out


def run(argv):
    path, name = argv[0], argv[1]
    R, start, jobs = int(argv[2]), int(argv[3]), int(argv[4])
    with Pool(jobs) as p, open(path, "a") as h:
        for rec in p.imap_unordered(one, [(name, r, 2000) for r in range(start, start + R)],
                                    chunksize=2):
            h.write(json.dumps(rec) + "\n")
            h.flush()


def rows_of(name):
    m = law.LAWS[name]
    eff = law.effect_names(m)
    rows = {"theta11": ("lin", [1, 0, 0.0]), "theta10": ("lin", [0, 1, 0.0]),
            "theta00": ("lin", [0, 0, 1.0]), eff[0]: ("lin", [0, 1, -1.0]),
            eff[1]: ("lin", [1, -1, 0.0]), eff[2]: ("lin", [1, 0, -1.0])}
    if name == "S":
        rows.update({k: ("log", v) for k, v in law.RATIOS.items()})
    return rows


def read(paths):
    rng = np.random.default_rng(2026)
    state = {}
    for path in paths:
        recs = [json.loads(x) for x in open(path) if x.strip()]
        name, n = recs[0]["law"], recs[0]["n"]
        tr = study.truths(name)
        print(f"{name} n={n} draws {len(recs)}")
        for arm in ("study", "param"):
            keep = [r for r in recs if "error" not in r["arms"][arm]]
            R = len(keep)
            print(f" arm {arm}: {R} fits, {len(recs) - R} refused")
            P = np.array([r["arms"][arm]["psi"] for r in keep])
            G = np.array([r["arms"][arm]["gram"] for r in keep])
            for lab, (kind, c) in rows_of(name).items():
                if kind == "lin":
                    c = np.array(c)
                    e = P @ c
                    var = np.einsum("i,rij,j->r", c, G, c)
                    t = tr[lab]
                else:
                    i, j = c
                    e = np.log(P[:, i] / P[:, j])
                    a, b = 1 / P[:, i], -1 / P[:, j]
                    var = a ** 2 * G[:, i, i] + b ** 2 * G[:, j, j] + 2 * a * b * G[:, i, j]
                    t = np.log(tr[lab])
                s = np.sqrt(var / (n - 1))
                eff = study.EFFICIENCY_BOUNDS[f"{name}_{lab}"] / np.sqrt(n)
                bs = np.array([(s[k].mean() / e[k].std(ddof=1), e[k].std(ddof=1) / eff)
                               for k in (rng.integers(0, R, R) for _ in range(400))])
                cov = float(np.mean(np.abs(e - t) <= 1.96 * s))
                ratio = s.mean() / e.std(ddof=1)
                print(f"  {lab:8s} SE ratio {ratio:.3f} ({bs[:, 0].std():.3f})  "
                      f"cov {cov:.3f} ({np.sqrt(cov * (1 - cov) / R):.3f})  "
                      f"SD/eff {e.std(ddof=1) / eff:.3f} ({bs[:, 1].std():.3f})  "
                      f"SE/eff {s.mean() / eff:.3f}  bias/SD {(e.mean() - t) / e.std(ddof=1):+.3f}")
                state.setdefault(arm, []).append(
                    [name, lab, float(ratio), cov, float(bs[:, 0].std() * np.sqrt(R / 4000))])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "calib_correct_hr_state.json"), "w") as h:
        json.dump(state, h, indent=1)


def ready(argv):
    import ready_predict8 as rp
    sims = int(argv[0]) if argv else 20000
    state = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        "calib_correct_hr_state.json")))
    rng = np.random.default_rng(20261201)
    for arm, rows in state.items():
        st = [tuple(r) for r in rows]
        half = [(lw, k, 1 + (se - 1) / 2, 0.95 + (p - 0.95) / 2, b) for lw, k, se, p, b in st]
        # empirical Bayes: true departure ~ N(0, tau^2) per leg; shrink each 1,000-draw reading
        se = np.array([r[2] for r in st]); cv = np.array([r[3] for r in st])
        sd_se = np.array([r[4] for r in st]) * 2.0  # back to the 1,000-draw SD
        sd_cv = np.sqrt(cv * (1 - cv) / 1000)
        t2_se = max(0.0, np.mean((se - 1) ** 2 - sd_se ** 2))
        t2_cv = max(0.0, np.mean((cv - 0.95) ** 2 - sd_cv ** 2))
        k_se, k_cv = t2_se / (t2_se + sd_se ** 2), t2_cv / (t2_cv + sd_cv ** 2)
        print(f"{arm:6s} 27 rows: chi2 SE leg {np.sum(((se - 1) / sd_se) ** 2):.1f}, coverage leg "
              f"{np.sum(((cv - 0.95) / sd_cv) ** 2):.1f} (df 27); tau SE {np.sqrt(t2_se):.4f}, "
              f"coverage {np.sqrt(t2_cv):.4f}")
        eb = [(lw, k, 1 + ks * (x - 1), 0.95 + kc * (c - 0.95), b)
              for (lw, k, x, c, b), ks, kc in zip(st, k_se, k_cv)]
        for name, s_ in (("central", st), ("half", half), ("eb", eb)):
            for rho in (0.0, 0.5):
                P, by, _, _ = rp.simulate(s_, rho, "old", rng, sims)
                print(f"{arm:6s} {name:8s} rho={rho}: P(ready passes, pre-route rule) {P:.3f}; "
                      "refused by law " + ", ".join(f"{k} {v:.3f}" for k, v in by.items()))


if __name__ == "__main__":
    {"run": run, "read": read, "ready": ready}[sys.argv[1]](sys.argv[2:])
