# X91 part D stall fix: implementation review

Reviewer: independent implementation review (correctness, statistics, numerics, tests, docs),
2026-11-12. Subject: worktree `/home/user/wt-stall`, branch `claude/project-thread-vz3voh`, HEAD
`e9c6b73`. Diff read: `git diff 8c31d7a..HEAD` (merge base with `origin/main`) over `src`, `tests`
and `docs`. Read against `X91-D-stall-plan.md` rev 2.1 (sections 2, 4, 5, 7, 11),
`X91-D-stall-plan-review.md`, `X91-D-stall-study-review.md`, `CLAUDE.md` and the docs rules.

## Verdict

**Approve with changes.** The phase loop is sound in the cases the study exercises, the
factor-wise structure holds through every phase, the inner fit's unclipped likelihood is the right
choice, the record matches the reported state, and the tests carry real mutation controls. Two
things should change before the PR. First, the `cell_separated` rule reads rows one by one, so a
cell that holds events and has an interior root near the clip reads as separated. That mislabels
the fit, and it also skips phase 3 on such fits (finding 1, reproduced). Second, the inner fit's
decrement test never fires, so every inner fit runs all 100 Newton iterations. That roughly
doubles the cost of a cross-fitted fit and of the three slow unit tests, and it changes no result
(finding 2, measured). The rest are minor.

## What I ran

All runs used `PYTHONPATH=src:.` with one BLAS/OMP thread. Probe scripts are in
`/tmp/claude-0/-home-user/917badd7-710a-57d0-8e71-58ba09250ddd/scratchpad/`.

| check | result |
| --- | --- |
| `pytest -n 3 tests/unit/test_separable_effects_law.py tests/unit/test_separable_effects_design.py --durations=30` | 110 passed, 1 failed (`test_the_committed_run_holds_no_suspect`, expected until the rerun lands); 190 s wall |
| `ruff check`, `ruff format --check src tests`, `mypy` on `separable.py` and `hazard.py` | clean |
| `pytest tests/unit -k prose` | 33 passed |
| pilot CSV recount (`separable_effects_pilot.csv.gz`) | 50 of 9,000 cross-fitted primary+calibration fits `cell_separated` (6 + 44), 7 of 300 `dr_mechanism_16k`, max relative score 2.3e-5, every cross-fitted fit `phase=iterative`. These match the docs and the study docstring |
| `probe_sep.py`, `probe_sep3.py` | finding 1 |
| `probe_fit.py`, `probe_cap.py` | finding 2 |
| `probe_steps.py` | finding 4 |
| `probe_capmut.py`: phase-3 cap removed | `test_the_jacobian_phase_stops_within_its_cap` would fail (n_iter 17 > 4), so the cap test does witness the cap |
| non-negative weights | `cleverly.data.validate.check_weights` refuses negative weights (`DataError`), so signed weights cannot reach `_factor_fit` |

## Findings

### 1. [major] `_separated` labels a cell with events and an interior root as separated, and that also skips phase 3

`src/cleverly/longitudinal/separable.py:877-882`, used at `:993` (phase-3 skip) and `:1027`
(label).

A row counts as "heading" when its logit is within `_BOUND_MARGIN` of the lower clip and *that
row* has no event. In a low-hazard cell that holds events, every no-event row qualifies. The
"pinned" score then sums only the no-event half of that cell's residual, `-sum H*lambda`. That
half is about one event's worth of `H/n` and never vanishes at the root. Near any root its
Sigma-norm exceeds half of the small total score, so the rule fires. The plan-review remedy asked
for rows whose residuals *all* push outward. The per-row form drops that "all".

Reproduction (`probe_sep.py`, `probe_sep3.py`): exact-law engine, cell (W=0, A=0, node 3) given
exactly one death among 96 rows, with `alpha` chosen so that the cell's root logit (log 1/95)
sits 0.5 inside the clip. The root is interior and the cell is not separated.

| state | `_separated` | outcome |
| --- | --- | --- |
| converged root (relative score 9.8e-16) | **True** | |
| same, `tol=1e-300` so the fit cannot converge | True | `failure="cell_separated"` (should be `newton_stalled`) |
| root with W=1 logits perturbed by 1e-2, `_STALL=0`, `_ITERATIVE_STEPS=0` | | shipped: **`cell_separated` after 1 step**, phase 3 skipped. With the rule off, phase 3 converges in 4 steps |
| same, perturbation 1e-3 | True at the start | shipped: `cell_separated`, phase 3 skipped. Rule off: converges in 3 steps |

