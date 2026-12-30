# X382: independent review of the finished change

**Verdict: approve.** 0 blockers, 0 majors, 4 minors. No rule, number, status or label needs a change. Two minors are fixed in
cleverly-tmle `ef26b490` (branch `claude/project-thread-rqstxs`, on top of `78b12e52`), which touches tests and one study module only.
That commit needs a read by somebody else before the merge. The pull request waits for X353.

Read: `78b12e52` against its base `efd57bf0`, [plan rev 2](plan.md), [the build report](build-report.md).

## The two amendments

Both are right. A1 reaches `SequentialIPW`, `SequentialGComputation`, `IPSI` and the Riesz fit. A2 removed the flag, the stored field
and the compatibility work. All 17 calls outside `msm.py` read the rows of positive weight, `frequency.py` through its counts, and `msm.py` keeps all rows.
I found no other caller in `src/`.

## Own check

[Six new laws](evidence-review/build/laws.py) that the builder did not use: two treatments with a covariate between them, uneven weights, 15% of rows at weight 0, no weighted event
at visit 2 under one regimen. 18 configurations: `LTMLE` and `SDR` at both horizons, with a rule, a random forest and four folds, stopping rule, bounded step,
both IPW forms, g-computation, `IPSI`, working models; with and without clusters ([output](evidence-review/build/compare.txt)).

| comparison | result |
| --- | --- |
| rows of weight 0 against deletion, one fold: status, label, interval shown, node term | equal in every fit, 12 of 12 per configuration. The base differs in every one |
| standard error against deletion | within .3%, or 1.2% with a forest |
| positive weights; no weights; weight 0 but outcomes that vary among weighted rows | identical to the base, curves too |
| working models with rows of weight 0, one and four folds | identical to the base |

## Tests

The 43 new cases and 11 neighbouring files pass (658). Six of seven faults that I planted fail a test. The seventh is minor 2. The static tier passes
except two tests that need study data a lean checkout leaves out. Ruff, mypy and the strict docs build pass.

## Minors

1. **A caller was missed, fixed.** `strata_fluctuation` in `tests/studies/deep_ltmle_stack_screen.py` replaces `_fluctuate_node` and did not take the new argument,
   so every fit under it raised `TypeError`. The only test that runs it needs Torch, which neither the builder's machine nor this one has, but CI does. It now
   passes the weights on. A new test without Torch checks that one bin gives the shipped fit. Study rows are not affected.
2. **One call had no test, fixed.** Reading all rows in `_fold_fluctuations`, the solve of a fold-average target, passed the whole new file. The new test fails on it.
3. **"Subject to rounding" is not true with a bounded step.** The report gives at most 3.8e-13 for the change of a point. With `step_bound=.1` and the best iterate it was up to 5.9e-5: the
   base walk stops before it reaches 0, and the change gives the exact 0. That is the better number and needs no code. State it in the pull request.
4. **Planned fits.** On such a node with a numeric target, as under a declared bound, the preview now counts one learner fewer. True, and worth one line in the pull request.

## Studies

None reruns, as in the [plan review](independent-plan-review.md#studies-none-to-rerun): no registered study outside `replicate_weight_ltmle` has a weight of 0, its refits do not move,
and fits with positive weights are bit-identical.

## Rehearsal of the merge with X353

I merged `76bac3d8` into the change on a scratch tree. Three files conflict.

- `sequential.py`, `boundary_cells`: keep X353's version, with `rows = step.trained_on & (fit.obs_weights > 0.0)`, `constant_target(target, rows)` and `BoundaryCell(step.time, rows, value)`.
  X353's `_iterated_mass` already gives rows of weight 0 no mass.
- `inference.md` and `scope-and-refusals.md`: keep X353's words on the variance and this row's words on positive weight.

On that tree 12 laws agree with deletion on every status, label and node term, with and without clusters. The limits of the interval differ by at most .0004, or .0041 with a forest. The unit tests were not run there:
`_loading` in the new test file computes the bound of today's main, so check it first after the real merge.

## Left to do

1. Read of `ef26b490` by somebody other than its author.
2. After X353 merges: take main in, resolve as above, repeat `laws.py` and the new tests.
3. Pull request with label `full-ci`, merge, close. X385 is built after it.
