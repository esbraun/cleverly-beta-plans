# X148 probes

Run from the cleverly-tmle clone at the pinned commit `7fec4e78` with its venv
(`.venv/bin/python rows/X148/probes/<probe>.py`, cwd the cleverly-tmle clone). The family probes
import `FAMILIES` from `tests/unit/test_plotting_result_matrix.py`: one small fit of each of the
101 result families the plot-result matrix pins, so a new family joins these probes by joining
that matrix.

| probe | checks | promise ids |
| --- | --- | --- |
| `family_roundtrip.py` | per family: global RNG, warning filters and figures untouched; summary rows; covariance diagonal against `std_error`; `dumps`/`loads` keeps type, summary and `to_frame`; no warning on the same version | P10-P14, P25, P30 |
| `summary_vs_frame.py` | the summary's estimate table against `to_frame()`, row by row with wrapped aliases: point, interval to printed precision, the support column | P1-P4 |
| `pvalue_vs_interval.py` | every estimate: the interval holds the point; p < 0.05 exactly when the null (0, or 1 on the ratio scale) is outside the 95% interval | P5, P6 |
| `label_surfaces.py` | reading-output "Where the label appears": `repr` marker, `to_dict` keys, `to_frame` support column | P7-P9 |
| `protocol_members.py` | `isinstance(result, CausalResult)` and missing members, one fit per class | P15-P17 |
| `point_surface.py` | mapping access, `estimate`/`psi()` errors, `ratio` (rr, or, self, negative, continuous), `contrast` edge inputs, attributes, polars and Arrow inputs | P18-P24 |
| `provenance_fingerprint.py` | `data_fingerprint` and fold fingerprint under weights and cluster columns; a no-cluster split plan reused on a clustered design | P26-P28 |
| `fit_warnings.py` | warnings shown during each family's fit against `fit_warnings` and the summary | P31, P32 |
| `global_rng.py`, `global_rng_trace.py` | NumPy global RNG after an unseeded fit, and the call that draws from it | P30 |
| `path_agreement.py` | `keep_learners`, `n_jobs=4`, `max_memory_bytes` against the default point fit; kept learners after a round trip | P13, P14 |
| `save_size.py`, `load_peak.py` | exploratory (pre-harness) save size, save time, load time and load peak at 100k x 100 with linear learners | P35 |

Scratch: outputs go to the session scratchpad only, never to plans or `/mnt/project-files`.

Added after the findings review: `repeatability_state.py` (bit-for-bit repeats, rcParams and
thread pools, repeat surfaces; P37, P38) and `warning_count.py` (warnings on the R0 workload; run
from the audit folder with `PYTHONPATH=.`). `save_route.py` is the X145-harness route of the C6
save and load cells.
