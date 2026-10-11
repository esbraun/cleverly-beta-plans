# X20 implementation review

Reviewer: implementation reviewer. Branch `agent/beta-x20`, `git diff origin/main...HEAD`
(7 commits, db625b2d..e4033eea), worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20`.
Probes ran in the worktree `.venv` (`cleverly.__file__` checked to be under the worktree), at most
`-n 4`. Probe scripts are beside this file: `x20_review_probe_power.py`, `x20_review_probe_cont.py`,
`x20_review_probe_names.py`, `x20_review_probe_calib.py`.

Verdict: the post-fit algebra (parts a to e) is correct and well tested. The study harness must
change before compute is spent: one blocker (power), and three majors on what the bootstrap flag
licenses, what the study measures, and what the docs claim.

## Verified

| item | result |
| --- | --- |
| e14ea7f6 fixes | `test_canonical_runner_parity.py`, `test_serialization.py`, and the new test files (`test_contrast_conveniences.py`, `test_ctmle_logistic_plugin.py`, `test_ltmle_bootstrap.py`, `test_full_refit_bootstrap_cell_design.py`), `test_study_provenance.py`, `test_refusals.py`: **413 passed**, `-n 4`, 32 s |
| RR / OR math (`ratio_contrast`, `results.py:250-332`) | correct. It reuses `log_ratio_influence` / `log_odds_ratio_influence`, so `ratio("ey1","ey0")` is bit-identical to the registered `rr`/`or` (pinned, `test_contrast_conveniences.py:164-180`). The survival view (`psi -> 1-psi`, `IC -> -IC`) is correct, and survival OR = 1/risk OR is pinned |
| R1 fix (`smooth_contrast`, `results.py:218-226`) | correct chain rule: `log_psi = log v`, curve `/ v`. Agrees with the registered `rr` at 1e-12. **Deviation accepted**: the FP order differs. `transform=Transform.log()` against `scale="ratio"` is bit-identical (pinned, `:514-524`) |
| transform back-map (`influence.py:466-475`, `multiplier.py:489-499`) | `f^{-1}` of the transformed limits, sorted. The test checks the `drtmle` list-contrast arithmetic. Mutation witnesses: dropped slope, forward map, unsorted decreasing map |
| `wald_test` against `pvalue` | one body (`_plugin_wald_test`). The default null maps to 0 on the inference scale, so `pvalue` is bit-identical to the pre-PR `two_sided_pvalue`, and no study moves. The ratio null is logged, and the transform null is `f(null)`. `wald_test` refuses on every non-inferential status (`influence.py:692`) |
| RMST/RMTL definitions and curves (`estimator.py:1185-1352`) | `tau - sum_{t<tau} F(t)` with the curve `-sum IC_F(t)`. RMTL is `sum F_j(t)`. The competing RMST sums every cause. The independent enumeration truth is in `survival_grid_law.py:121-149`, checked at every `tau` in 2..5 on a weighted-support fit with the curve equal to the weighted EIF (`test_contrast_conveniences.py:706-722`). Off-by-one and dropped-cause controls are present |
| registered-name rule | probe `x20_review_probe_names.py`: `ratio(ey1,ey0)` gives `rr` only when the denominator is the reference arm, including `reference=1`. Multi-arm `rr[a vs ref]` equals the registered estimate. A non-reference pair takes `rr[a vs b]` |
| `logistic_plugin` math (`ctmle.py:2045-2089`) | it matches `calc_varIC` lines 39-60: `IC = D* + term1' I^-1 S`, `ate` term = `ey1` term - `ey0` term. Probe `x20_review_probe_cont.py` on a **continuous** outcome (range 14.05, constant-`Q` misspecification) gives `plugin_logistic_std_error = 0.137010644...`, equal to the `[0,1]`-scale R formula times `(b-a)` to all digits. Status stays `working_mechanism_plugin` (pinned, `test_ctmle_logistic_plugin.py:258-274`). Naming is diagnostic only (`plugin_logistic_*`, no `std_error`/`ci`/`pvalue`) |
| bootstrap resampling contract | whole rows (`LongitudinalData.subset`, `data.py:664-714`), field coverage pinned by name (`_ROW_FIELDS`/`_SHARED_FIELDS`), per-occurrence cluster codes, weights renormalised as in `CausalData.subset`. A failed replicate is dropped and counted (`run_bootstrap`). The stream comes from `SeedSequence(random_state)` after the fit returns, so the fit's draws cannot move. Pinned: the analytic fields are bit-equal at `n_bootstrap=4` and the committed `canonical-ltmle` row is reproduced. Replay strips `bootstrap` on both sides (`estimator.py:3239-3248`), and the `truncation_curve()` test is present. There is one parallel layer (`_replicate_estimator` sets `n_jobs=1`) |
| deviation: replicate outer split from the fit's `random_state` | **accepted**. It matches `_bootstrap_point_estimates`. Resampled rows are i.i.d., so a fixed positional partition is still independent of the data. `longitudinal-tmle.md` states it |
| deviation: `ratio()` refused on MSM fits | **accepted** (a coefficient is not a regimen mean). The message names `contrast()` |
| deviation: four-node law changed before any run | **accepted**. `MarkovCellMeans` column selection checked against `history_design` / `covariate_history` order (`data.py:862-1000`): outcome `[W, L_t]`, treatment `[W, L_t, A_{t-1}]`, censoring `[W, L_t, A_t]`. Each equals the law's true conditional set (`survival_grid_law.py:74-91`), so the learners are correctly specified |
| deviation: R witness = `calc_varIC` on one fit's inputs | **accepted, with finding 12**. Estimate pairing could not work because the qualifying rows select the intercept-only candidate, where the term is absent |
| deviation: `references.md` pointer placement | **accepted** |

