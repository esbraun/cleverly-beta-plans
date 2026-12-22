# X200 plan: exposure ranking free of the listing order

Rev 1, 2026-12-22

Code is cited at cleverly-tmle `4b1b2f40`. Finding: EFA-017 (S3), [scope.md](scope.md).

## 0. Sources

None needed. The change makes a computation invariant to an input's order. It adds no estimator and
no statistical claim.

## 1. Scope

**Confirmed on main.** [repro.py](repro.py) `tree` (seeded depth-3 trees with `max_features=1`, the
audit's law, n = 600) compares all six orders of three candidates, keyed by candidate and parameter:

| run | largest absolute move of any numeric column |
| --- | ---: |
| mutual adjustment, max-T | 1.035 |
| mutual adjustment, BH | 1.035 |
| the other candidates named in `covariates=` in a fixed order | 0 |
| `adjust_for_other_candidates=False` | 0 |

**Cause.** `_checked_candidates` appends the other candidates in listing order
(`src/cleverly/exposure_ranking.py:1375-1376`). That tuple becomes the design's column order
(`:1377`, `:1383`), which a learner can read: a tree's feature subsample or tie-break, a gradient
booster, a penalized solver's stopping point.

**Ships.**

1. The other candidates join the adjustment set in canonical order (section 3, change A).
2. Everything after the fits is computed on rows in canonical order (change B), so the correlation,
   the draws and the adjusted p-values are bit-identical and not only equal to rounding.
3. Rows with equal adjusted p-values are ordered by their own p-value, then canonically (change C).
   Today they keep the listing order, so the printed ranking itself depends on it.

**Unchanged.** The order of `covariates=` is the user's and is kept, including a candidate named
there. The adjustment sets, as sets, are the same. `facts.candidates`, `fits`, the plan's rows and
the header facts of the first fit keep the listing order: they report what was run, not a ranking.

**Out of scope.** Invariance to the order of `covariates=`, to renaming a column, or to an
unseeded learner. No refusal is added.

## 2. Theory

For each candidate, the estimand and the adjustment set are unchanged, so the identification, the
influence curve and the remainder are too. Either column order gives a valid fit of the same
nuisance regressions. The fix selects one of them by a rule that does not read the listing order.
No linear-remainder question arises.

The canonical order reads names only, never data, so it adds no data-adaptive choice.

## 3. Code

All in `src/cleverly/exposure_ranking.py`.

- **A.** At `:1375`, extend `chosen` with the other candidates sorted by `_canonical_key`
  (`:1125`, the X160-F1 key: digit runs as numbers, then the label, so distinct names never tie).
  Sort once before the loop. `rank_exposures_plan` runs the same generator (`:1862`), so the plan
  prices the same designs.
- **B.** After the fit loop (`:1651`), sort `raw` by the canonical key of its candidate. The sort is
  stable, so a candidate's parameters keep their fit order. `_canonical_step_down` stays as it is.
- **C.** At `:1679`, the entry order sorts by `(adjusted, own p-value)`, stable on B's order.
- Docstrings: `rank_exposures` (`covariates`, `adjust_for_other_candidates`, `multiplier_seed`,
  Returns), `rank_exposures_plan`, `_canonical_step_down`.

Alternative rejected: sort `candidate_names` itself. It would be shorter, but it would discard the
listing order of the fits, the summary's facts and the assessment rows, which users read.
Alternative rejected: the data frame's column order. Reordering the frame's columns would then
move the estimates.

## 4. Tests

In `tests/unit/test_rank_exposures_max_t.py`, beside the X160-F1 test, on a small frame with two
binary candidates and one three-level candidate, seeded column-sensitive trees, cross-fitted:

1. Every permutation of the candidates gives a `to_frame()` exactly equal to the reference, with
   no sorting by the test: estimates, SEs, intervals, raw and adjusted p-values, `adjustment_set`
   and row order. Under `max_t` and `bh`. The `correlation` matrix is exactly equal.
2. **Mutation control for A.** With `_canonical_key` patched to a constant, the stable sort keeps
   the listing order, and the estimates must move by more than 1e-3. This also shows that the
   learner reads the column order, without which test 1 is blind.
3. Fixed-order control: the other candidates named in `covariates=` keep the user's order in
   `adjustment_set`, and a reversed `covariates=` moves the estimates (the user's order is honoured).
4. `adjust_for_other_candidates=False` is order-invariant, and its `adjustment_set` holds no other
   candidate.
5. `X2` joins before `X10`.
6. Tie order: two rows with equal adjusted p-values sort by their own p-value in every listing
   order. The test asserts that the tie occurs.
7. The X160-F1 regression test stays unchanged and passes.

## 5. Studies: rerun classification

| record | reads the changed path | class | reason |
| --- | --- | --- | --- |
| `variable_importance` (X125) | yes | **unaffected** | It lists `X1` to `X10`, then `Z` (`tests/studies/variable_importance_law.py:44`), which is already the canonical order, so A and B are identities. C reorders tied entries only, and the study reads entries by name (`fit_order`). Checked by a paired replay: base against head on a few replicates of both configurations, bit-equal. |
| `ranking-exposures` tutorial sweep | yes | **stands** | Its practices are not listed in canonical order. Logistic regression's optimum does not depend on the column order, so estimates move by solver tolerance only. Measured on the tutorial's draw before the PR; its re-executed outputs are committed. |

No other registered study calls `rank_exposures`. No study run is needed, so there is no runner brief.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added. The plots read the
entries in order, so tied rows can swap places. Assessment, sensitivity and refutation read each
candidate's stored fit and adjustment set, which hold the same names. All unchanged.

## 7. Docs

- `docs/user-guide/rank-exposures.md`: what the order promise covers (a seeded learner), and the
  order of the added columns and of tied rows.
- `docs/technical-reference/validation-methods.md`, "Exposure ranking": the same, for the
  whole call and not only the draws.
- `docs/examples/ranking-exposures.ipynb`: re-executed outputs, since two rows tie and an
  adjustment set is printed.
- Pages that `python -m tests.docs_impact` lists.

## 8. Order of work

A, B, C with tests; replay; docs; PR. No dependency on another row.

## 9. Open questions

None.