When this matters: the target's factor at a moved level has a cell whose root lies within 1 logit
of the clip. At the default `alpha=0.9995` (clip -7.60) that is a node hazard below about 0.0014.
At `alpha=0.99` it is below about 0.027. Rare events on a fine time grid hit that range. In
the `separable-effects` study the fold-cells hold 14 to 30 units, so an interior cell hazard is at
least about 1/30. The study's labels are therefore probably right, and the pilot's 50
`cell_separated` fits are not in doubt on this account. `separable_effects_separation.inward_rows`
checks only rows *at* the clip with an inward outcome, so it would not catch this case either.

Fix: decide on the net residual of the near-clip rows, not on the outward rows alone. Include
every factor row within the margin (event or not) in `pinned`. A separated cell has no events, so
nothing changes for it. An interior cell at its root sums to about zero. If cells must be named,
grouping near-clip rows by identical logit gives the saturated-learner cell exactly. Add the
reproduction above as a witness: one event, root 0.5 inside the clip, not separated at the root,
and phase 3 still runs from a perturbed state. The current margin test
(`tests/unit/test_separable_effects_law.py:788`) uses only emptied cells, so it cannot fail on
this.

### 2. [medium, performance/CI] The inner fit's decrement test never fires, so every `_factor_fit` runs `_FIT_ITERATIONS = 100`

`src/cleverly/longitudinal/separable.py:782`: `gradient @ step <= 1e-30 * max(1, |loss|)`.

`probe_fit.py` counted inner Newton iterations per `_factor_fit` call:

| fit | `_factor_fit` calls | inner iterations | last decrement of capped fits | time in `_factor_fit` / total |
| --- | --- | --- | --- | --- |
| split 0 (two folds, converges in phase 2) | 18 | **100 in all 18** | 4e-24 to 1e-20 | 20.7 s / 29.4 s |
| split 163 (phase 3) | 22 | **100 in all 22** | 3e-24 to 1.3e-20 | 26.8 s / 61.7 s |
| separated fixture | 14 | 100 in 4, 2 to 72 in the rest | 2e-26 to 1e-22 | 4.9 s / 14.6 s |

The decrement settles at a rounding floor of about 1e-20 to 1e-26, far above the threshold of
1e-30 times |loss|. The loop therefore never breaks on the decrement and runs to the cap. Each extra
iteration takes a full-step trial that the slack accepts (a loss change below 1e-12 |loss|), so
the extra iterations are harmless numerically but cost time. The code comment ("it, not the
loss, decides convergence") and plan section 11 ("stops on the Newton decrement") describe
behaviour that does not happen.

`probe_cap.py`, the same captured inputs with `_FIT_ITERATIONS = 12`:

| fit | cap 100 | cap 12 |
| --- | --- | --- |
| split 0 | converged, iterative, rel 9.19e-11, psi 0.249930213559, **29.5 s** | identical to 12 digits, **12.6 s** |
| split 163 | converged, jacobian, rel 6.00e-13, psi 0.249409618554, **57.0 s** | rel 6.22e-13, psi differs by 2e-11, **37.9 s** |
| separated fixture | `cell_separated`, rel 6.98e-08, 14.5 s | same label and score, 10.3 s |

Fix: a stopping rule that can be met. Two options: stop once the decrement fails to fall by a
factor (for example below half of the previous one) after it has dropped below a loose level, or
use a threshold on the order of 1e-20 times |loss| with a smaller cap (Newton is quadratic, and
about 10 iterations suffice here). Confirm that draw 29, split 163 and the separated fixture keep
their outcomes. This is not result-determining at the study's 1e-10 tolerance, but it changes
rounding. Make the change before the declared run, or declare it result-neutral afterwards.
Either way it roughly halves the study's cross-fitted wall time.

### 3. [medium, docs accuracy] "span 10 or 11 of the 12 cells … puts each spanned cell at its own fold's empirical hazard" conflates rank with cells

`docs/technical-reference/longitudinal-tmle.md:464-470`.

The targets span 10 or 11 *dimensions* of the 12-cell space, not 10 or 11 cells. A cell reaches
its own fold's empirical hazard only when its indicator lies in that span: the residual vector is
orthogonal to the covariates' column space. The plan's own evidence (section 2 table; plan review
finding 2) has D nodes 1-2 and Y node 3 *not* at the in-fold hazard, and "on draw 0, 24 of the 48
targeted cells keep a mean residual per row of 0.004 to 0.13". A reader of the current sentence
will conclude that 10 or 11 of 12 cells sit at their empirical hazard. This is the claim plan
review finding 2 asked to avoid. Suggested wording: "the 12 targets span 10 or 11 of the 12
dimensions of a factor at a level. Each cell whose indicator lies in that span reaches its own
fold's empirical hazard; on one draw, half of the 48 targeted cells did. Along the one or two
free directions…". Also "the scores sit far from an out-of-fold start" should be "the root of the
scores lies far from…".

### 4. [minor] `max_steps` accounting: abandoned tail steps are not counted, and a cap hit mid-phase is labelled by the wrong reason

`separable.py:991, 997, 1017-1024`.

At the start of phase 3 the guard reads `steps` *before* the reset to `best_steps`. A phase-2 tail
that reaches `max_steps` on a non-best step therefore skips phase 3. Then `steps = best_steps <
max_steps`, so the label is `cell_separated` or `newton_stalled`, not `max_iter_reached`.
`probe_steps.py` shows this on the separated fixture: with `max_steps = 89` (best at 88) the
phase stopped on the cap, and the record reads `n_iter 88, failure cell_separated`. Conversely, the
abandoned tail's steps are not counted against `max_steps` (up to `_PATIENCE` extra steps per
phase), contrary to plan section 4 ("All steps count against `max_steps`"). `target_separable`
never passes `max_steps` (default 20,000), so a user cannot reach this. Fix: track
`taken_total` separately from `best_steps` and classify `max_iter_reached` on the total.