## Findings

### 1. [blocker] The bootstrap and cross-fit RMST cells cannot pass the verdict they are held to

Evidence: every cell is `interval_calibration` (`full_refit_bootstrap_properties.py:1-12`). A
positive cell passes only when the 99% SE-ratio interval lies inside `(0.93, 1.07)` and the 99%
coverage interval inside `(0.92, 0.98)` (`property_verdicts.py:885-889`, `registry.py:55-59`).
The bootstrap cells run `R = 1000` and `rmst_crossfit` runs `R = 1200`
(`canonical_full_refit_bootstrap.py:66-79`). Committed studies show the SE-ratio 99% half-width is
about ±0.036 at `R = 2400` and ±0.045 at `R = 1600` (probe `x20_review_probe_calib.py` over every
`properties.csv`). That extrapolates to about ±0.057 at `R = 1000`, which leaves ±0.013 of band.
Simulation of a **perfectly calibrated** cell (`x20_review_probe_power.py`):

| R | P(cell passes), true SE ratio 1.00 | true SE ratio 0.98 |
| ---: | ---: | ---: |
| 1000 | 0.41 | 0.31 |
| 1200 | 0.53 | 0.51 |
| 2400 | 0.96 | 0.87 |
| 4000 | 1.00 | 0.99 |

There are nine positive bootstrap cells at `R = 1000`. Rule 3 flips every longitudinal bootstrap to
diagnostic on any one red cell. So the declared design almost certainly publishes red from Monte
Carlo noise alone. The decision then comes from the replicate count, not from the method.
Committed precedent agrees: `multi_arm_ctmle_selector` and `multi_arm_drtmle` at `R = 1600` failed
calibration with SE ratios 0.94 and 0.97. The plan's own design check sized `R = 1000` against the
**0.90 coverage floor** (plan review, "Study design check"), not against the calibration band.

Required fix, before the run, recorded in the design test:
- Choose `R` from a pass-power calculation committed in `test_full_refit_bootstrap_cell_design.py`.
  Target at least 0.95 per cell at a true SE ratio of 0.98, which means `R >= 4000`. The ratio and
  RMST cells at 2400 give 0.87 to 0.96 per cell and also need the raise. As an alternative, put the
  bootstrap cells under the coverage-floor rule the plan sized for, as a declared design change.
- Re-extrapolate the budget. At `R = 4000` the bootstrap blocks are about 4 × 81,000 core-seconds,
  about 5.6 h on 16 cores. Lowering `B` from 400 to 200 roughly halves that, because the B-noise
  averages over `R`. Declare the choice. Do not move it after a verdict.

### 2. [major] `LONGITUDINAL_BOOTSTRAP_INFERENTIAL = True` licenses compositions the study never measures

Evidence: `estimator.py:290` sets one global `True`, and `attach_bootstrap(..., inferential=...)`
(`estimator.py:2755-2757`) stamps it on every bootstrapped `LTMLE` fit: MSM coefficients,
competing-risk incidences, dynamic rules, weighted fits, Gaussian outcomes, and any learner
(SuperLearner, forests). The study measures only static never/always plans with correctly specified
cell-mean learners on binary finite laws. The docs claim the opposite. `longitudinal-tmle.md:328`
says "licensed only where the registered study measures it". The evidence page "Limits" says "not
licensed at other sizes". The constant is also `True` **before** the study has run, although the
row's acceptance says the interval is inferential only after the registered study.

