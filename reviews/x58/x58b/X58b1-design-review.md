# X58b1 pre-queue design review: `ctmle-oat-per-arm-parametric-crossfit`

Reviewed 2026-10-16. Code: `/home/claude/wt-x58b1`, branch `x58b1`, head `b8894bd8`
(`origin/claude/project-thread-qm2csl`). Spec: `X58-plan.md` section 13 (rev 3.1), with the
section 12 lessons. Pilot: `reviews/x58/x58b/pilot/` (`declared_report.log`, `step2_report.log`),
raw parts in `/home/claude/x58b1_declared_parts` and `/home/claude/x58b1_step2_parts`.
No code was edited, and the declared study was not run.

## Verdict

| grade | count |
| --- | --- |
| BLOCKER | 0 |
| MAJOR | 1 |
| MINOR | 7 |
| NIT | 5 |

**Declare after M1 is fixed**, and preferably also m2, m3 and m4. These four change declared values
or the design test, so they must land before the declaration commit. m1, m5, m6, m7 and the
NITs change test metadata, support-row text or docs only. They can land with the results, and
none of them needs a regeneration.

The cells, the controls, the truths, the seeds, the budgets and the RM39b2 wiring are correct.
The declared-size pilot rows, summarized by the study's own `summarize_properties`, give 32 of 32
verdict rows `passed = True` and `property_passed = True`. Both shipped-curve controls read red
on the declared side.

## Checks run

| check | how | result |
| --- | --- | --- |
| design unit test | `pytest tests/unit/test_ctmle_oat_per_arm_parametric_crossfit_study_design.py` | 25 passed, 9 s |
| study verdicts on the declared-size pilot rows | pilot parts through `props._assemble` and `props.summarize_properties` | 32/32 rows pass, the cell set equals `STUDY.property_cells` |
| exact-law truths and ratios | `oat_parametric_quadrature` at 20, 30 and 40 nodes | `psi*` and the SDs stable to `1e-8`; see check 4 |
| seed overlap | every property seed of the study, the pilot and X58a, over the full budgets | see check 6 |
| clause bindings | `property_differential.judge` on the pilot rows, for the 8 rows of `clause-bindings.csv:519-526` | 7 decisive, 1 not (m1); rules agree with the study (`wrong` empty) on every kind run |
| primary-phase pass probability | 20,000 bootstrap resamples of the 15,200 `crossfit_1500` pilot replicates (same law, `n`, folds and estimands as the primary fit), through the primary verdict rules | 0.9915 at 800, 0.99985 at 1,200 (M1) |
| support rows | `POINT_ROWS` C11 entries, `test_support_rows.py`, `test_support_review_fixes.py` | every listed cell exists; 42 tests pass |

## Findings

### M1 (MAJOR). The primary phase is a gated unit that `G` does not count, and it is under-sized

`UNITS["primary_phase"] = 0`, and the module docstring says the plan "counts no primary phase
among the units of `G` for this study, because the in-sample primary rows are X58a's". The
primary phase of this study is not X58a's in-sample phase. It fits `MAIN_FIT` cross-fitted at
`n = 1,500` for 800 replicates on `ey0`, `ey1`, `ate`, `rr` and `or`. The driver gates it:
`tests/canonical/regenerate.py` puts `performance.loc[~performance["passed"]]` under
"independent performance", and a `gated` study raises on it. The verdict needs the lower 99%
Clopper-Pearson bound of coverage at or above `coverage_floor = 0.90`, which is at least 742 of
800 covered. At a true coverage of 0.95 that is 0.9977 per estimand. The bootstrap of the pilot's
`crossfit_1500` replicates gives a joint pass probability of **0.9915**, below the per-unit target
`0.95 ** (1/9) = 0.99432`. The declared-size pilot does not read the primary phase at all.

The study-wise figure stays near 0.99, because every other unit reads 0.9999 or more. The study
does not fail its 0.95 claim. But the declared statement "G counts nine units ... so the study
passes with probability at least 0.95" is false as written. The primary phase is also the largest
single chance that the declared run fails for a design reason (about 0.85%).

Remedy:

1. Count the primary phase: `UNITS["primary_phase"] = 1`, `G = 10`, per-unit target
   `0.95 ** (1/10) = 0.99488`.
2. Set `PRIMARY_REPLICATES = 1_200`. The pilot bootstrap gives 0.99985 there. The cost is
   400 fits at about 0.1 s each.
