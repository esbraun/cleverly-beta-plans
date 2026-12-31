# X361 build report

## Open question

**Should the existing guarded sweep refusal take precedence over §3’s generic cache error?** Changing a fitted guard, reduction or reduced cross-fitting setting already makes the capability unavailable and raises a detailed `CapabilityError`. Section 3 asks for `DataError("The cached DR-TMLE construction differs. Fit again.")`. The existing `test_summary_and_message_accuracy.py::…::test_a_changed_construction_refuses_every_surface` requires the detailed refusal. I preserved that earlier check pending a decision. New cache mismatches raise the §3 error. Plain TMLE given guarded DR-TMLE nuisances retains the “no learners” explanation required by `test_drtmle_fit.py`, now as a `DataError`. No mismatched solve proceeds.

Run this with the environment from `plans/rows/X361/evidence/build/setup.ps1` for either tree. Both raise the detailed guard refusal. See `boundaries-{base,tmle}.txt`.

```python
from routing2 import fitcase
from cleverly.sensitivity import truncation_curve

r = fitcase("foldwise")
r.estimator.guard = ("Q",)
truncation_curve(r, [0.05])
```

## Result and departures

Implemented approved assumption A with a **four-coefficient limit**. For complete guarded arm fits in sample or with pooled reductions, flexible helpers trigger ordinary targeting under declared probabilities. Estimated probabilities retain the guarded calculation and interval, with experimental support and a warning. The stored decision governs reuse. Foldwise cross-fitting remains exempt. **No registered number or label moved in the checks below.**

- Used the requested BASE `810f4aebbc2b856677c9b838e4770b27380f66d1` in place of rev 2’s earlier pin. The registry now has 251 entries. The mapped route table was identical.
- Preserved the earlier refusals above. Reused existing ordinary targeting, inference, refit, serialization, bootstrap and cost paths where the effective guard and stored decision already supplied the required behavior. No calibration policy, gate, floor, seed or law changed.
- Updated one incompatible shared assertion in `test_in_sample_donsker_gate.py::test_drtmle_reads_its_reduced_treatment_regression_under_a_known_mechanism`. It counted an inherited adaptive forest after declared fallback. It now checks the empty effective guard and primary-only assessment. Explicit empty and estimated controls still check adaptive use. Guarded study fixtures now specify their actual simple reductions.
- Tested the twelve defaults through refusal, routing and classification. Kept the expensive real default ATE fits and frozen digests in build evidence outside routine pytest. I did not train twelve full ensembles.
- Started the frozen BASE controls before implementation. The early single-process red run overlapped the continuing BASE default fits. That violated the pytest-alone instruction even though only two processes were active. Subsequent pytest runs ran alone.
- Followed the requested test cap in place of the plan’s full suite. The search found 1,038 candidates. I selected the nearest 132 files including memory and reviewed-function checks, let that run finish, and ran only failing IDs on BASE. No full study rerun or whole-suite run.

## Files changed

Paths below are relative to `tmle`. Brace groups list individual files.

- `src/cleverly/_support.py`, `src/cleverly/estimators/{drtmle,_method_summary,_nuisance,tmle}.py`, `src/cleverly/sensitivity/positivity.py`, `src/cleverly/validation/{_fit_record,_learner_assessment,_weight_calibration}.py`.
- **No edits to `src/cleverly/estimators/reduced.py`**. No X356 overlap there.
- `tests/studies/{canonical_drtmle,drtmle_one_wrong,support_cases}.py`, `tests/tiers.py`, `tests/unit/test_{drtmle_flexible,in_sample_donsker_gate,plotting_result_matrix}.py`.
- `docs/technical-reference/dr-tmle/{diagnostics,index,nuisance-conditions,supported-estimands,targeting,theorem,validation-programme}.md`, `docs/technical-reference/{index,inference,nuisance-learners,point-treatment-tmle}.md`, `docs/technical-reference/method-evidence/{dr-tmle-foldwise,dr-tmle-one-inconsistent-nuisance,known-mechanism-dr-tmle}.md`, `docs/user-guide/{assessment,methods-learners,refutation,sensitivity}.md`. No live X361 roadmap entry found.
- In `plans`, added `rows/X361/build-report.md` and scripts, lists, outputs and documentation rationale under `rows/X361/evidence/build/`.

