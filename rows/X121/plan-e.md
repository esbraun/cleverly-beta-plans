# X121 part (e) plan: the `msm-projections` notebook, rev 2

Part (e) of X121 (`scope.md`), findings in `reviews/ex-msm-projections.md` (MP-S1 to MP-P4) and
EC-45 of `rows/X122/reviews/ex-coverage.md`. Docs-only part: no registered study, no code change
in `src/`. Base: cleverly-tmle main `e671bb7c`. Branch `claude/project-thread-t386m6` in both repos.

## 0. Sources read

| source | what it gives |
| --- | --- |
| `docs/examples/msm-projections.ipynb` at `e671bb7c` | the page: 1,972 main-path words of 2,000 (`scripts/render_for_reader_review.py`), refit cells `sensitivity`, `refute`, `generated` |
| `tests/unit/tutorial_semantics/msm_projections.py` | the callback; `_assert_unprinted_sources` pins `sweep.log` and `shortfall.log` |
| `docs/development/example-notebooks.md` | outline (Check the fit = overlap and model checks, :100), sensitivity row for an MSM (:303 in the file, :201 of the rendered table), checks rule, method-evidence cell parts, refit-cell rule |
| `docs/technical-reference/msm-projections.md` "Variations" and "Baseline strata" | link options, `MSM.linear` refusal on string labels, design declarations |
| `docs/user-guide/longitudinal.md` "Summarize several plans with a trend line" (X112 d, `6b86afd1`) | a runnable, `supported` over-time projection on `make_longitudinal(n=2_000, seed=11)` |
| `src/cleverly/datasets/synthetic.py:1720-1780` (`multi_arm_dgp`) | the gaussian law's outcome mean `0.6*step[a] + W1 - 0.5 W2 + 0.2 W3` (no arm-covariate interaction); binomial law `expit(0.6*step[a] + 0.6 W1 - 0.3 W2 + 0.2 W3 - 0.5)` with steps `(0, 0.5, 1.6)` |

## 1. Re-check of each finding on current main (probes on the page's fits, this session)

| id | status at `e671bb7c` | action |
| --- | --- | --- |
| MP-S1 | fixed by X108 (`cleverly[all]`) | none |
| MP-S2 | fixed (stamp 0.2.8, clean) | the re-execution below refreshes it again |
| MP-S3 | open: "about 40 seconds" for 400 refits | measure once outside the notebook, after the sweep, on this 4-vCPU machine; write the time with the machine class, rounded to minutes |
| MP-S4 | open in `method-evidence` ("No study checks ... the simultaneous bands") | reword: no study checks the bands of a three-level trend; link `band-t-reference.md`; one sentence that `Inference(band_reference="t")` is the band a study covers for a point MSM |
| MP-S5 | fixed by X112 d (user guide has a runnable call) | `where-next` points also to the new Go deeper lesson (L below) |
| MP-S6 | open | rerun `sweep.py` on main with a provenance header (done, see section 4); update callback and text if the counts move |
| MP-U1 | open. Probe: `ate[medium vs low]` rv 0.204 (rva 0.181), `ate[high vs low]` rv 0.420 (rva 0.393), slope 0.394 | new main-path cell (C below) |
| MP-U2 | open. Probe: treatment AUC 0.778 / 0.620 / 0.782 (high, low, medium), in-sample calibration slopes 0.998 / 1.042 / 1.001 (note: in sample, no test), outcome R2 0.669, outcome MSE 0.0034 on an internal scale; estimating-equation concentration for `msm` 1032.8 effective rows of 3,000 (34%), largest weight 268.53 | add to `assessment` (B) |
| MP-U3 | open. `plotting.overlap(trend_result)`, `plotting.sensitivity(truncation_curve)`, `plotting.forest(arm_result, arm_contrasts)` all run | B and H |
| MP-U4 | open. `simulated_confounding(SLOPE, grid=...)` still raises `ValueError` asking for `arm_pair=`; with `arm_pair=("low", "high")` it runs | one sentence in the sensitivity Details dropdown, link `point-treatment-tmle.ipynb`; add `arm_pair=` to the MSM row of `example-notebooks.md` |
| MP-U5 | open. Modifier design `[1, c, r, c*r]` runs: slope 0.267, risk 0.949 (0.875 to 1.019), interaction 0.009 (-0.009 to 0.029), all `experimental` | Go deeper lesson I, with the `MSM.linear` sentence |
| MP-U6 | probe: cross-fit with `q_bounds=(-6, 12)` gives 0.2685; `repeats=2` refuses without `Inference(simultaneous=False)` | declined as a fit, see section 2 |
| MP-P1 | open | one sentence in `protocol-reading` (A) |
| MP-P2 | open | gap sentences and the page-simulation sentence in `method-evidence` (F) |
| MP-P3 | open. Probe: binomial `make_multi_arm(n=3_000, seed=61, family="binomial")`, logit MSM, odds ratio per contact 1.152 (1.108 to 1.197), `experimental`; true projection (Newton on the three true means 0.3892, 0.4551, 0.6022, uniform weights) intercept -0.5692, slope 0.1659, odds ratio 1.1805; `robustness_value` refuses (`CapabilityError`, logit coefficient has no Riesz representer, X82) | Go deeper lesson J |
| MP-P4 / EC-45 | user guide now shows the call; no tutorial. Probe: the guide's fit runs in 0.5 s, both coefficients `supported`; true plan means 0.4189, 0.6441, 0.7804 from `trend_truth` | Go deeper lesson L; update `example-notebooks.md` worked-examples row (":387 No tutorial fits a longitudinal projection") |

