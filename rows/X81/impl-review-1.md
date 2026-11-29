# X81 PR 1 implementation review (fold-mechanism cache)

**Verdict: merge after fixes.** 0 blockers, 1 major, 1 minor, 0 nits.

Reviewed `git diff 3adb64f...9633cb2` (commits 432070a, 9633cb2) against plan rev 5.1, sections 1 (cache
row), 2.1, 3.1, 4.1, and the PR 1 lines of 6 to 8. Read only: two source mutations were run on copies
with sha256 checks, and both files were restored and verified (`sha256sum -c` OK).

## Verified, no finding

1. **Plan conformance.** `fit_fold_mechanisms` runs the `fit_inner_designs` pair loop: one
   `cross_fit_companion` per `k < K-1`, with `fit_mask & (assignment != k)`, `only=range(k+1, K)`, and
   companions at `_design_rows(matrix, held[k])`, so a `RowDesign` stays a `RowDesign` slice. It covers
   all three mechanisms (g with `classes=arms`, pi_a, and pi at `_mechanism_designs`), starts each slab
   as a copy of the production array, and keeps the known-mechanism stack. The docstrings
   (`FoldMechanisms`, `fit_fold_mechanisms`, `_plan_extras`) are rewritten, and the plan rows now say
   "per pair of outer folds". The roadmap cost paragraph is gone and `adaptive-iptw.md` is updated. The
   deviations are recorded and acceptable: `FitCounter.one` instead of `only=` (already accepted),
   `both` for law MA, no release-notes file, and no edit to the pinned `test_counterfactual_row_designs`
   count, which is a lower bound and still holds. Nothing else changed outside the plan except 432070a
   (see the row checks below).
2. **Correctness, traced at K=3 with `RandomForestClassifier(random_state=3)`, n=300, complete data.**
   I instrumented `fit_on_rows`. The shipped loop makes 3 fits, on the complements of {0,1}, {0,2} and
   {1,2} (100 rows each, `random_state=3`). The reference makes 9: those 6 ordered-pair fits plus 3
   production refits on 200 rows. All 9 slab blocks equal the reference bit for bit, and the 3 diagonal
   blocks equal `nuisance.propensity.values`. Both sides of a pair come from one model: slab 0 at fold
   1, and slab 1 at fold 0. The learner is the same resolved template, seeded once by `_resolve_learner`
   and cloned per fit by `fit_learner`. `learner_for_rows` (screening) and `groups` depend only on the
   row set, which arrives in the same order, `train[mask[train]]`. Nothing seeds per fold. The masks
   match the old code (eligible for g and pi, all rows for pi_a). The plan masks match the fit masks.
3. **Tests.** The new module passes 52/52. Mutation A (each companion reads `stack[0]` in place of
   `stack[position]`) fails 32/32 identity cells. The implementer's three source mutations are
   recorded in progress.md. The NaN-diagonal check reads psi, the plug-in SE, the curves, and every
   record field including `score`. It has power: the pooled and swapped-pair controls each move psi by
   more than 1e-8. The `n_jobs` 1 vs 2 check, the spy count (3 at K=3, 45 at K=10, matching the
   `plan()` rows) and `bound == "exact"` are all asserted.
4. **Docs and docstrings.** K(K-1)/2 and 45 at K=10 match the code and the spy test. "Production
   mechanism, which the construction does not read" is backed by the NaN test. Both docstrings are
   numpydoc and accurate. `docs/technical-reference/dr-tmle/targeting.md:323` already says its
   timing ran "before the pair cache", so it needs no change.
5. **Project rules.** No compatibility code, no study regeneration (the change is result-neutral and
   gates no container or R hash), and nothing specific to Python 3.11 to 3.13 (`zip(strict=)` is 3.10+).
   The lambdas passed as `columns` run in the parent process, so a process pool never pickles them.
6. **Pattern search.** No other K*K leave-two-out loop remains. Already pair-cached:
   `_nuisance.fit_inner_designs` (DR-TMLE), `atmle.py:2093` and `atmle_result.py:960` (form="cv"),
   `drtmle.py:1390` (plan), `iptw.py:939` and `_strata.py:429/443` (pair preflights only). The
   reduced-regression fold loops (`reduced.py:737/844/1373`) use fold-specific designs, so they are
   not symmetric and cannot be cached. A related but different instance is
   `longitudinal/sdr.py:452` `fit_fold_mechanisms`, which refits each outer fold's production
   mechanism K times (K fits, not K*K). That is a possible later cost item, not part of this row.
7. `tests/unit/test_sweep_coverage.py`, `test_plotting_result_matrix.py` and
   `test_counterfactual_row_designs.py` pass, together with the new module: 1314 passed. The diff
   changes no test except the new module, so it adds no exemption.
8. **Docs impact.** The check passes. The `cv-tmle.md` waiver is true: line 16 describes one
   nuisance fit per outer fold, and the page never mentions the AdaptiveIPTW slabs. The
   `point-treatment-tmle.md` waiver is also true: lines 468-493 state the two-rows-per-class rule
   with no row set for the treatment role.

**Commit 432070a (`tmle.py:5092-5103`).** The change is correct, and no result that ran before
moves:

