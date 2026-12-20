# R-120 and R-121 fixed replay preflight

**Ready for the short GCP replay.** No required change to the reviewed probe, brief or dispatcher. This is a source review only. Neither finding has been confirmed by this preflight.

Reviewed plans `bd20360ce5e00dad75c29140c263f2c332c7629f` against library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` under audit §§2.3–2.4, 7 and 10. These four fits test fixed examples. No simulation, scale ladder, timing comparison or inference about statistical validity is involved.

## Interfaces and failure modes

- The locked Python 3.13 dev install includes the numerical stack and pandas through the all extra. The synthetic generator supplies W1–W3, A and Y. No study module or external data is required. The public method defaults to DirectRiesz with theorem tuning, CV and five inner folds.
- In `src/cleverly/riesz/{engine,result,direct,dictionary}.py`, the first repeat contains member stages sharing the fitted direct object. The frozen records accept dataclass replacement. Training rows are integer indices, history is two-dimensional, and each member stores the observed vector plus both intervention vectors. Re-evaluation uses the same held-out blocks. The default dictionary requires knots, so the empty tuple is used only on the declared basis.
- Plan rows and totals have the requested fields in `_planned_fits.py`. Inference and tuning are strings. The trace reduces arrays and NumPy scalars to JSON-compatible values, with scalar fallback via `.item()`. Fixed penalties have an empty loss tuple. Infinite losses are counted before serialization. Nonfinite ATEs fail strict JSON encoding. An exception in either control prevents the entire R-121 line from being emitted. Preserve the first flushed line and traceback if that happens.

## What could disprove each claim

**R-120.** Check two shared stages, ten 900-row training sets, 101-column logistic inputs and width seven for the declared dictionary (cell, intercept and five terms). Require the 64-byte overlap control, matching names and 100 continuous flags per fold, 1,000 distinct owners, no aliases, and matching union and logical bytes. The predicted 7,200,000 bytes equal 8.91 full outcome designs of 808,000 bytes or 8.82 whole inputs. Even the 6,840,000 bytes for unselected columns exceed eight outcome designs. Revise the comparison if learner shapes or ownership disagree.

Require zero ECDF and low-column reads during estimation, exact reconstruction from training rows, and identical declared columns and all six replayed vectors after removal. Require sensitivity to moved knots in the appendix helper and the default dictionary. A failed control weakens the necessity argument. These checks support possible on-demand reconstruction for this history. They do not establish safe deletion across strategies, equivalence of a saved artifact, RSS or a memory-guard failure. Assess documentation separately before applying §7. This concerns continuous supports, distinct from X155-F5.

**R-121.** In `riesz/engine.py::_plan_extras` the row counts solves. In `riesz/min_distance.py`, `fit_members` invokes sequential theorem paths, and `_path` checks each descending penalty before coordinate descent and breaks on rejection. The wrappers target the names resolved there, including the locally imported linear program. Require ordered prefixes, matching plan and stored slots, and the following accounting.

- CV has 24 paths of six slots. Fixed 1.25 has four paths of one. Fixed and Linear should show four and 144 optimizer calls respectively, without skips.
- For every case require levels = checks = optimizer calls + rejections and slots = levels + never reached. Count nonconverged calls. Keep linear programs, convergence, infinite losses and returned fits separate.
- Equal actual and exact planned solves would defeat the mismatch claim. A qualified upper bound changes its interpretation. Only positive unvisited counts defeat counting a checked rejection as an attempt. Compare total plan against logistic plus optimizer calls, separately from the representer row. A mismatch alone does not establish the greater-than-twofold §7 threshold or X155-F7's usability concern.

## Dispatch and receipt

From the clean pinned audit directory on a fresh worker use `bash briefs/short.sh riesz-witness "$REV"`. Setup fetches the library and locked dependencies. The probe itself needs no network. The dispatcher records thread settings, checks provenance, applies the 500-second timeout and 3 GiB available-memory guard, and uploads environment and riesz-witness archives with SHA-256 sidecars under the worker prefix. Verify both downloads against the sidecars. Expect `runs/wave-riesz-witness.txt` and `runs/R-riesz-witness/replay.{jsonl,status,stderr,time}`.

The replay upload precedes checks for zero status, empty stderr and two lines. A warning can fail dispatch even when Python succeeds. Inspect both status and stderr, parse the two ordered cases and match both plans SHAs to the environment record. Shell success does not validate the numerical controls. Return discrepancies and any partials without changing inputs or rerunning to obtain a preferred result.
