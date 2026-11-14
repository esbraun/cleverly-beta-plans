# X11 PR 2, part (f3) compositions: implementation notes

Branch `x11-pr2` in worktree `/home/user/x11-pr2`, on PR 1 (`f234812`). Not pushed. Commits:

- `70a5e90` Admit the compositions of the optimal-rule value (code and tests)
- `2b5a004` Document the compositions of the optimal-rule value (docs)

Scope: plan rev 2 sections 1 "PR 2", 2.1 to 2.5, 3 "PR 2", 4 "PR 2", 6 (PR 2 docs). No study,
no support rows (T55 comes with the study), no evidence page.

## What was built

`estimands=["ey_optimal_rule"]` / `OptimalRuleValue` now admits:

1. `weights=` (known, and estimated under the conditional reading): target
   $\Psi^w_{d_0^w}(P_w)$.
2. `strata=`: each stratum's optimal value, marginal $\Psi_{d_0}$ as the share mixture.
3. Known regimes (`interventions=`, `reference=`): reports `ey_optimal_rule`,
   `ey_known_regime[...]` and the new `ate_optimal_rule[...]`. Naming `ey_optimal_rule` alone
   with `interventions=` reports all three; an explicit list beside it (`ey_known_regime`
   and/or `ate_optimal_rule`) reports the names it holds.
4. `cross_fit=False`: in-sample TMLE of the full-sample rule.
5. `intermediate=` on the engine, and `OptimalRuleValue(intermediate=z)` on the method layer.

Code (`src/cleverly`):

- `interventions/learned.py`: removed the optimal rows of `_data_refusal` (intermediate,
  weights, strata) and of `learned_rule_scheme_refusal` (in sample);
  `_optimal_configuration_refusal` rewritten (learned-rule names beside the optimal value
  refuse as `INVALID_DECLARATION`; contrast declarations without regimes, name clashes and bad
  `reference=` go through the shared `_contrast_refusal`); new `_family_refusal`
  (`ate_optimal_rule` without `ey_optimal_rule` refuses; also applied to `retarget`);
  `_OPTIMAL_REMEDY` rewritten; `OPTIMAL_CONTRAST_TARGET` added to `CONTRAST_TARGETS`;
  `learned_rule_estimands` resolves the optimal names with known regimes; refusal-table
  docstring renumbered 1 to 10. `LearnedRuleRecord` gains `weighted`, `strata`,
  `known_regimes` (set by `tmle.py` for every learned-rule fit) so `_describe_optimal` names the
  target of each composition; `_describe_optimal` also handles `scheme == "in_sample"` (it
  raised `KeyError` before, unreachable while the in-sample optimal fit was refused).
- `targets/builtin.py`: `ate_optimal_rule` registered (`in_default_set=False`, same arithmetic
  as `ate_learned_rule` through a shared `_learned_column_contrasts`);
  `_OPTIMAL_RULE_CONTRAST_ID` = optimal assumptions + the two known-regime contrast items
  (factored into `_KNOWN_REGIME_CONTRAST_ITEMS`) + a regret-of-the-contrast item;
  `_OPTIMAL_RULE_ID` target sentence and C6 rewritten per composition, C5 states C5a for the
  in-sample fit.
- `estimators/_strata.py`: `ey_optimal_rule`, `ate_optimal_rule` in
  `FOLD_EVALUATED_STRATA_TARGETS`, X28 text updated. `_typing.py`: `ate_optimal_rule`.
  `inference/multiplier.py`: (c2) band refusal text names `ate_optimal_rule`.
- `study.py`: `OptimalRuleValue` docstring (no refusal sentence; intermediate field
  documented). `estimators/tmle.py` docstring updated (also fixed its stale learned-rule refusal
  list, which still named `intermediate=` and estimated weights).
- `_support.py`: unchanged; `_point_families` already keys `P12` whenever `ey_optimal_rule`
  is reported, contrast and known values included, with the `known_regimes` qualifier.