## 2. Scope

Ships, in one cleverly-tmle PR:

Main path (must stay at or under 2,000 words, measured by the fast-tier gate):

- **A. `protocol-reading`**: one sentence naming the six changed fields in plain words (outcome,
  start of follow-up, the three schedules and what each delivers, the handling of events after
  assignment, and the reasons the assumptions are believable). Callback already pins the set.
- **B. "Check the fit" (`assessment`)**: heading becomes "Check overlap and the models". The cell
  adds `assessment.report("nuisance_models")` read through its frame/attributes, printing for each
  treatment-model arm the AUC and in-sample calibration slope, and for the outcome model R2 only
  (not MSE, which is on an internal rescaled outcome); the `msm` estimating-equation concentration
  (effective rows, share, largest weight) from the support report; and two figures,
  `plotting.overlap(trend_result)` and `plotting.sensitivity(trend_result.diagnostics.truncation_curve())`.
  The reading names the model each check comes from and what it cannot see: the treatment model
  ranks patients moderately (AUC about 0.78 for `high` and `medium`, 0.62 for `low`), in-sample
  calibration slopes near 1 are by construction for an unpenalized logistic model and are no
  evidence, R2 0.669 says the outcome model explains two thirds of the score's variation and says
  nothing about missing confounders; the six contacts of `high` multiply its weights, so the
  equation as a whole rests on about 34% of the rows' worth of equal weight. Implementation picks the
  exact print form after reading the report object; numbers printed must match prose (narration
  tests).
- **C. New cell `sensitivity-arms`** directly after `sensitivity-reading` (same section, no new
  heading): `arm_contrasts = study.identify(ATE(reference="low")).estimate(method=method)` and
  `arm_contrasts.sensitivity.robustness_value(estimand=...)` for both contrasts, printed beside the
  slope's value. It reads no refit-bound name (it must not use `sensitivity`, which the refit cell
  binds), so it is not a refit cell and `REFIT_CELLS` is unchanged. Reading: the first step,
  `medium` against `low`, is the most fragile result on the page, rv 0.204 against 0.394 for the
  slope and 0.420 for `high` against `low`. The robustness-value reading rule applies (floor, both
  sides).
- **D. `title` and `interpret`**: the caveat adds the fragile first step in one clause, quoting
  the printed 0.204 (NARRATION_SOURCES entries for `title`/`interpret` not needed: summaries may
  quote any main-path cell).
- **E. Trims** to pay for A to D: move the definitions of `cf_y`, `cf_d` and `rho` from
  `sensitivity-heading` into its existing Details dropdown, keeping one plain sentence per side on
  the main path (the R7 rule keeps every claim, in the dropdown); shorten the `trend-reading`
  paragraph on note [2]; tighten `estimate-arms` list and `identify-reading`. Target at most 1,990
  words so a later one-word edit does not break the gate.

