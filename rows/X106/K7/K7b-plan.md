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

## Implementation review

2026-11-18, independent, read-only, on `/tmp/claude-0/wtk/k7b` (`claude/x106-part-k7b`, `e517a8b9`),
K7b diff = `git diff 002a9afe HEAD` (the main merge excluded). Imports confirmed from the worktree.
Ran: `test_variable_importance_plan.py`, `test_variable_importance_retention.py`,
`test_variable_importance.py` (53 passed), the module doctest, `test_documentation_prose.py` and
`test_documentation_api.py` (311 passed), ruff check/format, mypy on the two files (clean). Not run:
`nox -s docs`. Mutations applied to a scratch copy (`scratchpad/review-k7b/mut`), results below.

Verdict: **MERGE AFTER FIXES** (finding 1 is a real behaviour bug against the plan's central
claim; the rest are small).

What holds: the pre-pass refactor is result-neutral. The checks, their order, the per-candidate
copy (`estimands`, `conditional_form="arm_mean"`) and the status call are moved verbatim; the run
now takes engine copies made during the pre-pass instead of right before each fit, which is
equivalent because a shallow copy of an unmutated template is the same at either time. K7a's
`keep_fits` and refusal witnesses pass unchanged. The preview calls `engine._planned_fits(data)`
(rev 2 item 2), suffixes scopes (item 3), asserts equal fold states (item 4), and merges notes and
`unpreviewed` once through `absorb`. Counting witnesses cover in-sample, cross-fit, Super Learner,
clustered+weighted, both adjustment modes, three-level, DR-TMLE (upper), under both `keep_fits`.
Mutations: dropping the equal-multiplier copy (2 fail), dropping `("candidates", C)` (14 fail),
dropping the scope suffix (14 fail), copying the first value regardless (1 fail) are all caught.

1. **High: the preview's refusal order differs from the run's when a later candidate fails the
   pre-pass and an earlier candidate's fit preflight refuses.** `variable_importance.py:760-773`
   prices candidate k (running `_planned_fits`' `_single_preflight`/`_draw_preflight`) before the
   generator checks candidate k+1; the run drains the whole pre-pass first (`:580-598`), then fits.
   Reproduced: `candidates=["X1","X2"]`, `X2` with one NaN, `adjust_for_other_candidates=False`,
   `estimand="rr"`, gaussian outcome. The run raises `DataError: candidate 'X2' has missing
   values`; the preview raises `CapabilityError: estimand(s) ['rr'] require a binary outcome`.
   This contradicts the docstring (`:681`), `validation-methods.md:3891` and the plan's "refuse
   identically and in the same order". The refusal-parity test misses it because every `REFUSALS`
   case fails on the first candidate. Fix: drain `_checked_candidates` first in the preview,
   keeping `(name, adjustment_set, engine)` and the `prepare` closure, then re-prepare and price
   each candidate in a second loop. That mirrors `keep_fits=False` exactly and still holds one
   candidate's data at a time. Add this case (later-candidate pre-pass refusal plus an
   earlier-candidate preflight refusal) to the parity test. Also say in the docstring that a fit
   preflight refusal on candidate k is raised by the run after it has fitted candidates 1..k-1,
   while the preview raises it without fitting.

2. **Medium: two rev 2 witnesses are neither present nor recorded as unwitnessed.** (a) Item 6(a),
   a learner-backed tuner template with non-empty `unpreviewed`: absent from
   `test_variable_importance_plan.py`. The tuned policies part I uses are continuous-treatment
   shifts, and every candidate is prepared with `treatment_kind="discrete"`, so this template may
   be impossible here. If so, say so in the test module docstring (or add a refusal-parity case if
   the template refuses). (b) Item 2/6(b): the `_plan_prepared` instead of `_planned_fits` mutation
   survives all 24 tests (confirmed). The plan allows that only when recorded. Add one line in
   the test module docstring that no fixture separates them (no dose declarations reach a
   discrete candidate) and so it is unwitnessed. `conditional_form` removal also survives, which
   the plan accepted as possibly vacuous; recording it alongside costs one clause.