Required fix:
- Default the licence to `False`, so the bootstrap prints `bootstrap sd` and `percentile range`
  with `UNLICENSED_BOOTSTRAP_NOTE`. Flip it only for the measured compositions when their cells are
  green.
- Key the licence on the design kind (end-of-study / single-cause survival × in-sample / cross-fit
  / cluster, no MSM, no competing, static plans), not on one boolean. The infrastructure exists:
  `bootstrap_column` and the note text already say "for this kind of fit".
- Make rule 3 per composition. One red crossfit cell should not demote the in-sample cells, and
  the reverse also holds.
- Pin by test that an unmeasured composition (for example an MSM or competing fit with
  `n_bootstrap=2`) prints the diagnostic names.

### 3. [major] `boot_rmst_survival` measures an interval the package does not ship

Evidence: `full_refit_bootstrap_properties.py:315-319` sums the replicate risk draws by hand. But
`LongitudinalResult.rmst` returns `linear_functional(...)` → `smooth_contrast` → `make_estimate`,
which carries no bootstrap (`results.py:335-390`). So `result.rmst(...).bootstrap is None` on a
bootstrapped fit. The same holds for `ratio()` and `contrast()`. A green cell would license an
output no user can obtain.

Required fix, by one of two routes:
- (preferred, generous policy) Propagate the bootstrap through derived functionals. When the
  inputs carry aligned replicate draws (`result.bootstrap.draws`), apply the same function to each
  replicate and attach `BootstrapSummary` with the inputs' `inferential` flag. Pin it by test.
  Then read `result.rmst(...).bootstrap.ci` in the study.
- Or drop the cell and the evidence-page row.

Also, for every bootstrap cell, read the shipped `estimate.bootstrap.ci` and `.std_error`. Do not
recompute quantiles (`_bootstrap_rows`, `:229-233`). The study should measure the shipped value.

### 4. [major] The licensing-scope sentence names the wrong learners and size

Evidence: the study uses saturated cell means and `MarkovCellMeans`
(`canonical_full_refit_bootstrap.py:182-185`, `full_refit_bootstrap_properties.py:62-108`). The
evidence page says this correctly. Five other places say "correctly specified (logistic and linear)
GLM nuisances at n = 1000": `inference.md:303`, `longitudinal-tmle.md:264` and `:328`,
`user-guide/longitudinal.md:157`, `references.md:1446`. The `LTMLE` docstring (`n_bootstrap`
entry, `estimator.py:~2336`) says "correctly specified GLM nuisances at n = 1000". The clustered
cell also runs at 1,500 rows.

Required fix: one sentence everywhere, matching the evidence page. For example: "measured with
correctly specified cell-mean nuisances on finite binary laws, at n = 1000 (1,500 rows in 60
clusters)". Keep the data-adaptive warning. Check it against the final `R`/`B` after finding 1.

### 5. [major] e14ea7f6 rewrote a runner hash for bytes that never ran

