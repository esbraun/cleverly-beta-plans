"""Plan rev 4 (review 3 B1): CPU cost of the learned-rule fit with the declared interacted outcome learner.

On the rule law of probe_learned_rule.py (c = -4, m = 8, 4 a W1), equal sizes, at 10 and 39
clusters, in-sample known and stacked estimated TMLE, one process, one BLAS thread. Times per fit:
the plain fit (the plain estimands of plan 5.1, main-terms learner), the learned-rule fit with the
main-terms learner (rev 3's price basis), the learned-rule fit with the interacted learner, and the
truth refits of the harness (one refit of the interacted learner per fold on its training rows).
Prints each as a multiple of the plain fit.

Run from a git archive of cleverly-tmle 69f2ff1e7 with PYTHONPATH=src:. OMP_NUM_THREADS=1.
Output: time_learned_rule.txt.
"""
import os
import sys
import time
import warnings

warnings.simplefilter("ignore")
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_learned_rule as p  # noqa: E402
from cleverly.estimators import TMLE  # noqa: E402
from cleverly.learners import GLM  # noqa: E402

PLAIN = ("ey0", "ey1", "ate", "att", "atc", "rr", "or", "ey_obs", "par", "paf")
RULE = (0.0, 4.0, 0.0, p.C, p.M)


def plain(config, frame, J):
    roles = dict(outcome="Y", treatment="A", covariates=["W1", "W2", "V"], id="cluster")
    s = dict(outcome_learner=p.learner("main"), treatment_learner=GLM(family="binomial"),
             estimands=PLAIN, simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
             targeting_scheme="pooled", stratify_folds="none")
    if config == "in_sample_known":
        roles["treatment_probabilities"] = {1.0: "g1", 0.0: "g0"}
        s.update(cross_fit=False, g_bounds=(1e-9, 1 - 1e-9))
    else:
        s.update(cross_fit=True, n_folds=min(5, J), g_bounds="auto")
    return TMLE(**s).fit(frame, **roles).single()


def refits(result, frame):
    design = np.column_stack([frame["A"], frame["W1"], frame["W2"], frame["V"]]).astype(float)
    y = frame["Y"].to_numpy()
    for train, _ in result.nuisance.folds:
        rows = np.arange(len(frame)) if len(train) == 0 else np.asarray(train)
        p.learner("interacted").fit(design[rows], y[rows])


if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    for J in (10, 39):
        for config in ("in_sample_known", "stacked_estimated"):
            frames = [p.draw(J, np.random.default_rng([7, J, r]), True, *RULE) for r in range(R)]
            out = {}
            for tag, call in (("plain", lambda f: plain(config, f, J)),
                              ("learned main", lambda f: p.fit(config, f, J, "main")),
                              ("learned interacted", lambda f: p.fit(config, f, J, "interacted"))):
                t0 = time.process_time()
                results = [call(f) for f in frames]
                out[tag] = (time.process_time() - t0) / R
                if tag == "learned interacted":
                    t0 = time.process_time()
                    for res, f in zip(results, frames):
                        refits(res, f)
                    out["truth refits"] = (time.process_time() - t0) / R
            base = out["plain"]
            print(f"J={J:<3d} {config:18s} plain {base:.4f} s; " + "; ".join(
                f"{k} {v:.4f} s ({v / base:.2f}x)" for k, v in out.items() if k != "plain"), flush=True)