Go deeper (no budget):

- **F. `method-evidence`**: fix MP-S4 as above. Gap sentences, one each: the slope's sensitivity
  bound (no `ovb-limit-coverage` row covers a continuous outcome or a three-arm projection; link
  `ovb-limit-coverage.md`); the generated-outcome checks at 20 refits print level L1 only; the
  logit-link and effect-modifier fits of the lessons below have no study (`experimental`); the
  over-time lesson's coefficients are covered by the two longitudinal projection studies (link both
  method-evidence pages; they carry `supported`). One sentence that the page's simulations under
  `reviews/notebook-review/probes/msm-projections-final/` check readings of the page and do not
  validate the method.
- **G. `generated-reading`**: the measured 400-refit time (MP-S3).
- **H. `saturated`**: reuse `arm_contrasts` from C (drop the duplicate fit) and draw
  `plotting.forest(arm_result, arm_contrasts)`; the table it prints is the companion. The reading
  adds one sentence on the figure.
- **I. New lesson "Does the trend depend on discharge risk?"** (cells `modifier-heading`,
  `modifier`, `modifier-reading`): design `[1, contacts, discharge_risk, contacts * discharge_risk]`,
  `design_kind="known"`. Truth: the simulated outcome mean is additive in the characteristics with
  no schedule-by-characteristic term, and the characteristics are independent standard normal, so
  the true interaction is 0, the true risk coefficient is 1 and the contact slope keeps its
  three-point value 0.2657. The reading says what the interaction coefficient means (how much the
  per-contact slope changes per unit of standardized risk) and that its interval includes the true
  0. One sentence: with a numeric treatment column, `MSM.linear(modifiers=(...))` builds this
  design; it refuses text labels, which is why this page writes its own.
- **J. New lesson "A yes-or-no outcome: the trend on the odds scale"** (cells `logit-heading`,
  `logit`, `logit-reading`): `make_multi_arm(n=3_000, seed=61, family="binomial")`, same renames
  with the outcome column `good_transition`, protocol `replace(protocol, outcome=...)` for a yes-or-no
  outcome, logistic outcome learner, `MSM(..., link="logit", design_kind="known")`,
  `coefficients(scale="ratio")`; true projection by a five-line Newton solve on the three true
  means (the same quasi-binomial loss the fit minimizes). Reading: odds ratio per contact with
  interval against the true 1.18, what the logit link changes (each contact multiplies the odds of a
  good transition), `link="log"` for a risk ratio in one clause, and in one sentence the limit that
  the omitted-variable bound is not derived for a logit-link coefficient, so the bound on the
  page's arm contrasts is the sensitivity analysis to report (link the technical entry's
  Variations; no refusal is shown in code).
- **L. New lesson "The same trend over treatment plans"** (cells `over-time-heading`, `over-time`,
  `over-time-reading`): the user guide's `make_longitudinal(n=2_000, seed=11)` fit, with the true
  line through `trend_truth`'s three plan means printed beside the estimate and the
  `supported` label read. The reading says what changes from the point fit (the design receives the
  plan, the time and the covariates; regimens name the plans) and links the guide section for the
  refusals. EC-45's "generator that meets the supported row" is met: the fit prints `supported`.
- **`where-next`**: points to lesson L and keeps the guide link.

Other pages:

- `docs/development/example-notebooks.md`: MSM sensitivity row adds that `simulated_confounding()`
  on the slope needs `arm_pair=` (three arms); worked-examples row becomes "msm-projections
  (point; a longitudinal projection in its Go deeper)".
- Whatever `python -m tests.docs_impact` lists, each fixed or waived with a true reason.

Probe: `sweep.py` gains a provenance header (version, commit, src clean) and is rerun on main
(4,000 draws, seeds 30000 to 33999); `sweep.log` and `sweep.csv` replaced; callback assertion and
the 94% wording follow the new counts.

Declined, with reasons:

- **MP-U6 cross-fitted fit.** The page's score has no documented range, and a cross-fitted
  continuous fit needs `Targeting(q_bounds=...)` from a known range. A lesson would have to invent
  one, which teaches the habit the page's list warns against. The list already states the
  requirement in one sentence. `example-notebooks.md` also says not to add an estimator only as a
  reference.