3. Update the module docstring ("Sizes"), `CONFIGURATION["units"]` and `["budget_rule"]`, the
   design test (`UNITS = 10`, `record.replicates == 1_200`, and a pin of the primary pass
   probability from the pilot), and plan 13.6 (the X58b1 row of the sizing table, with a 13.12
   remediation row). Every other unit already clears 0.99488 on the pilot.

### m1 (MINOR). One clause-binding row does not bind on the pilot rows

`ctmle-oat-per-arm-parametric-crossfit,interval_calibration,coverage in calibration band,bias`
(`clause-bindings.csv:521`) is not decisive on the declared-size pilot rows. The X58a row it was
copied from binds on X58a's rows, not on these. On the pilot rows the clause binds under `affine`,
`shift/0.7` to `shift/3`, `coverage/0.5` to `coverage/0.925`, `coverage/0.99`, `mixed/7`, `mixed/9`
and `mixed/10`. The other seven rows bind, and the rules agree with the study on every kind tried.
`test_each_binding_witness_decides_its_clause` in the `property-differential` job would fail once
the declared rows are committed. This is test metadata and moves no result.

Remedy: after the declared run, run
`python -m tests.canonical.property_differential --bindings <dir> --subjects ctmle-oat-per-arm-parametric-crossfit`
and write the row from the search (`affine` is the likely result). Plan 13.6 already requires the
binding search before declaration. On the pilot rows it changes this one row only.

### m2 (MINOR). The declared reading names controls that do not exist, and one control has no expected value

The module docstring and `CONFIGURATION["declared_reading"]` name `shipped_curve_control` and
`shipped_curve_median_control`. The cells are
`crossfit_1500__ate__shipped_curve__shrunken_se_control` and
`repeats__ate__shipped_curve__shrunken_se_control` (`NEGATIVE_CONTROLS`).
`CONFIGURATION["negative_control_expected_se_ratio"]` is keyed by the old name and gives 0.845 for
the first control only. The 0.845 is the in-sample exact-law ratio. The cross-fitted pilot reads
0.852 at `crossfit_1500` and 0.853 at `repeats`. The wiring itself is correct:
`calibration_verdicts` reads the last token `shrunken_se_control`, so both controls pass only when
the upper end of the SE-ratio interval is below 0.93.

Remedy: use the cell names in the docstring, in `declared_reading` and as the keys of
`negative_control_expected_se_ratio`. Give both controls their exact-law value (0.845, the
cross-fitted limit by CW4) and the pilot value (0.852, 0.853). Say that the repeated control's
exact value equals the single-draw value up to the draw-spread term (m6). Extend
`test_the_two_negative_controls_are_declared_and_read_the_right_side` to assert the keys equal
`NEGATIVE_CONTROLS`.

### m3 (MINOR). The coverage of `psi_0` is not declared before the run

The brief calls 0.57/0.56/0.30 "as declared", but the code declares no value. Plan 13.6 only says
"coverage of `psi_0`" is reported. The quadrature predicts the values exactly. `psi*` of the
`W1`-dropped fit is `(0.404085, 0.595915)`, and `psi_0` is `(0.440704, 0.559296)`. The standardized
gaps at `n = 1,500` are 1.797 (arm means) and 2.495 (ATE). The predicted coverage of `psi_0` is
`Phi(1.96 - b) - Phi(-1.96 - b)` = **0.5646, 0.5646 and 0.2963**. The pilot reads 0.571, 0.562
and 0.303.

Remedy: put `psi0_coverage_expected = {"ey0": 0.5646, "ey1": 0.5646, "ate": 0.2963}` in
`CONFIGURATION`, computed from `quad.population_fit(..., covariates=(1, 2))` and `curve_sd`. Pin
the values in the design test, which now asserts only `|psi* - psi_0| > 0.05`.

### m4 (MINOR). The design test omits the pilot-derived numbers the plan requires

Plan 13.6 ("Sizing") says the design test computes three items from the pilot. The first is each
type I group's pass probability at the pilot's rejection rate and with the worst case of
`FAILURE_BOUND`. The second is each control's probability of being red at its budget. The third
is the study-wise figure with every unit. The test has the exact-law separation and the type I
probability at 0.05 and 0.055 only. It also has no witness that the type I cell can see the stack
term.

Remedy: add a `PILOT` constant table (ratio, interval, rejection rate per row, from
`declared_report.log`, with the pilot commit `0cb5fd5b` and `PILOT_SEED`). From it, assert the
following.

