# X141 byte guard: implementation review from X154

Reviewed: cleverly-tmle branch `claude/project-thread-dy0om6` at `ed2674ed` (base `bcf54f01`), the
guard pieces only (`selection_budget`, `check_selection_budget`, `_dictionary_bytes`,
`_lasso_bytes`, `lars_columns`, the units check in `_fit_kept`, the `max_memory_bytes`
plumbing, `PlannedFits.peak_bytes`, `check_memory_budget(alternative=)`) and
`tests/unit/test_atmle_streamed.py` section 10. The solver rewrite is the other review's.

## What I ran

| check | result |
| --- | --- |
| X154-F1 repro cell (harness law, 10,000 x 100, L0, default method), on the branch | refused after 19 s at 0.47 GB peak, **0 learner fits**, `MethodConfigurationError` (invalid_declaration): "63,541 effect and 127,082 bias dictionary columns ... would need about 616,131.3 MiB ... Pass working_basis=WorkingBasis(interactions=False), which has 1,412 bias columns and needs about 202 MiB" ([record](../X154/results/atmle-n10k-p100-L0.x141-ed2674ed.record.json)). At `bcf54f01` the same cell was stopped at 13 GB. The widths match X154's p02 count exactly. |
| the refusal's alternative, same cell with `WorkingBasis(interactions=False)` | completes: 75 learner fits (planned 75), peak 0.54 GB, **wall 976 s, learner time 0.33 s** ([spec](../X154/results/atmle-n10k-p100-L0-additive.spec.json), [record](../X154/results/atmle-n10k-p100-L0-additive.record.json)); one BLAS thread, otherwise idle 4-core machine |
| section 10 tests (`-k "budget or units or peak or planned or width"`) | 5 passed |

## Findings

1. **Required: the refusal names a class users cannot import.** `WorkingBasis` is not exported
   from `cleverly` or `cleverly.estimators`; the technical reference names it but gives no
   import path, and it has no API page. A user who reads "Pass
   working_basis=WorkingBasis(interactions=False)" has to find
   `cleverly.estimators._working_basis` by themselves. X154-F1's disposition asked for it to
   be exported or described. Export it (with its API page and docstring example) or have the
   refusal give the import. Exporting is the better fix, since the default dictionary is the
   documented estimand's projection.
2. Minor: the sizes print as "616,131.3 MiB". `atmle._size` already prints GiB above 1 GiB;
   `check_memory_budget` could use the same rule (it is shared, so check its other callers'
   tests).
3. Minor: `check_selection_budget` fits the additive basis on every selection's rows on
   every default fit, even when the budget passes, only to word a refusal that is not
   raised. It is cheap for `WorkingBasis` (knot quantiles), but it can be computed only
   when the check fails.
4. Information for F2, not the guard: the guard's own alternative takes 976 s of library
   overhead against 0.33 s of learner time at 10,000 x 100 (1,412 bias columns). That is
   above section 4's major line (max(2 min, 0.5 x learner)) though under the blocker line
   (max(30 min, 5 x learner)) at this size. At 100k rows it is likely past 30 min unless
   the path cost is flat in n after the TSQR screen. Worth a 100k x 100 L0 cell with the
   additive basis as F2's acceptance check, since that is the configuration users will be
   sent to.
5. Accepted as designed: the units check runs after the learners, because the selected
   widths are known only then; `planned_fits`' note says so. A pre-learner bound at the
   pre-screen widths would refuse far too much. The selection check counts the q^2 phases
   only, which is right once the dictionaries are streamed in row blocks.

Verdict: the guard does what X154-F1 asked (counts the encoded width, runs before any
learner, names a cheaper choice, takes `max_memory_bytes`, reported by `planned_fits`).
Fix 1 before merge; 2 and 3 are optional.

## Follow-up (72027013)

X141 fixed all three: `WorkingBasis` is exported as `cleverly.WorkingBasis` with an API entry
and a docstring example, and the refusal names it; sizes print in GiB above 1 GiB; the additive
basis is fitted only when the check refuses. Checked the export and the refusal text on the
branch. Item 4 is now X141's F2 acceptance work (10k and 100k x 100 additive cells).
