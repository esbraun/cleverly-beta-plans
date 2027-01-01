# X416 build

## Open questions and outstanding checks

No label or scientific decision needs resolution. Independent review and full CI in a full checkout remain necessary before use.
The lean checkout omits 15,327 files. The 264 affected study directories are listed individually in `evidence/build/absent.txt`.
In particular, the X395 and X353 row identities, 45 decision comparisons, artifact timing and peak memory remain unverified.
The committed summary tables contain 8 and 37 decisions. The X353 failure file has 58 records at attempt 1.
A full run should report any invalid flag by study, column and count. Do not relax the reader.

## Scope and departures

- The plan and checkout both name ab7b9df6. No intervening merged rows touch these functions. BASE reproduced the flag and recovery controls in `faults.md`.
- Fetching codex/x405 returned “couldn't find remote ref”. Implemented the shared integer helper here. X405 integration, absent and zero flag delegation and witness comparisons belong to the second merge.
- The final plan numbers the controls and documentation as sections 7 and 8. No study, Google brief, change to registered cells, public estimator, support, warning, threshold or seed. No release entry under the template for test tooling.
- The synthetic option tests change request coordinates and check reuse and merge. Bootstrap, saved estimator, retarget and replay implementations are untouched.
- The strict reader delegates study-specific truth, scale, reference comparisons, coupled completions and original failure clauses to the adapter. It does not migrate registered drivers.
- The observed 20/980 exceeds .02 even before completing losses. Both that observation and 40/1000 fail.
- Synthetic comparisons use deterministic inputs. The legacy comparison covers decompressed pickle bytes, result order, labels, statuses, records, reuse and warnings. It excludes gzip timestamps.

## Changes

Under `tests/studies/evidence/`

- `shards.py:85,105,155` freezes outputs, tasks and plan, validates independent IDs and hashes assignments. `289,331,517,540,557,657,713` verify inputs, write atomically, export, restore, merge, bind workers and run.
- `replication.py:347,518,640` adds optional scope, deadline admission and scoped fit dispatch. Unscoped runs retain the original split and checkpoint codec.
- `reading.py:25,68,78,107,195,257` validates gates, bits, intervals, counts, saved rows and direct children. `inference.py:364` calculates integer pairs. `properties.py:942` validates flags before conversion.
- `tests/unit/test_evidence_framework.py:1366,1480` replaces only the invalid rejection in the valid summary comparison with zero. The estimate NaN remains. Separate tests now require refusal for either invalid column.
- `tests/unit/test_study_shards.py:122`, `test_study_reading.py:16`, `tests/tiers.py:432`, `tests/docs_map.py:874`, `docs/development/method-benchmarking.md:552`, plans `guide/studies.md:344`. CI caps unchanged. Set CLEVERLY_MACHINE_TYPE from provisioning for declared runs.

## Tests and mutations

The initial 22 BASE failures cover both flag columns and missing helper and plan APIs. The new tests exercise these controls.

| Test | Change or fault | Outcome |
| --- | --- | --- |
| plan | Assignment, cap, child, path, label, empty shard, JSON duplicate | refused or caught |
| binding | HEAD, inputs, policy, request, seed, phase, run, transplanted final | refused |
| shards | Reverse, zero, gap, repeated, wrong total, 3/2, stray path, sealed gap | reverse preserved order, others refused |
| restore | Partial and sealed copies, new host, damaged member, wrong index, existing destination | valid copies resumed, others refused |
| limit | Zero time and partial admission | exact prefix drained and resumed |
| interruption, child exit | Competing writer, exit after flush, receipt failure | exclusive recovery, no repeated fits |
| failures, properties | Failed singleton, split prefix, entire failed label, invalid result, fatal draw, two cells and derived control | policies and stops held |
| worker death | Injected broken pool after start | singleton retry succeeded |
| legacy | Exception then ordinary loop | scope reset and pickle bytes equal |
| rows, direct children | Drop, repeat, shift, foreign ID, overlap, false stamp, invented loss, swapped children | refused |
| hits | Wrong truth, hit, limit, hidden hit, nonbinary scalar | refused |
| withheld, verdicts | Integer splits, exact tails, minimum shown, ban, equality, report | matched table |
| size boundary | Skip one rejection, withhold it or lose it | gap refused, both adverse readings red |
| replay options | Change request after seal | resume and merge refused |
| admission_counts, seal | Extra or short pool response, false failure receipt | refused |
| identity_rr, identity_thin | Reverse shard order, swap two rows | parquet unavailable |

The 18 source substitutions in `evidence/build/mutate.py` each caused a failure. The script restores the function and rechecks the control. See `mutations.txt`.


## Commands and evidence

All commands used the locked Python 3.13 environment with numerical libraries limited to one thread. Evidence paths are relative to this row.

- Both filtered clones and lean checkouts succeeded. The plans revision is eb2f5fe6. The optional X405 fetch ended with `fatal: couldn't find remote ref codex/x405`.
- `uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project` ended with `+ wcwidth==0.9.4`. Imports resolved to the matching source trees.
- `python faults.py` on BASE ended with `all failed every replicate of loop failed; first: FloatingPointError: singular`.
- BASE with red tests only ended with `22 failed, 90 deselected`. See `evidence/build/red.txt`.
- `python evidence/build/identity.py` under each source path and `cmp` returned identical 5,332-byte outputs. Both SHA-256 digests are `caaa273352faaefedb81be1092fa8b2a1f2ac7adebebc9a0303435ec1c4929ed`.
- `python evidence/build/mutate.py` ended with `test_withheld binary_pairs shown = total - held caught AssertionError`.
- `ruff check` and `ruff format --check` over source, scripts, unit tests, shared evidence, map, tiers and docs ended with `All checks passed!` and `2377 files already formatted`. Changed files also passed after refinements.
- `python -m pytest -q` on the new modules, memory budget, evidence property helpers, property loops and study provenance ended with `319 passed, 2 deselected`.
- The shared framework run reached the missing-parquet lookup at `test_evidence_framework.py:1416` and raised StopIteration. The early failures in new tests were fixed and rerun.
- The search found 165 modules. `evidence/build/selection.txt` names the 152 outside the cutoff, including design modules that can draw registered keys. No full evidence suite, study run, notebook execution, publication or push.
- `CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit` ended with `2 failed, 12418 passed, 1 skipped`. Both red-ledger cases read the absent `continuous_time_longitudinal/longitudinal-rows.csv.gz`. The skip measures omitted checkout files.
- `mypy` ended with `Success: no issues found in 418 source files`. The configured scope covers the library and scripts.
- `python -m tests.docs_impact --worktree --body-file <review>` ended with `PASS`. The tier-list edit needed two waivers in `evidence/build/review.md`. The CI policy and time limits stayed the same. The prose check prompted a paragraph split. Remaining long sentences cited by the check predate the addition.
- `python evidence/build/workers.py` used two real workers with synthetic keys. Last line `4 outcomes, 1 recorded failure, reverse merge correct 9.941 s`.
- `python -m pytest -q tests/unit/test_replication.py` ended with `63 passed, 2 deselected in 137.50s (0:02:17)`. Excluded the three-worker killed-retry parameter and the three-worker collector test to keep the test driver and workers within three processes.
- No library API changed. The patch needs full CI, an independent review and the two artifact comparisons before use.
