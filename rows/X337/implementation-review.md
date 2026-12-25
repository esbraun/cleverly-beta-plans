# X337 implementation review

**Verdict: needs another review.** The rule, the solvers and the fixed-number path are right. The withheld-interval rule leaks on four routes, a Riesz result can no longer be loaded, and the group tests do not test the groups.

Reviewed: `git diff 36006ebb...9d41f90b`, against plan rev 8 and `progress.md`.

| severity | count |
| --- | --- |
| blocker | 4 |
| major | 5 |
| minor | 6 |
| nit | 2 |

## Verified, no finding

- **Fixed number.** With `alpha=.9995`, the estimates, influence curves and statuses equal main's bit for bit. This held on 73 direct fits: point (in sample, cross-fitted, one-step, weighted, ruled, bounded step, fold, `cv_evaluation`, ATT/ATC, strata, linear, missing), DR-TMLE on a cost, C-TMLE, Riesz, LTMLE by iterated means and by hazard, on ordinary, rare and wide-range data. 9 more raised the same error on both. It also held on `SurvivalCTMLE` and `SurvivalDRTMLE` (4 fits), and on 191 `fit_*` cases of `_capability_sweep_support.py` with every "auto" forced to the fixed pair (MSM, DR-TMLE, mediation, blip, separable, backward hazard and dose curves among them). 13 further cases return an object the script could not read, so they were not compared.
- **`finite_root`.** 6,000 random problems with the solver's endpoint, against a linear program: no fit without a root passed, and every solved fit with a root passed. See m1 for the rest.
- **Range invariance under "auto".** Riesz ATE, working model, interventional and incremental mediation move by at most .0002 SE between `q_bounds` of 20,000 and 2,000,000.
- **Hazard check.** `loss_limit` is used by the secant step, the one-step walk and the separable walk as the plan says. No fixed-number fit above changed.
- **Continued calls.** The DR-TMLE rounds, closing pass, missing-outcome rounds, tilt, C-TMLE links and production solve all pass `continued()` or `floor_outcome`.
- **Settings.** Refits and replays store "auto" and not a pair. The remaining fixed clips are the blip prefix and the mediation and drift mechanism margins, as decided.
- **Nuisance standard.** No learner code, no label that reads a learner, no certification.
- Ruff check and format pass. `tests.docs_impact` passes.

## Blockers

### B1. A fold-specific fit without a root reads `converged=True` and keeps its interval

`src/cleverly/estimators/tmle.py`, `_solve_by_fold`, the `Fluctuation(...)` it returns (about 10965).

`rooted` is never set, so it is `True`. Under `stopping="relative"`, `converged` reads the pooled score, which is near zero because the logits run to the boundary.

- Input: a rule whose followers have no event, `targeting_scheme="fold"`. All 4 folds have `rooted=False`. The fit reports `converged=True`, `rooted=True`, and `ey_regime[rule]` = 0 with a standard error of 3e-14 and status `influence_curve`.
- Input: 3 events in arm 0, 4 folds. Two folds have no root, and the fit reads `converged=True`. At .9995 it reads `converged=False`.
- `progress.md` says that such a fit reports `converged=False`. It does not. The decision to keep the interval is also wrong: the rootless folds add no variance.

Fix: set `rooted=all(record.rooted ...)`, and `converged = ... and rooted`. Withhold as for a pooled fit.

### B2. A constant arm cell anywhere switches the withholding off for every other estimate

`src/cleverly/estimators/tmle.py:11352` and `:11370` (`_constant_cell_somewhere`).

The status is skipped when any arm, in any stratum, has one outcome value. The per-estimate check then covers only estimates that read a cell that is constant on their own rows.

- Input: three arms, arm 2 constant, and a rule over arms 0 and 1 whose followers have no event. `ey_regime[rule]` = 0 with a standard error of 1.3e-13, `influence_curve`.
- Input: `strata="s"`, no event in arm 0 of stratum 1. The solve has `rooted=False`. `ey[0]`, `ate` and `rr` over the whole sample keep a finite interval, and `ey[0]` and `ate` read `supported` in one draw. Their standard error leaves that cell out. The same holds for a cost.

The pages `inference.md:267`, `scope-and-refusals.md` and `user-guide/inference.md:18` say that every estimate of the step takes the status.

Fix: when `rooted` is false, withhold every estimate of the group except one whose own score columns have a root. If that is too much, withhold all that lack `constant_arm_cell_plugin`. The existing test that `ey[1]` keeps its interval needs the column version.

### B3. `cv_evaluation=True` drops `separated_score_plugin`

`src/cleverly/estimators/tmle.py:12315` (`_carry_cell_status`).

Only `constant_arm_cell_plugin` and `out_of_range_plugin` are carried from the pooled estimate.

