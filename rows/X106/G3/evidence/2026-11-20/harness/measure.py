"""One refute call in this process, for the X106 G3 overhead bound. Prints one JSON line.

Usage: python measure.py ARM N R. ARM is "plain" (no keywords), "checkpoint" (a fresh
RefutationCheckpoint directory and a no-op progress callback), or "both:SEED": one warm-up call,
then both arms in this one process in an order drawn from SEED, which removes the process-start
noise the separate-process pairs showed in the pilot. Both arms run the candidate tree.
The fit is an in-sample point TMLE with linear and logistic learners, which dummy_outcome takes."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import hashlib, json, struct, sys, tempfile, time, warnings
warnings.simplefilter("ignore")
ARM, N, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
import numpy as np, pandas as pd
import cleverly
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.validation import RefutationCheckpoint, refute
rng = np.random.default_rng(0)
w = rng.normal(size=(N, 2))
a = rng.binomial(1, 1 / (1 + np.exp(-w[:, 0])))
y = 0.5 * w[:, 0] - 0.3 * w[:, 1] + 0.5 * a + rng.normal(size=N)
frame = pd.DataFrame({"W1": w[:, 0], "W2": w[:, 1], "A": a, "Y": y})
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
result = study.identify(ATE()).estimate(
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False, random_state=0)
def run(arm):
    kwargs = dict(tests=("dummy_outcome",), n_replicates=R, random_state=7)
    with tempfile.TemporaryDirectory() as directory:
        if arm == "checkpoint":
            kwargs.update(checkpoint=RefutationCheckpoint(directory), progress=lambda record: None)
        t = time.perf_counter()
        report = refute(result, **kwargs)
        elapsed = time.perf_counter() - t
        files = sum(len(f) for _, _, f in os.walk(directory))
    return report, elapsed, files
def sha(report):
    h = hashlib.sha256()
    for test in report.tests:
        h.update(test.name.encode())
        for v in test.values:
            h.update(struct.pack("<d", v))
    return h.hexdigest()
if ARM.startswith("both:"):
    import random
    run("plain")
    arms = ["plain", "checkpoint"]; random.Random(int(ARM[5:])).shuffle(arms)
    for arm in arms:
        report, elapsed, files = run(arm)
        print(json.dumps({"arm": arm, "n": N, "R": R, "order": arms, "t_refute": elapsed, "files": files, "values_sha": sha(report), "cleverly": cleverly.__file__}), flush=True)
    raise SystemExit
out = {"arm": ARM, "n": N, "R": R, "cleverly": cleverly.__file__}
report, out["t_refute"], out["files"] = run(ARM)
out["values_sha"] = sha(report)
print(json.dumps(out), flush=True)
