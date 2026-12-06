# X150-F6 fix plan (taken by X182): an unsolved score equation reads experimental

Rev 1. Finding: [X150-F6](../../../../external-review/library-audit-2026-12-06/findings/X150-F6.md)
(minor, label), handed to X182 by X150 on 2026-12-06 because the fix sits in `_support.py`.
Builds on X182-F5 (#1010) and X182-F7; branch from main after both merge.

## Rule

A point fit whose `score_check()` fails at the default tolerance reads experimental, keeps its
row, and names the unsolved equations. `score_check()` is the documented test of whether the
targeting solved the equations the estimate relies on (fluctuation rows under the fit's stopping
rule, mechanism and reduced halves, DRTMLE correction rows, sampling-tilt rows, and each
estimand's influence-curve mean). A fit that fails it is not the estimator the studies measured:
`Targeting(max_iter=0)` moves the ATE from 0.1513 to 0.1583 (X150 p17) and still reads
`supported`, while `summary()` already warns. `Fluctuation.converged` is not used: it compares the
relative score with `tol=1e-10`, far tighter than the check, and would relabel ordinary fits.

## Mechanism

- Group-A condition (`INFERENCE_GAP`, `roadmap=None`) with opening `SCORE_OPENING` ("Targeting
  did not solve the score equation for "), predicate `is_score_condition`, text "... for
  {names}: the largest score is {k} times its threshold. The estimate is not the one the studies
  measured, and its interval may be wrong. Raise max_iter, or read score_check() and the
  positivity diagnostics." and the same advice as `alternative`.
- Computed once at the end of `TMLE._fit_single` (covers TMLE, DRTMLE, CTMLE, AdaptiveIPTW and
  the Riesz engine's TMLE path) from `result.score_verdict` inside a guard: a refusal of the
  check (augmented trial, continuous survival) or any exception means no condition, so the
  classifier path never raises. When it fails, the classification gains the condition
  (strip-and-replace) and every estimate's support is re-stamped by a generalised
  `replay_support` (a supported estimate becomes experimental with the sentence alone; an
  experimental one gains it once). The same applies to the band estimates and the repeats'
  estimates the result carries, so `summary`, `to_frame` and `save` agree.
- Passed-back conditions: `classify` keeps an incoming score condition (the band, derived
  estimates, omitted-variable bounds and two-phase rebuilds read the same unsolved fit, so they
  inherit it). `TMLE.retarget` re-solves, so it strips the incoming one and judges its own
  fluctuations with the fluctuation-row criterion of `score_check` (a helper factored out of
  `score_check`, used by both), so each positivity-sweep row reads its own solve.
- Two-phase and case-control rebuild their result after `_fit_single`; they pass back
  `config.support_conditions`, so they inherit the condition with no extra code (checked by a
  test).

## Tests

`tests/unit/test_truncation_label.py` (or a sibling `test_score_label.py`):
`Targeting(max_iter=0)` reads experimental with its row and one sentence, and `score_check()`
fails; the default fit passes and reads supported; a derived RR of the unsolved fit carries the
sentence once; a retarget of an unsolved fit at `max_iter` default drops it; a deliberate
mutation (the check patched to pass) restores `supported`; a refused check (continuous survival
or an augmented trial) leaves the label unchanged; save/load keeps the label. Existing tests
that pin `supported` on a fit with `max_iter=0` or a capped iteration are fixed and listed.

## Docs

`reading-output.md` "Read the support label" and the support-label owner page gain the
condition; the `max_iter` row of the settings page and the options table note it.
