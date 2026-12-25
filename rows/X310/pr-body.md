# Draft body of the cleverly-tmle pull request

Fill in the places in brackets when briefs 6 and 7 are read. Drop a waiver that `python -m tests.docs_impact --worktree --body-file <this body>` no longer needs.

## What this changes

One cross-fitted split of two to four folds is refused in `TMLE`, `LTMLE`, `SequentialDR` and `LongitudinalIPSI`. In the two-fold study at n = 500, two-fold intervals of the last three covered less often
than ten-fold ones, those of `TMLE` were not shown to cover as often, and five folds passed for all four. [`BlipProjection` and the repeated fits: readings of briefs 6 and 7.]

Support labels carry the fold count that the study behind them measured, and cover that count and every larger one. `five-fold-cvtmle` is registered, so the default point-treatment
`TMLE` reads `supported` from five folds.

Read "One split of two folds" in `docs/technical-reference/cv-tmle.md` first. It lists the fits that still run on few folds, and why.

Fits that ran before and are refused now: every one-split fit of the four estimators at two to four folds, including the two-fold configurations of `separable-effects` and `eliminated-competing-events`
and the three-fold configuration of `point-shift-learned-density`. The same fits at five folds or more keep their label.

## Evidence

[CI counts.] Registered here: `five-fold-cvtmle`. The two-fold study is a decision study and has no registry record: `tests/unit/test_two_fold_package.py` reads its committed rows. No other study was rerun.

Shared-test edits:

- `tests/conftest.py`, `tests/few_folds.py`, `tests/few-fold-modules.txt`: fold-mechanics tests keep small splits. `tests/unit/test_few_folds.py` runs at the shipped limit and lists every internal fit.
- `tests/unit/summary_fixtures/` and the tests that read them: longitudinal, model, learner and setup fixtures fit five folds, and the two-cluster score comparison fits in sample. `tests/unit/test_longitudinal_learned_regimen.py` fits five folds.
- `tests/studies/evidence/band_rerun.py`: `five-fold-cvtmle` joins the studies registered after the band flip (`POST_FLIP`).
- `tests/tiers.py`, `tests/docs_map.py`, `tests/studies/evidence/{study_imports,registry,descriptions}.py`, `tests/studies/support_cases.py`: entries for the new modules and study.
- `tests/studies/fold_floor.py`: the older studies that fitted two or three folds can run again.
- Fold counts raised to those of the study behind the label, signatures with `n_folds`, and message text: see `git diff --stat tests/unit`. No study threshold changed.
- Tutorials now fit five folds, and their pinned numbers moved with them. In `interventions`, the screen's joint cell now moves the estimate as far as the flip alone, so that check reads
  "small beside the flip" instead of "negative and small".

## Docs

Updated: the cross-fitting reference, inference, validation methods, longitudinal and point-treatment references, scope and refusals, the new evidence page, the user guide on learners, output, refutation and
competing events, the testing strategy, and seven tutorials.

Docs-waiver: docs/api/plotting.md: only a label's fold count changed, no plot did
Docs-waiver: docs/development/pull-requests.md: new test modules joined tiers, no rule changed
Docs-waiver: docs/technical-reference/adaptive-iptw.md: this estimator is exempt and keeps its three-fold rule
Docs-waiver: docs/technical-reference/dr-tmle/index.md: DR-TMLE is exempt and its fits are unchanged
Docs-waiver: docs/technical-reference/dr-tmle/supported-estimands.md: DR-TMLE is exempt and its fits are unchanged
Docs-waiver: docs/technical-reference/riesz-tmle.md: the Riesz estimators are exempt and unchanged
Docs-waiver: docs/user-guide/assessment.md: every check named there reads the same results
Docs-waiver: docs/user-guide/capabilities.md: the Riesz estimators are exempt and unchanged
Docs-waiver: docs/user-guide/estimands.md: every example there already fits five folds or ten
Docs-waiver: docs/user-guide/plots.md: only a label's fold count changed, no plot did
Docs-waiver: docs/user-guide/policies.md: every example there already fits five folds or more
Docs-waiver: docs/user-guide/survival-fitting.md: no example there cross-fits with few folds
Docs-waiver: docs/user-guide/survival.md: the drift-corrected estimator is exempt and unchanged

A public `retarget` now refuses nuisances of another fold count, and a repeated `frozen_seeds` entry is refused.

## Departures to state

- `SurvivalCTMLE` and `SurvivalDRTMLE` still run at two to four folds. They inherit `LTMLE`'s one-split standard error, and no study measured them there. Their labels read experimental, and the page
  says so.
- Five clusters in all still leave training subsets of four for the curve checks. Those refits run, because they read held-out predictions and no interval.
