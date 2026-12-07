# Review 2 of plan-survival-memory.md (rev 2)

**Verdict: amend then implement.**

- Plan read: `rows/X137/plan-survival-memory.md` rev 2 at plans commit `383ce4c3`, against rev 1
  (`git diff bd71d00e 383ce4c3`), with review 1 and its remediation table.
- Code read: cleverly-tmle `git -C /tmp/x137/wt2 diff b8768726 283e5d45`; the scratch shadow
  plugin `/tmp/x137/shadow/x137_shadow.py` (read only; its run was at 29% when read).
- Review stage: repeat plan review. Only the sections the fixes touched were re-reviewed.
- Counts: **0 blocker, 3 major, 4 minor, 1 nit.**

Scratch scripts cited below (kept): `/tmp/x137/review2/hs.py` (`HazardState` values and strides on
C, F and permuted logits, with and without `full`) and `/tmp/x137/review2/mut.py` (the pooled
memory test's excess with the shipped `StackedRows.rows` and with `rows(None)` reverted to
`column_stack` + `vstack`). Checks run in one process: the fast-suite module
`tests/unit/test_survival_memory.py` plus `test_the_stacked_design_sets_each_plan_arm` on
283e5d45 (36 passed, slowest 3.3 s); mypy on the four changed source files.

## Review-1 findings

| finding | status | evidence |
| --- | --- | --- |
| 1 blocker: thresholds leave out ladder cells | fixed in the plan | section 5 judges every cell and names residuals (a) and (b); the wiring that keeps them open is not done (new 1), and the single-fold path is missing from (b) (new 2) |
| 2 major: single-fold path holds two stacks | fixed | `StackedRows.rows(None)` fills one preallocated array; the fast suite pins strides for C and F designs. The memory test only half guards it (new 4) |
| 3 major: committed `.npz` values | fixed | no recorded values; patched-in old paths and same-process references. `_old_post_init` and `_old_direction` match b8768726 `hazard.py:1047-1073`, `2879-2913` line for line |
| 4 major: witness matrix misses branches | partly fixed | the shadow plugin checks values, strides and state inputs, but counts only some branches, so it cannot name the others as uncovered, and it does not reach loky workers (new 3) |
| 5 major: memory tests without mutation control | fixed | stub learners, 8 nodes, 42 columns, old-path controls breach every bound. Bounds are coarse (new 4) |
| 6 major: one-sided guard check | fixed in the plan | section 1 E is two-sided, has the 15 GB refusal check, and recalibrates on the final code; to be run after F6 |
| 7 minor: `HazardState` layout on `full` | fixed | `hs.py` on 283e5d45: hazards, survival and incidence bit-equal **and** stride-equal to the shipped construction for C, F and permuted logits, with and without `full` (18 of 18) |
| 8 minor: tests index the stack; wrong names | fixed | both tests call `.rows()`; `test_the_stacked_design_sets_each_plan_arm` passes; names corrected |
| 9 minor: D and `bound` | fixed | D dropped with a reason |
| 10 minor: read-only history readers | fixed | sweep recorded; `test_the_history_is_shared_and_read_only_inside_a_fit` passes |
| 11 minor: measurement protocol | fixed, one claim wrong | alternation, pilot, largest warm fit, `n_jobs=4`, savings, owner. The rollback claim does not hold for the branch's history (new 6) |
| 12 minor: docs list | fixed | — |
| 13 nit | fixed in the plan, not the code | the branch still fails mypy on the typing the plan describes (new 5) |
| Q2 | adopted | decided by the R0 time cell; no finding |

## New findings

### 1. major: residuals (a) and (b) are open in the plan only, and the tracker would close F5 at merge

Evidence.
- `TRACKER.md:61` (fix table 9d) gives F5's done condition as "X137 fix merged". Merging this
  part's PR meets it, which closes F5 while (a) and (b) are still open. That is the outcome review
  1's blocker asked the plan to prevent.
- "X137 part 2 (result records)", which section 5 makes the owner of residual (a), is not in
  `scope.md`. It is not in TRACKER row 118's "Later parts" either: that list has LTMLE histories,
  sequential baselines, g-formula, panel ingestion and Deep LTMLE.
- `progress.md` at 383ce4c3 still says "rev 1 in Opus medium plan review", "prototype @ a91f87c4"
  and "then parts C-D".

So residual (a) is kept open in words. Nothing that closes rows would see it.

