<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqCgia7Y3wny5shHjyvr3WED)_

Row X11 (f4), (j4).

**Claim.** `simulated_confounding` now runs on the compositions of a learned-rule fit that X11
(f4) and (j4) held, with exact witnesses (each cell equals a manual refit of its perturbed table,
with mutation controls), and the placebo of a learned-rule level at a level of the intermediate
reads against an estimated reference instead of refusing. A defect of the shipped level fit is
fixed on the way (R6).

Read first: `src/cleverly/sensitivity/_simulated_confounding_learned.py` (the shared validator
and the comparator freeze), then `src/cleverly/validation/_level_placebo.py`, then
`TMLE._refuse_absent_cells` in `src/cleverly/estimators/tmle.py`.

## What this changes

1. **The shared learned-rule validator** (commit 1). Frozen and relearning replays check the fit
   in one place. Known comparators are frozen at the densities the fit stored, and a stored draw
   that disagrees with the declared comparators refuses (`invalid_declaration`). The value of the
   optimal rule now replays with baseline strata (the rule relearned once per fold, shared by the
   strata) and beside known regimes or a natural course. `SimulatedConfoundingResult` gains the
   public field `rule_replay` (`"frozen"`, `"relearned"` or `None`). The natural-course value
   beside a rule refuses (`invalid_declaration`): it is $E[Y]$, which no common cause moves; its
   contrast with the rule runs.
2. **The level** (commit 2). The learned-rule value at a level of the intermediate replays the
   rules frozen at that level, and the optimal value relearns them; every cell holds $Z = z$.
3. **(f4c)** (commit 3). The frozen learned-rule replay beside known regimes or a natural course.
4. **R6** (commit 4), a fix to shipped behaviour, see the release notes below.
5. **The placebo of a level** (commit 5). On the placebo law every rule's value at level $z$ is
   $E_W E(Y \mid Z = z, W)$, not $E[Y]$. The placebo reads its draws against a TMLE of that value
   with $Z$ as the treatment on $(W, Z, Y)$, under the fit's learners, folds, seeds, report,
   weights and strata, fitted once before any permutation. The reading is descriptive: the
   detail names no null and no degrees of freedom, and `statistic_pvalue` is `None` at a level.
   A stratum with no positive weight at one level of $Z$ refuses the reference before any
   permutation (R3). The defensive build and preflight sources of R3 reach the capability row
   through the request rule `level_reference`; the data source is read in the call only, as for
   every data refusal.
6. **Sweep, pins and docs** (commit 6).

The joint fluctuation of the regime columns (`targeting.build_submodel`) means a comparator cell
beside a learned rule is the joint refit, not a fit of the comparator alone; the witnesses check
the joint refit.

## Release notes (behaviour changes)

- **R6.** A fit at a level $z$ of a binary intermediate that reads an empty (arm, $Z = z$) cell,
  in the sample or in a baseline stratum, or a cell with no observed outcome under `delta=`, now
  refuses with a `DataError` before any learner, instead of returning the outcome learner's
  extrapolation with an interval. Inside a stratum every arm is read; in the sample every arm,
  except that known-regime values and contrasts read only the arms their regimes assign and
  `ey1` / `ey0` read their own arm. A study estimand with `intermediate=z` now fits that level
  only, and equals that level of the two-level fit at `abs=1e-12` (W-r6-5, with strata, with the
  bootstrap). `TMLE.fit` still reports both levels, refuses when either is not identified, and
  names the other level as a fit of its own when it passes. On data R6 admits, a bootstrap
  replicate whose resample empties a cell the fit reads is dropped and counted in `n_failed`, so
  the interval is from the replicates that ran. A replicate that keeps every cell is unchanged.
- **Frozen-replay seeds.** The frozen learned-rule replay of `simulated_confounding` now refits
  each cell with the seeds of the fit's repeats, as the relearning replay already did. An
  unseeded fit with a seeded learner (a random forest) now replays its own learner draws, so its
  zero-strength cell reproduces the estimate; before, each cell drew new learner seeds.
- **Placebo at a level.** `refute(..., tests=("placebo",))` and the default `refute` on a
  learned-rule level at a level of the intermediate now run (they refused before), with a
  descriptive reading and no p-value.

## Evidence

No registered study. A replay cell is one estimate on one perturbed table and carries no
interval; the shipped replays shipped on exact witnesses, and these are the same replays on more
aliases. The placebo of a learned-rule fit prints no verdict (no refuter-calibration row covers
it), and the level placebo keeps that status.

R6 can move a study only if one of its datasets has an empty cell. A check over the generated
data of every registered level study at its recorded seeds, every arm, both levels, with the
$\Delta$ mask (`canonical_cde_tmle`, `cde_tmle_properties`, `learned_rule_intermediate` and its
properties payload, `ovb_limit_coverage` O2, `projection_evidence` cde_4k, and the
`intermediate` setting of `learned_rule_optimal_compositions`), found every cell populated; the
smallest cell held 35 rows (`cde_tmle_properties`). No study is regenerated. The study routing
through `TMLE._fit_levels` gives that level of the two-level fit bit for bit on the shared
nuisances (W-r6-5). Bootstrap resamples of the study data were not checked; a resample that
empties a cell would now be counted in `n_failed` instead of producing a replicate.

Witnesses (section numbers are those of the X11 plan):

