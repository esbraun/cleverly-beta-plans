# X150-F6 fix plan (taken by X182): an unsolved score equation reads experimental

Rev 2 (plan review 1 remediated: [review-1.md](review-1.md)). Finding:
[X150-F6](../../../../external-review/library-audit-2026-12-06/findings/X150-F6.md) (minor,
label), handed to X182 by X150 on 2026-12-06 because the fix sits in `_support.py`. Builds on
X182-F5 (#1010) and X182-F7; branch from main after both merge.

## Rule

A point fit whose `score_check()` fails at the default tolerance reads experimental, keeps its
row, and names the unsolved equations. `score_check()` is the documented test of whether the
targeting solved the equations the estimate relies on (fluctuation rows under the fit's stopping
rule, mechanism and reduced halves, DRTMLE correction rows, sampling-tilt rows, each estimand's
influence-curve mean), and `summary()` already warns from it. `Targeting(max_iter=0)` moves the
ATE from 0.1513 to 0.1583 (X150 p17) and reads `supported`. The review ran 225 supported fits of
22 unit modules and a grid of options (CTMLE, AdaptiveIPTW, one_step, the stopping rules, fold
targeting, repeats, linear fluctuation): only a deliberate mutation fails the check, so no
ordinary fit is relabelled. Some DRTMLE fits at small n fail it, which is right; the drtmle
studies' replications include 0.25 to 0.9 % such fits, so the reason says the interval may be
wrong, not that the study never saw such a fit.

Decisions: `identity` rows (`ScoreCheck.identity_failures`) are software defects, not an unsolved
equation, and are excluded from the condition. A fluctuation `failure` whose score rows pass
(for example `bounds_pinned` with solved scores) is not an unsolved equation and is not labelled;
the finding's "or a failure" clause is narrowed to the check's verdict for that reason.

## Mechanism

- Group-A condition (`INFERENCE_GAP`, `roadmap=None`), opening `SCORE_OPENING` ("Targeting did
  not solve the score equation for "), predicate `is_score_condition`. Text names the failed rows
  and the largest score-to-threshold ratio, then "The interval may be wrong." Advice: "Raise
  max_iter (and max_outer on DRTMLE), and read score_check() and the positivity diagnostics."
- **Where:** in `TMLE._fit_single` right after the `TMLEResult` is built (tmle.py ~4459), before
  `_with_simultaneous` and `attach_bootstrap`. A guarded call of `score_check(result)` (a refusal
  or any exception means no condition, so the path never raises) decides it. When it fails, the
  classification gains the condition (strip-and-replace), and the estimates,
  `repeats[i].projection` and `cv_targeting` (pooled and fold-evaluated) are re-stamped with
  `support_for(new_classification, status, reference_df)`, so their records equal what any later
  `support_for` call builds. The band, the bootstrap and `record_fit` then read the new
  classification.
- **Two-phase and case-control** return early from `_fit_single` (tmle.py ~4271); the same
  function runs on their rebuilt result, whose augmented influence-curve rows the inner pass does
  not see.
- **Passed-back conditions:** `classify` keeps an incoming score condition. Every route that
  passes saved conditions back (band, derived estimates, omitted-variable bounds, positivity
  sweep, two-phase rebuilds) goes through `classify`, `classify_point_fit` or `retarget`, and so
  inherits the fit's verdict once. `retarget` does not re-judge per draw (a per-draw verdict would
  make `median_estimates` raise on a repeated fit whose draws disagree, and would use a narrower
  criterion than the fit's). A sweep row of an unsolved fit therefore reads the fit's condition;
  a sweep row's own solve is shown by `truncation_curve`'s columns, not by its label.
- The F5 band fix (each condition stated once, #1010) makes the band carry the sentence once.

## Tests

New `tests/unit/test_score_label.py`:
- `Targeting(max_iter=0)` reads experimental with its row and one sentence, and `score_check()`
  fails; the default fit passes and reads supported;
- the separated fit of X150 p08 (a default fit stopping at 20 iterations) reads the condition;
- the band and the bootstrap interval carry the sentence once; `cv_targeting` and
  `repeats.projection` supports equal the estimates' records;
- a derived RR, an omitted-variable bound and a positivity-sweep row (at the fitted bound and at
  another) of an unsolved fit with `repeats=3` carry the sentence once and do not raise;
- a DRTMLE fit that fails only its correction or influence-curve rows reads the condition;
- a two-phase fit whose outer rows fail (the existing mutation) reads it;
- a refused check (continuous survival) leaves the label unchanged; save/load keeps the label;
- deliberate mutation: `score_check` patched to pass restores `supported`.
Existing tests that pin `supported` on an unsolved fit are fixed and listed in the PR.

## Docs

The support-label owner page and `reading-output.md` "Read the support label" gain the
condition; the `max_iter` row of `docs/user-guide/settings.md` and the DRTMLE `max_outer` text
note it. `python -m tests.docs_impact` decides the rest.
