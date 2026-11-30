# X2 S1 replicate-weight-tmle: post-run pre-PR review

**Verdict: fix first.** Nothing is wrong with the run or its verdicts. Before the PR opens, fix one
major about how widely the estimated-weights row is worded, and add the missing f-string test (a
minor). Neither needs a rerun.

Reviewed: run 9e1de8e96, artifacts 99a003563, registration and docs 65c0a7840, compared against
f6bbff22d. Also read: rows/X2/s1-reading.md.

## Major

**M1. `T59.linearized_stacked_brr_estimated` covers more estimated weights than S1 measured.**

- The support key's weighting reads `"estimated"` from `WeightSpec.estimated`, which is the
  `weights_estimated=True` flag.
  - Its docstring (`src/cleverly/data/weighting.py:386-390`) says the flag covers "a propensity
    of selection, a non-response adjustment, a calibration".
  - `docs/user-guide/data-design.md:45` gives a nonresponse model as the example.
- So any fit with estimated weights and BRR replicates, cross-fitted at df ≥ 15, reads supported.
  This includes:
  - raking or GREG calibration;
  - nonresponse-model weights;
  - user replicates that never re-ran the weighting.
- S1 measured only one of these: post-stratification with every replicate recalibrated (cell P).
  Its own control `P__p_not_recalibrated` shows that replicates which skip that step under-cover:
  the paired SE ratio is 1.614 (1.60 to 1.68).
- The package cannot tell recalibrated replicates from the others. The theory row
  (`replicate-weights.md:94`, Rao 1994, Judkins 1990) also rests on "every weighting stage is
  recomputed in each replicate".
- The row's extra limit discloses the measured setting. But `replicate-weights.md#validation`
  (row "BRR with `weights_estimated=True`") and the T59 description present it without the
  user-side condition.
- Fix, either of:
  - (a) keep the row, and state the condition in the row's limit, in `replicate-weights.md`
    Validation, and in data-design.md. The condition is that each replicate column must repeat
    the whole weighting, which the package cannot check. Also state that only post-stratification
    was measured, and that raking, GREG and nonresponse models were not.
  - (b) drop the row until a raking or nonresponse cell exists.

  (a) matches how the other user-supplied declarations in the docs are worded. Either way, say it
  where users read it.

## Minor

- **m1. Check 5 fails: no test pins the f-string fix in `refit_floor_refusal`.**
  - `src/cleverly/inference/replicate.py:277` now interpolates `{floor}`.
  - A grep of `tests/` for "measured the refit", "or more degrees" and `refit_floor_refusal`
    finds no assertion on the message.
  - Before the fix the literal `{floor}` would have passed every test.
  - Add a test that the refusal text contains "at 15 or more degrees of freedom" (and does not
    contain "{floor}"), for example beside the existing refit-floor refusal tests in
    `tests/unit/test_replicate_weights.py`.
- **m2. In-sample (L) Fay and JKn rest on n_h = 2 cells only.**
  - The A cells have two PSUs per stratum. At that size JKn is an exact rescaling of the
    half-sample arithmetic, so in-sample JKn with n_h ≥ 3 was never measured. S3 is stacked only.
  - Both T59 in-sample JKn rows (linearized and refit) are keyed on type, not on n_h.
  - Either add "two PSUs per stratum" to those rows' limits, or accept it and say so in the
    method-evidence page's limits.
