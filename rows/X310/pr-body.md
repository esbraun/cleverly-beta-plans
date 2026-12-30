<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqYGsM8BEn44nwaW5QL28BPp)_

## What this changes

One cross-fitted split of two to four folds is refused in `TMLE`, `LTMLE`, `SequentialDR` and `LongitudinalIPSI`. In the two-fold study at n = 500, two-fold intervals of all four covered less often
than ten-fold ones in one of two cells, and five folds passed for all four. `BlipProjection` keeps running: five folds pass, and two folds end undetermined after every declared draw, which gives no
ground to refuse them and none to extend their support. The page, a roadmap item and the stored rows say so.

Support labels carry the fold count that the study behind them measured, and cover that count and every larger one. `five-fold-cvtmle` is registered, so the default point-treatment
`TMLE` reads `supported` from five folds.

Read "One split of two folds" in `docs/technical-reference/cv-tmle.md` first. It lists the fits that still run on few folds, and why.

Fits that ran before and are refused now: every one-split fit of the four estimators at two to four folds, including the two-fold configurations of `separable-effects` and `eliminated-competing-events`
and the three-fold configuration of `point-shift-learned-density`. The same fits at five folds or more keep their label.

Row: X310

## Evidence

Registered here: `five-fold-cvtmle`. The two-fold study is a decision study and has no registry record or manifest: `tests/unit/test_two_fold_package.py` recomputes its excess, shift and coverage at two and five folds from the committed rows (round 1 for all five
estimators, round 2 for `TMLE` at its present standard error). No other study was rerun. The standard errors of `BlipProjection` changed after its run; `tests/canonical/recorded-before.md` says by how
much, and five folds still pass. The rows of that refit are in `tests/canonical/two_fold/blip-current-se.parquet`, and a test recomputes the probe from them.

Shared-test edits:

- `tests/conftest.py`, `tests/few_folds.py`, `tests/few-fold-modules.txt`: fold-mechanics tests keep small splits. `tests/unit/test_few_folds.py` runs at the shipped limit and lists every internal fit.
- `tests/unit/summary_fixtures/` and the tests that read them: longitudinal, model, learner and setup fixtures fit five folds, and the two-cluster score comparison fits in sample. `tests/unit/test_longitudinal_learned_regimen.py` fits five folds.
- `tests/studies/evidence/band_rerun.py`: `five-fold-cvtmle` joins the studies registered after the band flip (`POST_FLIP`).
- `tests/tiers.py`, `tests/docs_map.py`, `tests/studies/evidence/{study_imports,registry,descriptions}.py`, `tests/studies/support_cases.py`: entries for the new modules and study.
- `tests/studies/fold_floor.py`: the older studies that fitted two to four folds, two few-cluster studies among them, can run again.
- Fold counts raised to those of the study behind the label, signatures with `n_folds`, and message text: see `git diff --stat tests/unit`. No study threshold changed.
- Tests that main added since fit five folds too. Three that work out each fold by hand join `tests/few-fold-modules.txt`.
- The five-fold study joins the point inventory (`tests/point_targets.py`), the two interval screens and `tests/canonical/clause-bindings.csv`. `scripts/smoke_backend.py` fits five folds.
- Five more studies that fitted two to four folds may run again (`few_folds_allowed`). The fits of `tests/unit/test_fractional_glm.py` and `tests/unit/test_estimand_floor_snapshot.py` keep four folds. Two tests of `tests/unit/test_two_fold_design.py` need CatBoost, so the `study-tests` job runs them.
- Tutorials now fit five folds, and their pinned numbers moved with them. In `interventions`, the screen's joint cell now moves the estimate as far as the flip alone, so that check reads
  "small beside the flip" instead of "negative and small".

## Docs

Updated: the cross-fitting reference, inference, validation methods, longitudinal and point-treatment references, scope and refusals, the new evidence page, the user guide on learners, output, refutation and
competing events, the testing strategy, and seven tutorials.

Docs-waiver: docs/api/plotting.md: only a label's fold count changed, no plot did
Docs-waiver: docs/development/pull-requests.md: new test modules joined tiers, no rule changed
Docs-waiver: docs/development/releases.md: the installed-package check fits five folds instead of four, and the page names no fold count
Docs-waiver: docs/technical-reference/adaptive-iptw.md: this estimator is exempt and keeps its three-fold rule
Docs-waiver: docs/technical-reference/dr-tmle/index.md: DR-TMLE is exempt and its fits are unchanged
Docs-waiver: docs/technical-reference/dr-tmle/supported-estimands.md: DR-TMLE is exempt and its fits are unchanged
Docs-waiver: docs/technical-reference/riesz-tmle.md: the Riesz estimators are exempt and unchanged
Docs-waiver: docs/user-guide/assessment.md: every check named there reads the same results
Docs-waiver: docs/user-guide/capabilities.md: the Riesz estimators are exempt and unchanged
Docs-waiver: docs/user-guide/estimands.md: every example there already fits five folds or ten
Docs-waiver: docs/user-guide/plots.md: only a label's fold count changed, no plot did
Docs-waiver: docs/user-guide/policies.md: every example there already fits five folds or more
Docs-waiver: docs/user-guide/sensitivity.md: its replays keep their numbers, and only a refusal that stopped one is gone
Docs-waiver: docs/user-guide/survival-fitting.md: no example there cross-fits with few folds
Docs-waiver: docs/user-guide/survival.md: the drift-corrected estimator is exempt and unchanged

A public `retarget` now refuses nuisances of another fold count, and a repeated `frozen_seeds` entry is refused. On a fit that combines several splits it labels one draw as one split, and refuses a
draw of two to four folds. A draw of a fit on a supplied split plan stays `experimental`. `check_model().ltmle` is `None` where its split has two to four folds.

Two faults of refits on given splits are fixed on the way: the overfit check compared such a `TMLE` fit with itself or was refused, and the longitudinal replays (`simulated_confounding`, `random_common_cause` and their
previews) redrew the splits from the seeds.

## Departures to state

- `SurvivalCTMLE` and `SurvivalDRTMLE` still run at two to four folds. They inherit `LTMLE`'s one-split standard error, and no study measured them there. Their labels read experimental, and the page
  says so.
- Five clusters in all still leave training subsets of four for the curve checks. Those refits run, because they read held-out predictions and no interval.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup`: CI runs it. The static tier and the modules this change touches passed before the push
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [x] the strict documentation build passes
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks: left to CI
- [x] the committed rows of `five-fold-cvtmle` match the hashes in its manifest
- [x] `docs/roadmap.md` is updated: F47 is a new item with a topic row

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4buXcmhM8KNNP9H3if
