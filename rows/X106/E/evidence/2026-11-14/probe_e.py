"""One X106 part E run: fit the adaptive TMLE fixture once in a fresh process.

Usage: python probe_e.py --cell A|W|P|D --n N --arm baseline|candidate --worktree PATH
Run with PYTHONPATH=<worktree>/src. Prints flushed JSON lines: stage markers, then a record.
"""

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time

T0 = time.perf_counter()


def rss_mib() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def mark(event: str, **extra: object) -> None:
    print(json.dumps({"event": event, "t": time.perf_counter() - T0, "rss_mib": rss_mib(), **extra}), flush=True)


parser = argparse.ArgumentParser()
parser.add_argument("--cell", choices=["A", "W", "P", "D"], required=True)
parser.add_argument("--n", type=int, required=True)
parser.add_argument("--arm", choices=["baseline", "candidate"], required=True)
parser.add_argument("--worktree", required=True)
args = parser.parse_args()

mark("import_start")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import scipy  # noqa: E402
import sklearn  # noqa: E402
from scipy.special import expit  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

import cleverly  # noqa: E402
import cleverly.estimators.atmle as atmle  # noqa: E402
from cleverly import AdaptiveTMLEMethod, CausalStudy, TrialATE, TrialWithExternalData  # noqa: E402
from cleverly.learners import GLM  # noqa: E402

mark("import_end")
worktree = os.path.realpath(args.worktree)
imported = os.path.realpath(cleverly.__file__)
head = subprocess.run(["git", "-C", worktree, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
dirty = subprocess.run(["git", "-C", worktree, "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True, check=True).stdout.strip()
committed = subprocess.run(["git", "-C", worktree, "show", "HEAD:src/cleverly/estimators/atmle.py"], capture_output=True, check=True).stdout
module_matches = hashlib.sha256(open(atmle.__file__, "rb").read()).hexdigest() == hashlib.sha256(committed).hexdigest()
sentinel = hasattr(atmle._RLoss, "path")
if dirty or not module_matches or not imported.startswith(worktree + os.sep) or sentinel != (args.arm == "candidate"):
    mark("refused", imported=imported, worktree=worktree, sentinel=sentinel, dirty=dirty, module_matches=module_matches)
    sys.exit(3)
from threadpoolctl import threadpool_info  # noqa: E402

mark("fixture_start")
n = args.n
rng = np.random.default_rng(20261114)
p = {"W": 8, "D": 5}.get(args.cell, 4)
w = rng.normal(size=(n, 4))
treatment = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
intercept = -4.0 if args.cell == "D" else -0.4
y = rng.binomial(1, expit(intercept + 0.5 * treatment + 0.3 * w[:, 0] - 0.2 * w[:, 1]))
names = [f"W{j + 1}" for j in range(p)]
frame = pd.DataFrame(w, columns=names[:4])
frame["A"] = treatment
frame["Y"] = y
frame["S"] = rng.binomial(1, 0.4, size=n)
if args.cell == "D":
    # Difficult case: about 2% events and a fifth covariate nearly collinear with W1.
    frame["W5"] = w[:, 0] + 0.01 * rng.normal(size=n)
if p == 8:
    extra = rng.normal(size=(n, 4))
    for j in range(4):
        frame[f"W{j + 5}"] = extra[:, j]
design = TrialWithExternalData(outcome="Y", treatment="A", adjustment=names, source="S")
effect = CausalStudy(frame, design=design).identify(TrialATE(population="trial"))
method = AdaptiveTMLEMethod(form="pooled") if args.cell == "P" else "atmle"
cheap = dict(
    outcome_learner=GLM(family="binomial"),
    treatment_learner=LogisticRegression(max_iter=1000),
    n_folds=3,
    random_state=20261114,
)
mark("fixture_end")


def status_kib(field: str) -> int:
    for line in open("/proc/self/status"):
        if line.startswith(field + ":"):
            return int(line.split()[1])
    raise KeyError(field)


# Reset the high-water mark so VmHWM after the fit is the fit stage's own absolute peak. The
# reset also clears ru_maxrss on this kernel, so the pre-fit peak is read first and the
# whole-process peak is the larger of the two.
pre_fit_hwm_kib = status_kib("VmHWM")
with open("/proc/self/clear_refs", "w") as handle:
    handle.write("5")
rss_before_fit_kib = status_kib("VmRSS")
if status_kib("VmHWM") > rss_before_fit_kib + 4096:
    mark("refused", reason="the high-water mark did not reset")
    sys.exit(4)
mark("fit_start")
start = time.perf_counter()
try:
    result = effect.estimate(method, **cheap)
    refusal = None
except cleverly.CleverlyError as error:
    result, refusal = None, f"{type(error).__name__}: {error}"
fit_s = time.perf_counter() - start
fit_hwm_kib = status_kib("VmHWM")
mark("fit_end", fit_s=fit_s, refusal=refusal)
digest = hashlib.sha256()
widths = []
if refusal is not None:
    # An identical refusal in both arms is the outcome the bitwise contract predicts.
    digest.update(refusal.encode())
else:
    fit = result.fit
    digest.update(np.float64(fit.estimate).tobytes())
    digest.update(np.float64(fit.std_error).tobytes())
    digest.update(np.ascontiguousarray(fit.influence_curve, dtype=float).tobytes())
    for model in fit.working_models:
        for selection in (model.effect, model.bias):
            digest.update(np.asarray(selection.selected, dtype=np.int64).tobytes())
            digest.update(np.asarray(selection.risk, dtype=float).tobytes())
            digest.update(np.asarray(selection.coef, dtype=float).tobytes())
            digest.update(np.float64(selection.penalty).tobytes())
            widths.append(int(np.asarray(selection.coef).size))
    if not widths:
        raise RuntimeError("no working-model selection was hashed")
    digest.update(repr((fit.passes, fit.converged, fit.epsilon)).encode())
mark("extract_end")
record = {
    "event": "record",
    "cell": args.cell,
    "n": n,
    "arm": args.arm,
    "head": head,
    "cleverly_file": imported,
    "sentinel": sentinel,
    "fit_s": fit_s,
    "peak_rss_mib": max(pre_fit_hwm_kib, fit_hwm_kib, status_kib("VmHWM")) / 1024.0,
    "fit_stage_peak_mib": fit_hwm_kib / 1024.0,
    "incremental_fit_rss_mib": (fit_hwm_kib - rss_before_fit_kib) / 1024.0,
    "rss_before_fit_mib": rss_before_fit_kib / 1024.0,
    "events": int(frame["Y"].sum()),
    "n_trial": int(frame["S"].sum()),
    "n_external": int(n - frame["S"].sum()),
    "selection_rows": None if refusal else [int(f.selection_rows) for f in result.nuisance_report().folds],
    "threadpools": threadpool_info(),
    "refusal": refusal,
    "estimate": None if refusal else float(result.fit.estimate),
    "std_error": None if refusal else float(result.fit.std_error),
    "passes": None if refusal else int(result.fit.passes),
    "converged": None if refusal else bool(result.fit.converged),
    "dictionary_widths": widths,
    "output_sha256": digest.hexdigest(),
    "versions": {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__, "sklearn": sklearn.__version__, "pandas": pd.__version__},
    "nproc": os.cpu_count(),
    "threads": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")},
}
print(json.dumps(record), flush=True)
