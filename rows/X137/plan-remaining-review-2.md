# Review 2 of `plan-remaining.md` (rev 2)

2026-12-24. Plan at plans commit d5264b69, code at cleverly-tmle eccc61e2. Stage: plan review, repeat.
Scope: the remediation of review 1 and the sections it changed.

**Verdict: NOT READY.** 0 blockers, 4 majors, 4 minors, 1 nit. The algorithms, the part B formulas
and the section 1 figures hold. The majors are the study list and class, and the gates of part D.
Each is a text fix; none needs a new design.

Runs: `OMP_NUM_THREADS=1`, `/home/user/cleverly-tmle/.venv/bin/python`, at most two processes.
"Prototype" is `remaining/glmpatch.py` installed over the library. The review scripts were scratch
and are deleted.

## Majors

**R1. Eleven registered studies on the changed path are not named, and the repeated grep does not find
them (M5 is not fixed).** The grep lists module files that contain `GLM(`. It returns
shared laws such as `_design_width_law.py` and `snmm_cell_floor.py`, which are not registered
studies, and misses studies that import a fit from another module. I counted `GLM.fit` calls and
closed-form-eligible `_score_block` calls (no trim weight, no active node bounds, J <= 2) in one
replicate of each study (`draw_and_fit(replicates=1, n=STUDY.n, n_jobs=1)`). Not named, and on the path:

| study | calls in one replicate |
| --- | --- |
| `structural_nested_mean_repeated` | 626 `GLM.fit` |
| `blip_projection_ladder` | 2,420 |
| `snmm_near_floor` | 120 |
| `replicate_weight_ltmle` | 6 |
| `few_cluster_floor_stacked` | 5 |
| `in_sample_design_width`, `in_sample_design_width_events` | 1 each |
| `point_survival_curve`, `point_survival_curve_crossfit` | 171 and 173 walk calls |
| `survival_dr_tmle` | 152 walk calls |
| `eliminated_competing_events` | 24 walk calls |

All eleven have a `manifest.json` under `tests/canonical`. The 20 named ones have one too. Of those,
`hazard_multinode` makes no eligible call (it runs `_path_score_block`), so it can only be a control;
`survival_ctmle` is on both paths. Fix: name the eleven, and replace the grep by this call count
over the registry, property modules included.

**R2. "Unaffected" is the wrong class for a study that agrees within rounding.**
`docs/development/testing-strategy.md` ("Choose affected studies") defines it: documentation,
formatting, comments, type annotations, "presentation that preserves fitted arrays", or validation
that exits early. *Stands* is "the change can move the study's numbers, but neither reason holds", and
takes a row in `tests/canonical/recorded-before.md` and a **Recorded before** note.
`method-benchmarking.md` says the same. Part A and part E change fitted arrays in the last digits, and
ten replicates do not show that "no printed figure can move". Parts 2b and 2c needed no rows because
they were bitwise. Fix: class a study with bitwise-equal replicates as unaffected only if the path is
also shown not to be reached; class the others as *stands*, with the paired agreement as the
judgement, and add the rows, notes and method-evidence pages to section 6. If the owner prefers no
rows for rounding, that is a change to the rule, made in the docs first.

**R3. D1's gate cannot fail.** The lower bound (1.0 on "the cells each guard was fitted on") holds by
construction: both linear programs constrain every fitted reading. The upper bound is "the factor
the refusal states", which the same step sets, and the plan allows "the wider factor". Leaving every
constant as it is and stating a factor of 6 would pass. This is not idle: with the prototype the
structural guard already reads 3.27 against its stated 2.0 (table). Fix: set a number now, for example
at most 3.5 for each guard, and check on held-out cells. The `glm/` records have two
cells still sealed as `final` (`allowance-h.jsonl`); the structural and blip grids need some.

The keep-the-larger rule is right, but nothing in D1 measures the case it is for: every structural
and blip cell uses `GLM`. One reading suggests the risk is small. `StructuralNestedMean`,
60,000 x 100, 3 nodes, 5 folds, traced, from `structural_cases.py`:

| learners | peak | predicted / peak |
| --- | --- | --- |
| `GLM`, prototype | 121.4 MB, 2.48 designs | 3.27 |
| scikit-learn logistic and linear | 114.0 MB, 2.33 designs | 3.49 |

Add one scikit-learn cell to each of the two grids, with the lower bound applied to it.

**R4. D2's odd and even split leaves terms unfitted, and two counts are never varied.**
- In the order the plan lists the factors, regimens vary fastest with two values. The odd
  cells then all have 2 regimens and the even ones all have 6, so the regimen constant is not
  identified in the fit half.
- Each one-at-a-time change has one cell. In the listed order, two causes, a policy node, 200 clusters
  and one-worker bootstrap fall in the check half, so their terms have no fit cell.
- The counts include `n_draws` and the multiplier draws, but no cell varies them, and
  `n_derivative_draws` of `ParametricGFormula` is not counted. The simulation and band phases
  would rest on one setting.
- With `n_jobs=4` the peak is over several processes. The plan does not say that the resident peak
  is summed over the workers (`structural_run.py --tree` does this).

Fix: declare the split by cell, with every term varied in the fit half. Give each one-at-a-time
change two sizes, one to fit and one to check. Vary `n_draws`, `n_derivative_draws` and the band. Use the
summed resident set for parallel cells.

## Minors

