# X335 study repair

## Open questions

- What minimum power, if any, must each control reach? Section 5 specifies the observed N1 and N2 verdicts and the joint chance for the 15 gated positives. It gives no separate power threshold. The design checks power against the respective boundary as a sensitivity check. It sets no minimum. Please supply the N2 pilot SE ratio and its relative spread. The provisional evidence gives squared-transfer coverage only. Its constant-SE normal equivalent cannot establish the power of the actual ratio test.
- How should the shared primary checks handle a refusal or a withheld interval? The primary schema needs finite estimates. Its independent check counts a withheld interval as a miss, and the existing record grants no failure allowance. The primary property uses exactly the shown intervals and both 2% rules. Those readings can differ. I left the shared checks intact. A single refusal goes to the primary failure collector and remains an attempt in the property rows. The collector can stop on systematic failure.
- Does the plan's general missing-interval sentence extend to the reported S cells? I followed the explicit instruction to keep `disposition`, which exempts them. The existing insufficient-interval and zero-spread checks still precede it. No change to either verdict.

## Departures and decisions

- The registry had no pending-study category. Its default list requires committed manifests. I added a lazy `pending()` list and kept this study out of published evidence. The entry point blocks declaration pending sizing. The existing page still says no study has run. No grid entry, support row, study output or change under `src/`.
- The provisional CSV takes the section 5 inputs from its cited `chances.py` and `summary.csv`, including the U1 proxy for O1 through O3 and the pooled R1 override. The control inputs come from the same table. Replace the provisional readings after sizing. No limits or counts changed.
- The standard primary sampler uses the record's `replicate_seed`. The registered primary property repeats those fits on the same samples and partitions so the property artifact holds every attempt. This costs another primary fit per replicate. The original diagnostic streams are unchanged. Other properties use the diagnostic study seeds. Refusals are observations. The property module retains the framework's zero default for genuinely lost rows.
- Two files have the literal harness suffix. I included all three existing regimen design files as well as both harnesses and the two X335 tests.
- The first pytest cache setting lost Windows path separators during parsing. Pytest wrote ignored `Usersericscodex-build-x335tmprep-cache` directories in base and tmle. I left them in place and disabled that cache for subsequent runs. Basetemps and other scratch went to tmp. I limited pytest to four xdist workers plus the controller and one serial test process. I saw two additional Python children during the overlap. I cannot confirm the six-process limit held when counting children started inside tests. Base has no tracked edits.

## Changed files

Under tmle

- `tests/diagnostics/x335_fold_covariance/run.py`
- `tests/studies/_learned_regimen_fold_covariance_law.py`
- `tests/studies/learned_regimen_fold_covariance.py`
- `tests/studies/learned_regimen_fold_covariance_properties.py`
- `tests/studies/learned_regimen_fold_covariance_pilot.csv`
- `tests/studies/evidence/registry.py`
- `tests/canonical/learned_regimen_fold_covariance/regenerate.py`
- `tests/unit/test_learned_regimen_fold_covariance_design.py`
- `tests/tiers.py`

Under plans, only `rows/X335/build-report-study.md`.

## Before and after

Both worktrees started at `4b969a505d85aa51234e5c11b236ad776d02d417`. I checked `cleverly.__file__` under base/src and tmle/src with each worktree's absolute src and root first on PYTHONPATH. From each root I saved the ordered list of complete `draw(cell, "sizing", 0)` dictionaries using pickle protocol 5. The byte comparison includes all fields, numeric types, floating-point bits, seeds and optional values.

| Before | After | Comparison |
| --- | --- | --- |
| repair-before.bin | repair-after.bin and repair-final.bin | 806 bytes each, identical for P1, U9, R1, O1 and N2 |

All three SHA-256 digests were `c753c810c1dbf3b722f3e59472b012f50aef7835156caf7de31eca167f7cf965`.

## Mutation controls

Each injection used a fresh synthetic R1 table with asymmetric transfers and deterministic normal quantiles. I read the full property summary before injection, after it and after removal. These check the gates, without estimating performance on the R1 law.

| R1 change | Red legs | After diagnosis | Restored |
| --- | --- | --- | --- |
| No term | coverage, SE ratio | wait | green |
| Half of C | coverage, SE ratio | wait | green |
| Twice C | SE ratio | wait | green |
| Squares for products | SE ratio | wait | green |
| 3% withheld | without interval | wait | green |
| 3% fallbacks | pair fallback | wait | green |

Only deliberate controls remain. The ordinary synthetic interval also failed both negative-control verdicts when substituted for their respective faults.

## Splitting R1

Yes, after declaration. The shared driver uses `--shard i/k` and `--merge D1 ... Dk`. Each shard takes interleaved replicates of every property through `replication.in_shard`. The last also takes the primary phase. I checked all 64,000 R1 keys over four shards, 16,000 each, without gaps or duplicates. A capped two-shard checkpoint list also matched the unsplit list. No machine split or declared run is authorized by the provisional entry point.

## Commands and last lines

Except for the pytest cache mistake above, scratch names are under tmp. Python used the supplied environment. Pytest used separate scratch basetemps. Static results are compared by sorted failing node ID.

| Command or check | Last line or difference |
| --- | --- |
| `python -c` with the five draws and byte equality above | `all five identical` in rep-bits2.log |
| `CLEVERLY_TEST_TIER=static python -m pytest -q -n 4 --dist loadgroup tests/unit` on base and tmle | 10 additional passes, no change to failing node IDs or skip count. Compared rep-base.log with rep-final.log |
| `python -m pytest -q -v --tb=short tests/unit/test_learned_regimen_fold_covariance_design.py` | 13 passed in 8.48s |
| `python -m pytest -q --tb=short tests/unit/test_learned_regimen_*.py tests/unit/test_study_provenance.py` with filenames expanded | 415 passed, 7562 warnings in 886.94s (0:14:46) |
| `python -m tests.canonical.learned_regimen_fold_covariance.regenerate --replicates 2 --jobs 1 --output ../tmp/rep-smoke --cache ../tmp/rep-run --allow-failures` | wrote 6 artefacts and a manifest to rep-smoke |
| `python ../tmp/rep-property.py` | done. Two U8 checkpoints reused with identical rows. No unlisted transitive study imports |
| `python ../tmp/rep-mutations.py` | unmutated SE rejected as a control for N1 and N2 |
| `python ../tmp/rep-verify.py` | checkpoint partition passed. Synthetic Parquet round trip also passed |
| `ruff check .` | All checks passed! |
| `ruff format --check .` | 4025 files already formatted |
| `python -m mypy --show-traceback` | `Success: no issues found in 411 source files` |
| Additional `python -m mypy --follow-imports=skip` on the eight changed Python files | Found 1 error in 1 file (checked 8 source files). The same registry.py line 490 set/frozenset assignment fails on base |
| Scoped `git diff --check` | No output |

## What remains unchecked

No pilot, declared run, full merge, published verdict or actual multi-machine execution. The two-draw smoke checks exercised plumbing only. The bootstrap emitted zero-spread warnings on resamples of two rows. The real control power and final sizing remain open. Provenance tests passed for published records. The pending record has no committed manifest to verify. I checked its import closure separately.