Tests:

- New `tests/unit/test_learned_rule_optimal_compositions.py`: W-f3-id (13 pairs: weights,
  estimated weights, strata fold-evaluated and stacked, known regimes both reports,
  `reference=`, known regimes with strata, in sample, intermediate engine z = 0, 1, method
  layer z = 0, 1; bit-for-bit estimates, curves and records, key differs only in family,
  experimental, nonzero epsilon); W-f3w (gap 0.0537 at the study weight with
  $d_0^w = d_0$; weight $1 + AY$: share 0.347 > 0.3, value gap 0.0277 > 0.025; controls with
  weights in A alone and in (W, Y) keep the rule; a fit at n = 3,000 treats >= 90% of the rows
  in $W_1 \in (-0.7, -0.2)$ weighted and <= 10% unweighted); W-f3s (stratum values differ by
  0.067 > 0.05, mixture equals marginal to 1e-12, ten-fold stratified fit runs); W-f3c (oracle
  identity, learned-contrast and sign mutations, fold-by-fold Gateaux at oracle nuisances with
  a dropped-term control, identification record); W-f3z (gaps 0.00676 > 0.005 and 0.00426 >
  0.003, shares 0.166 and 0.134 > 0.1, and the other level's rule is worse); W-f3n (band skip,
  stratified band control, `simultaneous_bands()` refusals, the declaration refusals, retarget
  refusals, X28 and (j2) kept); W-f3i (in-sample identity, adaptive learner warns, summary,
  method layer); the OVB/benchmark and simulated-confounding refusal for every name of seven
  compositions.
- `tests/discrete_law.py`: oracle branch, names and truths for `ate_optimal_rule`.
- Updated: `test_learned_rule_optimal.py` (refusal class rewritten to the declaration rows),
  `test_learned_rule_intermediate.py` (two tests that pinned (f3)),
  `test_simulated_confounding_attributable.py` (disposition of the new target),
  `test_band_scale.py` (declared bound of the new target).

Docs: `point-treatment-tmle.md` (compositions table, a per-composition passage with the
decomposition, the intermediate table, the refusal table renumbered 1 to 10 and every "row N"
reference fixed in it and `cv-tmle.md`; one stale "rows 11 and 8" from PR 1 corrected to
"rows 8 and 7"), `evidence.md` (new `ate_optimal_rule` row, required by the registry gate,
and a row for the new module), `scope-and-refusals.md`, `user-guide/estimands.md`,
`roadmap.md` ((f3) row now only the sensitivity analyses; the (f) and (j) paragraphs),
`method-evidence/learned-rule-optimal-value.md` (one stale "refuse" cell).

## Deviations from the plan, with reasons

1. Explicit name lists: plan says the caller "may also list" `ate_optimal_rule` or
   `ey_known_regime`; implemented as "an explicit list reports the names it holds", while
   `["ey_optimal_rule"]` alone reports both, mirroring `estimands=None` on the learned rule.
2. `ate_optimal_rule` without `ey_optimal_rule` (e.g. `["ey_learned_rule", "ate_optimal_rule"]`)
   refuses as a declaration rather than silently adding `ey_optimal_rule` or reading the
   learned column under the optimal name. Plan silent; the alternative would mislabel a target.
3. Retarget across the families refuses (plan silent): a learned fit retargeted to
   `ate_optimal_rule`, or an optimal fit to `ate_learned_rule`, would report another target.
4. A contrast declaration without regimes on an optimal fit now refuses as
   `INVALID_DECLARATION` (the shared learned-rule text) instead of the old X11 (f3)
   implementation gap, since the composition itself is admitted.
5. Record fields `weighted`, `strata`, `known_regimes` were added to `LearnedRuleRecord` (plan
   says only "summary lines name the target"); the record had no other way to know the setting.
6. No `roadmap-delivered.md` entry: (f3) is not finished (sensitivity analyses remain until
   PR 3). The delivered line belongs to PR 3.