## Section 4 tests and mutations

All 107 dedicated cases passed. Each of the 14 code mutations in `mutate.py` failed its test, then passed after restoration, twice. The other rows used changed inputs, paired controls or corrupted records. They did not have separate code mutations.

| Case | Intervention and result |
| --- | --- |
| Default and registered | All twelve outcomes passed, including four ATT/ATC refusals. Removing the foldwise exemption separately broke declared default, estimated default and registered spline controls. The declared default repeat matched. |
| Split matrix | Varied source, pooling, in-sample settings, reduction, order, supplied 5/10 folds, repeats and unreadable widths. Guarded foldwise controls passed. Two-fold and one-step restrictions held. Pooled declared tree gave .05395813914 with empty guard. Estimated qr retained .07547111608 and lost D01 support. |
| Exact law | Direct, prepared and study calls and four declaration forms gave .275. Independent H and U checks caught sign reversal, swapped columns, omitted indicator, empirical allocation, reversed contrast and diagonal-only covariance separately. Reordered labels, unequal and zero weights, scaling by 17 and a wrong admissible declaration passed. |
| Dimension | Four and five pieces in each slot passed, including nonzero correction at four, throwing unused learner, both sources and guard variants. Filtering by guard, wrong gr2 inheritance, counting one bivariate gr1 input, including inactive gr2 and dropping the support restriction each failed. |
| Reader | Changed family and width markers, invalid declarations, GLMs, Ridge, LassoCV, dummies, pipelines, splines, polynomials, ensembles, unset learners and tied designs. Row count, allocation, outcome and weight changes preserved the decision. |
| Finite fixture | Seed 50100 results below. Strata, three arms, RR, OR, observed mean, PAR, PAF, custom contrast and 10Y+42 passed. The 500-row 1:1 trial with 20 pieces in all three helpers kept .06742385501 and changed from supported to experimental. |
| Failure and dependence | Removed arm weight overall and within stratum. Checked sparse and constant arms, all-one outcomes, iteration caps, 9/10/14/15 clusters, tilted sample law, estimated weights, BRR with 16 df, replicates, jackknife, case-control and two-phase restrictions. Expected refusals and inference limits held. |
| Replay | Changed widths, source, foldwise settings, declarations, payload and a second draw. Invalid reuse refused, including 126 moved rows at [.25,.75]. Checked subsets, saved and stripped learners, loaded results, same bounds, refit, band, costs, companion, notices and four bootstrap draws. Both sources exercised strata, clusters, weights and missing outcomes on first and second paths. |
| Exclusions | Observed-only, randomized missing, composite, prohibited cross-fitted missing and both projection sources retained their controls. Both projection suites, zero-weight fold, replicate and jackknife controls ran. |

Text and HTML, fit records, correction and score rows, capability checks, influence concentration and forest plots, placebo, noise and subset refuters were exercised. An estimated missing-outcome raw retarget can read supported before final fit checks restamp it experimental on both trees. I compared like stages.

## Bit-for-bit comparisons and study smoke

- `controls.py` and `matrix.py` compared SHA-256 digests of array bytes with dtype and shape, scalar values, existing record fields and notices. They covered initial Q/g, inner fits, reductions, targeting, curves, scores, covariance, intervals and support. New decision fields were excluded. These are comparisons of recorded outputs across the fixtures, not serialized object identity or a proof for every possible fit.
- **137/145 matrix rows and 23/30 controls matched exactly.** Every sampled foldwise, simple, projection and empty-guard control matched, including notices. The eight matrix changes were declared residual fallback and seven estimated label/notice changes with identical arithmetic. The seven other control changes were declared, estimated, qr guard, pooled guard, both in-sample defaults and the all-helper trial. Real foldwise defaults matched with 175 declared and 230 estimated SuperLearner calls and zero warnings. The repeated declared digest matched.
- At seed 50100, n=1,000, declared qr moved from .0614369060 and residual gr2 from .0472414989 to **.05353263055 [−.00769029582, .11415259219]**, supported D06.none. Explicit empty with an unused tree remained experimental. Estimated qr kept **.07411034434 [.01553035398, .13196423675]** and lost D07.estimated_g support.
- The no-fault observation for 5–20 pieces applies **only to one flexible helper at a time**. The earlier 500-row all-helper 20-piece trial covered 257/300. The new trial test checks its label.
- Mapping found 18 registry entries with 4,582 arm rows, 4,423 exempt and 159 screened, plus 420 joint observed rows. All 27 D support cases matched. Registered spline draw zero retained D11 and .05279253528 [.01605572939, .08931508517]. Known and cubic smoke retained D06.qg at .19379093532 and .08346560655. Committed spline coverage was 1,135/1,200 with SE/spread .977385787.