Evidence: the commit renames `run_calc_varic.R` → `calc_varic_witness.R` and edits its usage
string. It records the new SHA-256 in `tests/canonical/ctmle_logistic_plugin/manifest.json`, but
`output.csv` is unchanged. So the manifest now describes a script that did not produce the output.
CLAUDE.md forbids exactly this ("rewriting a recorded hash ... would leave the manifest describing
bytes that never ran").

Required fix: rerun `python -m tests.canonical.ctmle_logistic_plugin.regenerate`. It takes seconds
in the pinned image, and it makes the manifest describe what ran. Verify LF and the hashes. If
Docker is unavailable, restore the old name and hash and record the rename as result-neutral in
`tests/canonical/provenance-revisions.md`.

### 6. [minor] Rule 4 has no implemented branch

Evidence: rule 4 says "rule 3 applies to TMLEResult", but `tmle.py:1537` calls
`attach_bootstrap(result, bootstrap)` with no licence constant. The plan required both branches to
be implemented and tested before the run (plan 3.3 rule 3, checklist "Branch for red-cell rules 3
and 4").

Required fix: add a point-treatment licence constant read at `tmle.py:1537`, with a test of the
demoted branch. The test `test_a_point_bootstrap_takes_the_same_rule` covers `attach_bootstrap`,
not the estimator path.

### 7. [minor] `logistic_plugin`'s outcome-scale factor has no witness

Evidence: every test fit is binary (`test_ctmle_logistic_plugin.py:56`, R witness on
`binary_discrete`), where `scaler.range == 1`. Dropping `scale *` in `ctmle.py:2058` survives the
suite. The probe shows the code is right on a continuous outcome.

Required fix: add the continuous-outcome transcription test (probe `x20_review_probe_cont.py`,
with `make_linear_ate` and a constant-`Q` learner). It has a nonzero witness `range != 1`.

### 8. [minor] Exact equality against committed artifacts may not hold on CI

Evidence: `test_ltmle_bootstrap.py:236-238` asserts `fitted[...].psi == row.estimate` against
`tests/canonical/ltmle/replicates.csv.gz`. `test_ctmle_logistic_plugin.py:233` asserts
`atol=1e-12` against `inputs.csv`, which an lbfgs `LogisticRegression` fit produced on this
Windows machine. CI is `ubuntu-latest` (`ci.yml`). No existing study test compares a refit to a
committed artifact exactly: `test_ltmle_method_study.py:108` uses 3e-7.

Required fix:
- Keep the bit-for-bit check where it matters: between `n_bootstrap=0` and `>0` fits in one
  process.
- Compare to committed rows at a stated tolerance, such as `rtol=1e-10`, or confirm green on CI
  before merge.

### 9. [minor] Study seed reuses another study's resampling seed

Evidence: `SEED = 20261002` (`canonical_full_refit_bootstrap.py:41`) is the `resampling_seed` of
`canonical_multi_arm_ctmle_oat.py:49`. `stream_seed` hashes labels (`seeds.py:58-80`), and no
label is shared today, so no stream collides now. Repo convention is one date per study.

Required fix: pick an unused seed and assert it differs from every registered `seed` and
`resampling_seed`.

### 10. [minor] Domain-error texts name `EY1`/`EY0` for every input

Evidence: `ratio_contrast` reuses `log_ratio_influence` / `log_odds_ratio_influence`
(`delta.py:207-229`). On `ratio(view="survival")` or a regimen ratio the message reads
`EY1=...` for `1 - F(t)` of a regimen. The plan kept the texts, which is acceptable. A one-line
wrap in `ratio_contrast` that names `numerator`/`denominator` (and "1 - " under the survival
view) would make the refusal accurate.

### 11. [minor] Gaps in the refusal and inheritance tests

Evidence:
- `logistic_plugin` refusals for missing outcomes and `intermediate=` have no test
  (`test_ctmle_logistic_plugin.py:277-333`).
- The plan's DRTMLE inheritance case is absent (`TestInheritance`, `:262-340`).
- `rmst` with `versus=` on a regimen that lacks a horizon is untested.

Required fix: add the three tests.

### 12. [minor] Evidence wording of the R witness

Evidence: the selector page says "`logistic_plugin` reports R's variance"
(`selector-based-point-treatment-c-tmle.md:+26`). The witness runs R's `calc_varIC` on
**cleverly's** targeted `Q`, bounded `g` and selection (`README.md`). It checks the formula, not
that R's own fit and selection give the same number.

Required fix: write "reports R's `calc_varIC(ICg = TRUE)` variance at this fit's inputs".
`collaborative-tmle.md` already says "on the inputs of one fit".

### 13. [nit]

- `LongitudinalResult.ratio(view: str)`: type it `Literal["risk", "survival"]`.
- `descriptions.PARAMETERISED["rr_regimen"] = "log risk ratio"`, but the primary table's `estimate`
  column is the ratio. The log is `inference_estimate`.
- The end-of-study rr/or is measured twice: the primary table (`R = 1000`, floor rule) and the
  property cells (`R = 2400`, calibration rule). Two verdicts on one quantity can disagree. State
  which one the grid row cites.
- `_measure` (`properties.py:345`) has no per-replicate failure handling, so one raising main fit
  aborts the multi-hour run. This matches precedent, so it is acceptable, but smoke-test a few
  hundred replicates of `boot_survival` at `n = 1000` first.

## Red-cell policy and budget

The policy is declared and committed (`RED_CELL_POLICY`, design test `:128-133`) before any run.
Rules 1, 2 and 5 are fine. Rule 3 needs per-composition granularity (finding 2). Rule 4 needs its
code branch (finding 6). The budget is extrapolated from a measured smoke pass and pinned, but it
must be recomputed after finding 1.