- **E-value on the contrasts.** Not in the MSM sensitivity row; the checks rule admits it only if it
  changes the conclusion, and the robustness values already read the same contrasts. The Details
  sentence on the E-value stays.
- **Baseline strata (`strata=`).** Not named by the part's scope line; lesson I covers effect
  modification, the scope's ask.
- **`simulated_confounding` run.** Named in one sentence only (checks rule: the bounds already read
  this fit).

## 3. Code

No `src/` change. Files: `docs/examples/msm-projections.ipynb`,
`tests/unit/tutorial_semantics/msm_projections.py`,
`reviews/notebook-review/probes/msm-projections-final/sweep.py`, `sweep.log`, `sweep.csv`,
`docs/development/example-notebooks.md`, `tests/prose-report.md` (ledger), plus docs-impact pages.
Re-execute with `scripts/execute_notebook.py docs/examples/msm-projections.ipynb`, then `--check`.
Run `ruff format` and `ruff check` on the notebook first.

## 4. Tests (callback assertions)

- C: `arm_contrasts` rv for `ate[medium vs low]` is below the slope's rv, which is below
  `ate[high vs low]`'s (the ordering the reading states); the saturated lesson's influence-curve
  check stays.
- B: printed AUCs, slopes and R2 equal the report's values; the reading's "34%" equals the support
  report's msm share. Mutation control: none needed (no sign or mask).
- I: the true interaction 0 and risk coefficient 1 are computed in the callback from a large draw
  of `multi_arm_dgp()`'s covariates and its outcome mean function (independent of the notebook);
  a nonzero witness: the same callback projection of a mean with an injected `0.1 * c * W1` term
  returns interaction 0.1, so the computation can see an interaction.
- J: the callback recomputes the logit projection from `make_multi_arm`'s truth by its own Newton
  solve and checks the notebook's printed true odds ratio; witness: the identity-link projection of
  the same means gives a different slope (shows the link enters).
- L: the true line equals the least-squares line through `trend_truth`'s three plan means; both
  coefficients print `supported`.
- Probe: `_assert_unprinted_sources` follows the new `sweep.log`, and asserts its header names a
  commit.
- Gates: `pytest -q tests/unit/test_documentation_runtime.py -k msm-projections`, the refit test
  `-m slow -k msm-projections`, `test_the_derived_refit_cells_are_the_reviewed_ones`,
  `tests/unit/test_documentation_links.py -k msm-projections`, `python -m tests.prose`,
  `nox -s docs`, `python -m tests.docs_impact --worktree --body-file <body>`.

## 5. Studies

None. The sweep is a page probe that checks a reading, not a validating study.

## 6. Plots and checks coverage

Figures after this part: `curve` (trend), `overlap`, `sensitivity` (cap curve), `forest`. Checks:
refutation and generated outcomes unchanged; sensitivity bound on slope and both contrasts;
`simulated_confounding` named; model checks read.

## Rev 2: answers to review 1 (`reviews/plan-e-review-1.md`)

Where this section and the sections above differ, this section wins.