| pin | value |
| --- | --- |
| type I at the pilot rate 0.0483 | 0.99999 (93 of 1,200) |
| type I with 12 lost replicates counted as rejections | 0.99868 (81 of 1,200) |
| each control red at its budget | 1.000 |
| primary phase at its budget (M1) | at least the per-unit target |
| study-wise, every unit | at least 0.95 |
| exact-law shipped ATE ratio on the sharp-null law | 0.833, so the type I cell sees the term: the shipped curve rejects at about 0.10 |
| exact-law shipped ratio of the pseudo-true fit | 0.855 (arms), 0.861 (ATE) |

### m5 (MINOR). `C11.stacked` cites the pseudo-true cells without the matching limit

`C11.stacked` lists `crossfit_pseudo_true__{ey0,ey1,ate}__corrected` as licensing cells. Those
cells calibrate against `psi*`, and their coverage of `psi_0` is 0.30 to 0.57. The row's only
limit is the fold count. The X58a validation-grid row states "It covers the arm mean under a
correct outcome model and its limit psi* otherwise". The row should say the same.

Remedy: add a limit to `C11.stacked`: "Under a wrong outcome model the interval covers the limit
psi*, not the arm mean (cells crossfit_pseudo_true)." Otherwise, remove the pseudo-true cells
from `cells`. The other cells (`crossfit_1500` five, `crossfit_500` and `crossfit_8000` three
each, `binary_active__estimated`, `sharp_null`; and `repeats` three for `C11.repeated`) exist and
match what each row claims. `C11.repeated` is correctly `P1` only, because the `repeats` group
measures no ratio.

### m6 (MINOR). The `repeats` cells cannot see the split-adjustment term

The mean SD of the three draws' ATE estimates is 0.0012 (pilot `draw_spread_mean`), against a
reported SE of about 0.029. The `(psi_r - psi_med)^2` term of `median_estimates` is about 0.2% of
the variance. Dropping it moves the SE ratio by about 0.1%, below the interval half-width of 1.7%.
The deterministic witness of the rule is
`test_the_repeated_shipped_control_reads_the_reported_rule_on_stored_standard_errors`, which pins
the identity to `1e-12` on a fit with nonzero spread. This is the vanishing-term case of
`CLAUDE.md` ("Scientific changes").

Remedy: no design change. State in the evidence page's limits that the study measures the
median rule's calibration, and that the unit identity test, not the study, pins the spread term.

### m7 (MINOR). The pilot record does not reconcile step 2 with step 4

Step 2 and step 4 read the same pilot seed: the first 400 rows of `crossfit_1500` in the two
parts directories carry the same estimates. Step 4 therefore contains step 2's 5,200 draws per
group, and it is not on fresh seeds relative to step 2. Step 2's predictive model at the declared
budgets gives a study-wise 0.913, with five groups below target (`step2_report.log`). Plan step 3
says "Budgets by the study-wise rule from step 2". The budgets stayed at the plan's expected
values, and step 4 reads 1.000. The budgets are adequate. At three times the data, every positive
row lies at least 3.9 sampling SDs inside the band, and the generated-design pair is the
closest. But the record does not say why step 2's figure was set aside.

Remedy: add one paragraph to plan 13.6 or 13.12 and a README in `pilot/`. It states that the
budgets kept the rev 3.1 expected values, that step 4 contains step 2's draws, and that step 4's
figure governs because its interval half-widths equal the declared run's. No code change.

### n1 (NIT). Draw seeds are 32-bit, so a few coincide by chance

The study's entropies are fresh (`SEED = 20261168`, `RESAMPLING_SEED = 2026116801`; no
registered study uses either; the pilot used `9_158_000_058`). `stream_seed` returns
`generate_state(1)`, a `uint32`, so over 122,800 property seeds birthday coincidences occur.

| pair | coincidences | detail |
| --- | --- | --- |
| this study and the pilot | 5 | every pair at a different `n` |
| this study and X58a | 3 | every pair at a different law or `n` |
| within this study | 3 | across groups, never within a cell |

The primary seeds overlap with nothing. The effect on any cell is negligible. Remedy: none for
this study. Optionally, state it once in `docs/development/method-benchmarking.md`. A framework
change to 64-bit seeds would move every study's draws, so it does not belong here.

### n2 (NIT). The support case points at the docstring line

`support_cases.py:1339` gives `canonical_ctmle_oat_per_arm_parametric_crossfit.py:612`, which is
the docstring of `estimator`. The `def` is at line 611. X58a's pointer (`:681`) is also off by two.
Remedy: `:611`.

