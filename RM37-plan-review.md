# RM37 plan review

Reviewed against worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm37` at `8ec68865`
(clean). Plan: `RM37-plan.md`.

## Facts the plan states that I verified as correct

| claim | evidence |
| --- | --- |
| `_REFUSED["shifts"]` text and its `TypeError` wrapper | `src/cleverly/longitudinal/estimator.py:203-206`, `:341-350`; raised at construction via `**refused` (`:1929`, `:1957`) and at `fit` (`:2105`) |
| `_REFUSED` has 12 keys, 5 redirections in the ledger | probe `len(_REFUSED) == 12`; `tests/unit/test_refusals.py:143-156` |
| the page says "Seventeen" | `docs/technical-reference/longitudinal-tmle.md:298` |
| categorical nodes up to 20 levels, warning at 10 or more numeric levels | `src/cleverly/data/validate.py:62,184,212,283`; `src/cleverly/longitudinal/data.py:1053-1065` |
| missing treatment: numeric NaN raises in `validate.py:158`, object `None` raises in `causal_data.py:1201`, both before any learner | probe run with the worktree venv (`cleverly.__file__` under the worktree); outputs matched the plan's table verbatim |
| `treatment_delta` appears only in the doc row and the roadmap | grep over `docs src tests` |
| shortest non-redirect reason after `shifts` is `incremental` at 136 characters | probe; `shifts` is 94 today, as the floor comment says |
| X19 covers longitudinal incremental with Kennedy (2019) "which treats time-varying treatments" | `docs/roadmap.md:539-558` |
| X18 part (c) owns the stochastic categorical policy via F1 | `docs/roadmap.md:344`, `:1094-1102` |
| Theorem 3 locator "page 853" | `docs/references.md:612-622` |
| no prose-ledger rows exist for the four touched pages | `tests/prose-report.md` has three rows, none on those pages |
| `src` cites the roadmap as `docs/roadmap.md X8 tracks it` | `src/cleverly/estimators/tmle.py:369`, `ctmle.py:1223` |
| `DRTMLE` learner kwargs are `reduced_outcome_learner`, `reduced_treatment_learner` | `src/cleverly/estimators/drtmle.py:492-493`; `never_fit_learners()` is already passed to `DRTMLE` at `tests/unit/test_drtmle_missing.py:449` |
| a one-fold GLM categorical fit exists in the unit tier | `tests/unit/test_pooled_longitudinal_targeting.py:564-581` (`fit_linear_categorical`, `multivalue_panel` from `tests/unit/test_sequential_design.py:58`) |

## Findings

1. **major. The rewritten table intro overclaims.** Plan 2.2 [sibling] replaces "Seventeen ..." with
   "The table gives the kind of each refusal." The table at `longitudinal-tmle.md:302-313` lists
   neither `interventions=` nor `incremental=`, and it lists `delta=` only as "an outcome missing for
   a reason other than censoring". A reader cannot find three of the seven non-redirect keys.
   Required: either (a) keep the intro scoped, "The table gives the refusals that are statements
   about the question, the construction, or coverage", and add one sentence, "`interventions=`
   redirects to `regimens=`"; and (b) add an `incremental=` row filed `not written yet` citing
   Kennedy (2019) and X19, because the plan moves the ledger kind for `incremental` and the
   acceptance says "the two pages agree with the refusal taxonomy". Do not claim completeness
   that a test does not pin.

2. **major. The "five" count: drop the number, do not recount.** `scope-and-refusals.md:390-400`
   has four non-`supported` rows (`ey1`/`ey0`, `incremental=` above two arms, the joined
   longitudinal row, `DRTMLE` with `delta=`) plus the partly supported common-cause row. "Five" is
   already ambiguous before the split and no test pins it. Required: line 85 "which five are not"
   becomes "which are not"; line 388 "the five that do not" becomes "those that do not". Open
   question 3 is decided by this.

3. **major. The missing-treatment test should not start from `_binary_trial`.** That fixture
   carries `Delta` and NaN outcomes (`tests/unit/test_drtmle_missing.py:42-60`). Dropping `delta`
   and completing `Y` by hand is more scaffolding than the test needs and risks the outcome check
   firing first. Required: build a 100-row frame `{W1, A, Y}` with binary `A`, `Y`, as the probe
   did, and parametrize `A[3] = np.nan` on a float column and `A[3] = None` on an object column.
   Assert the `DataError` match per path ("missing or non-finite" and "contains missing values and
   is not numeric"), because the doc row names both files. The clean-frame control raising
   `NeverFit`'s `AssertionError` with `NeverFit.calls > 0` is correct. Reset `NeverFit.calls = 0`
   before each case; it is class-level.

4. **major. Mutation proof (c) is not a witness as written.** "Mutating the witness label set to 2
   levels" confirms nothing about the message. Required: the categorical witness asserts on the
   fitted object that the first node carries three levels (for example the per-label shares in
   the diagnostics report, which `tests/e2e/test_ltmle_multivalue.py:80` already reads, or the
   container's level tuple) and that the regimen assigning the third label reports a finite
   mean. The deliberate mutation is then "collapse the third label into the second in the frame"
   and the level-count assertion must fail. Reuse `multivalue_panel(n=600, seed=8)` with the
   `_linear_settings` learners from `test_pooled_longitudinal_targeting.py` rather than building
   a new frame; a static plan `{"third": (2, 0), "never": 0}` suffices. Keep it at `n_folds=1`.

5. **minor. The `shifts` text is accurate but long; trim one clause.** Proposed text is
   scientifically right (categorical nodes, conditional density at every node, ratio in the
   cumulative product, Theorem 3, X12). "and each regimen assigns one label at each node" is
   imprecise for a dynamic regimen, which assigns a label by a rule. Replace with "and a regimen
   assigns one label per unit at each node", or delete the clause. Keep "continuous dose"
   (`tests/e2e/test_ltmle.py:994`), keep "categorical", keep "docs/roadmap.md X12 tracks it".
   The new refusal test's negative assertion on "binary treatment at every node" is the
   nonzero witness for the text change; confirmed it fails on the current text.

6. **minor. Floor comment rewrite must happen after the optional X19 suffix.** After the `shifts`
   rewrite the shortest non-redirect reason is `incremental` at 136 characters. If the plan
   appends "docs/roadmap.md X19 tracks it" to `_REFUSED["incremental"]`, the next shortest is
   `n_bootstrap` at 163. Compute the number last and name the keyword, not the text.

7. **minor. X18 part (b) "refusal today" cell is required, not optional.** `docs/roadmap.md:343`
   names `validate.py` only. The probe shows `causal_data.py:1201` for a non-numeric column, and
   the new doc row will name both files. Leaving the roadmap at one file makes the two disagree
   on the day the row ships. Add "or `src/cleverly/data/causal_data.py` for a non-numeric
   column".

8. **minor. `supported-estimands.md` intro: also fix "Every row raises ... with a message naming
   what a derivation would need".** The plan's edit covers the exception sentence. Also change
   the first sentence to "Each row below is refused because the derivation read here does not
   cover it, or because no code path accepts the input", so the missing-treatment row is not an
   exception to two sentences at once. One idea per sentence.

9. **minor. Roadmap record pointer.** `docs/roadmap.md:17-19` says the roadmap at `4ce96cda` holds
   the record of each delivered row. RM37 was added in `e8c0945b`, after that commit, so that
   link does not hold RM37. No page will name RM37, so the sentence stays true for RM8 to RM33.
   Do not edit it. Name the commit that holds the RM37 contract (`8ec68865` or the PR's base) in
   the PR description so the record is findable.

10. **minor. Scope-page `### Not written yet` row: name the construction-time raise precisely.**
    Proposed text "`LTMLE` raises `TypeError` by name at construction" is correct for `LTMLE(...,
    shifts=1)`; `fit(shifts=1)` raises the same text with `where="LTMLE.fit"`
    (`estimator.py:2105`). Say "at construction or at `fit`".

