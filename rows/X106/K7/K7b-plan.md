# X106 part K7b plan: planned-fit count for variable importance

Rev 2, 2026-11-18. Rev 2 adopts every finding of design review 1 as written (below); the
review says no second round is needed in that case. Rev 1, 2026-11-18. Trigger: part I merged (cleverly-tmle #697, main `bbd0d2bf`). K7 comparison
plan section "Component K7b" defers the shape to this short plan and its own design review.
Owner: cloud thread "Profile AdaptiveIPTW, importance and Cox at scale". Mode: I (a new read-only
preview; no estimator output changes).

## Part I's API on main

- `TMLE._planned_fits(data, **fit arguments)` prepares the data, runs the fit's preflights, draws
  the outer folds from the estimator's seeds and counts every nuisance fit; `_plan_prepared(prepared)`
  is the same on prepared data, with `engine._defers_learned_tuners = True` on a copy.
- `PlanBuilder.absorb(plan, scope)` adds another preview's rows under a new scope; `build(folds)`
  returns a `PlannedFits` (rows, candidate totals, multipliers, notes, `unpreviewed`, `exact`).
- Witness: `tests/unit/_planned_fits_support.py` (`witness`, `check`): counting learners and a
  class-wide `fit` patch; the preview must fit nothing and every exact row must equal the realized
  count, upper rows bracket it.
- `refit_plan(result)` prices a refit of a fitted result; it needs a fit, so it is not the unit here.

## Shape

`cleverly.variable_importance_plan(data, *, outcome, candidates, covariates, estimand="ate",
adjust_for_other_candidates=True, estimator=None, delta=None, weights=None, weights_type=...,
weights_estimated=False, id=None) -> PlannedFits`, the same arguments as `variable_importance`
without `keep_fits`.

- It runs `variable_importance`'s entry checks and per-candidate pre-pass (fold policy, declaration
  and derivative-array refusals; empty adjustment set; candidate missing values; prepared data;
  outcome-scale refusal; inference status) through one shared private helper, so the preview and
  the run refuse identically and in the same order.
- For each candidate it copies the template as the run does (`estimands = estimand`,
  `conditional_form = "arm_mean"`, `_defers_learned_tuners = True`) and calls `_plan_prepared` on
  that candidate's prepared data. Each candidate's plan is absorbed under the scope
  `"<candidate>: <scope>"`; the record adds the multiplier `("candidates", C)` and keeps the
  candidates' notes and `unpreviewed` names once.
- Fold state: the least determined of the candidates' states (`"realized"` only when every
  candidate's is).
- A free function beside `variable_importance`, not a `planned_fits=` keyword: the run returns a
  `VariableImportanceResult`, and one return type per function keeps both simple. It is exported
  from `cleverly`, listed on the API pages beside `variable_importance`, and named in the
  technical-reference paragraph on `keep_fits`.

## Witnesses (fast suite)

- Counting witness (part I's `witness` and `check`): plain TMLE template, cross-fit TMLE, a
  Super Learner outcome, DR-TMLE template, clustered with weights, `adjust_for_other_candidates`
  both ways, a three-level candidate; under both `keep_fits` settings the realized counts of
  `variable_importance` match the preview row by row (scoped by candidate) and in total.
- The preview fits nothing (class-wide guard), and every pre-pass refusal raises the same type and
  message from the preview as from the run, with no learner fitted (the K7 refusal table reused).
- Deliberate mutations: a preview that counts one candidate (drops the multiplier), and one that
  skips `conditional_form = "arm_mean"` on a fixture where that changes the count if any exists;
  otherwise the first alone. A plan whose scopes collide across candidates must fail the
  per-candidate row comparison.
- Summary and repr through the existing `PlannedFits` printing; a summary-contract fixture if the
  coverage test requires one.

## Cost

No timing claim. The preview prepares each candidate's data once (as the run's pre-pass does) and
fits nothing; a test asserts no learner `fit` runs. No study moves.

## Rollback

One new function and one shared helper; removing the function restores K7a.

## Design review 1

