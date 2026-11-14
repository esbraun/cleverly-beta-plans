"""X106 part F, F4b post-A measurement (comparison plan F4b, m4).

On main after part A, point fixture at n = 1,000,000 (probe.py's `point`), the median of 3
timings of nuisance_diagnostics(result) minus the median of 3 timings of building only what the
calibration plot reads (_calibration_table and _recalibration per probability model, called
directly on the arguments the report passes them), as a fraction of the first.
Run: PYTHONPATH=<main worktree>/src python f4b.py
"""
import json, statistics, subprocess, sys, time
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.validation import nuisance as module

n, seed = 1_000_000, 721
rng = np.random.default_rng(seed)
w = rng.normal(size=(n, 2)); a = rng.binomial(1, 1 / (1 + np.exp(-.5 * w[:, 0])))
y = rng.binomial(1, 1 / (1 + np.exp(-(-.5 + .8 * a + .3 * w[:, 0] + .2 * w[:, 1]))))
frame = pd.DataFrame({'Y': y, 'A': a, 'W1': w[:, 0], 'W2': w[:, 1]})
result = CausalStudy(frame, design=PointTreatment(outcome='Y', treatment='A', adjustment=('W1', 'W2'))).identify(ATE()).estimate(
    outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False, n_folds=2, random_state=seed)

captured = {'table': [], 'slope': []}
table, slope = module._calibration_table, module._recalibration
def record_table(*args):
    captured['table'].append(args); return table(*args)
def record_slope(*args):
    captured['slope'].append(args); return slope(*args)
module._calibration_table, module._recalibration = record_table, record_slope
module.nuisance_diagnostics(result)
module._calibration_table, module._recalibration = table, slope

full = []
for _ in range(3):
    start = time.perf_counter(); module.nuisance_diagnostics(result); full.append(time.perf_counter() - start)
plot = []
for _ in range(3):
    start = time.perf_counter()
    for args in captured['table']: table(*args)
    for args in captured['slope']: slope(*args)
    plot.append(time.perf_counter() - start)
head = subprocess.run(['git', '-C', cleverly.__file__.rsplit('/src/', 1)[0], 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
out = {'head': head, 'n': n, 'models_table': len(captured['table']), 'models_slope': len(captured['slope']),
       'nuisance_diagnostics_s': full, 'plot_only_s': plot,
       'median_full_s': statistics.median(full), 'median_plot_s': statistics.median(plot)}
out['non_plot_s'] = out['median_full_s'] - out['median_plot_s']
out['non_plot_share'] = out['non_plot_s'] / out['median_full_s']
out['opens_follow_up'] = bool(out['non_plot_s'] >= 0.5 and out['non_plot_share'] >= 1 / 3)
print(json.dumps(out))
with open('f4b.jsonl', 'a') as handle:
    handle.write(json.dumps(out) + '\n')