## Commands and last lines

Run from the workspace with `. plans/rows/X361/evidence/build/setup.ps1 tmle` or `base` in a fresh shell. The setup verified `src/cleverly/__init__.py` in the selected tree. Evidence names below refer to that build directory. `Invoke-Checks` ran `python -m pytest -q --disable-warnings --tb=short -p no:cacheprovider` with fresh temporary directories. Larger runs used `-n 2 --dist loadgroup`. Counts overlap.

| Command or selection | Last line or result |
| --- | --- |
| Red spline and defaults | 10 failed, 4 passed, 3 warnings in 5.46s |
| `CLEVERLY_TEST_TIER=static`, `tests/unit` | 15 failed, 12237 passed, 1 skipped in 211.94s |
| `python search.py`, pytest files in `selected.txt` | selected 132. 38 failed, 15316 passed, 3 skipped, 52155 warnings, 14 errors in 5152.80s |
| BASE union of failing IDs | 50 failed, 3 passed, 891 warnings, 14 errors in 74.33s |
| Repair files covering assessment battery, Donsker gate, flexible fits, fit record, weight calibration, summary accuracy and capability predicates | 1 failed, 1001 passed, 9217 warnings in 202.45s. Same missing `r_folds.csv.gz` on BASE |
| Additional focused checks | 7 passed, 100 deselected, 41 warnings in 29.55s |
| Final flexible and weight calibration files | 179 passed, 8958 warnings in 89.14s |
| `python -m ruff check .`, `python -m ruff format --check .`, `python -m mypy` | All checks passed! 4085 files already formatted. Success: no issues found in 414 source files |
| `docs_impact --worktree --body-file …/waivers.md`, `tests.prose --path` on touched docs, scoped `git diff --check` | PASS. Prose gave sentence-length advice. Diff check clean |
| `python offline.py` | Could not import extension myst_nb (exception: No module named 'myst_nb') |
| `python compare.py`, `python mapping.py`, `python mutate.py`, `python verify.py` | No registered moves. identical route table. foldwise registered restored and passed. all memory files selected |

The paired inputs and outputs are in `controls.py`, `matrix.py`, `checks.py`, `cases.py`, `boundaries.py`, `reports.py`, `replay.py` and their text files. `failures.py` extracted case IDs. Of 67 initial failures and errors, **64 reproduced on BASE**. Two assessment regressions involved missing extra records. I confined the capability refusal to the predicate and avoided the missing lookup in weight calibration. Those two cases and the updated shared assertion passed on rerun. No known new test failure remains.

## What I could not check

- Thirteen BASE failures in `test_ci_scope_sites.py` require working Bash. Offline Sphinx could not start without `myst_nb`.
- The other 51 BASE failures or errors blocked study design, support, ledger and reference checks. Missing under `tests/canonical/` were `continuous_time_longitudinal/longitudinal-rows.csv.gz`, `ctmle_sequences/r_folds.csv.gz`, `{drtmle,drtmle_stratified,learner_assessment_dose,learner_assessment_families,learner_assessment_longitudinal}/property-replicates.parquet`, dose `supplement/readings.parquet`, families and longitudinal `pilot/pilot-replicates.csv`, `learner_assessment_reassignment/run/*.jsonl` and `two_phase_tmle/{harness.csv.gz,replicates.parquet}`. See `basefail.txt` for IDs.
- I left `test_method_evidence.py` and the wider suite to CI. I did not regenerate historical replicate labels, rerun the full coverage or 2,400-fit foldwise screen, cross every option with every other option, or independently inspect every band endpoint, refuter path or plot label pixel.

No commit or push. Independent finished-change review remains required before merge.