Remediation.
- Change 9d's done condition to "X137 part 1 merged with residuals (a), (b) recorded in
  X168-F5's disposition; F5 closes when part 2 (a) and the amendment or fix of (b) land".
- Add "part 2: per-node result records and the walk's flat n x T set at narrow p (F5 residual
  (a))" to `scope.md` and to TRACKER row 118's later parts.
- Bring `progress.md` to rev 2 and 283e5d45.

### 2. major: residual (b) and its amendment leave out the single-fold whole stack and concurrent fold jobs

Evidence.
- On one fold, `cross_fit_companion` predicts each design with `predict_all(model, None)`, which
  is `StackedRows.rows(None)`: one whole stack (`_nuisance.py:1478`, through `_design_rows`). At
  1M x 100 x 20 nodes that is 1M x 20 x 101 x 8 B = 16.2 GB.
- That is larger than the training matrix residual (b) prices (about 9 GB, the at-risk training
  rows), and it is a library choice of prediction block, not the learner's input.
- Section 5 runs the pooled n ladder cross-fitted only and measures `cross_fit=False` at R0
  alone. So no cell gives the single-fold 1M extrapolation that the audit line judges.
- With `n_jobs > 1`, `map_parallel` runs folds at once, and each worker gathers its own training
  block. "Plus the learner's training matrix" (singular) does not say how concurrent jobs count.

Remediation.
- Add `cross_fit=False` pooled cells at 10k and 30k so the 1M extrapolation can be judged.
- State the expected single-fold result: training rows, then one whole stack per prediction
  design.
- Either name the whole prediction stack in residual (b) as outside the amendment, or predict
  the single-fold stack in row blocks. Take the second only if the same-environment A/B shows
  bit-identity on the shipped learners: blocked BLAS calls are not guaranteed to give the same
  bits.
- Price the amendment per process (see the ruling).

### 3. major: the shadow run cannot report the branches it does not count, and it does not see worker processes

Evidence (`/tmp/x137/shadow/x137_shadow.py`).
- **Counters.** The plan (section 4) says "the plugin counts the calls per branch, and a branch
  with no call is named in the PR as uncovered". The plugin counts only these branches:
  `HazardState`, `.full`, `.bounded`; `direction` by weighted, trim, multinode and per-unit; one
  total for `covariate_history`; and `rows` versus `rows(None)`. It has no counter for:
  - C versus non-C logits, the new branch in `__post_init__`;
  - cells where `survival == 0`, the only cells where `_per_survivor_into`'s added
    `out[~alive] = 0.0` does anything. This is a mask that vanishes on most data. CLAUDE.md asks
    for a nonzero witness for such a mask, and the fast suite has none that is known to reach it;
  - bounded or `full` states inside `direction`;
  - a `covariate_history` cache hit against a build, and `last > 0` (time-varying covariates)
    against `last == 0`;
  - non-converged or rejecting walks, and the `walk_curve` handoff, which the plugin does not
    wrap at all.

  The plan lists those modules as carrying "non-converged walks" and "full, empty and held cells",
  but nothing would show that the run reached them.
- **Inputs.** The "inputs unchanged" check snapshots the state arrays and `coefficients` only, not
  `inputs.weight`, `inputs.q` or `inputs.inverse`.
- **Workers.** The patches are made with `monkeypatch` in the pytest process. They do not reach
  loky worker processes, so pooled `n_jobs > 1` calls of `StackedRows.rows` are neither checked
  nor counted. The A/B covers that case, but the PR must not count it as shadowed.

Remediation.
- Add the counters listed above.
- Snapshot the `HazardInputs` arrays.
- In the PR, report every enumerated branch with its count and name the zero-count ones.
- Add a fast-suite witness where `survival` reaches 0 inside `direction`, for example a `full`
  cell at the last node, and check it against `_old_direction`. Pair it with a mutation control:
  dropping `out[~alive] = 0.0` must fail it.
- State that worker-process calls are covered by the A/B only.

### 4. minor: the pooled memory bound does not catch the review-1 major 2 regression on iterated mean

Evidence. `/tmp/x137/review2/mut.py` on 283e5d45 gives the excess in stacks, against a bound of
1.2:

| path | iterated mean, 1 fold | iterated mean, 3 folds | hazard, 1 fold | hazard, 3 folds |
| --- | --- | --- | --- | --- |
| shipped | 0.107 | 0.005 | 0.494 | 0.224 |
| `rows(None)` reverted to `column_stack` + `vstack` | 1.182 | 0.006 | 1.404 | 0.223 |

