<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqCgia7Y3wny5shHjyvr3WED)_

Row X11 (n2), PR 2 of 3: the one-sided limits of the learned-rule bound, and the study that
licenses them.

## What this changes

Claim: the point bound's $\hat\nu^2$ applies $V - 1$ of the fold rules to rows they were learned
on, so its curve needs a Donsker condition the contract excludes. The limits read instead the
fold-norm scale $\bar\nu = \sum_v \omega_v \nu_v$, with each $\nu_v^2$ the Lemma 3 score of fold
$v$'s rule averaged over that fold's held-out rows only. By the triangle inequality
$\bar\nu \ge \nu$ in the population, so the limits cover the exact endpoints at least as often as
their own target. Each fold mean is a mean over rows independent of $(d_v, \hat g_v)$, so no
Donsker condition and no margin rate enter (the fold-term step of van der Laan and Luedtke 2015,
Theorem 6). This PR ships those limits in every setting of PR 1 and the limits of the value of the
optimal rule. It registers the study `learned-rule-ovb-limits`, whose eight `ovb_limit` rows
license them on the fits it measured.

Read first: `fold_norm_scale` and `majorant_weights` in `src/cleverly/sensitivity/_rule_bound.py`,
then `_fold_norm_limit`, `_upper_limit_scale`, `_limit_scales` and `_bound_std_error` in
`src/cleverly/sensitivity/omitted_variable.py`, then `tests/unit/test_learned_rule_bound_limits.py`,
then `_lr_rows` in `src/cleverly/validation/_interpretation.py` and
`tests/unit/test_learned_rule_ovb_limits_registry.py`.

| piece | what it reads |
| --- | --- |
| fold-norm scale | curve $\omega_v n w_i(\varphi_v - \hat\nu_v^2)/(W_v 2\hat\nu_v)$ on fold $v$'s rows; the stacked report adds $n w_i(\hat\nu_{v(i)} - \hat{\bar\nu})/W$; a stratum adds its pooled share's term |
| optimal value, side `sup_side`, known mechanism | the exact $\nu^2_{\sup} = P_n h$, curve $h - P_n h$, no nuisance remainder (`limit_scale` `...+exact_known`) |
| optimal value, side `sup_side`, estimated mechanism | the doubly robust majorant $M_K = E[\sum_a \kappa_a c_a] - E[k_0] \ge \nu^2_{\sup}$, $\kappa_a = K(a)^2 + (1 - 2K(a))^+$, a sum of known-regime Lemma 3 scores (`...+majorant`) |
| variance rule | the estimate's own: `cross_validated_variance` of the fold curve for one fold-evaluated split, the second moment over $n^2$ across fold-evaluated splits, `influence_variance` otherwise. Zero-strength limits equal the estimate's interval exactly |
| reading | `cap_by_estimate`: a `learned_rule` or `optimal_rule` limit whose estimate is not `supported` prints unlicensed with `ESTIMATE_CAP_SENTENCE`; otherwise the registry row of the fit's feature rule decides |

Removed: `LEARNED_RULE_LIMITS`, `OPTIMAL_RULE_LIMITS`, their `_LEARNED_RULE_LIMIT_REFUSAL` and
`_OPTIMAL_RULE_LIMIT_REFUSAL` wrappers, and the `limits_withheld_learned_rule` and
`limits_withheld_optimal_rule` notes. The `learned_rule_bound` and `optimal_rule_bound` notes
append how the limits read. New fields: `SensitivityElements.nu_limit`, `psi_nu_limit`,
`max_bias_limit`, `psi_max_bias_limit`, `nu2_upper_limit`, `psi_nu2_upper_limit`,
`max_bias_upper_limit`, `psi_max_bias_upper_limit`, `limit_scale`, and
`SensitivityBounds.limit_scale` and `limit_clamped`. Only learned-rule fits change their variance
rule; every other bound keeps `influence_variance`.

