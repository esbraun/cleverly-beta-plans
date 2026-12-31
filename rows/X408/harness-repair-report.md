# X408 harness repair

**Development checks passed. Final review is pending.** The repair is on its own branch from plans `d431707b`, with the harness from `124d4f06`. The build remains at `041d48960a974c4531986168558d133f4d01c550` and the table base at `3992d44c4d10f80d4c2c4c945da856478d4489aa`. Neither library tree changed. The private `_inherited_flag` minor remains unchanged. I left “Harness commit pending” intact, drew no reserved samples, never started final mode and made no commit or push.

## B1 comparison

File references below are relative to `rows/X408/evidence/harness/`.

- `comparator.py:78–113,248–293` validates each display against its snapshot and compares every field across pairs. Keys, undefined and infinite marks, status, support, reasons, df and other metadata must match exactly. A point or SE change grants no exception to these checks.
- `worker.py:117–167` uses the same encoder for displayed and stored effective df. Only positive infinity in the Satterthwaite small-sample or effective df gets the `infinite` mark. Infinite effective df requires infinite small-sample df and a matching display entry. Undefined diagnostic endpoints remain confined to withheld results. An undefined public p-value requires zero SE and both limits equal to the point.
- I checked both files for other skipped comparisons and stops on documented states. In the comparator I traced JSON and array decoding, preflight, estimate validation, table columns and cells, hook and leaf records, on/off and point comparisons, any-event checks, all three pairings, manifest and row counts and end of file. In the worker I traced freezing, df and display conversion, snapshots, stripped copies, function dispatch, support, tables, hooks, both fits and serialization. I found no further instance of either fault.

Let D = |x₂ − x₁| and S = |s₂ − s₁| for the observed points and plug-in SEs. Both must be ≤ 10⁻⁹. Iterated means also require each gap ≤ 10⁻¹² s₁, with exact equality at zero. The display must reproduce its own point and SE.

For a 95% Wald endpoint, subtracting x₁ ± c s₁ from x₂ ± c s₂ and applying the triangle inequality gives **D + c S**. The comparator uses that ceiling separately for each public or diagnostic endpoint, including mapped endpoints as a B1 cap. Here c is the 0.975 quantile of the common Student reference, or normal for absent or infinite df.

For the ordinary zero-null test with positive SE, p(x,s) = 2 Pr(T ≥ |x|/s). The allowed gap is **|p(x₂,s₂) − p(x₁,s₁)|**, twice the reference mass between the two absolute statistics, evaluated with the library’s tail function. For zero SE, mapped or asymmetric tests and widened intervals I require exact p-value agreement because the two inputs alone do not establish a tail change there. This conservative choice could reject a rounding change on those routes. No free epsilon applies. Unchanged inputs allow no display movement.

## Controls and rehearsals

`break_comparator.py:41–54,182–354` reads selected development rows, checks the unmodified or rounding-only case first and then challenges each display field. All 83 negative controls rejected their mutations. These include p changing from 0 to .75 beside a one-step hazard point move, both undefined diagnostic limits becoming finite, a zero-SE mark against a finite p under hazard tolerance, the non-full iterated case, an SE-only change, one step beyond each propagated bound, missing or inconsistent df and nonfinite values outside the exceptions.

The constructed 100-row difference passed serialization, fit validation and comparison with point 0, SE 0.049493, p = 1 and infinite effective df. I also ran the panel separately on main1, main2 and build. All three pairs agreed with zero gaps.

The short supervisor run passed 96 accepted paths, 576 primary comparisons and 44 triples. For the full rehearsal I used a scratch copy with development indices 0–199 and 0–29 in each part and 2,000 accepted paths per cell. A used 408993 and B used 408999 plus part. I kept the shard rows, logs and manifests on disk. The checked-in schedules, counts and limits are unchanged.

Full A took 563,881 attempts, passed over 515,881 survivors and zero empty sets, and accepted 48,000 paths. All 288,000 primary comparisons agreed. All 460 B triples passed. Every absolute and scaled gap was zero.

| Method | Full | Non-full | Paid | Estimate pairs | Function pairs | Changed | Retained |
|---|---:|---:|---:|---:|---:|---:|---:|
| Iterated mean | 286 | 114 | 0 | 24,912 | 24,756 | 1,593 | 4,769 |
| Hazard | 40 | 20 | 12 | 3,978 | 3,759 | 148 | 837 |

## Commands and results

`python` denotes the supplied Python 3.13 interpreter. I checked `cleverly.__file__` with the selected tree’s absolute `src` and root first on PYTHONPATH, disabled bytecode and used one numerical thread. The harness used Haswell and hash seed 88001. H denotes the harness above, W its scratch copy and R `rows/X408/evidence/harness-repair/`. Output names below are symbolic. Long JSON lines are summarized in the tables and saved in R as `short.json`, `full.json` and the three A cell files.

| Command | Last line or result |
|---|---|
| `python H/run.py dev SHORT` | 576 comparisons, 26 iterated and 18 hazard triples, zero gaps |
| `python H/break_comparator.py SHORT` | `nonfinite reference_df rejected` |
| `python H/break_worker.py` | `770401 index 26 log1p 0.0` |
| `python H/break_closed.py` | `3360 support comparisons, empty-path controls and one draw per attempt passed` |
| `python W/closed.py dev N FULL` for 100, 600, 2000 | `96000 comparisons, zero discrepancies, peak bytes 197558272` on the last shard |
| `python W/worker.py dev METHOD PART ROLE FULL NONCE` | 12 successful workers, last `completed 30 peak bytes 270229504` |
| `python W/comparator.py dev METHOD PART FULL NONCE`, then `python R/summarize.py FULL` | Four comparisons passed, totals above |
| `python -m pytest -q -p no:cacheprovider --tb=short --disable-warnings --basetemp=TEMP` on `tests/unit/test_longitudinal_incidence_total.py` | `72 passed, 54 warnings in 41.23s` |
| Same with fresh TEMP on `tests/unit/test_hidden_flag.py` and `tests/unit/test_longitudinal_repeats.py::test_mixed_incidence_table_shows_the_sparse_arms_interval_spread` | `17 passed, 51 warnings in 18.36s` |
| Library `python -m ruff check .` and `python -m ruff format --check .` | `All checks passed!` and `4115 files already formatted` |
| Library `python -m mypy` | `Success: no issues found in 416 source files` |
| Plans `python tools/plans_check.py` | `plans-check: 0 error(s), 5 warning(s)` |

## Limits

The plans warnings concern five unavailable archive commits. All four edited Python files passed formatting. Extra harness lint passed on the controls and summary script. The worker and comparator retain the same 18 style findings as their originals under `ruff check --statistics` (C408, SIM905, PLR0402). I left those unrelated lines alone. Harness workers peaked at 284,934,144 bytes. Mypy exceeded the approximate 500 MB target and reached about 979 MB before I reduced its working set.

The lean checkout lacks 15,322 study files. For example, without `tests/canonical/adaptive_iptw/property-replicates.parquet` I could not verify that study’s replicate evidence. No requested test was blocked. I left `test_method_evidence.py` to CI and did not run the wider suite or the reserved test.