### 5. [minor, tests/CI] Three new or changed tests exceed 30 s

Durations under `-n 3` on this box:

- `test_nearly_collinear_targets_converge_through_the_jacobian_steps`: 101 s
- `test_saturating_targets_converge_through_the_iterative_tmle`: 76 s
- `test_a_cross_fitted_separable_fit_solves_every_factor_score`: 38 s

Finding 2 alone takes about 40 to 55% off the first and third (split 0: 29.5 s to 12.6 s; split
163: 57 s to 38 s per walk, and the test walks twice). Further cuts:

- Split 0's test is mostly covered by split 163, which also passes through phase 2 and checks a
  converged cross-fitted fit. Fold it in or drop it.
- In both mutation controls, `_rewalk` reruns the walk from the start. Capturing the state at the
  handover (record it in `_captured` by wrapping `_iterative_direction` once) and starting the
  control there with `_STALL = 0` keeps the witness and saves the walk's 50+ steps.

All three already carry good mutation controls. The draw-29 control fails above 1e-4 without
phase 2, and the split-163 control fails without phase 3.

### 6. [minor, tests] Missing witnesses

- **The phase-3 skip when separated** (`separable.py:993`) has no test. Removing that line would
  pass the suite. Assert on the separated fixture that phase 3 makes no `_jacobian_direction` call.
- **The upper-clip branch** of `_separated` (`:881`) and of `inward_rows` is not exercised. A
  mirrored fixture (all events in a cell, start at the upper clip) would witness it.
- **`_BOUND_SHARE`**: the margin test uses `sigma = ones` and a cell whose residual dominates.
  Moving the share to 0.01 or 0.99 would likely still pass. Finding 1's witness would also cover
  the share.

### 7. [minor, docs evidence] The 0.13 SE path-dependence figure has no artifact in the repository

