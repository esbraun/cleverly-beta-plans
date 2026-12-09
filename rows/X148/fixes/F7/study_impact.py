"""X148-F7 study impact: run one replicate of a cv_evaluation study module at its primary n and
compare, on every fold-evaluated estimate built, the new (uncentred) small-sample df,
acceleration and interval with the old (centred) ones. Usage: study_impact.py <module>."""
import importlib, inspect, json, sys, time, warnings
from dataclasses import replace
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np
from cleverly.inference import influence as inf

warnings.simplefilter("ignore")
name = sys.argv[1]
stats = {"module": name, "estimates": 0, "skew_t": 0, "max_rel_df": 0.0, "max_abs_accel": 0.0,
         "max_rel_ci": 0.0, "max_abs_ci": 0.0, "max_mean_over_sd": 0.0}
original = inf.ParameterEstimate.__post_init__
busy = [False]

def post_init(self):
    original(self)
    if busy[0] or self.covariance_rule != "fold_evaluated" or self.small_sample_df is None:
        return
    busy[0] = True
    try:
        old = replace(self, covariance_rule="centered", partition=None)
        curve = np.asarray(self.influence_curve, float)
        rows = curve != 0
        stats["estimates"] += 1
        sd = float(np.std(curve[rows])) or 1.0
        stats["max_mean_over_sd"] = max(stats["max_mean_over_sd"], abs(float(np.mean(curve[rows]))) / sd)
        if np.isfinite(self.small_sample_df) and np.isfinite(old.small_sample_df):
            stats["max_rel_df"] = max(stats["max_rel_df"], abs(self.small_sample_df / old.small_sample_df - 1))
        stats["max_abs_accel"] = max(stats["max_abs_accel"], abs(self.acceleration - old.acceleration))
        try:
            new_ci, old_ci = self.ci, old.ci
        except Exception:
            return
        if self.interval_scale == "skew_t":
            stats["skew_t"] += 1
        width = abs(old_ci[1] - old_ci[0]) or 1.0
        diff = max(abs(new_ci[0] - old_ci[0]), abs(new_ci[1] - old_ci[1]))
        stats["max_abs_ci"] = max(stats["max_abs_ci"], diff)
        stats["max_rel_ci"] = max(stats["max_rel_ci"], diff / width)
    finally:
        busy[0] = False

inf.ParameterEstimate.__post_init__ = post_init
module = importlib.import_module(f"tests.studies.{name}")
start = time.time()
params = inspect.signature(module.draw_and_fit).parameters
kwargs = {"replicates": 1, "n": module.PRIMARY_N}
if "n_jobs" in params:
    kwargs["n_jobs"] = 1
try:
    module.draw_and_fit(**kwargs)
    stats["status"] = "ok"
except Exception as error:  # noqa: BLE001
    stats["status"] = f"error: {type(error).__name__}: {str(error)[:200]}"
stats["seconds"] = round(time.time() - start, 1)
print(json.dumps(stats))
