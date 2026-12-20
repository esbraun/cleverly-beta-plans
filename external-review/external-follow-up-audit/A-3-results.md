# A-3 · Twins notebook on source and wheel

**Decision, December 20, 2026.** Close the page 65 execution gap. Both installations completed the 22 code cells in order without a recorded exception. Only `setup` differed from stored text. All 21 subsequent cells passed the declared text comparison. No new defect or repeat run is indicated. Retain both earlier timeouts.

## Evidence and controls

Worker #36 used the [A-3 brief](briefs/A-3.md) at plans revision `396752ff9a78a29ccd0fa7986dff0f5ac9d06336`. The [environment](runs/wave-twins.txt) records library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, Debian 12, eight CPUs and Python 3.13.18. Both installations ran this checkout's notebook. The comparison tests the published wheel against the same example as the editable source.

| Evidence through `c4383b184f6` | Editable source | PyPI wheel |
| --- | --- | --- |
| A-1, 900 s per cell | [124, CELL TIMEOUT](runs/A-1/source/65.json) | [124, CELL TIMEOUT](runs/A-1/wheel/65.json) |
| A-3, 5,400 s per cell, 9,400 s per process | [22 cells](runs/A-3/source.jsonl), [exit 0](runs/A-3/source.status) | [22 cells](runs/A-3/wheel.jsonl), [exit 0](runs/A-3/wheel.status) |
| Import root, version | `src/cleverly`, 0.2.11 | `site-packages/cleverly`, 0.2.11 |
| `refute` elapsed, line 26 | 1,445.25 s | 1,448.42 s |

The coordinator verified 59 receipts, comprising the environment, 28 matching partial prefixes per stream and two terminal packets. The [launcher](briefs/wave.sh) checks the library pin and requires a clean library at completion. [A-3](briefs/A-3.sh) checks both timeout records before rebuilding each notebook namespace. Each final stream has the expected package and environment headers, one numerical thread per reported backend, the same 68 pages and 641 cells discovered as before, and only Twins selected. Lines 5–48 pair every start with its completion, from `setup` through `dose`. Line 49 summarizes all 22. Both process stderr files are empty. The [reader](probes/A/pages.py) redirects cell stderr internally, so this does not establish an absence of warnings.

Both planted changes (count 2,000 to 1,999 and ATE 1.513 to 1.113) had to trigger before discovery under the declared invocations. The reader applies the standard [freshness rules](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/notebook_freshness.py#L108-L138), including exact count comparisons, relative decimal tolerance of 0.0001 and a single last-place allowance. It compares each stream to the notebook independently. It excludes image content. The transcripts establish agreement under those rules, without supplying raw fresh estimates, validating figures or testing causal assumptions.

Only `refute` exceeded 900 seconds in either extended run. That makes the short watchdog a credible explanation for the interruption. Neither original record identifies the active cell at timeout. The timings are diagnostic only.

## What changed in setup

Both line 6 records report `the text around the numbers differs`. The [stored output and setup code](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/examples/twins-causal-inference.ipynb#L93-L147) show three version lines before any data loading. Python and cleverly match the run headers. The stored NumPy, pandas and scikit-learn versions are **2.5.4, 3.1.1 and 1.9.1**. Both headers record **2.5.5, 3.1.2 and 1.10.0**. The [normalizer](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/notebook_freshness.py#L45-L94) masks only the cleverly version line and treats dotted three-part versions as text. Those dependency changes would produce this signal. The headers use distribution metadata, while the cell prints imported module versions. The reader retained the comparison message alone for this cell. An exact reconstruction of its stdout or exclusion of any additional setup text change is unavailable.

For context, the [stored ATT table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/examples/twins-causal-inference.ipynb#L718-L748) gives −173.27 g with interval [−190.76, −155.63] g. Its rounded magnitude and interval agree with the [opening summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/examples/twins-causal-inference.ipynb#L13-L26). Neither reader flagged `att-fit` (line 18).

## Combined coverage

The existing 67 pages and 619 blocks plus this notebook account for **68 executable pages and 641 distinct blocks or cells per installation**, including 28 notebooks. Count Twins once. This is cumulative coverage across environments. Preserve page 13's three missing torch imports and page 47's table display difference. The separate [source](runs/evidence/optional-source.jsonl) and [wheel](runs/evidence/optional-wheel.jsonl) checks completed those three blocks with CPU torch, reproduced the display difference, cleared it with expanded columns and detected a deliberately changed value. Markdown narrative claims require separate review.