On iterated mean with one fold, the reverted path holds two whole stacks again and still passes,
by 0.018 stacks. Only the hazard cell catches it. The bound is a difference of peaks, and on the
cross-fitted iterated-mean cell the gathered training block does not show at all (0.005).

Remediation.
- Use per-(model, folds) bounds near the measured values, for example the measured value plus
  0.3 stacks.
- Add the `rows(None)`-through-`vstack` mutation as a second control, which must breach.

### 5. minor: the branch fails mypy on the typing section 3 describes

Evidence. `mypy` on `pooled_hazards.py`, `_nuisance.py`, `hazard.py` and `data.py` at 283e5d45
gives 5 errors:

- `pooled_hazards.py:234`: `np.empty(..., order=order)` with `order: str`;
- `pooled_hazards.py:339`, `344` and `hazard.py:1739`, `1744`: a `StackedRows` is passed where
  `cross_fit_predictions` expects `FloatArray` or `Mapping[str, FloatArray | RowDesign]`.

`Design` is still `"FloatArray | RowDesign"`, and `fit_on_rows(design: FloatArray)` is unchanged.

Remediation.
- Do what section 3 says: `Design` gains `StackedRows`, `fit_on_rows` and
  `cross_fit_predictions` take `Design`, and `order` is typed `Literal["C", "F"]`.
- Run mypy before the implementation review.

### 6. minor: the rollback relies on per-part commits the branch does not have

Evidence. Section 5 says "Each of A, B and C is its own commit". The branch has a91f87c4
("prototype: one-copy cached histories, lazy pooled stacks, in-place hazard state"), 20a3a8e2 and
283e5d45, and each of them mixes the parts. PRs land as merge commits (`pull-requests.md:102`), so
the branch's commits are what a revert would act on.

Remediation. Before the PR, rebase into one commit per part (A, B, C, then witnesses), or drop
the claim and describe rollback as a reverting patch per part.

### 7. minor: residual (a) is attributed by inference, and its wording contradicts part 2

Evidence.
- Section 5 calls (a) and (b) residuals "which no analysis-preserving change in this row can
  remove". Yet part 2 is to find records it "can keep once where several fits hold equal arrays".
  That is an analysis-preserving change, deferred to part 2, not impossible.