- Input: the rule of B1 with `cv_evaluation=True`. The pooled fit has `rooted=False`. `ey_regime[rule]` = 0 has a standard error of 3.7e-14, `influence_curve`, and `never` and the contrast keep intervals too.

Fix: carry `SEPARATED_SCORE_STATUS` by `precedent_status`. The three calls (9539, 9826, 9845) share the function.

### B4. A saved Riesz result cannot be loaded

`src/cleverly/riesz/persistence.py:171`.

The post-load check refuses `Fluctuation.outcome_floor`, because `OutcomeFloor` is not in its set of types. `RieszTMLE(...).fit(...).save(p)` and then `cleverly.load(p)` raise `CleverlyError: ... a cleverly.utils.bounds.OutcomeFloor is outside the checked set`. The 12 round-trip tests of `tests/unit/test_riesz_persistence.py` fail at this commit. A plain `TMLE` result loads.

Fix: add the type and its fields to the check. Look for other lists of allowed types.

## Majors

### M1. The longitudinal fold-average record holds fold 1 only

`src/cleverly/longitudinal/sequential.py:6721` and `:6743` (`_fold_fluctuations`).

`replace(solves[0], ...)` keeps fold 1's `outcome_floor` and `rooted`. The `FoldFluctuation` records hold neither. With `rooted=False` forced on fold 1, the regimen is withheld. Forced on fold 2, it keeps `influence_curve`. The diagnostics and the few-event label also read fold 1's counts only.

Fix: `combined_floor` over the folds, `rooted=all(...)`, and both fields on each record, as in the point engine. Same pattern as B1; no third instance was found.

### M2. Mediation, the dose curve and the blip projection do not carry the label

- `estimators/_mediation_targeting.py:335`: `MediationFloors.few_events` has no reader. A cross-fitted fit with 4 events in arm 0 and predictions of 2e-4 has `few_events=True` and reads `supported`, for static and incremental effects.
- A mediation fit with `submodel_alpha=.9995` reads `supported`. So does a censored `BlipProjection(alpha=.9995)` estimate. The `Targeting` docstring and `point-treatment-tmle.md` ("Every number makes the result experimental") say otherwise.
- `dose_response.py`, `resolve_dose_floor`: the floor is local to the fit. Its few-event flag reaches no label (read from the code, not run).
- The score tables of mediation show no pair, events or share moved, which plan section 3 asks for.

Fix: pass both conditions into `mediation_support`, the dose support and `classify_blip_fit`, and show the pair. Or narrow the plan and the pages.

### M3. The group tests pass without the groups

`tests/unit/test_outcome_floor_groups.py`.

I removed, all at once, the policy groups and the modifier levels of `_outcome_floor.py`, the policy probability and the levels of `node_floor`, and the treatment levels and modifier levels of `hazard_floors`. All 44 tests in the rule, group, route and hazard files still pass. In the "rule" case the floor rises from 2.6e-9 to 2.6e-6 and the estimate does not move. Two reasons:

- Each group has a constant mean and a constant clever covariate, so one coefficient repairs any clip of the start.
- The comparison fit passes a number, which clips after every step. Its miss shows that clip and not the pooled group.

Only the baseline stratum has a test that fails. The page says that "a floor that pools the group with its arm, fails" on each law. For a clip of the start that is not shown.

Fix: a law where the outcome mean and the wrong weight both vary within the group, and a control that monkeypatches the groups under "auto". At least assert the resolved pair per group.

### M4. New behavior without any test

These 11 changes were made together, and 275 tests passed in the five new files and the mediation targeting, incremental, dose fluctuation, time-varying hazard, failure and fluctuation files:

1. never set `separated_score_plugin` in the point engine, in LTMLE and in the longitudinal working model (3 changes)
2. let a band include a separated member
3. drop the root check of the static and of the incremental mediation tilts (2 changes)
4. fix the dose floor at 1e-5
5. fix the pair of the joint stack, of the backward hazard panels and of the nested Riesz stages at .0005 (3 changes)
6. clip again in later rounds of the tilt

No test names `separated_score_plugin`. A second run, over the joint stack, nested Riesz, tilt, status, dose and longitudinal working-model files, showed only the failures of M5. `test_joint_stack.py` does not import there, so it says nothing about the joint stack.

Fix: one witness per item. B1 to B3 give the point laws. For item 1 use a law with no constant arm.

### M5. Tests fail at this commit

The brief said that the wide run had no failure. `/tmp/x337/out/D1.fail` lists 58 lines. Reproduced here:

- `test_inference_status_registry.py`, 4 tests: the status table in `docs/technical-reference/inference.md` (about line 1532) has no `separated_score_plugin` row, and the pinned order lacks it.
- `test_joint_stack.py:67` runs `float("auto")` at import, so the whole file is not collected. `test_longitudinal_repeats.py` imports it.
- `test_longitudinal_truncation_refit.py`, 3 tests: one pinned number, and two that ask a replay to equal a fresh fit. The estimates are equal and the support reasons are not. The replay does not rebuild the few-event sentence where a fresh fit puts it.
- `test_drtmle_projection.py::test_randomized_reads_its_mechanism`: an estimate reads `sparse_arm_plugin` under "auto" and `influence_curve` at the fixed pair. I did not find the cause. Explain it before the test is changed.
- `test_longitudinal_learned_regimen.py::test_wb1c...`: a reference that differs by 4e-8. It looks like a clip in the test's own reference.

In the log only: `test_riesz_targeting.py` and `test_riesz_mar.py` still pass `alpha=` to `check_direction`.

## Minors

- **m1.** `fluctuation/_score.py:209`, `steps=40`. In 8 of 6,000 problems a root existed and was not certified. Each started at 1e-4 on every row with many events, and the solver had not converged either. The fit then says that no solution exists. All 8 were certified at 400 steps. Fix: more steps.
- **m2.** `architecture-invariants.md:412`: "No route keeps a private floor". The blip prefix (`SHRINK`) and `mechanism_margin` do. Name them.
- **m3.** `pr-body.md`: the waiver of `conditional-effects.md` says that the page states no outcome clip. Lines 255 and 256 say that the outcome regression is "shrunk into the open unit interval". Link the floor there and drop the waiver.
- **m4.** `riesz/nested.py:297` groups rows by the sign of the representer. The plan says the observed arms and never the score columns, and `riesz-tmle.md` says the followers of each target. Two arms with the same sign are pooled. Correct the page, or pass the arms.
- **m5.** `point-treatment-tmle.md:977` says that a fit without a root reports `converged=False`. That is false under B1, and true after its fix.
- **m6.** Plan section 7 asks for a release note that estimates with rare outcomes or wide bounds can change. No file of the diff says it. Put it in the PR body if this PR carries no release.

## Nits

- `utils/bounds.py`: `resolve_hazard_floors` is missing from `__all__`, although `utils/__init__.py` exports it.
- `assessment.py`, `_constant_cell_cause` explains an unsolved score by a constant arm only. A separated score gets no clause.

## Remediation

Fixed on cleverly-tmle `claude/project-thread-mf2t03`, commits after `9d41f90b`.

| finding | answer | what changed |
| --- | --- | --- |
| B1 | adopted | A fold-specific fit reads every fold's solution. One fold without a solution gives `rooted=False` and `converged=False`, and the estimates that read the fold are withheld |
| B2 | adopted in part | Constant cells no longer switch the check off. A linear program decides per score column, over the rows of the solve. An estimate is withheld when its own column, or one it reads, has no solution. The wish to withhold every other estimate is rejected: the arms' columns are separate, so an estimate whose columns have a solution keeps a valid score equation. A whole-sample mean over a stratum without events keeps its interval, because its own column is fixed by the other rows, and reads `experimental` (since [round 2](implementation-review-r2.md)). The pages now state this rule |
| B3 | adopted | `cv_evaluation=True` carries `separated_score_plugin` |
| B4 | adopted | The Riesz loader accepts and checks `OutcomeFloor` |
| M1 | adopted | The fold-average record combines the floors and solutions of all folds, and each fold record holds its own |
| M2 | adopted | Mediation, dose and blip fits read `experimental` with few events. Mediation and blip fits also do with a declared number. The mediation score table has the pair, events and share moved |
| M3 | adopted | Means and the wrong propensity now vary within each group. The control removes the groups under "auto". Leaving out modifier levels, treatment levels, horizons or followers fails exactly its case |
| M4 | adopted | One witness per item in `test_outcome_floor_witnesses.py` |
| M5 | adopted | All listed tests fixed. The DR-TMLE status: the mechanism alternation has several solutions on that small law. At .9995 the fit did not pass its score check; under "auto" it converges, at a solution where few rows decide the slope, and says so |
| m1 | adopted, another fix | When the 40 Newton steps certify nothing, a linear program decides whether a solution exists |
| m2 | adopted | `architecture-invariants.md` names the two fixed margins |
| m3 | adopted | The page links the floor; the waiver is gone |
| m4 | adopted | `riesz-tmle.md` states the grouping by representer sign |
| m5 | adopted | Holds with B1 |
| m6 | adopted | Release note in `pr-body.md` |
| nits | adopted | Both |

Found while fixing: a regime fit on data with missing treatments failed when it resolved its floor. Rows with a missing treatment now have weight zero in the groups.