`longitudinal-tmle.md:469-470` ("on 60 draws of that study, two solvers that both reach `tol`
gave estimates up to 0.13 standard errors apart"). The number comes from plan section 3, measured
with the prototype before the rev 2.1 inner-fit change, from scratch scripts. CLAUDE.md asks for a
source, test or artifact for each material claim. Re-measure at HEAD and commit the table, for
example as a column of the rerun's `convergence.csv` comparison or as a small artifact beside the
pilot. Otherwise say "with a prototype of this solver". The study review measured the rerun
pilot moving cross-fitted estimates by up to 1.34 SE, which mixes in the previously stalled fits,
so the two figures should not be confused.

The theory sentence ("so the cross-fitted argument of Zheng and van der Laan (2011) applies to
it; that needs the caps") is acceptable because the evidence row already lists "a theorem with
rate conditions" as not covered. "Its structure applies" would be the more careful verb.

### 8. [minor, API text] Failure texts

- `vocabulary.py:1177`: rendered through `ROW_STOPPED` it reads "…the correction step stopped
  because a hazard could solve its equation only at zero or one, beyond its bound, because one
  group of rows held no event of that cause." It has two "because"s and leaves out the upper case
  ("or only events") that the `_FAILURE_TEXT` entry has. Suggested wording: "a hazard could solve
  its equation only at zero or one, beyond its bound: one group of rows held no event of that
  cause, or only such events".
- The `newton_stalled` warning still advises "Try a smaller step_size" (`separable.py:1036`). The
  step size steers only the walk, so the advice does not reach the phase that stalled. Point to
  `result.diagnostics` only, or say the fit reports the best state.
- `HazardFit.phase` is typed `str | None` (`hazard.py:746`) while the docstring lists a closed
  set. A `Literal["walk", "iterative", "jacobian"] | None` alias would match `algorithm` and let
  mypy check the three assignments. `phase=None` for non-separable fits is documented and fine.
- `line_search_exhausted` is effectively unreachable in a separable fit. The fallbacks run whenever
  the walk stops above `tol` with a positive norm. This was true before the change too. The
  study's suspect list names it harmlessly.

### 9. [nit] Study code

- `separable_effects_pilot.py` module docstring still lists the convergence columns as
  `converged, failure, relative_score`. `phase` is now written too.
- The checkpointed resume reads back every row of a chosen label, including replicates beyond the
  current `count` if an earlier run used more draws, and a crash mid-append can leave a partial
  line. Both are acceptable for a pilot tool. Filtering on `(label, replicate) in jobs` would close
  the first.

## Answers to the specific questions

1. **Phase loop.** The best-state bookkeeping is correct. Each phase restarts from `best`, the
   trace, norm and loss lists are truncated to `best_steps + 1` at each phase start and at the
   end, and `phase` is set only when a step becomes the new best, so it names the phase that
   reached the reported state. `n_iter`, `trace`, `norm_trace`, `walk_loss_trace`, `score`,
   `failure` and `phase` all describe the same state (`test_a_fallback_record_describes_the_reported_state`).
   The classification order is max_iter, then no fallback, then separated, then stalled. That
   order is right, apart from finding 4's tail case. The separation check runs before phase 3 only
   (`fallback` is set), on the best state, as planned. Its correctness depends on finding 1. A
   walk that converges is untouched (the loop breaks on `best[0] <= tol`), which matches the
   bit-for-bit in-sample claim and the study review's refits.
2. **`_factor_fit`.** Fitting without the clip and clipping afterwards is sound. The inner MLE
   at frozen covariates is the classical step, and the state's clip is what `alpha` declares.
   Under separation the coefficient along the separating direction grows by about one logit per
   Newton iteration until the decrement passes the rounding floor or the cap is reached (100 on 4
   of 14 calls on the fixture, max |delta| 23 logits). The clip then pins the cell, and the other
   cells sit at their own MLE, so no harm results. Held cells (infinite offsets) and zero-weight
   rows are excluded through `used`, and `moved` leaves infinite cells alone (witness: the
   held-cell test through both fallbacks). Negative weights are refused upstream. Duplicate or
   zero columns are handled by min-norm `lstsq`. The loops terminate: halving stops at
   `_MIN_STEP`, the outer loop at `_FIT_ITERATIONS`. An accepted step can raise the loss only by
   1e-12 |loss|, which does not matter. The decrement stopping rule does not work (finding 2).
3. **`_jacobian_direction` and `_separated`.** Central differences at 1e-6 per unit coefficient
   are fine. Clipped or held directions give zero or one-sided columns, which `lstsq` and the
   best-state rule absorb. With no heading rows `_separated` returns False at once. The sigma
   floor is the walk's fixed floored `sigma`, so there is no division by zero. The upper branch
   mirrors the lower one but is untested (finding 6). The per-row reading is finding 1.
4. **Factor-wise structure.** It holds in every phase. `_factor_fit` builds factor `j`'s design
   from `covariates[m][j]` on rows at `target.levels[j]` and adds the increment at that level
   only, and `_jacobian_direction.increments` does the same per (m, factor).
   `test_every_phase_moves_each_factor_only_at_its_own_level` has a nonzero witness (the moved
   levels change by more than 1e-3) and an exact check that the other levels do not move, for all
   three phases. The robustness witnesses and the both-wrong control run per phase. The
   weights-as-duplicates test pins the walk, so each fallback is tested on its own. The
   clip-start test fails under the clipped likelihood, as the plan says.
5. **Runtime.** See finding 5. About 215 s of new slow-test time under `-n 3`. Finding 2 and the
   handover-start trick should bring it under about 100 s.
6. **Docs.** The pilot figures are correct (recounted). The caps sentence is correct. The
   cell-by-cell sentence needs finding 3, and the 0.13 SE figure needs finding 7. I found no em
   dashes in the added text. Paragraphs stay within six sentences (the cross-fitted paragraph is
   at six). The numpydoc form of `HazardFit.phase` is correct, and `_factor_fit` and the other
   new helpers are private, with prose docstrings in the module's style. The `evidence.md` and
   `scope-and-refusals.md` edits are accurate, and so is the refusal wording in `estimator.py`,
   which no longer claims that no factor-wise iterative form exists.
7. **User-facing semantics.** See finding 8. The bigger risk of misreading is finding 1: a
   user with rare events would be told that a cell held no event when it did.

## Response (implementation thread, 2026-11-12)

All findings are taken. The code is at `31f57eb` on `claude/project-thread-vz3voh`, before the
declared rerun, which was held for it.

| finding | response |
| --- | --- |
| 1 `_separated` reads rows one by one | Taken, more strictly than proposed. Counting every row within the margin still labels a rare cell at the rounding floor (the reproduction at `tol=1e-13` stops at 6.3e-12 with the rule's share above one half, because at the floor any rows carry the residue). The rule now reads the net residual of the rows the clip *holds* (`_AT_CLIP = 1e-9` logits, replacing `_BOUND_MARGIN = 1`). The unclipped inner fit takes every cell with an interior root off the clip, so only a cell whose root lies at hazard 0 or 1 stays on it. On the reproduction the fit now converges at `tol=1e-13` through the Newton steps. Witness: `test_a_rare_cell_with_an_event_near_the_clip_is_not_separated` (fails under the old rule and under a margin-1 rule); the margin test is now `test_rows_read_as_separated_only_on_the_clip` (offsets 0 and 0.5). The 57 pilot fits that read `cell_separated` all keep the label under the new rule, at phase `iterative`. |
| 2 decrement stop never fires | Taken. A first attempt (`decrement <= 1e-20 * max(1, |loss|)`) stopped too early on the exact-law engine, whose weights sum to one, so the stop is now scale free: after a full step that moves no used logit by more than `_FIT_CHANGE = 1e-9`, the fit stops (the next Newton step would move them by about the square). Inner fits take 2 to 5 iterations (split 0: 29.5 s to 11.1 s). On 80 pilot cross-fitted fits (40 primary, 40 calibration) every estimate equals the pilot's within 2.4e-14 and every fit converges at phase `iterative`. |
| 3 rank versus cells | Taken: "the root lies far from an out-of-fold start … the 12 targets that move a factor at a level have rank 10 or 11 among its 12 (fold, W, node) cells, so solving their scores pulls those cells toward their own fold's empirical hazard, by up to two logits". |
| 4 step accounting | Taken. A `spent` counter includes abandoned tail steps and caps the fallbacks; `max_iter_reached` is read from it. `n_iter` still counts the reported state's steps. |
| 5 slow tests | Partly. Finding 2 brings split 163 to 45 s and draw 29 to 65 s under `-n 4` with four workers busy; split 0 is now 11 s. The handover-restart refactor of the mutation controls is not done: the tests are below the fast tier's per-test budget and the walk to the handover is part of what they check. |
| 6 missing witnesses | Taken: `test_a_separated_fit_skips_the_jacobian_phase`, `test_a_cell_whose_rows_all_die_reads_cell_separated_at_the_upper_clip`, and an upper-clip case in `test_the_refit_check_counts_clipped_rows_that_pull_inward`. The share value is witnessed by the rare-cell test only as far as the reviewer notes; no separate share test. |
| 7 0.13 SE | Taken as "a prototype of two solvers that both reach `tol` gave estimates up to 0.13 standard errors apart". "Its structure applies" taken for the Zheng and van der Laan sentence. |
| 8 texts and typing | Taken: vocabulary entry reworded with one "because" and the only-events case; `newton_stalled` warning no longer advises `step_size`; `HazardFit.phase` is `Literal["walk", "iterative", "jacobian"] | None`. `line_search_exhausted` left as is (pre-existing, harmless). |
| 9 nits | Taken: pilot docstring lists `phase`; checkpoint resume keeps only the current `(label, replicate)` jobs. |

Checks at `31f57eb`: `tests/unit/test_separable_effects_law.py` and
`tests/unit/test_separable_effects_design.py` 113 passed, 1 failed
(`test_the_committed_run_holds_no_suspect`, expected until the rerun lands); ruff, ruff format,
mypy, and `python -m tests.prose` with no ledger change.