- (f4a) strata: `tests/unit/test_optimal_rule_sensitivity.py::TestTheRelearningReplayWithStrata`.
- (f4b) comparators: `TestTheRelearningReplayBesideComparators` in the same file.
- (j4a) frozen at a level: `tests/unit/test_simulated_confounding_learned_rule.py::TestTheFrozenReplayAtALevel`, and the seed witness `test_an_unseeded_frozen_level_fit_replays_with_its_own_seeds`.
- (j4b) relearned at a level: `TestTheRelearningReplayAtALevel`.
- (f4c): `TestTheFrozenReplayBesideComparators`.
- (j4c) placebo: `tests/unit/test_learned_rule_intermediate.py::TestThePlaceboWithAnIntermediate`.
  The reference equals the manual TMLE on $(W, Z, Y)$ bit for bit under either report, with
  weights, by stratum code (with the fit's code 0 being `W2=1.0`), with a labelled treatment and
  over three arms; at $n = 20{,}000$ on a confounded law it lies within 3 SEs of $\theta_z$
  while $E_n[Y]$, the unadjusted mean, the other level's reference, the unweighted reference and
  the marginal reference for a stratum miss it. Mutation: routing a level record through the
  exact-null detail fails W-p4; removing the data check lets the derived fit's learners run.
- R6: `TestTheEmptyLevelCell` in the same file. The two-level fit with the check removed
  reproduces 415fca9 bit for bit on all five witness tables (checked against an archive of the
  base). Mutation controls run by hand (source backed up with its sha256 and restored): dropping
  the $\Delta$ mask, the `ey1` case, relaxing on declared regimes instead of resolved stems,
  removing the call from `_intermediate_preflight`, and fitting both levels in the study each
  fail their witness. In-test controls: the rev 4 arm rule, every arm in the sample.

## Shared tests and allow-lists edited

- `tests/unit/test_capability_row_predicates.py`: the request-rule order pin names
  `level_reference` in place of `learned_rule_placebo`.
- `tests/unit/test_simulated_confounding.py`: the rule-name pins drop `optimal_rule`,
  `learned_rule_level` and `learned_rule_comparators`.
- `tests/unit/test_learned_rule_optimal_compositions.py`, `tests/unit/test_learned_rule_optimal.py`:
  the removed refusals are no longer asserted.
- `tests/unit/_capability_sweep_support.py`: new kinds `optimal_rule_level_study`,
  `optimal_rule_strata_study`, `optimal_rule_natural_course_study`; `simulated_confounding` must
  run on `learned_rule+level`, `optimal_rule_contrast_study`, `learned_rule_contrast_study` and
  `learned_rule_natural_course`; M3 no longer names `learned_rule+level` and
  `optimal_rule+intermediate`, whose default `refute` now runs.
- `tests/unit/test_planned_refits.py`: new level-placebo cases, including a Super Learner reference, pin that `planned_refits` counts the reference's fits and raises its refusal.
- `tests/unit/summary_fixtures/coverage.py`: the learned-rule surface fixture sets `rule_replay="frozen"`, which the reading note now follows.
- `tests/docs_map.py`: `src/cleverly/validation/_level_placebo.py` joins the refutation area.

## Docs

Updated: `user-guide/learned-rules.md`, `user-guide/estimands.md`, `point-treatment-tmle.md`, `validation-methods.md`, `scope-and-refusals.md`, `evidence.md`, `roadmap.md` and `roadmap-delivered.md` ((f4) and (j4) leave the X11 table). Each other page `docs_impact` lists is waived below.

## Checks

- `ruff format --check .` and `ruff check .`: clean. `mypy`: no issues in 282 source files.
- Targeted pytest (no full or fast suite was run in this session):
  - the tests of every module that uses an intermediate, plus `test_planned_fits.py` and
    `test_planned_fits_refit.py`: 4521 passed before two fixes (a vector-treatment guard and
    `_planned_fits`' signature), whose 12 failing tests then passed (25 and 535 passed);
  - `test_learned_rule_intermediate.py` and `test_capability_row_predicates.py`: 624 passed;
  - refutation and learned-rule refusal files (`test_refute_learned_rule.py`,
    `test_refutation_gate.py`, `test_refutation_reference.py`, `test_band_placebo.py`,
    `test_refute_sampled.py`, `test_projection_refutations.py`, `test_refuter_draw_replay.py`,
    `test_refuter_input_reuse.py`, `test_access_summaries.py`, `test_docs_map.py`,
    `test_learned_rule_refusals.py`): 1176 passed, 28 skipped;
  - `test_capability_row_sweep.py` on the learned and optimal kinds: 120 passed; its M8 set: 203
    passed; `test_sweep_coverage.py`: 10 passed; `test_plotting_result_matrix.py`: 1198 passed;
  - the Markdown examples of `conditional-effects`, `data-design`, `estimands`, `learned-rules`
    and the DR-TMLE supported-estimands page: 5 passed; the documentation link, prose and map
    tests: 5732 passed;
  - `pytest -q tests/unit/test_documentation_runtime.py -k population-impact -m slow`: 1 passed.
- `test_bootstrap_resolved_estimands.py` and `test_planned_fits.py` ran unchanged.
- `python -m tests.prose`: no unjudged finding; `--update` left the ledger unchanged.
- `nox -s docs`: succeeded with `-W`.
- `python -m tests.docs_impact --worktree --body-file` on this body: PASS.

Docs-waiver: docs/user-guide/data-design.md: the design declarations and their checks are unchanged
Docs-waiver: docs/user-guide/policies.md: no policy or rule class changes; only replay refusals were removed
Docs-waiver: docs/user-guide/refutation.md: the page never covers a learned-rule level, which learned-rules.md now explains
Docs-waiver: docs/user-guide/sensitivity.md: its table lists no learned-rule replay; learned-rules.md covers the new compositions

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Xubybzoynh4Wv4fyR
