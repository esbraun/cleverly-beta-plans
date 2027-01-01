# X395 build report

## Open question

**Should §6 record the existing refusal for omitted-variable bounds on `rr`?** Both BASE and the build raise `CapabilityError`. That bound requires a linear functional of the outcome regression. I kept the refusal under §6’s instruction to preserve capabilities. The marginal, tilt and E-value checks ran.

```python
# With rows/X395/probes on the import path
from reproduce import fit
from cleverly.sensitivity import omitted_variable_bounds

r = fit(2, targets=("ey", "rr", "or"))[2].single()
omitted_variable_bounds(r, estimand="rr", cf_y=0.0, cf_d=0.0)
```

[Reproducer](evidence/build/limits.py) and [both results](evidence/build/limits.txt).

## Result and departures

Implemented rev 2 against `3d3b88616388ee094b330a84c3abb75282c3b7d5`. Seed 2 moves from [0.966482, 1.019329] to **[0.953859, 1.019329]**. The estimate remains 0.992554, p remains 0.578643 and support remains T02.binary. No new failing test remains in the checks run. **The production study awaits review.** No prohibited key or seed was drawn. No commit or push.

- The audit’s per-draw files were absent. I recovered the changed IDs by replaying E3’s affected stratum and design I with one control per case, plus the listed Riesz fits. This required more fits than the 53 individual readings requested in the audit note.
- A private field on `WaldTest` carries the same provenance for display. Otherwise a widened normal interval would be called a t interval, or the shared-policy summary would change. No public fitting option was added.
- The documentation map checks tracked files only. An exact new filename failed before staging. The map now groups interval study modules under `tests/studies/*_interval.py`. The three existing matches are the correlated-contrast, continuous-survival early-interval and policy-ratio studies.
- The three affected studies already had ledger rows. I extended them and their notes. The validation grid describes pending evidence without assigning a verdict. The project publishes its changelog through releases. The [draft entry and four documentation waivers](evidence/build/notes.md) are ready for handoff.
- I restricted the Git calls inside [the documentation impact check](evidence/build/impact.py) to relevant paths. The search found 241 candidate test files, so I used the [43 nearest modules](evidence/build/tests.txt), the documentation map and follow-up checks.

## BASE and statistical checks

`_ratio_contrasts` and `_estimates_for` still distinguish the five alternative axes. `_ratio_arms` resolves distinct selected levels. `ratio_contrast` checks overlap before hidden variance. `_point_ratio`, `_unreported_ratio` and `_same_log_interval` still verify the fitted procedure and reciprocal. `median_estimates` uses log displacement and the central curve. The stratum, two-phase and tilted builders rebuild estimates.

`_carrying_curve` and `_acceleration` retain the existing centering. Entering `_takes_skew` would change the reference through `_unclustered_df`. The new branch instead enters `_skew_reference` with the existing critical value. `_asymmetric_interval`, `_grid_limits`, the policy unions, `_inverted_test`, `_rule_limits` and `interval_reference` already supply the arithmetic, inversion, exponentiation and endpoint recomputation.

[Saved replay](evidence/build/revision.txt) matched all 53 lines. [Routes and grids](evidence/build/checks2.txt) matched all 84 lines. [Fresh BASE refits](evidence/build/refits.txt) matched all 10,000 pilot inputs checked. These exploratory coverage numbers count losses as misses.

| Pilot | Attempts | BASE | Rev 2 | Mean log length factor |
| --- | ---: | ---: | ---: | ---: |
| Primary | 3,000 | .902000 | .957667 | 1.166809 |
| Three splits | 800 | .908750 | .962500 | 1.167478 |
| Fixed confirmation | 3,200 | .845938 | .957187 | 1.198776 |
| Ordinary control | 3,000 | .961000 | .961000 | 1.000000 |

## Changed files and X352 overlap

Library paths here start at `src/cleverly/`. These are all library edits, including every shared X352 location.

