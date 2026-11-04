# X11 G (part (c)) implementation notes: the learned rule beside known regimes

Branch `x11-pr-g` (worktree `/home/user/x11-pr-g`, on 582d80c: main with F1 registered, plus F2
part (a)). Plan: `X11-wave2-plan.md` rev 2.1, section 4, with plan-review finding 5 and the rev 2
re-review. The study `learned-rule-contrast` is **not** declared; every fit with known regimes
reads experimental (no P11 row declares the new `known_regimes` qualifier). No
learned-rule-in-sample or learned-rule-stacked study file or committed artifact was touched.

## What was built

- **Estimator.** `TMLE(learned_rule=..., interventions=[...])` runs. `_regimes` builds the learned
  column (code 0, with `fold_rules` and the margin) and appends `RegimeSet.evaluate(interventions)`
  as codes 1..K (`_learned_rule_regimes(..., known=, reference=)`), so the shipped regime
  fluctuation targets every column on the same folds (one epsilon per column). No new submodel,
  fluctuation or influence curve. `freeze_learned_rule`, `learned_rule_split`,
  `stacked_fold_estimates` and `learned_rule_truth` already read column 0 only and are unchanged.
- **Targets** (`targets/builtin.py`, axis `learned_rule`, group `regime`):
  - `ey_learned_rule` now builds code 0 only (it looped every code).
  - new `ey_known_regime[K]` (identification `_REGIME_ID`): each known regime's value.
  - new `ate_learned_rule[learned rule vs K]`: one contrast per known regime, rule minus regime;
    with `reference=` naming the rule, `ate_learned_rule[K vs learned rule]`, regime minus rule.
    New identification `_LEARNED_RULE_CONTRAST_ID` = learned-rule assumptions + regime
    positivity + the joint-asymptotic-linearity step stated as the package's step.
  - Both new names in `_typing.EstimandName` and `_strata.FOLD_EVALUATED_STRATA_TARGETS`.
  - `learned_rule_estimands` (learned.py): drops the two contrast targets from the default /
    `"all"` list without `interventions=`, and always puts `ey_learned_rule` first (the record
    reads its psi; a contrast-only list used to KeyError).
- **Reference.** `TMLE._reference_learned`: code 0 when `reference=` names the rule (or no known
  regime), else 1 (contrast target reads "rule minus each regime"). `_reference_arm` routes the
  learned-rule axis there.
- **Refusals** (`learned_rule_configuration_refusal`, row 2 rewritten):
  - `policies=`, `incremental=`, `msm=` -> `IMPLEMENTATION_GAP`, X11 (c2), remedy: fit the value
    without them, the other target in its own fit.
  - arm estimand (`ate`, ...) -> `API_REDIRECTION`, remedy `interventions=[Static(1)]`,
    `estimands=None`, read `ate_learned_rule[...]` (run as written in the refusal tests).
  - `ey_regime` / `ate_regime` -> `API_REDIRECTION` naming `ey_known_regime` / `ate_learned_rule`.
  - `_contrast_refusal` (`INVALID_DECLARATION`): `reference=` or a contrast target without
    `interventions=`; `reference=` naming a known regime (every contrast reads the rule; a
    contrast of two known regimes is a regime fit of its own); `reference=` naming nothing; a
    known regime with the rule's name.
  - Band: `LEARNED_RULE_BAND_REFUSAL` (`INFERENCE_GAP`, X11 (c2)), raised in the preflight before
    any learner when the band would hold two or more estimates (`learned_rule_band_refusal`).
    The comment at the construction site is updated (several estimates reach it on a
    learned-rule fit only with strata).
- **Support key.** Qualifier `known_regimes` whenever `learned_rule` and `interventions` are both
  set (`_support._point_key`), so `T24`, `T37.*`, `T38`, `T39.*`, `T42.*` never cover a
  contrast fit. Comment added in `_support_rows.py`.
- **Omitted-variable bound.** `axis_parameters` lists `ey_known_regime[K]` as a regime parameter
  of its column; `_combined_rule_regimes` keeps the known columns; `ey_known_regime` joins
  `AXIS_ESTIMANDS`. The bound of each value runs (learned value as the point bound, known value
  as a regime bound with limits). `ate_learned_rule` refuses by name (`IMPLEMENTATION_GAP`,
  X11 (n2)), remedy: bound each value.
- **Refute.** `_placebo_null` reads a learned-rule *level* (the rule or a known regime) against
  E[Y] and a contrast against 0 (it read every estimate of a learned-rule fit against E[Y]);
  `_learned_rule_stratum` matches the stratum alias of any reported marginal name.