- The p = 20 attribution comes from the p = 100 tracemalloc split ("about 6 designs ... flat in
  p"). Nobody has measured it at p = 20 on A to C.
- Residual (a) names only iterated-mean records. F5's worst p = 20 cell is hazard (70.3 designs),
  whose flat part is the walk's `(n, T, L, J)` states and temporaries; C reduces them but does not
  remove them.

Remediation.
- Run `peak3.py` at 30k x 20 on both models at the branch head.
- Name the measured components of (a) for each model.
- Reword (a) as "deferred to part 2" rather than "cannot be removed".

### 8. nit

- The time pilot, two before-and-after pairs, gives a poor spread estimate for "twice the pilot's
  spread". Three pairs cost little more.
- Section 0's pooled hazard baseline row still reads "(running)". Fill it in before the after
  runs, since alternation needs the before cells.
- The fast-suite `HazardState` stride witness uses C logits only. Non-C logits are equal
  (`hs.py`), and the code keeps the shipped expression there, so a non-C case in the witness
  would cost one line.

## Ruling on the amendment (residual (b))

**Granted, with this wording and these conditions.** The wording "the node-wise line plus the
learner's training matrix" is not accepted as written: it is ambiguous, because "node-wise line"
could mean the 8 GB threshold or the node-wise fit's measured peak, and it is open-ended about
copies and concurrency.

Reason to amend.
- The pooled estimator is, by definition, one learner fitted on the stacked person-time rows. The
  matrix it is fitted on is that estimator's input, not library overhead. README section 4 already
  states "Intrinsic cost is otherwise not a finding".
- The same row of section 4 names "the pooled stack" as the design unit of its 8-copy rule. At
  1M x 100 x 20 nodes one stack is 16.2 GB, so the 8 GB extrapolation line as written cannot be
  met by any pooled fit that hands its learner the at-risk rows. That line contradicts the 8-copy
  rule beside it.

Amended text for README section 4, peak-memory row, to be added after "a ladder extrapolation
> 8 GB at n = 1M, p = 100":

> For pooled fits (`hazard_pooling="pooled"`, pooled censoring), the 1M extrapolation is judged
> against 8 GB plus M_train, where M_train is 8 bytes x (w + 1) x the largest number of stacked
> rows that one learner fit is given in one process (the at-risk rows of the largest training
> fold), counted once per process. Any other array of stack size counts against the 8 GB. That
> includes a whole stack built for prediction, a second copy of the training rows, and the stacks
> of other plans. The R0/R1 3 GB line and the 8-copy rule are unchanged. (Amended 2026-12-07 by
> plan review `rows/X137/plan-survival-memory-review-2.md`.)

Conditions.
1. M_train in the evidence comes from the pooled n ladder (10k to 100k), measured as rows given to
   the learner, not from the plan's 9 GB estimate.
2. The single-fold whole-stack prediction is not covered (new finding 2). It stays a breach in
   residual (b) unless the row removes it bit-identically.
3. The row makes the README edit in its plans PR, citing this review. Every audit row that judged
   a pooled fit against the old line is re-marked under the new one in the same PR, or listed as
   unaffected. Search the findings for `pooled`.
4. Residual (b) is closed only by this amendment plus a cross-fitted pooled 1M extrapolation that
   meets it. The R0 3 GB line still applies, including to the `cross_fit=False` R0 cell.

## Ruling on residual (a)

**Kept open, not silently passed, in the plan's text.** Section 5 refuses to report F5 fixed on
R0 alone, marks every ladder cell met or breached, and names (a) in F5's disposition. It is not
yet kept open where it counts: the tracker's done condition for F5 is "X137 fix merged", and
part 2 is not registered anywhere (new finding 1). The residual's composition also needs a p = 20
measurement on both models (new finding 7). With findings 1 and 7 remedied, (a) is properly open.

## Remediation (rev 3, 2026-12-07)

| finding | done |
| --- | --- |
| 1 major: residuals open in the plan only | TRACKER 9d's done condition now names residuals (a), (b), (c) and closes F5 only when part 2 settles (a) and (c) and the cross-fitted pooled 1M cell meets the amended line. Part 2 is in `scope.md` ("Parts") and TRACKER row 118's later parts. `progress.md` is at rev 3 and 59a2bb0d. |
| 2 major: single-fold whole stack and concurrent jobs | Section 5 adds `cross_fit=False` pooled cells at 10k and 30k and records M_train for every pooled cell. Section 1 A states the single-fold holding (training rows, then one whole stack per prediction design). The whole prediction stack is residual (c), outside the amendment, and stays a breach; row-blocked prediction moves to part 2, shipped only on a bit-identical A/B. M_train is priced per process in the amendment and residual (b). |
| 3 major: shadow counters, inputs, workers | The plugin (`/tmp/x137/shadow/x137_shadow.py`) now counts C and non-C logits, dead cells, `direction` on `full` and bounded states, history cache hits and `last > 0`, walk outcomes and handoffs, and both `rows` paths; it snapshots the `HazardInputs` arrays. Section 4 lists them; the PR reports each count and names the zero ones, and says worker calls are covered by the A/B only. Fast-suite dead-cell witness added against `_old_direction`; removing `out[~alive] = 0.0` fails it (59a2bb0d); non-C logits witness in 3b9fc051. |
| 4 minor: pooled bound | Per-(model, folds) bounds 0.5, 0.4, 0.8, 0.6 stacks; the `rows(None)`-through-`vstack` revert is a second control (1.18 and 1.40 on one fold breach). |
| 5 minor: mypy | `RowSource` protocol and `Design` cover `StackedRows`; `fit_on_rows` and `cross_fit_predictions` take `Design`; `order` is `Literal["C", "F"]`. mypy clean on the four modules. |
| 6 minor: rollback | Section 5 describes rollback as a reverting patch per part, by file. |
| 7 minor: residual (a) | Reworded as deferred to part 2. `peak3.py` at 30k x 20 and 30k x 100 on both models at 3b9fc051: the flat n x T set is the whole node-wise peak (48.6 and 10.1 designs on iterated mean, 56.4 and 11.7 on hazard), so it also keeps the node-wise R0 cells over 8 designs. Its components per model are in section 5. |
| 8 nit | Time pilot is three pairs; section 0's pooled hazard row is filled (9.82 GB, 121.5 designs); the `HazardState` stride witness runs non-C logits. |
| Ruling on the amendment | README section 4 amended in this plans PR. Only X168-F5 and F6 judged pooled fits; both are re-marked in the evidence file. X172-F2's "pooled" is unrelated. |