3. **Low: `test_multipliers_not_copied_are_caught` (`test_variable_importance_plan.py:258`) does
   not test the mutation it names.** It patches `PlanBuilder.multiply` class-wide, so the inner
   TMLE previews also lose their multipliers and the assertion would pass even if
   `variable_importance_plan` copied them correctly. The real mutation (delete the copy line) is
   caught by the first assertion of this test and by the three-level test, so coverage exists.
   Fix: patch only the copy, for example by making the per-candidate plans carry multipliers and
   patching `variable_importance_plan`'s merge (or simply delete this mutation test and note that
   the first assertion plus the three-level test witness it).

4. **Low: the refusal-parity test does not check which refusal is reached**
   (`test_variable_importance_plan.py:294` discards the phrase). If both calls reached the same
   wrong refusal it would pass. Fix: `pytest.raises(kind, match=re.escape(phrase))` as the K7a test
   does.

5. **Low: the multiplier name `"candidates"` collides with Super Learner candidates in the
   summary.** With an ensemble template the full summary prints "Fits by candidate" (library
   learners), "super learner (2 candidates)" and then "candidates: 2" under "Where the counts come
   from". The VI rows are separate rows, not multiplied, so "candidates: 2" also reads as a factor
   the counts multiply by. Fix: name it `"candidate exposures"`. The note at `:795-797` ("each
   candidate's rows include its own") reads better as "each candidate's rows already count its
   own value".

6. **Low (nit): `_Candidate.prepare` is the same closure on every candidate**
   (`variable_importance.py:384`, read back from the last one at `:597`). Yielding it per candidate
   is harmless but odd; with finding 1's fix the preview needs it too, so consider returning the
   closure once (e.g. the generator's first yield, or a small factory) rather than storing it per
   candidate. Optional.

7. **Low: docs.** `methods-learners.md:341` "called with the same arguments" is untrue for
   `keep_fits` (a `TypeError`); say "with the same arguments, except `keep_fits`". After finding 1,
   the docstring and `validation-methods.md` "same order" claims become true; no other doc change
   needed. The architecture-invariants row is accurate. The prose ledger and API doc tests pass.

### Implementer's response (claude/x106-part-k7b 689f815c)

1. Fixed. The preview drains every entry check and per-candidate pre-pass first, then
   re-prepares and prices one candidate at a time, as `keep_fits=False` does. The parity test
   gains the reported case (X2 NaN, `rr` on a gaussian outcome, adjust False) and expects the
   run's `DataError` for candidate 'X2'. The docstring says a fit preflight refusal on candidate k
   comes from the run after it fitted candidates 1 to k-1, and from the preview without fitting.
2. Recorded in the test module docstring. (a) A learner-backed tuner cannot reach
   `variable_importance`: every candidate is a discrete treatment with the arm-mean form, and
   part I's tuned policies are continuous shifts. (b) The `_plan_prepared` mutation and the
   `conditional_form` removal are unwitnessed, because no fixture sends a dose declaration or a
   form-dependent fit to a discrete candidate.
3. Fixed. The mutation now patches only the preview's copy step (a `CandidatesOnly` builder
   subclass patched into the planned-fits module), so the inner TMLE previews keep their
   multipliers.
4. Fixed. Each refusal case matches its phrase on both calls.
5. Fixed. The multiplier is "candidate exposures", and the note reads "each candidate's rows
   already count its own value".
6. Left as is. The closure costs nothing and the generator stays one shape.
7. Fixed. `methods-learners.md` says "called with the same arguments apart from `keep_fits`".

Targeted checks: `test_variable_importance_plan.py`, the K7a retention tests and the doctest,
51 passed; ruff clean.
