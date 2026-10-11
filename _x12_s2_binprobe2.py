"""S2 binned-density bias over draws at n <= 8k. Not committed.

usage: _x12_s2_binprobe.py BINS DRAWS N
Memory: about N * (BINS / 2) * (BINS - 1) * 8 bytes per node design, ~3x peak.
"""
import json, sys, time, warnings
WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12"
sys.path[:0] = [WT, WT + "/src"]
warnings.simplefilter("ignore")
import numpy as np
import cleverly
assert "beta-x12" in cleverly.__file__, cleverly.__file__
from tests.studies import canonical_longitudinal_mtp as study
from tests.studies import longitudinal_mtp_common as common
from tests.studies import longitudinal_mtp_properties as props

bins, draws, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
if bins: study.DENSITY_BINS = bins
print("bins", study.DENSITY_BINS, "mechanism-only", study.MECHANISM_ONLY_BINS, flush=True)
print("mechanism-only design GB per node ~", n * study.MECHANISM_ONLY_BINS / 2 * (study.MECHANISM_ONLY_BINS - 1) * 8 / 1e9, flush=True)
truth = study.TRUTH[study.CONTINUOUS]
HSD, USD = 0.36617050902974607, props.EFFICIENCY_SD["up"]
arms = {
    "up_mechanism_correct": (lambda f: props.continuous_fit(f, "mechanism_correct")[props.UP].psi, props.UP, USD),
    "history_declared": (lambda f: props.history_fit(f)[props.HISTORY].psi, props.HISTORY, HSD),
    "history_dropped": (lambda f: props.history_fit(f, drop_inverse=True)[props.HISTORY].psi, props.HISTORY, HSD),
    "up_both_wrong": (lambda f: props.continuous_fit(f, "both_wrong")[props.UP].psi, props.UP, USD),
    "up_both_correct": (lambda f: props.continuous_fit(f, "both_correct")[props.UP].psi, props.UP, USD),
}
est = {k: [] for k in arms}
t = time.time()
for d in range(draws):
    f = common.sample_continuous(n, 20261151 + d)
    for k, (run, _, _) in arms.items():
        est[k].append(run(f))
    print("draw", d, round(time.time() - t), flush=True)
out = {"bins": bins, "draws": draws, "n": n}
for k, (_, name, sd) in arms.items():
    v = np.asarray(est[k]); scale = sd / np.sqrt(2000)
    out[k] = {"standardized_bias_at_2000": float((v.mean() - truth[name]) / scale),
              "mc_se": float(v.std(ddof=1) / np.sqrt(len(v)) / scale)}
print(json.dumps(out), flush=True)