- **Frozen-rule replay / simulated confounding.** The replay copies the estimator, so it keeps
  `interventions=` and carries the known columns (tested: all three estimates reproduce).
  `simulated_confounding` of a learned rule is CausalStudy-only, and the method layer has no
  spelling for known regimes beside `LearnedRuleValue`, so it cannot meet a contrast fit.
- **Docs.** `point-treatment-tmle.md` "Contrasts with known regimes" (h4 under Learned rules,
  links via `#learned-rules`), row 2 of the refusal table, the bound paragraph; roadmap X11:
  (c) row removed, (c2) row added, intro "(b), (c2) and (d)", the hard-stop sentence moves to
  (c2), a shipped paragraph for (c), (n2) gains the contrast bound, milestone row B5 reads (c2);
  F27 lead sentence and E-value row; `scope-and-refusals.md` learned-rule row; `evidence.md` row
  for the new test file; `index.md` row 27; `hard-stop-review.md` F17 (d) -> X11 (c2); user guide
  `estimands.md` one paragraph (engine spelling, experimental, the joint step). TMLE and
  LearnedRule docstrings, learned.py module docstring. `python -m tests.prose`: no new gated
  finding, ledger unchanged after `--update`.

## Deviations from the plan

1. **Parameter names.** The plan says "the parameter names follow" without naming them. Targets
   partition by axis, so `ey_regime` cannot appear on a learned-rule fit. I added
   `ey_known_regime` and `ate_learned_rule` on the learned-rule axis; `ey_regime`/`ate_regime`
   requested there redirect to them.
2. **Contrast set.** Each contrast reads the learned rule: rule minus each known regime by
   default, each known regime minus the rule with `reference=` naming it. `reference=` naming a
   known regime refuses (it would ask for known-vs-known contrasts, which a regime fit gives).
   The plan's text admits `reference=` naming the learned rule and is silent on the rest.
3. **Learned value always reported.** A contrast-only `estimands=` list gets `ey_learned_rule`
   added in front (record and contrasts read it).
4. **Band refused at the preflight, raised, not skipped.** `simultaneous` defaults to True, so a
   default contrast fit needs `simultaneous=False`. This follows the `repeats` precedent
   (`refuse_after_repeats` also raises on the default). Alternative: skip silently with a
   summary note, as for fits without inference. Open question 3.
5. **Method layer not extended.** `CausalStudy` / `LearnedRuleValue` have no way to declare known
   regimes; G ships on the engine only (user guide says so). No refusal needed, as nothing can
   request it.