- **r1. The condition-number rule is loose in one place and strict in another.** It hides no defect
  beyond ten times the baseline's own noise, and decisions stay exact. But the baseline fails
  the 1e-9 gate against itself well below 1e6, because the curve solves normal equations. Binomial fit,
  n = 4,000, two near-collinear columns, prediction rows moved by one unit along the weak direction,
  largest change of the curve over its standard deviation in five row permutations: 3.0e-11 at
  condition 2e2, 1.2e-9 at 1.9e3, 4.6e-7 at 1.9e4, 2.7e-5 at 2e5. The error is a false stop, not a false
  pass. Above 1e6 the bound can be tighter than 1e-9, since a permutation can change nothing. Use
  `max(1e-9, 10 x the largest of several permutations)`, on every fixture with condition above 1e3.
- **r2. Part E's 50-digit exemption needs its quantity.** State that it applies to the mean scale of a
  cause and horizon, not to single rows, where a tie in the last digit could go either way. State
  also what a step count that differs for this reason does. As written, "equal step counts" holds
  there too and stops the part, which is the safe reading.
- **r3. D2 at the smallest cells.** At 5,000 x 20 the resident peak is a few MB, so allocator noise can
  break the 1.0 to 3.5 band. The structural fit applies its upper bound only above `SETTING` bytes.
  Do the same, with the floor fixed now.
- **r4. The two guard families outside D1 need one line.** `SurvivalCTMLE`'s selection guard
  (`_memory_guard.SELECTION`) was also fitted with a `GLM` outcome learner. It does not need a refit: at
  2,000 units, 7 covariates and 5 nodes the traced peak is 11.10 MB now and 11.11 MB with the prototype,
  predicted / peak 1.40 in both. Record that, with a second reading at a width of 20. The base
  constants of `LTMLE` and `SDR` say "a GLM outcome" too (`_memory_guard.py:31`); say which learner their
  records used, and check one cell if it was `cleverly.learners.GLM`.

## Nit

- **n1.** The block formula is right for `interactions=2` (P = 12,091: block and information both 1.17 GB).
  "Never larger than the `P x P` information" is false below P = 2,896: at P = 2,048 the block is
  67 MB and the information 34 MB. Say "at most 64 MiB, or the size of the information if that is larger".

## Remediation of review 1

| finding | state | check |
| --- | --- | --- |
| M1 | fixed in scope, gate open | the three guards named are the ones that move; R3, r4 |
| M2 | fixed | derived, and run on K = 2, 3, 4 with weights and zero-weight rows: slope within 5e-17 and curve within 1.9e-15 of the shipped rows; dropping one residual column moves the curve by 0.45 to 1.14 |
| M3 | fixed | by reading, not run: the five controls each act on a term that is not zero, given the listed nodes; the stated reason for the two dropped ones is right |
| M4 | fixed | the loop stays as its own function, the golden file still pins the rest of the walk, and the both-ways test covers the shipped form on every CPU |
| M5 | not fixed | R1 |
| M6 | fixed | the rule reads the baseline alone; r1 |
| M7 | partly fixed | phases, learners, resident band and the 300k cells are stated; R4, r3 |
| M8 | fixed | re-run of `other.py`: `drift 8000 200 4` 3.39 designs, `msm 20000 200 3` 4.41; the `SDR`, `IPSI`, learned-regimen and hazard figures match their evidence files; the residuals are stated as residuals |
| m1 | fixed | r2 |
| m2 | fixed | section 3 states that the walk rows time part E's formula; timings not repeated |
| m3 | fixed | `glm.py:222` and `:586` give the row counts stated; active columns is what `lstsq` sees |
| m4 | fixed | n1 |
| m5 | fixed | every place listed |
| m6 | partly fixed | the 10k and 30k rules and the agreement gate are clear; the class is wrong, R2 |

## Other checks

- **Part B, g-formula chain.** `chain = X'(w s)/n`, `v = solve(I, chain)`, curve `w_fit r (X v)`, next chain
  `X_later'(w_fit f s_later (X v))/n` is the shipped `link.T @ projection` written without `(n, P)`
  arrays (`baselines.py:278-302`). The policy sum and the constant-target stop match. No finding.
- **Acceptance.** `gcomp` and `ipw` at 300k x 100: one design is 0.98 GB, so 4 designs at the
  largest allowed ratio of 3.5 is 13.8 GB, under 15 GB. The rule is reachable and consistent. No finding on
  the A, B, C and E lines.
- **Closing residuals.** No finding.

## Remediation (plan rev 3)

| finding | answer | where |
| --- | --- | --- |
| R1 | adopted: the eleven are named, a call count over the registry replaces the grep, `hazard_multinode` is a control | 6 |
| R2 | adopted: a study on the path *stands*, with its ledger row and note | 6 |
| R3 | adopted: band 1.0 to 3.5 fixed now, held-out cells, a scikit-learn cell in each grid | 2.D1, 4 |
| R4 | adopted: the split is declared by cell, each term has a fit and a check cell, the draw counts and the band vary, the peak is summed over workers | 2.D2 |
| r1 | adopted as proposed | 4 |
| r2 | adopted: the quantity is the mean scale; a differing step count stops the part | 4 |
| r3 | adopted: the upper limit applies above a 64 MB peak | 4 |
| r4 | adopted: the reading is recorded and the other cells are to be read on both commits | 2.D1 |
| n1 | adopted | 2.A.2 |