7. `hard-stop-review.md` not edited: its line 179 cites (i) to (n), not (f3); nothing stale.
8. W-f3w joint-weight law uses $c = 1$ (floors computed at the RM30 grid of 4,001 points).

## Commands and results

All with `PYTHONPATH=/home/user/x11-pr2/src /home/user/cleverly-tmle/.venv/bin/python -m pytest
-q -n 2`, `cleverly.__file__` confirmed under the worktree:

- learned-rule optimal, compositions, intermediate, refusals, compositions, contrast, strata,
  in-sample, EP, registry, band scale, fold-evaluated cluster refusal, Gateaux contrast,
  simulated confounding (attributable, learned rule), persistence: 894 passed before the last
  two fixes (registry evidence row, attributable disposition), then the affected subset plus
  doc links and roadmap layout: 5326 passed.
- `tests/unit/test_method_evidence.py -k "optimal or Grid or Quoted"`: 1802 passed, 155
  skipped. (The full file takes longer than 10 minutes at `-n 2` and was not run whole.)
- documentation prose and API, strata, in-sample, band scale, Gateaux contrast, cluster
  refusal: 441 passed.
- `ruff format .` (one file reformatted, the new test module), `ruff check src tests`: clean.
  `mypy` on the seven changed `src` files: clean.
- `python -m tests.prose`: no unjudged finding after shortening one paragraph;
  `--update` left `tests/prose-report.md` unchanged (22 findings, 0 undecided).
- `sphinx-build -W --keep-going -b html docs` (the `nox -s docs` command, run with the shared venv): exit 0, no warnings.

## Open issues

- The study `learned-rule-optimal-compositions` and its T55 rows (plan section 5) are not built;
  every composition reads experimental until then.
- The OVB and simulated-confounding refusal (`OPTIMAL_RULE_SENSITIVITY_REFUSAL`) is unchanged and
  pinned for every new composition; PR 3 replaces it.
- The full fast suite was not run (instructions); a CI run should cover it.

## Review fixes (impl-review-pr2.md)

- M1: the contract is stated, not detected. The C6 items of the learned-rule and optimal records,
  the optimal summary's weighted sentence and the `point-treatment-tmle.md` weights passage (new
  bullet "Weights with known treatment probabilities") say that `treatment_probabilities=` beside
  `weights=` is read as $P_w$'s mechanism $g_w = g_0 E[w \mid a, W]/E[w \mid W]$, which equals
  $g_0$ only for a weight in $W$ alone, and that with a weight in $A$ or $Y$ g is estimated. No
  cheap exact detection exists (a weight column cannot be shown free of A and Y from the data),
  so no heuristic was added. $1 + AY$ appears in docs only with estimated g. No registered row
  changed. **Out of this row:** the general defect (any weighted fit with known g and a weight
  that depends on A or Y, lost double robustness) predates (f3) and will be reported as a
  separate Fix candidate.
- m1: `test_the_fit_lands_on_the_weighted_optimal_value`, estimated g, $1 + AY$, n = 40,000,
  seed 100 (about 0.4 s per fit): psi 0.6909, SE 0.0030, more than 5 SE above
  $\Psi^w_{d_0} = 0.6624$ and within 3 SE of $\Psi^w_{d_0^w} = 0.6901$; the unweighted fit on the
  same rows must land within 3 SE of 0.5771. Probe over 8 seeds at 40k: 6.4 to 10.9 SE above
  $\Psi^w_{d_0}$, |z| against the truth at most 2.6.
- m2: the target sentence now states when the rule equals d0 (weight free of Y; with a binary
  outcome also a weight in (W, Y)) and when it can differ (a weight joint in A and Y, or in Y
  with a continuous outcome); the summary sentence says "can differ" with the same cases.