| File and lines | Change |
| --- | --- |
| `targets/builtin.py:1056,1082`, `inference/influence.py:8119` | Mark only the eligible native and low-level risk ratios. |
| `estimators/base.py:224,1442,1512,1534,1566,1619,1670,1729`, `_support_rows.py:237` | Match scales, mark direct, split and reconstructed pairs, distinguish measured base support from widening. |
| `inference/influence.py:706,711,732,2728,2859,3099,3189,3319,3353,3637,3814,4023,5205,6420` | Private provenance, strict eligibility, unchanged df, summary metadata, median and docstrings. |
| `estimators/tmle.py:12735,13794,13972`, `estimators/iptw.py:2172`, `estimators/two_phase.py:1487` | Preserve the target on rebuilds and exclude clusters. |
| `sensitivity/_tilt_targeting.py:46,773,846`, `sensitivity/_limits.py:48` | Carry the ratio marker through tilted targeting and clear it on diagnostic reset. |
| `inference/_summaries.py:121,327`, `_summary/_estimates.py:595,603,851` | Identify the actual reference and explain few non-events. |

Shared tests gained assertions only. `tests/unit/test_policy_ratio_interval.py:62` keeps X352’s generic disjoint pair unmarked. `tests/unit/_inference_status_support.py:253` checks widened ratios before the log-target skip. `tests/unit/test_contrast_conveniences.py:151,180,278` distinguishes callbacks and registered pairs, including repeats. X352’s study, artifacts, dedicated documentation and shared-policy arithmetic are unchanged.

`tests/studies/static_arm_rr_interval.py:16,28,34,60,96,129,176,197` defines laws, keys, fits, paired readings, losses, gates, scoring and shards. `tests/unit/test_static_arm_rr_interval_design.py:11,71,102,110` checks sizing, boundaries, completeness and smoke. `tests/tiers.py:136` assigns the design to the once tier. `tests/docs_map.py:349` routes the study. The existing CI budget suffices.

Documentation under `docs/` changed at `technical-reference/inference.md:164,328,3332,3510,3724,3732` including X352’s static caveat, `technical-reference/point-treatment-tmle.md:878`, `technical-reference/validation-methods.md:3712`, `technical-reference/evidence.md:61`, `technical-reference/index.md:6`, `user-guide/inference.md:229`, `user-guide/reading-output.md:418`, `user-guide/assessment.md:11`, `user-guide/results-assessment.md:6` and `api/sensitivity-validation.md:3`. Under `docs/technical-reference/method-evidence/` the edits are `validation-grid.md:7`, `evalue-limit-coverage.md:8`, `case-control-known-prevalence.md:7` and `riesz-point.md:8`. Ledger entries are at `tests/canonical/recorded-before.md:146,174,189`.

## Tests and mutations

Ten cases failed on the untouched library and passed after implementation. All 21 final interval cases passed. [Mutation script](evidence/build/mutations.py) and [results](evidence/build/mutations.txt) record 11 deliberate changes, each failing its witness and passing after restoration.

| Test in `tests/unit/test_static_rr_interval.py` | Witness and result |
| --- | --- |
| T1, line 51 | Exact four atoms, both directions and untouched side passed. Swapped arms, missing divisor, reversed acceleration, raw center and missing exponentiation each failed. |
| T2, line 108 | Native, named, saved and means-only ratios, reciprocals and five levels passed. Symmetric testing failed. |
| T3, lines 133, 265 | Boundary floats, both signs, missing df, invalid spreads and multi-arm pairs passed. Inclusive and signed-only cutoffs failed. |
| T4, lines 151, 275, 338 | Split displacement, embedded zeros and tilted curves passed. Taking the outer split’s decision failed. |
| T5, lines 166, 203, 405 | Weights, raw retarget, grouped and singleton IDs, replicate weights, t references, percentile and BCa passed. Count-only cluster exclusion failed. |
| T6, lines 174, 221 | Withheld diagnostics, constant arm, all-one error, fold separation, CV refusal and forced nonconvergence passed. Double score margin failed. |
| T7, line 249 | Named callback and OR kept their intervals. Shared-policy and other unchanged routes passed the separate comparison. |
| T8, lines 181, 287, 357, 384, 423 | Endpoint changes, 2,000 generated cases, containment, nesting, inversion, variance union, plots, E-value, coverage, subset refutation and marginal limits passed. The omitted-variable check confirms refusal. |