### n3 (NIT). Every studied `n` gives exactly balanced folds

All of `n = 500, 1000, 1500, 8000` are multiples of 5, so `m_v = 1` in every fold, and 2.9's
averaged fold map would give the same curve. The engine uses balanced folds
(`stratify_folds="none"`), so `m_v - 1` is `O(1/n)` for any user `n`. The exact unbalanced check
is CW2 in `tests/unit/test_oat_crossfit_stack.py`. Remedy: one sentence in the evidence page's
limits that cites that test.

### n4 (NIT). The fast tier and the differential job are red until the artifacts land

`test_study_provenance.py::test_the_manifest_names_every_study_specific_module[ctmle-oat-per-arm-parametric-crossfit]`
fails with no `manifest.json`. The 8 binding rows fail in the `property-differential` job for the
same reason. This is expected for a declared, unrun study. Remedy: land the declaration and the
artifacts in one PR, and do not read the red tests as a design failure.

### n5 (NIT). Support-row and docs text before the run

The `C11.stacked` limit names the 20-fold cap but not the 30-row minimum held-out fold that the
predicate also enforces (`ctmle.py:886-896`). `collaborative-tmle.md:800-801` labels both rows
`"supported"` while the run is pending. Remedy: add "with at least 30 rows in each held-out fold"
to the limit. If the declared run fails a gate, withdraw `C11.stacked` and `C11.repeated` in the
same PR.

## The eleven checks

| # | question | answer |
| --- | --- | --- |
| 1 | Do the cells separate the stacked curve from the shipped curve? | Yes. The exact-law shipped/corrected SD ratio is 0.8452 for `ey0`, `ey1` and `ate` on `binary_active`. The shipped covariance is a scalar multiple of the corrected one there, so the log-RR and log-OR ratios are the same. It is 0.855/0.861 on the pseudo-true fit and 0.833 for the ATE on the sharp null. Every positive row that read the shipped curve would fall below 0.93. The two controls read 0.852 and 0.853 on the same fits, about 10 interval half-widths below the band. `fit_cleverly` raises on any status other than `influence_curve`, so a silent fallback to the shipped curve becomes a failed replicate. |
| 2 | Do the controls fail at the exact law, wired as declared? | Yes. The exact ratio is 0.845. At the budgets, `0.845 (1 + z / sqrt(2 (R - 1)))` is below 0.93 (design test). `calibration_verdicts` reads the kind `shrunken_se_control` and the side `below`. `calibration_rule` binds `se ratio below band` to both. The pilot intervals are (0.840, 0.865) and (0.839, 0.868). The names in the declared reading are wrong (m2). |
| 3 | Are the sharp null and the type I cell adequate? | Yes. `BINARY_NULL` sets arm 1's outcome index to arm 0's, so the ATE is exactly 0 and the treatment law is unchanged. At 1,200 replicates at most 93 rejections pass, with probability 0.99998 at 0.05 and 0.99868 at the pilot rate with 12 lost replicates as rejections. The shipped curve would reject at about 0.10 and fail, so the cell sees the term. Pin it (m4). |
| 4 | Are the truths correct? | Yes. `arm_means("binary_active")` equals the quadrature `psi*` of the correct fit to `1e-15`. The log-RR is 0.23830 and the log-OR is 0.47661. `pseudo_true` uses `covariates=(1, 2)`, which is `W2`, `W3`, as the fit's `("W2", "W3")`. It gives `psi* = (0.404085, 0.595915)`, stable from 20 to 40 nodes. The predicted coverage of `psi_0` is 0.5646/0.5646/0.2963, against the pilot's 0.571/0.562/0.303. That value is not declared in code (m3). |
| 5 | Is the RM39b2 contract complete? | Yes. Both modules declare `FAILURE_BOUND = 0.01`, and the record has `failure_bound={IMPLEMENTATION: 0.01}`. `PROPERTY_WITNESS = SAMPLE_WITNESS`. `PROPERTY_RULES` is the one `generated_design_rule(group="family", shared="_generated_design_verdicts")`, and the shared rules cover calibration and type I. `fit_properties` gets `draw=`, `seed_of=`, `cells_of=` and `derived=DERIVED_CELLS`. There are 8 binding rows, which match the plan and have no `se_low` or `power` row. One row does not bind on the pilot rows (m1). |
| 6 | Are the seeds fresh, without collision with the pilot? | The entropies are fresh and distinct from the pilot's. The 32-bit draw seeds coincide 5 times with the pilot's, each at a different `n` (n1). |
| 7 | Do the budgets equal the plan's? | Yes. The budgets are 15,200 / 64,800 / 10,000 / 10,000 / 10,800 / 10,800 / 1,200, which sum to 122,800, the plan 13.6 rev 3.1 values. The primary phase is the exception (M1). |
| 8 | Do the support rows claim exactly the measured cells? | The cells and families are right. The fold and repeat limits are accurate, and the preflight adds the matching `INFERENCE_GAP` conditions (`ctmle.py:930-980`). The `psi*` limit is missing (m5), and the minimum fold size is not named (n5). |
| 9 | Does `regenerate.py` write everything? | Yes. It is identical in form to X58a's. `declared_run.run` writes `replicates.csv.gz`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`, `property-replicates.csv.gz`, `properties.csv`, the failure files when a fit fails, `manifest.json` (with the property failure bound merged into the configuration) and `run.log`. |
| 10 | Does the design test pin the declared values? | It pins the groups, `n`, the budgets, the 9 units, the type I ceiling, the entropies, the failure bound, the controls' sides and exact separation, admission, the noise scales and the median rule. It does not pin the pilot-derived figures, `psi_0` coverage, the null-law witness or the primary phase (M1, m3, m4). |
| 11 | Which docs evidence page must accompany the results? | `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric-crossfit.md`, with the anchor `outcome-adaptive-per-arm-c-tmle-parametric-crossfit`. It does not exist yet. See below. |

