# Fast-suite runtime review (2026-10-16)

Requested by Eric (2026-10-16 03:21): "ci per python distro is over an hour. make sure all tests
are necessary (covering important seams in meaningful ways, not flaky)." Added at 05:47: resolve
the density refit failure that keeps main red.

## 1. Where the time goes

Measured on main `925e2997`, Python 3.12, numpy 2.4.6, `pytest -q -n 3 --dist loadgroup
--durations=0 --junitxml`, on the cloud VM (4 cores). The CI job times come from the same commit's
main run, 38836566697.

| measure | value |
| --- | --- |
| tests collected | 24,824 (24,330 passed, 494 skipped) |
| local wall clock, 3 workers | 58 min 42 s |
| summed test time | 10,413 s |
| CI `tests` job | 3.11: 41 min, 3.12: 56 min, 3.13: 40 min |
| CI `property-differential` job | 29 min |

| file or pattern | seconds | share | tests |
| --- | ---: | ---: | ---: |
| `tests/unit/test_method_evidence.py` | 6,395 | 61.4% | 5,520 |
| the "declared cells are the cells a run publishes" tests (about 30 files) | 882 | 8.5% | 37 |
| `test_longitudinal_incremental_design.py` (mostly two declared-cells runs) | 496 | 4.8% | 133 |
| `test_longitudinal_mtp_design.py` (one 400,000-draw bound check: 216 s) | 253 | 2.4% | 17 |
| every other file | about 2,400 | 23% | about 19,000 |

Inside `test_method_evidence.py`, seven per-study functions take 5,940 s. Each one calls the
study's own `summarize_properties`: once on the committed rows (cached per worker), and once
more for each of the three mutation controls in `TestNegativeControls`. The profile of one
`sequential-baselines` summary (240 s) is:

| function | seconds |
| --- | ---: |
| `bootstrap_draw_blocks`, the row gather `values[index]` | 167 |
| `ndarray.std` over the draws | 47 |
| everything else | 26 |

The gather is the defect. Fancy indexing a `(rows, 2)` array by a `(k, rows)` index matrix runs
about six times slower than `np.take(values, index, axis=0)`, which returns the same C-ordered
array. A pure gather copies the same elements in the same order, so the draws, the reductions
and every interval are bit-identical.

## 2. Changes in the PR (no coverage removed)

| change | effect | evidence |
| --- | --- | --- |
| `bootstrap_draw_blocks` gathers with `np.take(axis=0)` | one `sequential-baselines` summary: 240 s to 120 s. Its 59 evidence tests: 1,158 s to 343 s | all 5,429 other `test_method_evidence` tests and `test_property_failures` pass, comparing every published `properties.csv` at `rtol=1e-9`. The `property-differential` job reads the same code and gets faster too |
| `longitudinal_mtp_common.first_regression` integrates in blocks of 4,096 rows | the bound check runs in about 80 s instead of 216 s. It no longer holds several `(400,000 x 96)` float arrays of 300 MB each | the pinned `EFFICIENCY_SD["up"]` still matches at `rel=1e-12`. Row sums are per row, so blocking changes no byte (checked with `np.array_equal` on 40,000 rows) |
| `cleverly.utils.memory.available_memory` reads `MemAvailable` from `/proc/meminfo` on Linux | fixes the density refit failure below | new `tests/unit/test_available_memory.py`, with a witness where free pages and `MemAvailable` differ |

Both study-code edits are result-neutral Python edits under `tests/studies/`. The manifests do
not gate Python module hashes, so no study is regenerated and no provenance revision is needed.

## 3. The density refit failure (main red on 3.13 after #346, then on 3.11)

`test_rm18_comparator_density_diagnostic.py::test_one_refit_reproduces_its_committed_rows` fits
the binned density at the committed design (2,000 rows, 320 bins, 0.8 GiB). The preflight in
`cleverly.learners.density` refused it with "0.6 GiB of memory is available".

The cause is the measurement, not the design. On POSIX, `available_memory()` returned
`SC_AVPHYS_PAGES`, which is `MemFree`. It leaves out the page cache, which the kernel reclaims on
demand. Late in the fast suite the workers have read thousands of committed artifacts, so the
cache is large and `MemFree` is small. The preflight then refuses a design that fits. Shrinking
the design or the bin count would not reproduce the committed rows, and patching the probe in the
test would hide a library defect that users also hit. The fix reads `MemAvailable`, the kernel's
own estimate of what an allocation can use, and keeps the free-page count as the fallback.

Not verified: the runner's `MemAvailable` at the moment of the failure. CI logs do not record it.
The inference rests on the 16 GB runner, worker processes that reached about 2.3 GB each in a local run, and
the kernel's documented meaning of `MemFree`.

## 4. Flakiness

| finding | status |
| --- | --- |
| the density preflight read free pages (section 3) | fixed in the PR |
| a worker killed by the out-of-memory killer leaves `--dist loadgroup` waiting forever on that worker's group. Seen locally when a probe ran beside the suite | reported. The quadrature blocking removes the largest single allocation in the suite, but the hang itself is pytest-xdist's |
| no test asserts on wall-clock time, and none retries | checked by search for `perf_counter`, `time.time()`, `monotonic()`, `flaky` and `rerun` |

## 5. Decisions for Eric

**D1. Run the committed-artifact evidence checks on one Python version.** `test_method_evidence.py`
recomputes published verdicts from committed CSVs with test-side code. It does not exercise the
library across Python versions. Running it on 3.12 only (the version that builds the docs) would
remove about half the work from the 3.11 and 3.13 jobs. The cost: scipy resolves to 1.17.1 on
3.11 and 1.18.0 elsewhere, so a scipy-dependent verdict difference on 3.11 would go unseen.
Recommendation: yes.

**D2. Replace the full-study runs in the declared-cells tests.** About 30 tests call a study's
`generate_property_rows(budget=2)`, which fits every cell twice at its declared sample size
(882 s in total; the incremental pair alone takes 476 s). `fit_properties` already refuses a key
whose rows name cells other than `cells_of(key)` (`tests/unit/test_replication.py:513`). So the
bookkeeping half of each test can read `cells_of` over `_payloads(budget)` with no fit. The truth
and `n` assertions would then run on one key per fit set rather than every cell. Recommendation:
yes, as a follow-up PR, because it touches about 30 files that other threads also edit.

## 6. Not cut, and why

| candidate | reason to keep |
| --- | --- |
| the three `TestNegativeControls` summary mutations | each one is the only check that its gate can fail, and that the corruption reaches no other verdict |
| `property-differential` | it checks the failure accounting under perturbed rows, which no fast test checks |
| `test_documentation_links.py` (2,516 tests) | 0.4% of the time |
| `test_capability_row_sweep.py` (539 tests) | 165 s, and each row is a declared capability |

## 7. After-numbers

Full fast suite on the PR branch (cleverly-tmle #355), merged with main `63bfc40b`, same machine
and command. Main gained 302 tests from #352 in between; its new parametric g-formula design file
alone takes 227 s.

| measure | main `925e2997` | #355 |
| --- | ---: | ---: |
| wall clock, 3 workers | 58 min 42 s | 49 min 35 s |
| summed test time | 10,413 s | 8,788 s |
| `test_method_evidence.py` | 6,395 s | 4,385 s |
| `sequential-baselines` evidence tests | 1,158 s | 343 s |
| the 400,000-draw bound check | 216 s | 79 s |
| density refit test | refused on CI | 10 s, passes |

D1 and D2 together would remove roughly another 3,000 to 3,500 s of summed time from the 3.11
and 3.13 jobs, and about 800 s from 3.12. These are estimates from the per-test times above.