2026-11-18, read-only, against origin/main (part I) and the K7a worktree (`/tmp/claude-0/wtk/k7`,
PR #706). Verdict: **REVISE**. The shape is right, but the plan relies on two behaviours part I
does not have (findings 1 and 2). Fix them in the plan, then implement. No second review is needed
if the fixes are taken as written.

1. **High: `absorb` drops the sub-plan's multipliers.** `PlanBuilder.absorb` copies rows, notes,
   `unpreviewed` and searches, but not `multipliers`. The precedent is `EPEstimator._planned_fits`,
   which copies them with `for name, value in outer.multipliers: builder.multiply(...)`.
   `multiply` also keeps the *first* value under a name, so a call that mixes a binary candidate
   with a three-level one would report `("arms", 2)` for both. Fix: copy each name whose value is
   equal across candidates. For a name whose value differs (arms, strata, repeats under a split
   plan), leave it out and add one note naming the candidates and their values. Witness: binary
   and three-level candidates in **one** call, asserting the multipliers and the note.
2. **Medium: call `_planned_fits(candidate_data)`, not `_plan_prepared`.** The run calls
   `fitted_estimator.fit(kept_data)`, and `fit` calls `_prepare_for_fit` first, which adds the dose
   declarations, before the single or intermediate branch. `_planned_fits` mirrors `fit`. It also
   sets `_defers_learned_tuners` on its own copy, and it is the method a subclass overrides
   (EP, longitudinal, survival). EP's compound preview calls `engine._planned_fits(data)` on
   prepared data. Also correct the wording: the run does not set `_defers_learned_tuners`. Only
   the preview does.
3. **Low: scope convention.** EP suffixes the context, as in `f"{scope}, EP size step's inner TMLE,
   per outer fold"`. Use `f"{scope}, candidate {name!r}"` (or a similar suffix) so that grouping by
   role reads the same everywhere. `("candidates", C)` is fine as an informational multiplier.
4. **Low: fold state.** `_plan_fold_state` reads only the template's `random_state`, `split_plan`
   and frozen seeds, so every candidate has the same state. Take the first candidate's
   `plan.folds` and assert the rest equal it, rather than coding a "least determined" rule that
   cannot fire.
5. **Low: naming and shape.** Part I's public previews are `planned_fits` methods beside
   `estimate`. `variable_importance` has no study route, so a free function is the right shape.
   The name could carry part I's vocabulary (`variable_importance_planned_fits`), but
   `variable_importance_plan` is acceptable if the docstring's See Also links `PlannedFits` and
   `IdentifiedEffect.planned_fits`. Part I's parity tests force nothing here.
   `preview_entries` derives the entries from engine classes, study `fit_`/`plan_` imports and
   `IdentifiedEffect.estimate`. A module function in `variable_importance.py` is none of these,
   and `test_variable_importance.py` does not use `assert_refused_before_any_call`. Add
   `variable_importance` to the replay set only if the refusal table moves onto that helper. If
   it does, the run's `TMLE.fit` call would reach the patched entry, which is a useful check.
6. **Medium: witnesses.**
   (a) Add a template whose tuner is learner-backed, so that `unpreviewed` is non-empty and is
   merged once. State what the run does: it raises the deferred check inside candidate k, after
   fitting candidates 1 to k-1.
   (b) The `conditional_form` and `estimands` mutations may be vacuous, because neither may change
   a count. Exact-law blindness applies (CLAUDE.md). Keep the dropped-multiplier and colliding-scope
   mutations. Add a "multipliers not copied" mutation, which fails finding 1's witness. Add a
   "`_plan_prepared` instead of `_planned_fits`" mutation only if a fixture separates the two
   (dose declarations). Otherwise record that it is unwitnessed and why.
   (c) The refusal-parity loop must cover the inference-status refusal with a CTMLE template.
   That is where `estimands = estimand` matters.
7. **Low: shared helper and sequencing.** Branch after #706 merges. The helper refactors K7a's
   pre-pass, so the K7a fast witnesses (the `keep_fits` equality fixtures) are the gate that shows
   it is result-neutral. The helper should yield one candidate at a time, so that the preview,
   like `keep_fits=False`, holds one candidate's prepared data at a time.
8. **Low: docs.** Add the function to `docs/api/results-assessment.md` beside
   `variable_importance`. Add the preview to the `variable_importance` row of
   `docs/architecture-invariants.md` (line 287, which states the refusal order the preview must
   share). Add one sentence and a link in the `planned_fits` section of
   `docs/user-guide/methods-learners.md`, which is data-scientist prose: plain words, lead with
   the answer. Add the technical-reference `keep_fits` paragraph as planned. Run
   `python -m tests.prose` with ledger judgments, and `nox -s docs`. The docstring is numpydoc,
   with an example that passes explicit cheap learners and runs in the fast tier.

## Rev 2 (adopts review 1)

1. Multipliers: each candidate plan's multipliers are copied when equal across candidates; a name
   whose value differs is left out with one note naming each candidate's value. Witness: a binary
   and a three-level candidate in one call; mutation: multipliers not copied.
2. Each candidate is priced with `copy(template)` (estimands, `conditional_form="arm_mean"`) and
   `engine._planned_fits(candidate_data)`, which mirrors `fit` and sets `_defers_learned_tuners` on
   its own copy. The `_plan_prepared` mutation is added only if a fixture separates the two;
   otherwise it is recorded as unwitnessed.
3. Scopes are suffixed: `f"{scope}, candidate {name!r}"`.
4. Fold state: the first candidate's `plan.folds`, asserted equal for the rest.
5. Name `variable_importance_plan`, with See Also links to `PlannedFits` and
   `IdentifiedEffect.planned_fits`.
6. Witnesses add a learner-backed tuner template (non-empty `unpreviewed`, merged once; the run
   raises the deferred check inside the failing candidate after fitting the earlier ones) and a
   CTMLE inference-status refusal case. The `conditional_form` and `estimands` mutations are
   dropped as possibly vacuous; the dropped-multiplier, colliding-scope and multipliers-not-copied
   mutations stay.
7. Branch after #706 merges; the shared pre-pass helper yields one candidate at a time, and K7a's
   `keep_fits` witnesses gate the refactor.
8. Docs: `docs/api/results-assessment.md` and the object index, the `variable_importance` row of
   `docs/architecture-invariants.md`, one sentence and a link in the `planned_fits` section of
   `docs/user-guide/methods-learners.md`, the technical-reference `keep_fits` paragraph; prose
   ledger and `nox -s docs`; a fast-tier numpydoc example with cheap learners.