| finding | change |
| --- | --- |
| B1 | J's limit sentence: for a yes-or-no outcome the omitted-variable bound runs on the arm differences of that same fit (`ATE(reference="low")` on `binary_study`), and a logit-link coefficient has none. Link `validation-methods.md#omitted-variable-bounds-robustness-value-benchmark-and-contours`. No mention of the score's contrasts |
| M1 | Word ledger below; measured with `scripts/render_for_reader_review.py` on the drafted markdown before re-execution; target at most 1,990 |
| M2 | Calibration reading: the slopes are computed on the rows the model was fitted to, so values near 1 are expected and do not show the model is right. No "by construction". Library note [1] (claims an unpenalized model on a penalized multinomial fit) reported to the coordinator for X124 |
| M3 | Concentration reading: in the contact-slope equation each patient's weight is the schedule's contact count over their chance of it, so `high` patients with small chances dominate; the weights are as uneven as if 1,033 of 3,000 rows (34%) counted equally; this describes unevenness, not a sample size. Callback asserts `group_score_load["msm"]["equation"]` is the slope's column (`h_msm1`) |
| M4 | J derives its protocol from `protocol` with outcome, the third intercurrent-event entry (a yes-or-no outcome has a worst value, but the page keeps the hypothetical strategy and says why in the field) and the rationale wording changed; prints the changed fields; the reading names them; the callback asserts `changed_fields` |
| M5 | C prints the contrasts' `rv` only (a point bound), not `rva`, whose limit no study checks for these fits. The `T36.three_arm` label question on the arm estimates is reported to the coordinator as a `src` question; F names the multi-arm `tmle3` study as now |
| M6 | Fit-level witness in `check`: refit the modifier MSM on a copy of `frame` whose score adds `0.1 * contacts(arm) * discharge_risk`; assert the interaction interval covers 0.1 and excludes 0. Also `covers(interaction, 0)` and `covers(risk, 1)` on the page's fit |
| m1 | J witness: the printed true coefficients zero `X'(m - expit(Xb))` to 1e-10, and differ from least squares on the probability scale fitted through `expit` by more than 1e-6 |
| m2 | Names the refit cells bind (`sensitivity`, `robustness`, `benchmarks`, `record`, `worst`, `aligned`, `middle`, `low`, `high`, `tipping_cf_d`, `refutation`, `columns`, `law`, `generated`, `test`, `bias`) are never read by new cells. New lessons use prefixed names (`modifier_*`, `binary_*`, `odds_*`, `plans_*`) and rebind nothing the callback reads (`trend`, `study`, `method`, `frame`, `protocol`, `design`, `projection`, `population`) |
| m3 | L passes a `TMLE`-style method with `Runtime(random_state=0, n_jobs=1)` if the longitudinal `estimate` accepts one, else `random_state=0` and `n_jobs=1` keywords; confirm both coefficients still print `supported`. Keep the guide's column names so the reader can match the guide; one sentence names each column |
| m4 | J reading: on the fitted curve each contact multiplies the odds by the printed ratio, a summary and not the gain of any one contact; one clause that the yes-or-no outcome is a separate simulation |
| m5 | Band sentence names the configuration the t-reference study covers (three-term line on a two-level treatment and a baseline characteristic) and keeps "no study checks the bands of a three-level trend" |
| m6 | New probe `generated_r400.py` with log (provenance header, wall time, each test's level-2 verdict and readings). `generated-reading` quotes the time and the verdicts; decimals go in `UNPRINTED_DECIMALS` with log assertions |
| m7 | C reading says "in this sample", keeps benchmarks tied to the slope; callback adds the rv +/- 0.01 crossing witness for `ate[medium vs low]` with `arm_contrasts.sensitivity.omitted_confounding` |
| m8 | AUC reading: how well the characteristics predict the schedule (0.5 is chance); a higher value means schedules differ more by patient and overlap is thinner; it shows nothing about missing confounders |
| N1 | `interpret`: "The main analysis shows one simulated sample"; no further one-draw caveat in lessons |
| N2 | Decline note: the page never advises `repeats`, so its caveat is not added; L's fit is cross-fitted by default (10 folds, no range needed for a yes-or-no outcome), said in one clause |

Sweep rerun (done): 4,000 draws on `e671bb7c`, slope coverage 3,782/4,000 = 0.9455 (was 0.9405);
`shortfall.py` rerun on the new `sweep.csv` (quartile coverages moved by up to 0.008; the true-g
share is unchanged). The page writes "about 95%"; the callback pins the new counts.

### Main-path word ledger (start 1,972)

| cell | change | words |
| --- | --- | --- |
| `protocol-reading` | A | +35 |
| `assessment-heading`, `assessment-reading` | B; the `shortfall.py` paragraph moves into a Details dropdown in the reading | +120, -55 |
| `sensitivity-arms-reading` (new) | C | +60 |
| `title`, `interpret` | D, trimmed elsewhere in the same cells | +10 |
| `sensitivity-heading` | definitions into the dropdown | -60 |
| `trend-reading` | the 4,000-draw coverage and the bands sentences move to `method-evidence`; note [2] sentence shortened | -85 |
| `estimate-arms-heading`, `identify-reading` | tightened | -30 |
| net | | about -5, so about 1,967 |