## The evidence page that must accompany the results

Path: `docs/technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric-crossfit.md`
(`STUDY.document`). Build it from X58a's page
(`outcome-adaptive-per-arm-c-tmle-parametric.md`), section by section.

| section | content |
| --- | --- |
| title, label | "Python property evidence, no comparator", and why: `drtmle`'s `adapt_g` reports the shipped curve |
| What was tested | the subject (`cross_fit=True`, `n_folds=5`, `repeats` 1 and 3, `simultaneous=False`, the two parametric learners, `g_bounds`); one table of the seven groups with law, `n`, replicates, estimands and role; the primary phase |
| Accuracy against known truth | the `<!-- generated: accuracy -->` block, from `python -m tests.studies.evidence.document` |
| Theory properties | the `<!-- generated: properties -->` block (32 cells) |
| Declared reading | the AGENT-BRIEF rule; both controls must be red, by their real cell names (m2); `gated` policy; `G` and the per-unit target (M1) |
| Negative controls | the exact-law ratio (0.845) and the measured ratio of each shipped-curve control; the derived `shrunken_se_control` (factor 0.70) and `noise_control` of each group |
| Quantities reported and not gated | `psi_0` coverage against the declared prediction (m3); the `sqrt(n)` SD at 500 and 8,000 against 0.7943 and 1.1234; `draw_spread_mean`; the paired deficit of the generated-design pair |
| Deviations from the plan | M1's primary-phase change, the step 2 and step 4 record (m7), and any lost replicate |
| Result | the gated outcome, with failed replicates per cell against `FAILURE_BOUND` |
| Measured values | the quoted-value table that `TestTheQuotedMeasurements` checks against the generator |
| Limits | `n_folds=5` only; `repeats` 1 and 3 only (`experimental` otherwise, with the condition); binary outcome, two arms, complete, unweighted; the two parametric learners; the default `alpha`; `psi*` under a wrong outcome model; the split-adjustment term pinned by a unit test (m6); balanced folds, with CW2 as the unbalanced witness (n3); no comparator |
| Reproduction | the `regenerate.py` declared-run command, the commit and the `run.log` |

The same PR must also change these pages.

| page | change |
| --- | --- |
| `docs/technical-reference/method-evidence/validation-grid.md` | one row; `test_method_evidence.py` requires a row per registered study and derives its counts |
| `docs/technical-reference/method-evidence/index.md` | a toctree entry after `outcome-adaptive-per-arm-c-tmle-parametric` |
| `docs/technical-reference/evidence.md` | the routing link beside line 112 |
| `docs/technical-reference/collaborative-tmle.md` | the evidence rows near lines 554 and 876; replace "Its declared run is pending" at line 794 |
| `docs/roadmap.md` | X58 at line 769: replace "its declared run is pending" |
| `outcome-adaptive-per-arm-c-tmle-parametric.md` | line 312, a link to the new page |
| `tests/prose-report.md` | `python -m tests.prose --update`, with an `accepted:` reason for each retained finding |