- Only cross-fitted `AdaptiveIPTW` reaches `_super_learner_inner_split_roles` with a missing
  treatment. `missing_treatment_refusal` (`composite.py:557`) refuses every other cross-fitted method.
  A selector C-TMLE is refused outright. Per-arm OAT is in-sample, and its selection preflight runs
  only for selector strategies. DR-TMLE's pair roles (`drtmle.py:864`) run on the complete route only.
  `_preflight_training_support` returns on single folds.
- `infer_task` drops non-finite values, so the task inferred from all rows equals the task inferred
  from the recorded rows.
- The finite classes and their counts are identical, because unrecorded rows hold NaN. The only class
  dropped is NaN. It always had count 0, sorts last, and always crashed in `arm_label(nan)`. Every
  refusal that fired before still fires in the same order.

The only test of this commit is incidental (see m1).

## Findings

### M1 (major): a SuperLearner with no `task` crashes on a treatment with three or more arms (pre-existing, package-wide)

- **Where:** `src/cleverly/learners/super_learner.py:856-858` (`resolve_learner`) and
  `super_learner.py:329` (`fit`).
- **Input:** `SuperLearner(library=[LogisticRegression(), DecisionTreeClassifier()], n_folds=3,
  random_state=2)` with no `task`, as `treatment_learner` on a three-arm treatment.
- **Reproduced:** it raises at base 3adb64f and at head 9633cb2, for cross-fitted `AdaptiveIPTW`,
  in-sample `AdaptiveIPTW`, and cross-fitted `TMLE(q_bounds=...)`:
  `AttributeError: predict_proba is only available for a classification task`, raised from
  `predict_probabilities` → `SuperLearner.predict_proba`.
- **Root cause:**
  - `resolve_learner` passes the role's `task="classification"` only to the default Super Learner it
    builds. An explicit `SuperLearner(task=None)` is returned unchanged, through `seed_unset` only.
  - `SuperLearner.fit` then resolves `self.task or infer_task(target)`. `infer_task` returns
    "classification" only for a 0/1 target, so arm codes {0, 1, 2} resolve to "regression".
  - The fit therefore never reaches `_fit_one_vs_rest`. It fits a regression ensemble, and the
    treatment mechanism's `predict_proba` call raises.
  - The same applies to any classification role whose target is not 0/1, for example the
    density-route cell factor. A binary 0/1 role is unaffected.
- **Smallest fix** (checked on a scratch copy; all three reproductions then fit). In
  `resolve_learner`, after `_validate_learner`:
  ```python
  if isinstance(spec, SuperLearner) and spec.task is None and task == "classification":
      spec = clone_learner(spec).set_params(task=task)
  ```
  Also import `clone_learner` from `._fitting`.
- **Why it moves no result:** only classification roles are touched, so an untasked outcome Super
  Learner keeps inferring its task. A 0/1 classification target already inferred "classification".
  Every non-0/1 classification target crashed before.
- **Side effect to accept:** the inner-split preflight now asks the two-rows rule of each arm for such
  a learner, as it already does for a tasked one.
- **Docs:** `docs/technical-reference/point-treatment-tmle.md:492-493` ("A `SuperLearner` with
  `task=None` counts when it infers a classification task from its target") then needs to say that a
  classification role passes its task to an untasked Super Learner.
- **Test:** a multi-arm fit with an untasked Super Learner that fits and returns probabilities that
  sum to one, and a mutation control that removes the line and fails. Drop `task="classification"`
  from `_super_learner()` in the new cache module, or keep it and add the untasked three-arm cell.
- **Severity:** it is a loud crash, not a wrong number, so it does not block PR 1's claim. The project
  rule puts it in this row, as its own commit.

### m1 (minor): commit 432070a has only one incidental witness, and progress.md overstates it

- **Where:** `tests/unit/test_adaptive_iptw_fold_mechanism_cache.py` (identity grid), and
  progress.md, which names the witness as "the super_learner x treatment_delta / both cells".
- **State:** with `recorded` reverted to `everyone` at `tmle.py:5100` (mutation B), only
  `test_the_pair_cache_reproduces_the_per_fold_slabs[treatment_delta-super_learner]` fails, and the
  `both-super_learner` cell passes. The fix is pinned by one cell of a test about something else. No
  test names the preflight behaviour, and none checks that a thin recorded arm is still refused with
  its label.
- **Fix:** add one named test, for example in `tests/unit/test_adaptive_iptw_refusals.py` or the
  cache module. It should check that a cross-fitted `AdaptiveIPTW` with `treatment_delta=` and a
  package classification Super Learner fits, and that a sample whose recorded rows hold 2 rows of one
  arm raises the Super Learner shortfall `DataError` that names that arm. Correct the witness line in
  progress.md.

## Remediation

| finding | status | commit | note |
| --- | --- | --- | --- |
| M1 untasked SuperLearner on a classification role | fixed | 81fe8da, f055c89 | the review's fix in `resolve_learner`, plus the `task` docstring; test `tests/unit/test_untasked_super_learner_roles.py` covers cross-fitted and in-sample AdaptiveIPTW and cross-fitted TMLE at three arms (bit-equal to the tasked learner) and a binary control; the mutation fails 4/8. Docs: `point-treatment-tmle.md`, `nuisance-learners.md`, `user-guide/methods-learners.md`; docs_impact PASS (the point-treatment-tmle waiver is dropped) |
| m1 432070a has one incidental witness | fixed | 48ca450 | two named tests in `test_adaptive_iptw_refusals.py`; both fail with `recorded` reverted to `everyone`; progress.md witness line corrected |