- m3: `_family_refusal` refuses every optimal-family name (`ey_optimal_rule` included) on a fit
  that does not name `ey_optimal_rule`, with a message that no longer says the name is missing
  from the request. Test `test_a_learned_fit_retargeted_to_the_optimal_value_refuses` covers
  `("ey_optimal_rule",)` and `("ey_optimal_rule", "ate_optimal_rule")`.
- m4: the tautological sign control is gone. `test_control_the_flipped_fit_is_the_negated_contrast`
  fits the exact law with `reference="learned rule"` and checks the point is minus the forward
  fit's and each fold curve is minus the unflipped Gateaux derivative while missing it by more
  than 1e-2. The oracle comparison of the learned-rule contrast is kept and labelled as an oracle
  check. W-f3s gained `test_the_fit_lands_on_each_stratum_optimal_value` (n = 40,000, seed 200:
  each stratum within 3 SE of its quadrature value, fitted gap more than 5 SE of the difference
  and within 3 of 0.067). The quadrature margin and the share mixture are now described as
  checks of the quadrature, not witnesses of the code (module docstring updated).
- m5: a frozen replay of an optimal fit now names the weights and the strata
  (`_replay_composition`), with a test.
- M2: kinds `optimal_rule` (known g), `+weights`, `+strata`, `+known_regimes`, `+in_sample`,
  `+intermediate`, each must_run `_LIVE`, after `learned_rule`. M1's fails_on gains all six
  (the learned-rule tilt refusal, signature unchanged). M3's fails_on gains
  `optimal_rule+intermediate`, and its signature gains the genuine X11 (j4) refusal "the placebo
  has no exact null for 'ey_optimal_rule[learned rule]'. The fit holds the intermediate at a
  level z". Expect a trivial conflict with the coordinator's PR 1 kinds
  (`learned_rule+estimated_weights`, `learned_rule+level`) in KINDS and M1/M3/M8.

## Study declaration: `learned-rule-optimal-compositions`

Files (x11-pr2): `tests/studies/_learned_rule_optimal_compositions_law.py` (laws, quadrature
truths and bounds, fits, rule-L4 harness), `tests/studies/learned_rule_optimal_compositions.py`
(record, primary), `..._properties.py` (cells, verdicts), `..._pilot.py` + `..._pilot.csv` (sizing
pilot), `tests/canonical/learned_rule_optimal_compositions/` (`regenerate.py`, README),
`tests/unit/test_learned_rule_optimal_compositions_design.py` and `..._harness.py`. Not in the
register (`registry.py`), no descriptions, no method-evidence page, no T55 rows: those come with
the registering change after the run. `learned_rule_run.declared_sample_seeds()` and every
sibling X11 design test's study list now include the study. `_learned_rule_intermediate_law.harness`
gained an `estimand=` keyword (result-neutral).

Deviations from plan section 5:
- In-sample lean: no separate cell. It is the `in_sample` calibration cell's published
  `rule_value_standardized_bias` (bias against Psi_{d_n}); pilot +0.225 SD.
- Primary count 3,200 (not >=1,000 floor): with nine parameters and regret biases up to 0.145 SD
  the family pass needs 3,200 (0.957; 2,800 gives 0.935).
- Calibration 8,400 per setting (plan budget 10,000-13,200): arm-pooled rule on a 2,000-draw
  pilot, pooled SE ratio 1.006, tau 0.013, family-wise 0.955. The per-arm rule
  (`per_arm_replicates`) finds no R at pilot 2,000 (strata_s1 at 1.028).
- Target control: gap 3.40 SE confirmed; power at 1,200 draws ~1 (design test, SE x 1.07).
- Budget: fits are 0.03-0.40 CPU-s each, not 1-2 s. Total ~3.6 CPU-h for 59,200 draws.
- Support rows: the weighted and intermediate fits carry no `weighted`/`intermediate`
  qualifier; rows declare `weighting=('fixed',)` and `missing=('intermediate',)`, which a design
  test checks against fitted keys.