6. **Cor 3 D_g check.** I could not read JCI Corollary 3's printed $D_g$ (no source text in the
   workspace). The docs state the projection argument as conditional ("if Corollary 3's $D_g$ is
   the projection on $T_g$") and say the conservative claim on that route is **not made**. Per
   the plan-review fix, the `misspecified_limit` contrast cell should then report, with the
   reason "Cor 3's $D_g$ form not read", unless the study design reads it first.
7. **W-c4 mutation.** The plan's "fold-misaligned mutation" is implemented as curves misaligned
   by one row (SE x 2.28). A known curve taken from a fit on another split moves the SE by only
   1.8% (the known regime's curve barely depends on the folds), too weak to declare, so it is not
   committed.
8. **Bound of known values runs** (the plan: "the bound of each value runs") with regime limits
   that resolve through the registry as descriptive; the stacked report, strata and repeats keep
   the fit-wide learned-rule bound refusals for every name, known values included.

## Witnesses (`tests/unit/test_learned_rule_contrast.py`, 51 tests)

Fixture: `law_frame(203, 1)`, misspecified outcome learner, 5 unequal folds, both epsilons
> 1e-2 (observed -0.37, 0.25), beside `Static(1)`.

- W-c1: contrast point = learned - known (1e-12); contrast variance = $V^{-2}\sum_v n_v^{-2}
  \sum (D_L - D_K)^2$ with both curves rebuilt longhand from the targeted fit (rel 1e-12, also
  each value's variance); stored curve rescaled = $D_L - D_K$ (1e-12); stacked: curve =
  difference, variance = `influence_variance` of it; `reference="learned rule"` flips sign only;
  two known regimes give two contrasts in order.
- W-c2: `SignStub` cross-fitted, fold-evaluated and stacked: same folds and regime densities as
  `TMLE(interventions=[Rule(1{W1>0}), Static(1)], reference="always 1")`; every value, contrast,
  variance and curve equal (observed exactly 0 difference); epsilon nonzero (max 0.097). Bound:
  known value = regime bound incl. `ci_lower/ci_upper` (rel 1e-10); learned value = rule's point
  bound, limits refused; contrast bound refuses with X11 (n2).
- W-c3: `repeats=4`: each of the three names = mean of the four single-split fits at the split
  seeds (exact); contrast curve = difference of mean curves; the known regime fitted alone with
  `repeats=4` reports the median of its four splits, and |median - mean| of the contrast fit's
  known value is > 1e-3 (observed 0.0021); `repeats=2` with `id=` keeps row 9 before any learner.
- W-c4: se_C > 5 |se_L - se_K| (observed 11.7x); se_C < 0.7 sqrt(se_L^2+se_K^2) (observed 0.44);
  mutation: $D_K$ rolled by one row raises the SE by > 1.5x (observed 2.28x).
- W-c5: both columns' fold-average scores < 1e-10 (observed ~1e-17); the initial fit leaves both
  > 1e-2 (0.085, 0.022); the learned-column-only fluctuation (a fit without `interventions=`)
  leaves the known score at 0.050 > 1e-2.
- Label: fold-evaluated and stacked: the lone fit reads supported, the contrast fit keys
  `known_regimes`, same family, every estimate experimental with no row; in-sample contrast keeps
  the learner-family options; fold targeting (both reports) runs experimental.
- Compositions: weights (key `fixed`, identity), clusters (`clustered`, qualifier, experimental),
  strata under both reports (each stratum contrast = stratum learned - stratum known).
- Band: refuses before any learner with `LEARNED_RULE_BAND_REFUSAL`; remedy runs; one estimate
  builds no band and runs; contrast-only list reports the value first.
- Other surfaces: frozen-rule replay carries the known columns and reproduces all three
  estimates; `_placebo_null` = E[Y] for both levels and 0 for the contrast (nonzero witness:
  E[Y] > 0.1), and the placebo run of the contrast centres near 0; the record describes the
  learned column (treated shares equal the lone fit's); round trip keeps names and regimes.
- `test_learned_rule_refusals.py`: row-2 parametrization rewritten (reference alone, arm
  estimand, contrast target alone, reference naming a known regime, unknown reference, name
  clash, three axes, `interventions=` + `msm=`), admission test, the copied-estimator test now
  sets `incremental=`, a test that runs the `Static(1)` remedy, and the remedy-ending tests.

Library mutations run by hand (not committed), each against the new file: `flip = False` in
`_ate_learned_rule` (1 failure), contrast curve = learned curve only (8), no `known_regimes`
qualifier (7), placebo reads every learned-rule estimate against E[Y] (1), contrast bound not
refused (1).

## Tests run

Commit 2a29825 on `x11-pr-g`.

- `tests/unit/test_learned_rule_contrast.py`: 51 passed.
- All `tests/unit/test_learned_rule*.py` + `test_support_key.py` + `test_support_rows.py` +
  `test_summary_coverage.py` + `test_refute_learned_rule.py` +
  `test_simulated_confounding_learned_rule.py` + `test_datasets_treatment_rules.py`: 1,235 passed.
- `test_documentation_links.py`, `_prose.py`, `_api.py` with the contrast and refusal files:
  3,998 passed. `test_capability_row_sweep.py -k learned`: 11 passed (full sweep not run).
- ruff check, ruff format --check, mypy (191 files): clean. `python -m tests.prose`: no new
  gated finding; `--update` leaves the ledger unchanged.
- `sphinx-build -W --keep-going`: exit 1 with 300 warnings, every one an unresolved
  `python:`/`sklearn:` reference (intersphinx inventories not reachable through the proxy); no
  other warning.

## Open questions for the study design

1. **Cor 3's $D_g$.** Read the printed Corollary 3 before declaring. If $D_g = -\Pi(D^* \mid
   T_g)$ (or the remainder form gives that projection), the `misspecified_limit` cell against
   `Static(1)` can gate and the docs' conditional sentence becomes a claim; otherwise it reports
   with reason "Cor 3's D_g form not read" / "differs".
2. **Rows.** The study rows must declare the `known_regimes` qualifier. Which reports? The plan's
   cells are at n = 2,000; the gated learned-rule rows are fold-evaluated (`T24`) and stacked
   (`T42`). Decide whether the contrast study runs one report or both, and whether a row should
   also cover the `ey_known_regime` values (same fit) or only `ate_learned_rule`.
3. **Band default.** Keep the preflight raise (users must pass `simultaneous=False`), or skip the
   band silently with a summary note? The raise is explicit but makes the default call refuse.
4. **Invalid inference control** $|se_L - se_K|$: on the unit law it is 11.7x too small, so it
   should under-cover strongly; the pilot must still check its power at the study law. The
   independent SE (diagnostic) is 2.3x too wide here.
5. **Truth.** The plan's truth is the refit fold-rule truth minus $\Psi_K$ by quadrature;
   `_learned_rule_law` and `learned_rule_truth` read column 0 and need no change, but the study
   harness needs $\Psi_{Static(a)}$ on the grid.
6. **Static(0) cell.** Against `Static(0)` the contrast is the rule's gain over treating nobody;
   on the `non_exceptional` law check it is not near-degenerate (the rule treats ~half).

## Review fixes

Against `X11-G-impl-review.md` (APPROVE WITH CHANGES), on branch `x11-pr-g` after 2a29825.

### Should-fix

1. **Band (finding 1, deviation 4, open question 3).** Adopted the reviewer's recommendation,
   the Student t precedent:
   - The preflight raise and `LEARNED_RULE_BAND_REFUSAL` / `learned_rule_band_refusal` are gone.
     At the band's construction site the fit skips the band when any banded estimate's stem is
     `ey_known_regime` or `ate_learned_rule` (`known_regime_estimates`,
     `inference/multiplier.py`), stratum aliases included.
   - `summary()` prints `NO_KNOWN_REGIME_BANDS` (`_inference_status.py`) in Settings, through
     `_band_settings`, as it prints `NO_T_REFERENCE_BANDS`. **Deviation:** the line does not name
     "X11 (c2)". The summary contract (`test_summary_contract.py:_check_internals`) forbids
     roadmap ids and `docs/roadmap.md` in every summary, and no summary line names one (the t
     line names no F28 either). The line states the reason in words and points to
     `simultaneous_bands()`, whose refusal names X11 (c2).
   - `simultaneous_bands()` refuses those estimates with `KNOWN_REGIME_BAND_REFUSAL`
     (`inference_gap`, roadmap X11), checked in `_checked_items` beside the t-reference refusal,
     so `median_bands` refuses too.
   - The stratified learned-rule band keeps working when `interventions=` is declared but only
     `ey_learned_rule` is requested: the skip reads the estimates, not the declaration (note 8
     resolved this way; tested).
   - Also found: the preflight `refuse_after_repeats` band guard (`len(estimands) > 1`) would
     have raised the *median* refusal on a default contrast fit with `repeats=2`. The guard is
     now skipped for learned-rule fits, as the construction-site guard already was (the mean is
     linear); tested with the defaults.
   - `simultaneous=False` removed from the user guide, the TMLE docstring, the
     point-treatment-tmle composition table (now describes the skip), the roadmap (c2) row and
     shipped paragraph.
   - Tests with the constructor's defaults (`simultaneous=True` asserted): the default fit
     skips and says why; the stacked report and `repeats=2` skip; strata beside known regimes
     skip; the learned value's stratified band runs; a lone stratified fit's band runs
     (control); `simultaneous_bands()` refuses four subsets and a stratum alias; the arm remedy
     and both `ey_regime`/`ate_regime` redirection spellings fit as written with defaults.
2. **`dr_condition` (finding 2).** Now conditional: "if Corollary 3's D_g term is the projection
   of D_j on the mechanism's tangent space, ... would be conservative; that form of D_g is not
   checked (X11 (c))".
3. **Refusal index (finding 3).** The band left the `implementation_gap` row of
   `scope-and-refusals.md` and has its own `inference_gap` row beside the t-reference band row,
   describing the skip and the `simultaneous_bands()` refusal.
4. **Experimental reason (finding 4).** The support reason now names the qualifiers that differ:
   `differing on qualifiers (known_regimes)` (`_support.support_for`, symmetric difference of
   the key's and the nearest row's qualifiers). `plain_support_reason` maps each through the new
   `vocabulary.SUPPORT_QUALIFIERS` ("the fixed rules reported beside the learned rule",
   "clusters of unequal size", "a rule learner", "baseline strata", "a known treatment
   mechanism"); a bare `qualifiers` keeps the old generic text. Summary test on a contrast fit.
   This changes the reason text of every fit whose nearest row differs on qualifiers; no test
   or committed artifact pins that text (the sweep and support tests pass).
5. **`retarget` (finding 5).** `learned_rule_retarget_refusal` (learned.py) runs in
   `_retarget_detailed` after the off-axis check and raises `_contrast_refusal` with the
   requested names; tested for both targets, and the refusal equals the constructor's.
6. **Composition-order docstring (finding 6).** Row 2 is now three lines (another axis, X11
   (c2); an arm estimand or `ey_regime`, a redirection; a contrast declaration, a declaration),
   and a paragraph after the table says the band is no row: the fit skips it and
   `simultaneous_bands()` refuses.

### Notes

7. **Repeats note.** `repeated_splits_mean_known` replaces the mean note on a fit with known
   regimes: the learned value and each difference have a target per split, a fixed rule's value
   has the same target in every split. Tested against the lone fit's note.
8. Resolved by 1.
9. **Witness gaps.**
   - Row-2 parametrization gained `ey_regime` and `ate_regime` with `interventions=[Static(1)]`
     (the constructor's `API_REDIRECTION`), and the redirection remedy runs as written.
   - Known-regime stratum placebo: on `_strata_frame()` of `test_learned_rule_strata.py`
     (stratum outcome means differ by more than 0.2, asserted), `_placebo_null` of
     `ey_learned_rule[...][S=s]` and `ey_known_regime[...][S=s]` is the stratum mean and of
     `ate_learned_rule[...][S=s]` is 0.
   - Stratum (both reports) and weighted contrasts now check the curve (difference, 1e-14),
     a nonzero curve gap (> 1e-2), and the variance (fold-evaluated `sum c^2 / n^2`, stacked
     `influence_variance`, rel 1e-12).
10. **W-c4 docstring** says it is a power check and W-c1 is the pairing witness.
11. **Row 2 wording.** "redirections (`api_redirection` ...) or declaration errors
    (`invalid_declaration`)".
12. **User-guide paragraph** rewritten for the data-scientist reader: names `TMLE` rather than
    `CausalStudy` and why, says `Static(1)` treats everyone, and "the interval of the difference
    uses the correlation between the two estimates, measured on those rows"; no
    `simultaneous=False`.
13. **Summary.** Method details gains a line naming the fixed rules, that each targets a fixed
    value on the same folds and models, the direction of each difference (flips with
    `reference=`), the correlation sentence, and that the confounding bound runs for each value,
    not a difference. Assumptions keeps a pointer: when the bare `omitted_confounding`
    capability is deferred on `estimand`, the new `SENSITIVITY_POINTER_ONE_ROW` names
    `omitted_confounding(estimand=...)`. That also adds the pointer to other several-row fits
    whose bound is deferred on the estimand (a regime fit, for one); it is true there too.
    Not done: "What each row estimates" prints the raw names for the regime and learned-rule
    axes (`_target_name` reads `parameter_keys`, empty on these fits, and the assumption list
    of a fit with no study is empty for the same reason). That is pre-existing for every
    regime-axis fit, not G's, and is left for a summary change.

### Open question 5 (truth), done now

`tests/studies/_learned_rule_contrast_law.py` (a new law module, following the
`_learned_rule_in_sample_law.py` precedent so the recorded `_learned_rule_law.py` is unchanged):
`static_value(arm, law)` is $\Psi_{Static(a)} = E\,\bar Q_0(a, W)$ by the RM30 trapezoid rule
(`rule_value` on `fixed_rule_grid`); `contrast_truth(result, learner, law, arm, column=,
reference_is_rule=)` returns the harness truth, the known value and their difference, after
checking the column is `Static(arm)`; `estimator`/`fit` build the RM30 estimator beside
`Static(a)` with the constructor's defaults. `tests/unit/test_learned_rule_contrast_truth.py`
(16 tests): closed form on `non_exceptional` (1e-8); Monte Carlo of $Y^a$ on both laws (400,000
draws, 4 SE); the contrast truth equals harness minus static value, sign flip under
`reference_is_rule`; Monte Carlo over the refitted fold rules (4 SE); a mismatched column
refuses (control).

Values for the declaration (Q6's nonzero witness), the best rule $1\{b(W) > 0\}$:

| law | $\Psi_{d^*}$ | $\Psi_{1}$ | $\Psi_{0}$ | $d^* - 1$ | $d^* - 0$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| `non_exceptional` | 0.57711 | 0.53162 | 0.51218 | 0.04550 | 0.06494 |
| `misspecified_limit` | 0.56025 | 0.51083 | 0.51218 | 0.04942 | 0.04807 |

(The learned rule's truth per replication is the refit fold-rule value, not $\Psi_{d^*}$.)

### Left for the study design

- **Q1, Corollary 3's $D_g$.** Not read; the registry text and docs stay conditional. The
  `misspecified_limit` cell reports with reason "Cor 3's $D_g$ form not read" unless the study
  design reads it.
- **Q2, rows and reports.** Not declared. The reviewer's recommendation stands: rows with the
  `known_regimes` qualifier for both reports, fold-evaluated primary, all three names gated on
  the same replications.
- **Q4, invalid-inference control pilot.** Not run; a 200-replication pilot at the study law
  and n = 2,000 before declaring the must-fail threshold.
- Q6's optional near-degenerate cell: not added.