Guards: C6ν reads, per fold, the Kish effective count of the held-out units that carry the fold
norm (rows where the rule differs from the comparator, a value's rows in its population; clusters
on a clustered fit). Below `FOLD_DISAGREEMENT_MIN` (10, a necessary floor) the limits are refused
with `fold_norm`. The operative check is each fold's t-ratio: at or below `FOLD_T_MIN` (2) they are
refused with `fold_norm_precision`, and an estimate more than 2 standard errors below 0 with
`fold_norm_mechanism`. All three carry `inference_gap`, withhold both limits as a pair, and keep
the point bound. Each limit is clamped at its point end, because $\bar\nu \ge \nu$ and
$M_K \ge \nu^2_{\sup}$ hold only in the population; the clamp only moves a limit outward, and
`SensitivityBounds.limit_clamped` records which limit it moved.

Registry: one L2 `ovb_limit` row per feature rule of a gated cell, `learned_rule` (S1 and S6's
value), `learned_rule+stacked_report` (S2), `learned_rule+split_mean` (S3),
`learned_rule+stratum+fold_evaluated_strata` and `learned_rule+fold_evaluated_strata` (S4),
`intermediate+learned_rule` (S5), `learned_rule+rule_contrast` (S6's contrasts) and
`learned_rule+optimal_rule` (S7, known mechanism only). Each row keys what its cells ran:
- TMLE at $n \ge 2000$ on two arms, with the cell's estimand names, outcome and treatment
  learners and fold count (10, or 5 for S4), and influence-curve inference;
- the plug-in rule, the intermediate's learner at S5 and no intermediate elsewhere, unweighted
  rows and pooled targeting;
- the cell's covariates per row and, for a binary outcome, a floor of 390 outcomes of each kind
  in each arm (420 at S5), between the minimum and the 5th percentile of the cells' property
  draws;
- a bias multiplier $|\rho|\sqrt{c_y c_d/(1 - c_d)}$ at most the cells' 0.274. Only 0.274 and
  zero (where the limits are the estimate's own interval at the matching level) carry evidence;
  strengths between rest on the pointwise theory, which holds at every fixed strength, and were
  not measured.

`FitConfiguration` gains `rule_learner`, `intermediate_learner`, `weighted`, `targeting` and
`strength`, and `CalibrationScope` the matching `rule_learners`, `intermediate_learners`,
`weighted`, `targeting_schemes` and `strength_max`. Every existing row leaves them unrestricted.
The bound passes its strength to the reading of its limits. Its confidence-limit robustness
value gets its own reading (`SensitivityBounds.rva_reading`, `rva_descriptive`, and
`rva_limit_licensed` and `rva_limit_sentence` in `to_dict()`) at the multiplier the value implies,
$|\rho|\,\mathrm{RV}_a/\sqrt{1 - \mathrm{RV}_a}$, as `robustness_value()` reads it, so both
surfaces agree on the same number. The summary marks that value descriptive when its reading is
unlicensed. The law, the split count of the split-mean row (licensed on the
linearity argument, as the estimate's row T38 is, and so stated in the row's sentence) and $n$
above 2,000 stay unkeyed, and the page's Limitations table says so. The reporting cells S8 to
S10 add no row.

## Evidence

The declared run of `learned-rule-ovb-limits` (commit 80da1a41, run from a2a603df) is committed
unchanged: 4,000 replications at n = 2,000 per cell. This PR edits none of its artifacts.

| reading | value | source |
| --- | --- | --- |
| primary tests | 22 of 22 pass; standardized bias -0.054 to +0.046, coverage 0.946 to 0.960, SE ratio 0.975 to 1.018 | `performance-tests.csv` |
| gated property cells | 82 of 82 pass (136 rows with the diagnostics) | `properties.csv` |
| calibration positives | 26 of 26 inside their bands, SE ratios 0.978 to 1.024, coverage 0.941 to 0.958; every `inflated_se_control` leaves the band | `properties.csv` |
| necessity pairs | 15 of 15; least displacement 2.27 positive-arm SDs against 0.25 | `properties.csv` |
| S5 refusal rate | 0.052 at $z = 0$ (99% upper 0.062) and 0.002 at $z = 1$, against 0.12; no `near_cutoff_suspect` | `properties.csv` |
| failed fits, clamped limits, refusals outside S5 | 0, 0, 0 | `properties.csv`, `run.log` |

The verdicts read against the plan's declared gates with no departure. Three readings carry no
verdict and are narrated on the page:

- Two `exact_endpoint_coverage` rows read below 0.96 at their 99% lower bound, S7's upper end
  (0.961) and S10's lower end (0.964), which the declared red-cell rule sends to diagnosis before
  narration. A read-only diagnosis of the committed replicates (no new fit or draw) finds no
  defect. On both rows the exact endpoint is the declared target, and the shortfall below 0.975
  is the inward second-order bias (S7: the regret $\theta_s - \theta_n$, identified from the
  same-draw necessity rows; S10: the in-sample optimism, inferred, since S10 has no necessity
  pair) plus the range-logit interval's narrowing on that side.
- The fold-norm gap reads 0.070 at `weak_blip` and 0.077 at `exceptional`, with one-sided coverage
  0.953 to 0.955 and 0.936 to 0.943. F27 holds both.
- The run log records library versions newer than the declared ones (for example numpy 2.5.5
  against 2.4.6), within the floating-version policy.

Witnesses (CLAUDE.md "exact-law checks are blind"): W7 rebuilds each fold's score by hand over its
validation rows. W8 checks the curve of $\hat{\bar\nu}$ against a finite-difference Gateaux
derivative on synthetic scores and on fitted frames in every setting; dropping the
$\omega_v n w_i/W_v$ factor, the stacked fold-weight term, the stratum share term or the
$\sigma^2$ term misses it. The review's mutations (`drop_sigma2`, `upper_no_share`,
`fold_share_sign`, `upper_curve_x3`, `nu_curve_x3`) each fail tests. W10 checks the majorant, W16
coherence on a strength grid, W17 the cap and W17 (c) its scope. The registry test adds mutation
controls on every keyed axis: n, learners, folds, estimand, arms, the known mechanism, the
covariate ratio, the event floor (every binary row must carry one), the rule learner, the
intermediate learner, weights, targeting and strength. Fresh fits with a blip rule learner, fold
targeting, weights, or a forest intermediate learner print descriptive limits, as do cf_y = cf_d
= 0.9, while cf_y = cf_d = 0.1 stays licensed. The optimal row is pinned to a known mechanism
against the S9 fit, each reporting cell's mismatch is asserted apart from the estimate cap, and an
experimental estimate under any row prints unlicensed (W17 (d)). Widening `_lr_rows` on each of
ten axes, one at a time, fails between 3 and 17 tests. Strength has value controls: every cap
equals the calibration multiplier, a multiplier 1% above it is refused, cf_d 0.195 and 0.205
(multipliers 0.270 and 0.278) read licensed and descriptive on the declared S1 fit, and
`robustness_value()` is checked at RVa near 0.05 (licensed), 0.25 (below the cap, but its
multiplier 0.289 is above) and 0.575 (descriptive). Scaling the cap by 2.5 or 3.2, reading the
robustness value at strength 0, dropping the RVa inversion, or reading the bound's RVa at the
bound's strength fails 18, 19, 3, 2 and 3 tests.

## Shared tests edited

- `tests/studies/evidence/registry.py` registers the study; `descriptions.py` describes its
  scenarios, estimands, cells and four new property families.
- `tests/studies/evidence/document.py` gates `rule_bound_necessity` and `reporting_necessity` on
  bias and prints the one-sided coverage (and gap) of the `exact_endpoint_coverage` and
  `fold_norm_gap` rows. `tests/unit/test_method_evidence.py` classifies the same families.
- `tests/canonical/clause-binding-reasons.csv` gains
  `learned-rule-ovb-limits,interval_calibration,refusal rate below bound,unperturbed input: tests.unit.test_learned_rule_ovb_limits_design:refusal_witness_rows`, and `tests/canonical/clause-bindings.csv` gains the study's seven
  binding witnesses.
- `tests/unit/test_check_summaries.py` names the five new axes in its plain-phrase check and
  adds two cases that reach them. `tests/unit/test_sensitivity_limit_coverage_registry.py` passes
  the new strength argument of `_limit_reading`.
- The study joins the screens that list every registered study: a `neutral` row in
  `tests/canonical/interval-audit-screen.csv` (no flip), and in
  `tests/studies/evidence/asymmetric_audit.py` the sets `BOUND_END_STUDIES` (its rows are ends
  of a sensitivity bound) and `CURRENT` (run under the shipped intervals), with its `current`
  row in `asymmetric-audit-screen.csv`. `_support_rows.EXEMPT_STUDIES` exempts it beside
  `ovb-limit-coverage`, since its limits are read through `VERDICT_EVIDENCE`.
- `tests/unit/test_refusal_codes.py` builds the study harness's `LimitRefused` with its own
  arguments (it already pickles through `__reduce__`), and
  `tests/unit/test_rule_widened_interval.py` points its margin mutation at `_clamped_limit`,
  where PR 2 moved the margin; the mutated run still fails.
- The pins of the removed refusals in the learned-rule test files now assert that the limits run,
  and the tutorial check pins the tutorial's limits as descriptive.

## Docs

Updated: the new method-evidence page `learned-rule-ovb-limits.md` (results, measured values,
limitations), `method-evidence/index.md`, `validation-grid.md`, `technical-reference/index.md`,
`validation-methods.md` (the limits and the registry rows), `point-treatment-tmle.md`,
`scope-and-refusals.md`, `evidence.md`, `hard-stop-review.md`, `learned-rule-stacked.md`,
`user-guide/learned-rules.md`, `development/example-notebooks.md`, `roadmap.md` (the (n2) row now
holds only the benchmark), the study's `README.md` status, and the markdown of
`examples/treatment-rules.ipynb`. Each other page `docs_impact` lists is waived below.

## Checks

- `ruff format --check .`, `ruff check .`: clean. `mypy` on `_interpretation.py` and
  `omitted_variable.py`: no issues.
- Before the registration review: two targeted batches, 7812 passed (one failure, the seed check,
  fixed) and 1276 passed, 11 skipped.
- After its fixes:
  - the registry and design tests of this study, the scope-machinery files
    (`test_check_summaries`, `test_refutation_gate`, `test_omitted_variable_part_g`,
    `test_evalue_part_g`, the refuter and limit-coverage registries), the learned-rule bound files,
    the documentation, provenance, registry and seed-root tests: 8305 passed (with 11 failures,
    fixed and rerun), then 6863 passed;
  - `test_method_evidence.py -k "ovb-limits or ovb_limits or binding or grid or registry or
    reason"`: 1835 passed, 192 skipped;
  - `tests/canonical/property_differential.py` on every case of this study (61 perturbations, 68
    extra-column shards, the threshold, the complete-case, own-binding and seven witness cases,
    and 68 shards of the stated reason): 207 passed in 57 minutes.
- After the registration re-review's fixes: the registry, check-summary, limit-coverage, bound,
  part G, repeats, sensitivity-summary, optimal-rule, refutation-gate and neighbouring registry
  files, the design, serialization and documentation tests: 7308 passed;
  `test_method_evidence.py -k "ovb-limits or ovb_limits or grid"`: 1783 passed, 182 skipped.
- After the third review round (strength rounding in the scope mismatch, `rva_reading` in the public
  signature) and the merge of main (#888; the conflicts in `test_method_evidence.py` and the
  technical-reference index kept both sides): the summary-contract, refusal, registry,
  check-summary and limit-coverage files 3838 passed; `test_method_evidence.py` on this study,
  variable importance and the diagnostic families 312 passed, 22 skipped.
- `nox -s docs` succeeded. `python -m tests.prose` left no unjudged finding, and the ledger did not
  change.
- `python -m tests.docs_impact --worktree --body-file` on this body: PASS.
- The fast suite was not run in the cloud; CI runs it.

Docs-waiver: docs/user-guide/estimands.md: it names no omitted-variable bound or limit of a rule
Docs-waiver: docs/user-guide/policies.md: it names no omitted-variable bound or limit of a rule
Docs-waiver: docs/user-guide/refutation.md: the cap reads only learned-rule and optimal-value limits, which this guide does not describe
Docs-waiver: docs/user-guide/sensitivity.md: the guide states no learned-rule setting and stays true

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Xubybzoynh4Wv4fyR