- **m3. `data-design.md` overstates in one sentence.**
  - The new sentence lists "BRR, Fay, JKn, JK1 and bootstrap" with no qualifiers. It does not say
    that:
    - JK1 and the estimated-weights row are cross-fitted only;
    - the refit route is in sample with BRR, Fay and JKn only;
    - everything requires df ≥ 15.
  - The sentence links to the table, but a short qualifier ("at a design df of 15 or more; which
    route and type, see ...") would keep the user guide from reading broader than T59.

## Nit

- **n1.** `tests/studies/support_cases.py` hardcodes the locator `f"{module}.py:317"`, which drifts
  on the next edit of the study module. Derive it, or point at the declaration symbol.
- **n2.** `replicate_weight_tmle_properties.py` gained `CellLaw` after the run (65c0a7840). It is
  metadata only and moves no number. Declaring it in `tests/canonical/provenance-revisions.md`
  is optional, since module hashes are ungated.

## Checks

1. **Git order: OK.**
   - The declaration, `PILOT_READ = True`, `SIZED_REPLICATES` and `SHARD_PLAN` are all at
     9e1de8e96, and that commit comes before the artifacts (99a003563).
   - The manifest records:
     - commit 9e1de8e96 with a clean worktree;
     - shards 1/2 and 2/2 both at 9e1de8e96;
     - seed 20260201 and resampling seed 2026020101;
     - per-cell R equal to `SIZED_REPLICATES`.
   - The run.log sha256 values match the committed files.
2. **Verdicts: OK.**
   - I recomputed the verdicts independently (`/tmp/claude-0/x2-s1-post/recompute.py`). properties.csv
     has 56 rows: 41 positive, 13 control and 2 diagnostic, so 54 are gated, which matches
     "54/54" in the docs. Every one passes.
   - Positives:
     - SE ratio 0.956 to 1.017;
     - minimum coverage lower end 0.933 (A31m refit_fay);
     - tightest allowance-band margin 0.008.
   - Withheld refits: 0. Failed replicates: 0. No calibration failure, so the df-floor clause
     cannot fire and `REPLICATE_DF_FLOOR` stays 15.
   - Every control clears its threshold:

     | control | value |
     | --- | --- |
     | Fay vs BRR | 0.500 |
     | Fay (1−ρ) | 0.707 |
     | JKn vs JK1 | 1.403 |
     | IID | 0.68 and 0.70 |
     | cluster | 1.57 and 1.55 |
     | refit path | 1.38 |
     | P not recalibrated | 1.61 |
     | UW bias/SD | 4.75 |

   - My bootstrap interval ends agree with summary.csv to within 0.004.
3. **Registration: OK apart from M1 and m2.**
   - Every T59 cell maps to a green gated positive at its route and type.
   - The bootstrap at 15 strata (df below the floor) is excluded.
   - JK1 is cross-fitted only (cell U), and the refit is in sample only.
   - No row names or pins a learner class.
   - `replicate_below_floor(key, reference_df)` reads each estimate's own df.
4. **Docs: OK apart from M1 and m3.** Each of these agrees with the 54 gated cells, the absent
   comparator and the R `survey` comparison still pending:
   - the evidence and index rows;
   - the validation-grid row;
   - the capability-map row and its test;
   - the scope-and-refusals floor text ("smallest df the study measured");
   - the natural-extension verdict.
5. **F-string: fix correct, no test** (m1).
6. **Test change: OK.** `test_the_record_declares_every_arm_and_its_own_seeds` now has to
   tolerate the study's own registration. It still asserts that the slug is unique and that the
   seeds are disjoint from every other study's. It is not weaker.

Targeted tests run on 65c0a7840, selecting on "replicate", "T59" and "capability" (`-k`): 137 passed, 12 skipped. The files were:

- `test_replicate_weight_design`
- `test_replicate_weight_shards`
- `test_documentation_capability_map`
- `test_support_rows`
- `test_method_evidence`

## Resolution

| finding | resolution |
| --- | --- |
| M1 | **Row dropped.** The support key reads only `WeightSpec.estimated`, the `weights_estimated=True` flag. It does not record which weighting made the weights, or whether each replicate repeated it, so the row cannot be narrowed to post-stratification. The sources read cover recomputing post-stratification and GREG calibration weights in every replicate (Rao 1994, Section 3) and state the whole-weighting principle (Judkins 1990, p. 224). They give no result for raking or nonresponse-model weights, so a row keyed on the flag would overclaim. `T59.linearized_stacked_brr_estimated` and its support case are removed, so such a fit reads experimental, naming the nearest row `T59.linearized_stacked_brr` and the differing `weighting` axis. A new test, `test_replicate_weights_estimated_read_experimental`, pins this. The condition, the unchecked requirement, the measured post-stratification only, and the non-recalibrated paired SE ratio of 1.61 are stated in `replicate-weights.md#validation`, `data-design.md`, the study page's limits, the `T59` limit text and the `weighting.py` docstring. Note: that control over-covers (coverage 0.9975, the SE ratio 1.64 against the empirical SD), so it does not under-cover. Cell P still passes and stays a gated property cell; only the support row is gone. |
| m1 | `test_t19_the_floor_refuses_before_any_learner` now asserts the rendered "at 15 or more degrees of freedom" and no `{floor}`. A new test, `test_t19_the_floor_refusal_renders_the_floor_it_is_given`, uses floor=31. Restoring the pre-fix non-f-string fails both (2 failed), and the fixed code passes both. |
| m2 | The in-sample JKn rows (linearized and refit) carry an extra limit: JKn was measured at two PSUs per stratum only, and at three PSUs per stratum cross-fitted only (S3). The study page's limits and `replicate-weights.md#validation` say the same. |
| m3 | The data-design.md sentence now names fixed weights, `outcome_by_arm=True`, the df of at least 15, the linearized types in sample or cross-fitted, JK1 cross-fitted only, the bootstrap needing more than 15 strata, and the refit in sample on BRR, Fay and JKn. |
| n1 | The locator is computed from the study module's `def estimator(` line. |
| n2 | The `CellLaw` edit is declared as result-neutral in `tests/canonical/provenance-revisions.md`, under "Registration edits of `replicate-weight-tmle` (X2 S1)". |