11. **minor. Sibling sweep is complete.** Grepped `binary treatment at every node`, `over a
    binary`, `different estimand`, `different question`, `continuous dose`, `missing treatment`
    across `src`, `tests`, `docs`, `README.md`. Beyond the plan's list, no further text makes the
    false claim. `docs/technical-reference/evidence.md:277` lists "continuous dose" as not
    covered, which is true and stays. `data.py:506` "indicator is binary at every node" is about
    the censoring indicator and is true. `dr-tmle/theorem.md:148` says missing treatment
    "remain[s] refused", true.

12. **minor. Study provenance.** `estimator.py`, `longitudinal/data.py` and
    `datasets/longitudinal.py` are hashed in study manifests; CLAUDE.md says no test gates
    those hashes, so the plan's "no provenance row" is right. `_check_step_rule` keeps its
    arithmetic.

## Decisions on the plan's open questions

| question | decision |
| --- | --- |
| 1. sibling scope | adopt every [sibling] item, including the three ledger moves. All are text, none moves a number, and tier e covers them by extension. Pair the `incremental` ledger move with finding 1(b) so the page and ledger agree |
| 2. `delta` kind | `wrong by construction`, following `longitudinal-tmle.md:312`. The message redirects to a censoring column, but the page's reason (observation probability silently taken as one) is the construction error, and no page files it as a redirect |
| 3. "five" count | drop the number on both lines (finding 2) |
| 4. categorical witness | reuse `multivalue_panel` and `_linear_settings` from the unit tier (finding 4); do not add a new frame builder, and do not cite another test in place of an assertion |
| 5. `reason[:40]` check | fine; the new text begins "a modified treatment policy on a continuous dose", which the e2e pattern also matches |
| 6. two `DataError` paths | name both files in the row (plan already does) and in X18(b) (finding 7) |
| `interventions` kind | `REDIRECTION, instead="regimens="`; the message says "Declare it in regimens=", and the redirect test then checks it |
| `incremental` text | append "docs/roadmap.md X19 tracks it" to `_REFUSED["incremental"]`; the e2e match "tilted mechanisms" survives |
| RM36 priority | leave at 0.2; the roadmap reassigns priorities only at a re-triage |

## Definition of done check

- refusal pinned: yes, the new `shifts` test plus the ledger kind, once finding 4 lands.
- two pages agree with the taxonomy: yes after findings 1 and 2.
- prose ledger: plan runs `tests.prose` and `--update`; no existing rows to preserve.
- RM37 leaves the roadmap with every cross-reference fixed: lines 35, 48, 74, 240-264, 385 are
  the complete list (grep confirmed).
- no study regeneration: correct.