## Bit comparison and registered cells

[BASE](evidence/build/base-bits.json) and [build](evidence/build/tmle-bits.json) were byte-identical for 33 records and nine warnings. SHA-256 was `8fa52d17406e4061ee45fc922dc947228c5ac8e17af2f4ee7ed9a31f169f60ec`. [The script](evidence/build/bits.py) compares numerical bytes, curves, support labels and rows, statuses, interval scales, tests, bootstrap values, warnings and refusals as applicable. For intentionally changed ratios it excludes the analytic limits, scale and p-value. It covers ordinary RR, OR, differences, fractions, custom and transformed contrasts, continuous outcomes, explicit references, clusters, replicate weights, longitudinal, survival, mediation and shared policies. [Option replays](evidence/build/paths.txt) also passed for strata, weights, missing outcomes and combinations, including bootstrap, saved fits, retargeting and tilt.

[All 53 moved readings](evidence/build/moves.txt) agreed with the paired formula. No coverage change or registered verdict reversal was found.

- E-value E3 `rr[V=2]` moved on 15 primary and 28 property draws, all experimental. Rejections of 1 were lost at 1486 and 2033 respectively. No gate reads those rejections.
- Known-prevalence design I with one control per case moved on 100, 2839 and 3567 under both readings, six supported upper limits.
- Riesz `D-Qwrong_rr_n500` moved on 555 and 1156, `D-both_rr_n500` on 1156 and `D-both_rr_n1000` on 212. All four were experimental.

## Commands and limits

Commands used one numerical thread, checked the library import and collected pytest selections first. [Check summaries](evidence/build/checks.txt) retain the failures and final lines.

| Command or selection | Last result |
| --- | --- |
| `python evidence/build/check.py`, `refits.py` from the plan row | `checks2 84 84 True`, `lowcontrol 3000 matched` |
| `python mutations.py`, `moves.py`, `paths.py` from the evidence scripts | `all restored`, `53 verified`, `complete` |
| `python -m tests.studies.static_arm_rr_interval smoke.csv --smoke 25` | 200 attempts, 195 supported shown, three experimental shown, two withheld |
| `CLEVERLY_TEST_TIER=static pytest -q tests/unit` | 15 failed, 12,332 passed, one skipped. All 15 failed on BASE. |
| `pytest -q` on the 43 modules plus documentation map | Two failed, 4,209 passed. Both failed on BASE. |
| Focused checks and final summary follow-up | 44 passed, then 649 passed |
| Ruff check and format check on source, unit tests, studies, scripts and docs | All checks passed, 3,201 files already formatted |
| `python -m mypy` | Success, 415 source files |
| `tests.prose --path` on edited pages, scoped `tests.docs_impact --worktree`, scoped `git diff --check` | Prose reviewed, [PASS](evidence/build/impact.txt), no whitespace errors |
| `python tools/plans_check.py` | Zero errors, five existing archive revision warnings |

[Smoke timings](evidence/build/smoke.txt) project **0.87 CPU-hours**. The [runner brief](runner-brief.md) reserves three CPU-hours, at most three single-thread workers, four law shards and an eight-hour limit per shard. No production verdict is claimed.

Thirteen CI scope cases could not start Bash. Two ledger cases lacked longitudinal rows and two support cases lacked the R fold file. The lean-checkout size test skipped. The complete registered judges and the 444,600-reading inventory rely on the reviewed audit because the large artifacts are absent. The comparison samples do not exhaust every possible configuration. I left `test_method_evidence.py`, installation-dependent checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py`, and the full suite to CI. The production documentation job installs dependencies and fetches external inventories, so it was not run offline.