- Record seed searched (steps of 10) until no sample seed is shared with another X11 study or a
  committed X11 pilot.

### Design review amendments (design-review-pr2.md, verdict amend)

- M1: the in-sample row declares `options={"outcome_learner_family": "parametric",
  "treatment_learner_family": "known"}` (the known-g fit keys `known`, not T43's `parametric`).
  `SUPPORT_ROWS` are now `point_row` keyword arguments; the design test builds each row and
  asserts `key.is_covered_by(row.key)` with options and qualifiers equal for every fitted key,
  both intermediate levels included, plus a mutation (the bare in-sample row differs on options).
- M3, fix (ii): weight `1 + A Y` (c = 1, W-f3w's `JOINT_C`), with `g_w = g0(1 + Qbar0(1,W)) /
  (1 + g0 Qbar0(1,W))` passed as `treatment_probabilities=`. `Qbar_w(1)` has odds 2x RM30's, so
  the interaction logistic learner stays correct and `d0^w = 1{W1 > -0.1 - log 2}`. Truth
  0.690108 (bound 0.604640). The target family now has two cells on the same 1,200 draws:
  `target_gap_control` vs unweighted Psi_{d0} = 0.577115 (8.36 SE) and `unweighted_rule_control`
  vs Psi^w_{d0} = 0.662385 (2.05 SE; power >= 0.90 even at SE x1.07 and -0.5 SE bias). The
  weighted row carries a limits sentence naming Fix-16. Re-piloted on streams
  `se_ratio_pilot_ay`/`_folds`: SE ratio 0.983, coverage 0.9415, bias -0.160, 0.171 CPU-s.
- M2: calibration sized on the joint family (arm-pooled SE family x nine coverage legs): 8,400
  gives 0.933, 9,600 gives 0.952 but 0.949 under a T46-style stress (pooled mean one pooled SE
  adverse, coverages one SE adverse, known), so 10,000 (0.957; stressed 0.954).
- Primary re-sized on the new pilot: 4,400 (0.960; 4,000 gives 0.949), the weighted bias -0.160
  binds.
- m1/m6: every truth and bound by `scipy.integrate.quad` split at the rule threshold; an
  independent quad (root-searched weighted threshold) in the design test checks all truths.
  Changed: weighted (new law); bounds strata_all/in_sample 0.664444, s0 0.925806, s1 0.950968,
  contrasts 0.650760/0.708934, z0 1.120875, z1 0.882349. Other truths unchanged at 6 dp.
- m2: `initial_estimate` filled for strata (fold means within W2) and contrasts
  (`_learned_rule_contrast_law.untargeted`); the weighted value reads weighted fold means.
- m3: 73,200 fits, about 4.7 CPU-h (pilot process seconds, harness included).
- m4: blind spots stated in the record docstring and README; `unnormalised_curve_control` added
  to both stratum labels (same fit, SE ratio ~0.5, fails by construction, no extra draws).
- m7: pooling caveat in README and the count comment: strata_s1 one pilot SD high passes its SE
  leg with ~0.79 at 10,000.
- Seeds: the larger counts made two within-study collisions across settings (rule L3 groups by
  law label only); record seeds re-searched (see the record comment).
- m5: full smoke `regenerate --replicates 4 --jobs 2 --allow-failures --output <scratch>
  --property-harness-check 3`: exit 0, 32 s wall; 7 artefacts + manifest, `harness.csv.gz` 36
  rows; `initial_estimate` finite for every parameter; property harness check 93 rows, all 31
  cells x 3, target controls read 0.577115 and 0.662385; rule agreement 1 everywhere, 0 solver
  warnings; the 9 performance tests fail at 4 replicates (expected). Recorded in the README.
- Seeds: RESAMPLING_SEED 20277912 -> 20283472 (SEED unchanged 20277921). The regimen-LTMLE design
  test's refused-candidate clash count became a floor (`>= 4`; the new seeds add a fifth).
