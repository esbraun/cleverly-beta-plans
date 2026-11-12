# Fix-3 plan: Wald intervals in small strata and sparse arms

Status: **rev 2**, 2026-11-12 (plan remediation). Code base cleverly-tmle `origin/main` = `1136744`;
every `file:line` is at that commit. Inputs: `TRACKER.md` row Fix-3 and "Fixes first";
cleverly-tmle `docs/roadmap.md` "Red-cell owners" (lines 406-521); `rows/Fix-3/sources.md` (plans
#563) and `rows/Fix-2/sources.md` (plans #568), both first-hand reads; the guide files
`science.md`, `studies.md`, `process.md`, `decisions.md`; the review of rev 1
(`rows/Fix-3/plan-review.md`, plans `0ae98d9`); the Fix-2 plan rev 2 (plans branch
`claude/project-thread-obrtl5-fix2`, commit `a023772`, sections 1.2, 2.5, 2.6, 5.7, 7, D6, D7)
and its diagnosis (`3b20ad9:rows/Fix-2/diagnosis.md`); `band-finite-sample-plan.md` rev 2.2.

Every number marked **(exploratory)** comes from this planning session's simulations on
undeclared seeds or from a post hoc re-read of committed rows. None is registered evidence and
none decides a verdict. Scripts and their printed outputs are in `rows/Fix-3/exploratory/`; the
parquet files they read were not kept. Rev 1's scripts (`sim_strat.py`, `sim_gen.py`,
`sim_ladder.py`, `ladder_an.py`, `analyze.py`, `size.py`, `nu_strat.py`, `cells.py`,
`cov_t_rows.py`, `primary.py`) wrote the fits; rev 2 adds `sim_fresh.py` (four laws not used to
choose the rule), `fresh_an.py`, `scale_compare.py`, `floor_under_logit.py`,
`empty_cell_prob.py` and `rev2_sizing.py`, each with a `.out` file of what it printed.

## Rev 2

Rev 2 changes the correction. Rev 1 put every unclustered interval on a Student t reference at
the moment-matched df, on the identity scale, and withheld estimates below 5 df. Re-weighing the
scale on merit (finding 6) and testing the rule on four laws it was not chosen on (finding 7)
showed two things **(exploratory, section 2.8)**:

- On bounded binary-outcome targets the error is the coupling of the estimate with its standard
  error, not the noise of the variance. The range-logit interval with the normal reference covers
  0.955 on the boundary arm mean and 0.956 and 0.953 on a fresh rare-event law, where identity
  plus t covers 0.940 with 25% of one estimand withheld. Adding the t to the logit interval
  over-covers (0.966 to 0.974).
- A withholding df floor removes intervals that cover. On the three fresh continuous laws the
  fits a floor of 5 would withhold cover 0.97 to 1.00 under the normal reference, and the floor
  cuts marginal coverage from 0.95 to 0.91 on the symmetric heavy-tailed law. A t at
  `max(nu, 5)` with nothing withheld is never worse than normal there and lifts coverage by about
  0.01.

So rev 2 ships a scale rule for bounded targets, a capped t for every other unclustered
interval, and one withheld case, the constant arm cell. That removes the df-triggered status
(`"sparse_influence_plugin"`), with it blocker 1's conflict, and Fix-2's df-trigger branch of
D7.

| finding | disposition | where it changed |
| --- | --- | --- |
| 1 BLOCKER "not sticky" rule erases the constant-cell status and launders labels | **adopted, by removal**: no status is set from the df. The only new status, `"constant_arm_cell_plugin"`, is set by builders and inherited by contrasts; `__post_init__` computes the df and never touches `inference`. A builder never replaces a status that already withholds; it does replace a shown labelled status, and the record says so. T7b, T7c added | 1.2, 3.1, 4 (T6, T7, T7b, T7c) |
| 2 BLOCKER `composite-high-arm` would close on fresh draws | **adopted**: an owner closes by the correction only with a passing paired-gain clause against the normal interval on the same fits. `composite-high-arm` stays a standing record | 5.2, 5.4, 5.5, 6.2 |
| 3 BLOCKER withheld-as-miss carries an over-covering cell under 0.98 | **adopted**: the lower leg reads withheld-as-miss, the upper leg reads shown-only. A cell whose predicted withheld share exceeds 0.5% is reported, not gated, because its lower leg would then measure the law's empty-cell probability rather than the interval (0.49 pass probability at perfect calibration with 1.6% withheld, `rev2_sizing.out`) | 5.1, 5.2, 5.4 |
| 4 MAJOR band membership conflicts with Fix-2 | **adopted** as Fix-2 rev 2 D7 states it. No estimate is withheld on its df any more, so the df-trigger case does not arise. A constant-cell estimate makes the fit's band refused under Fix-2's band status `"constant_arm_cell"`, counted not covered. T6 and T10 rewritten | 1.2, 2.9, 3.1, 4, 7 |
| 5 MAJOR sizing wrong or uncomputed | **adopted**: every gated clause's pass probability at perfect calibration and their product, 0.96, computed in `rev2_sizing.py`. The n = 500 and 1,000 cells are reported. The leverage SE leg is one-sided at R = 4,000 | 5.4 |
| 6 MAJOR logit exclusion rests on a misread decision | **adopted**: Q1 bounded only the band row. Re-weighed on merit: the range-logit interval is the correction for bounded targets | 2.4, 2.6, 2.8, 8.9 |
| 7 MAJOR rule chosen on diagnosis draws; Kish never falsifiable | **adopted**: Fay-Graubard App. B and Kauermann-Carroll Theorem 2 cited with their independence condition. Four fresh laws were simulated before the choice was fixed. Three of them are gated cells, and two paired falsifiers are declared with consequences for PR 2. The boundary cells are stated to re-measure the rule on its diagnosis law | 0, 2.5, 2.8, 5.2, 5.3 |
| 8 MAJOR shown-only ladder cells cannot fail | **adopted**: n = 500 and 1,000 are reported, with the claim limit stated on the inference and evidence pages | 5.2, 6.1 |
| 9 MAJOR harness counts floored fits with a normal interval | **adopted**: under the constant-cell status `plugin_interval` returns `(nan, nan)`, so every row counts the fit as not covered without a schema change. With no df floor, the monotone argument holds for unbounded targets. Bounded targets change scale, which is not monotone, so the audit recomputes their committed rows exactly from `estimate`, `std_error` and `truth` with no refit, and a data-only scan finds constant cells on every committed seed | 1.2, 3.1, 5.6 |
| 10 MAJOR non-H1 masking control cannot show masking | **adopted (second remedy)**: law L stays as the DR-TMLE family's non-H1 cell under the guide's rule. It is stated not to be a masking test of the correction, and the paired clause that passes trivially is dropped | 2.3, 5.2, 5.3 |
| 11 MAJOR missing sites | **adopted**: each site has a decision and a test | 3.3, 4 (T20-T23) |
| 12 MAJOR owner dispositions | **adopted** as remediated, with the clarifying sentence and the TRACKER note | 5.5, 6.2 |
| 13 MAJOR docs, ledger and support list incomplete | **adopted**: files added; the df column prints below 250 df; the slow notebook tests are in PR 2 | 1.1, 6.1, 7 |
| 14 MINOR Kish signature; Fix-8 order | **adopted**: `kish_count(curve, *, rows=None, centered=True)` in `influence.py`, no floor (Fix-2 rev 2 D6); merge order stated; the composed half-width is in neither study | 2.9, 3.1, 7 |
| 15 MINOR reason text misstates the sources | **adopted**: the only withheld case is now the constant cell, justified by this plan's evidence. The cap at 5 cites the sources only for "no source calibrates below about 5 df" | 1.2, 2.5 |
| 16 MINOR one-sided uses under skew | **adopted**: the sensitivity page states that a one-sided limit takes the t widening as a conservative adjustment without a calibration claim; one-sided miss rates are reported per cell | 3.3, 5.1, 6.1 |
| 17 MINOR centring differs from the stratum variance | **adopted**: stated, with its order | 2.5 |
| 18 MINOR Kish control power | **adopted**: 0.78 at 0.974 | 5.3 |
| 19 MINOR directory count | **adopted**: 134 `properties.csv` in 148 directories | 5.6 |
| 20 MINOR withholding is data-dependent | **adopted**: withholding now reads the data, not an estimated df. Each cell reports its constant-cell rate against the exact probability (`empty_cell_prob.out`: 0.104, 0.011, 0.0001 at n = 500, 1,000, 2,000; 0.015 on the rare law) | 2.8, 5.1 |
| 21 NIT bit-for-bit refactor | **adopted**: relative tolerance 1e-12 | 4 (T11) |
| 22 NIT paths | **adopted**: full paths | throughout |

Rev 2 supersedes rev 1's Decision summary, sections 1.1-1.3, 2.4-2.8, 3, 4, 5 and 8 in full,
and sections 0, 6 and 7 in part. Sections 2.1-2.3 stand with the edits marked. Rev 1 stays in
git history (`0066716`).

## Decision summary

| question | decision |
| --- | --- |
| correction | **Two rules by kind of target, on the existing estimate and standard error.** (a) A bounded binary-outcome target (an estimate with `bounds`, which `parameter_bounds` sets for a mean or a difference of means of a binomial outcome, `src/cleverly/inference/influence.py:151-172`) takes the Wald interval on the range-logit scale (logit for a mean, `2 atanh` for a difference, `src/cleverly/inference/delta.py:157-191`), with the normal reference. (b) Every other unclustered influence-curve interval, p-value and test takes a Student t reference at `max(nu, 5)`, with `nu = 2K / (1 - K/m)` the moment-matched df of the plug-in variance over the `m` rows that carry the curve and `K` its Kish count (section 2.5) |
| withheld | one case: a **constant arm cell**, where a treatment arm the estimate reads holds a single observed outcome value in its stratum. No df sees it (section 2.8). New withheld parameter status `"constant_arm_cell_plugin"` (text in 1.2). No estimate is withheld on its df |
| rejected | identity scale plus t with a withholding floor (rev 1: withholds intervals that cover, 2.8); logit plus t (over-covers 0.966 to 0.974); Kish as the pointwise df (Fay-Graubard's realised-term df, conservative there and here); leverage factors HC2/HC3/CR2 (nothing to repair under cross-fitting); the targeted bootstrap as a default (1.3) |
| default or gated | **default** for every unclustered estimate. Both parts are self-gating: the range-logit and identity intervals agree to first order as `n` grows, and `t_{max(nu,5)} / z - 1 ~ 1.24 / nu` vanishes as `nu` grows like `n` |
| clustered estimates | unchanged: identity scale, today's cluster rule (`reference_df = J - 2` below 40 clusters). Fix-4 owns them |
| band | studentization unchanged. A constant-cell estimate makes the fit's band refused under Fix-2's band status `"constant_arm_cell"` (Fix-2 rev 2 D7). On a bounded target the pointwise interval is now on the band's own default scale (`DEFAULT_BAND_SCALE = "logit"`, `src/cleverly/inference/multiplier.py:240`) |
| shared with Fix-2 | `kish_count(curve, *, rows=None, centered=True)` in `influence.py`, no floor, added by whichever row lands first. The pointwise rule reads `2K / (1 - K/m)` capped at 5; the band reads `max(K, 5)`. The same function and the same cap at 5, with different df values (2.9) |
| claim | asymptotic validity unchanged. Finite-sample calibration only where the registered study measures it, and a stated limit where it measures a failure (the heavy-skew continuous law, the DR-TMLE stratum) |
| what it does not fix | SE-ratio reds (no interval rule moves `mean SE / SD`); stratified DR-TMLE `ey[1][V=2]` (SE ratio 0.94, pooled bias; corrected 0.929 on the logit scale); a heavily skewed continuous outcome in a small stratum (0.863 normal, 0.888 corrected, SE ratio 0.85) **(exploratory)** |
| study | `small-sample-wald`: the owners' laws, a boundary ladder, three fresh laws as gated cells (plus a fourth as a reported limit), two paired-gain clauses, a constant-cell witness and control, a non-H1 family cell, a leverage pair. 13 gated coverage cells; family pass probability at perfect calibration **0.96**. About 22 CPU-hours, declared budget 45 (5.7) |
| PRs | PR 1: `kish_count`, `satterthwaite_df`, `constant_outcome_cells`, the estimate's `small_sample_df`, float df in `delta.py`, row columns, the study. PR 2: the default flip, the new status, the band refusal (with Fix-2), the sites of 3.3, the audit and the regeneration (5.6), the docs. Fix-3 closes at the PR 2 merge; owners close only by their own text (5.5) |
| for Eric | E1: the range-logit pointwise interval becomes the default for every unclustered binary-outcome mean and difference, library-wide (8.9). Recommended yes |

## 0. Sources read

All source claims come from `rows/Fix-3/sources.md` or `rows/Fix-2/sources.md` at the locators
given. **[derivation]** marks this plan's own reasoning.

| source (version read) | locator | what it gives this plan |
| --- | --- | --- |
| Bell and McCaffrey 2002, *Survey Methodology* 28(2) | Fix-3 §4; §5-6; Discussion | Satterthwaite df for a variance that is a weighted sum of chi-squares; a df from residual-based `V` "extremely conservative"; the approximation "may overcompensate", and the problem "does not seem noteworthy until the Satterthwaite degrees of freedom drop below 5" |
| Imbens and Kolesar 2016 (NBER WP 18478; March 2016 draft) | Fix-3 §1, §2 (eq. 2.6), §2.6, §3.3; Fix-2 §8 | HC2 with a BM df; the feasible Welch df "often leads to substantially conservative confidence intervals"; normal interval 0.77 at `N = 30, N_1 = 3` |
| Pustejovsky and Tipton 2018 (arXiv v2) | Fix-3 §3.1 display (11), §6 | Type I error at or below nominal "so long as the degrees of freedom are larger than 4 or 5" |
| Fay and Graubard 2001 (author copy) | Fix-3 §2.2-2.3, §3.1-3.2; **Fix-2 §7, App. A and B** | App. A: `d = {trace(B_1 Psi)}^2 / trace(B_1 Psi B_1 Psi)` by matching a Gamma to the first two moments of the sandwich quadratic form, under condition (3) that numerator and denominator are approximately independent. App. B: with realised terms, `d_hat = R / (1 + (R-1)/(K-1)^2)`, `R` the Kish count of the squared centred terms; size 0.034 against 0.055 for the smoothed df at `K = 20` (conservative) |
| Kauermann and Carroll (SFB 386 Paper 189, 2000; JASA version not read) | **Fix-2 §4**, Theorem 2 display (8), §4.2 display (9), pp. 11-13 | coverage of `theta_hat +- z sigma_hat / sqrt(n)` is `1 - alpha - phi(z) var(sigma_hat^2)(z^3 + z)/(8 sigma^4) + O(n^-3/2)`, assuming `sigma_hat^2` independent of `theta_hat - theta`; t quantiles do not correct the deficit in general; their adjusted quantile reproduces the exact t when `var(sigma_hat^2) = 2 sigma^4/(n-1)`; "slight overcoverage" on logistic and Poisson data |
| Hall 1986, 1988 (*Ann. Statist.*), via `band-finite-sample-sources.md` §3, §3a as cited in Fix-2 §3 | one-sided coverage error of the studentized mean carries `-(3/2) gamma^2` | skewness enters the coverage error of a studentized mean; Kauermann-Carroll's display omits it (Fix-2 §4, Limits) |
| Rothe 2017 (IZA DP 8758) | Fix-3 §3 Props 1-2, §4.1.2-4.1.3, §6.1 | coverage error of the normal interval driven by the thinnest cell's count |
| Brown, Cai and DasGupta 2001 | Fix-3 §10 | Wald coverage worst near 0 or 1 (worst case 0.905 at `np >= 10`); the Wilson interval inverts a score test whose null variance is a function of `p` alone. That is the mean-variance coupling this plan's scale rule addresses. A TMLE curve has no such variance function, so the Wilson interval has no direct analogue **[reader's derivation]** |
| MacKinnon and White 1985; Long and Ervin (1999 draft) | Fix-3 §2-5; Fix-2 §5 | HC corrections repair least-squares leverage only; nothing to repair under cross-fitting |
| Tran et al. 2023; Coyle 2017 ch. 1; van der Laan 2017 | Fix-3 §3-6, §1.1-1.5; Fix-2 §6 | the targeted bootstrap: evidence at n = 500 with correct parametric nuisances only; no df rule |
| Benkeser et al. 2017 | Fix-3 §4-5 | DR-TMLE's reduced-dimension correction is a bias correction |
| Chernozhukov, Chetverikov and Kato 2013, 2017; Pallmann, Ritz and Hothorn 2018 | Fix-3 §11; Fix-2 §2 | band theory, Fix-2's |

Not read, and nothing here rests on them: the JASA version of Kauermann-Carroll, Hall 1988
*JRSS B* and Hall 1992, Pipper et al. 2012, Lipsitz-Ibrahim 1999, Kish 1965, the published
versions of Rothe, Imbens-Kolesar, Pustejovsky-Tipton and Long-Ervin.

## 1. Scope

### 1.1 What ships

1. **Shared helper** `kish_count(curve, *, rows=None, centered=True) -> float` in
   `src/cleverly/inference/influence.py`: `(sum u^2)^2 / sum u^4` over the rows given (default
   all), centred when asked, `inf` for a zero curve, no floor. It moves the study helper
   `tests/studies/evidence/simultaneous.py:333-339`. The signature is Fix-2's (rev 2 D6), and
   whichever row lands first adds it.
2. **The df** `satterthwaite_df(curve, *, rows=None, centered=True) -> float` beside it:
   `2K / (1 - K/m)` over the carrying rows (section 2.5). The model check's private
   `_satterthwaite_df` (`src/cleverly/longitudinal/structural.py:1151-1189`, `count == 1`) calls
   it, a result-neutral refactor pinned at a relative tolerance of 1e-12.
3. **The estimate's df.** `ParameterEstimate` gains an `init=False, compare=False, repr=False`
   field `small_sample_df` set in a new `__post_init__` from its own curve (`replace` recomputes
   it). It also gains a property `effective_df`: `reference_df` on a clustered estimate, `None`
   (normal) on a bounded one, and `max(small_sample_df, 5.0)` otherwise. `__post_init__` sets no
   status.
4. **The range-logit interval (PR 2).** `_wald_interval` and `_plugin_wald_test`
   (`src/cleverly/inference/influence.py:814-889`): an unclustered estimate with `bounds`, no
   `transform` and scale level or difference builds its interval and test through
   `Transform.range_logit(*bounds)` with the normal reference. Every other unclustered estimate
   reads `effective_df`. A null on or outside the open range has p-value 0 and an infinite
   statistic, which is what duality with an interval inside the range implies (T9).
5. **The constant cell (PR 1 detector, PR 2 status).** `constant_outcome_cells(outcome,
   treatment, rows, *, weights=None, observed=None) -> frozenset` returns the arms whose observed
   outcomes over `rows`, among rows of positive weight, take one value. Builders use it in PR 2
   (section 1.2).
6. **Fractional df.** `reference_quantile`, `one_sided_quantile`, `wald_ci`, `wald_statistic`,
   `two_sided_pvalue` (`src/cleverly/inference/delta.py:214-380`) take `df: float | None`, with
   `math.inf` as normal and `df < 1` refused as today.
7. **Reporting.** `to_dict()` and frames gain `df` (`inf` for normal) and `interval_scale`
   (`"identity"`, `"log"`, `"range_logit"` or the transform's name). `summary()` prints a `df`
   column when any estimate's effective df is below 250, where the widening exceeds 0.5%, and
   one footnote line when any interval is on the range-logit scale. `reference_text`
   (`src/cleverly/inference/_summaries.py:65-78`) prints `t, 17.5 df (Satterthwaite)`,
   `t, 5 df (Satterthwaite, floor)` or `t, 18 df (clusters)`.
8. **Study rows.** `replicate_row` (`tests/studies/evidence/properties.py:493-531`) and the
   primary rows record `df`, `curve_kurtosis`, `carrying_rows` and `interval_scale`, so that
   every control and falsifier is recomputed from rows.
9. **The registered study** `small-sample-wald` (section 5) and the PR 2 audit (5.6).

### 1.2 What is withheld, with text

**Constant arm cell: withheld, parameter status `"constant_arm_cell_plugin"`.** The record joins
`STATUS_RECORDS` and `PARAMETER_STATUSES` (`src/cleverly/_inference_status.py:712-715`), modelled
on `"constant_node_plugin"` (`:578-616`), code `RefusalReason.INFERENCE_GAP`,
`interval="withheld"`, `reopened_by="F41"` (8.1).

- `reason`: "An estimate reports no confidence interval, no p-value and no standard error when a
  treatment arm it reads holds a single observed outcome value within its stratum, for example
  no events. The arm's term of the influence curve is then close to zero although the true
  outcome variance there can be positive, so the plug-in standard error leaves that arm's
  variance out, and no degrees-of-freedom rule can detect it: its degrees of freedom read like
  those of an ordinary estimate. On the registered boundary law such intervals covered in none
  of 215 samples. A contrast or ratio that reads such an estimate takes this status too, and a
  fit with such an estimate reports no simultaneous band. The plug-in standard error remains as
  a diagnostic under plugin_std_error; no plug-in interval is given. F41 in docs/roadmap.md
  holds the route that reopens it."
- `plain_reason`: "One treatment group in this estimate's subgroup shows a single outcome value
  (for example, no events), so the data say nothing about that group's spread and no standard
  error or interval can be estimated. More data in that group, or a coarser question, is
  needed."
- `assessment_note`: "the reported spread is a constant-cell diagnostic: an arm the estimate
  reads shows one outcome value, so the spread leaves that arm's variance out".
- `bootstrap_note`: "a diagnostic; a resample has the same constant cell, so the bootstrap
  spread leaves the same variance out".
- `diagnostic_noun`: "constant-cell plug-in diagnostic". `alternative`: `NO_ALTERNATIVE`.

**Where it is set.** Builders, not the curve. Each point-treatment builder with a discrete
treatment calls `constant_outcome_cells` on the rows an estimate reads and builds that estimate
with the status. The TMLE sites are `_estimates_for` and `_stratum_estimates`
(`src/cleverly/estimators/tmle.py:5912`, `:6048`); the DR-TMLE, composite, multi-arm and MSM
builders are located in PR 2 under T18's per-family cases. `stamp_inference` keeps a built status
(`src/cleverly/inference/influence.py:559-565`). A contrast or ratio built from estimates
(`src/cleverly/inference/results.py:198-270`, `:315-360`, `:795-897`) takes the status when any
input has it. An estimate whose value lies on or outside its `bounds` takes it too: the
range-logit interval is undefined there, and in the measured laws that case arises only from a
constant cell. Repeated cross-fitting reads the whole-sample rows, so every draw agrees. Fold-level
estimates (`tmle.py:6493-6503`) read the same whole-sample rows. **[derivation]** A continuous
outcome triggers it only in a cell of one distinct value. Continuous treatments are out of scope.

**Precedence (finding 1).** A builder sets the status over `"influence_curve"` and over any status
that shows its interval (`"estimated_weight_plugin"`, `"low_dose_support_plugin"`,
`"working_model_projection"`, `src/cleverly/_inference_status.py:395, 571, 680`), since the
interval is withheld either way. It never overrides a status that already withholds; the first
withholding reason stands. Nothing recomputes the status, so `replace` keeps it (T7b), and the df
never changes a status (T7c).

**What the accessors return.** `std_error`, `ci`, `pvalue`, `wald_test()` raise `CapabilityError`
with the reason. `plugin_std_error` returns the plug-in number. `plugin_interval` returns
`(nan, nan)`. With no valid plug-in interval at a constant cell, every study row then records the
fit as not covered through `reported_inference` (`tests/studies/evidence/schema.py:46-76`) with
no schema change (finding 9).

**The band.** A fit whose band family holds a constant-cell estimate builds no band and records
Fix-2's band status `"constant_arm_cell"`, with Fix-2's text (Fix-2 rev 2, 1.2). This replaces,
for this status only, the rule that a withheld estimate leaves the band
(`src/cleverly/estimators/tmle.py:2323-2329`). Fix-2's PR or this row's PR 2, whichever lands
second, carries the band change with Fix-2's test 11.

**Not withheld.** No estimate is withheld on its df. Below 5 the t reference reads 5 df (2.5).
Clustered estimates keep today's interval. In-sample flexible learners are neither refused nor
repaired: the df corrects the reference of an honest variance and cannot repair one shrunk by
own-row overfitting, as the leverage pair shows (5.2).

### 1.3 Out of scope

- SE-ratio legs. No interval rule changes `mean SE / SD`.
- Bands and their studentization (Fix-2), clustered intervals (Fix-4), linear-remainder bias
  (`docs/technical-reference/dr-tmle/theorem.md:528-571`) and the pooled one-correct bias (Fix-6).
- Joint tests over several coefficients (`src/cleverly/effect_curves.py:178-202`, the structural
  Hotelling): they keep their chi-squared or Hotelling reference (3.3).
- The targeted bootstrap as a default: Tran et al.'s evidence is at n = 500 with correct
  parametric nuisances (§5), Coyle's needs joint targeting of the variance (§1.5), neither gives
  a rule for strata or for the DR-TMLE alternation, and each adds `B` refits per fit.
- Intervals for a constant cell (F41).

## 2. Theory

### 2.1 Estimands and identification

Unchanged (rev 1 2.1). Fix-3 changes no estimand, identification condition, estimator,
influence curve or variance. It changes the reference distribution, and for bounded targets the
scale on which the Wald interval is formed.

### 2.2 Influence curves

Unchanged. A stratum parameter's curve is `I(V = s) D_s(O) / p_s` embedded with `n_s / n`
(`tests/studies/stratified_law.py:16-26`, `src/cleverly/estimators/_strata.py:737-748`). `K` and
`kappa` are scale-invariant, so the df is the same on every scale (Fix-2 rev 2 2.1).

### 2.3 Remainders and the linear-remainder check

The correction has no remainder: it changes a reference distribution, and on bounded targets a
monotone reparametrization of the interval, of an existing asymptotically linear estimator. The
estimator families keep theirs (rev 1 table: stratified TMLE and MSM products; DR-TMLE,
composite and multi-arm MAR linear in each one-wrong branch,
`docs/technical-reference/dr-tmle/theorem.md:462-571`, with the owner cells under H1 or H2). The
guide's rule ("The linear-remainder check") requires a registered non-H1 cell for the families
whose remainder has the linear form. Law L of `drtmle-one-inconsistent-nuisance` supplies it
(5.2). **Edit (finding 10):** law L's df is large and its arm means are far from the bounds, so
the corrected interval there is close to the normal one. The cell satisfies the family's non-H1
rule; it is not a test that the correction masks a first-order bias. **[derivation]** At large
`n` the range-logit and identity intervals agree to first order, and the capped t widens by
`O(1/nu)`. Neither can hide an `O_P(1)` bias of the studentized statistic.

### 2.4 Two mechanisms, two remedies

**[derivation]** A Wald interval of an influence-curve estimator can fail in finite samples for
two separable reasons, and the two have different remedies.

1. **Coupling of the estimate with its standard error.** For a binomial-type mean the plug-in
   variance is close to a function of the estimate itself: the IC terms of an arm mean are
   `A/g (Y - Q) + Q - psi`, and when few rows hold the rarer outcome the estimate and its SE move
   together. Near a bound, a sample with too few rare outcomes has an estimate pushed toward the
   bound and an SE pushed toward 0. Brown, Cai and DasGupta locate the worst Wald coverage there,
   and their Wilson interval works because the null variance is a function of `p` alone (Fix-3
   §10). The library already ships the remedy for bands: `parameter_bounds` keys the logit band
   on "the binomial mean-variance coupling the logit band corrects"
   (`src/cleverly/inference/influence.py:165-168`). On the logit scale the delta-method SE is
   `se / (p(1-p))`, which grows as `p_hat` nears the bound, so the coupling's direction is undone.
2. **Noise of the variance estimate.** When the estimate and its variance estimate are
   approximately independent, the coverage deficit is linear in `var(sigma_hat^2)/sigma^4`
   (Kauermann-Carroll Theorem 2 display (8), Fix-2 §4), and a t reference with matched df repairs
   it (their Example 5; Fay-Graubard App. A). For IC terms, `var(sigma_hat^2)/sigma^4 =
   (kappa - 1)/m = 2/nu`, so the moment df targets that quantity (Fix-2 Verdict 4,
   **[derivation]** there).

Mechanism 2's remedy assumes the independence that mechanism 1 violates (Kauermann-Carroll's
stated assumption; Fay-Graubard App. A condition (3)). For a bounded binomial target, the scale
removes the coupling, and stacking a t on top double-counts. Exploratory evidence agrees: logit
plus t over-covers (0.966 to 0.974) on both bounded laws measured, while logit alone covers
0.953 to 0.957 (2.8). For a target without a known range (a continuous outcome's mean or
difference, a working-model coefficient, a ratio on the log scale, a user transform) there is no
variance function to undo, and the t is the remedy. That is the rule of the Decision summary.
It is a design choice resting on this mechanism split and on the exploratory evidence. No source
read derives it for a TMLE curve, and the study tests it on fresh laws (5.2, 5.3).

### 2.5 The df rule (unbounded targets)

**[derivation]** Let `u_1, ..., u_m` be the curve's terms on the rows that carry it, centred at
their mean for `covariance_rule="centered"`. Matching `nu V_hat / E V_hat ~ chi^2_nu` with
`Var(sum u^2) = m (mu_4 - sigma^4)` gives

```text
nu = 2 (sum u^2)^2 / sum (u^2 - mean(u^2))^2 = 2m / (kappa_hat - 1) = 2K / (1 - K/m),
kappa_hat = m sum u^4 / (sum u^2)^2,   K = (sum u^2)^2 / sum u^4 = m / kappa_hat.
```

This is the shipped `_satterthwaite_df` with one contrast (`structural.py:1177-1188`) and
`2 / variance_rel_sd^2` of `src/cleverly/inference/sparse.py:1-41`. `nu = inf` when
`kappa_hat <= 1`, and `nu >= 2m/(m - 1)`.

**Why moment, not Kish.** `K` is the realised-term df of Fay and Graubard App. B (`R` there, up
to the factor `1 + (R-1)/(K-1)^2`), conservative in their simulations (size 0.034 against
0.055), and the "feasible" df Bell-McCaffrey and Imbens-Kolesar found conservative. The moment df
estimates `var(sigma_hat^2)` directly, which is the quantity Kauermann-Carroll's display shows
drives the deficit. Exploratory: Kish over-covers on every unbounded cell measured (0.9675
against 0.9535 on the symmetric heavy-tailed law; 0.974 against 0.970 on the logit-MSM slope). A
paired falsifier on the fresh laws tests it (5.3).

**The cap at 5, not a withholding floor.** The reference reads `max(nu, 5)`. No source read
calibrates a t reference below about 5 df (Bell-McCaffrey Discussion; Pustejovsky-Tipton §3.1),
so a df below 5 is not used. Withholding there was rev 1's rule, and the fresh laws reject it:
the fits a floor of 5 would withhold covered 0.968 to 1.000 under the normal interval on the
three continuous laws, because a large observation that drops the df also inflates the SE
(`fresh_an.out`, `floored_z`). With the cap, the interval is never narrower than the normal one,
and on those laws it reads within 0.002 of the uncapped t. The cap matches Fix-2's band floor, so
the pointwise reference is never heavier than the band's: the pointwise df `max(nu, 5)` is at
least the band's `max(K, 5)`, since `nu >= 2K`. Fix-2's containment argument (rev 2, 5.7) then
holds.

**Rows that carry the curve.** `m` counts rows with a non-zero term, as in rev 1:
conditional on `n_s` the stratum statistic is the within-stratum one. Counting all `n` rows gives
`2 n_s / (kappa_s - n_s/n)`, which is conservative and material only for small light-tailed
strata (6.7 against 10 at `n_s = 10`, T5). `K` is unchanged by zero rows, which is why Fix-2 can
read it over all rows.

**Centring (finding 17).** The df centres `u` within the carrying rows. The stratum variance
(`_strata.py:741`) is `sum(curve^2)/n^2`, uncentred, under `covariance_rule="centered"`. The
stratum curve has mean zero at the targeted fit up to the score tolerance, so the two differ by
`O(1/m)` in `sum u^2` and the df by `O(1/m)` relatively. The df takes no centring rule from the
variance's construction.

**Cross-fitting, repeats, contrasts.** As in rev 1: the rule reads the stored curve, including
the fold-evaluated curve scaled `n/(V n_v)` (`tmle.py:6497-6503`); repeated draws read the
central draw's curve; a contrast or ratio reads its own delta-method curve. `working_model_means`
(`src/cleverly/msm.py:1700-1717`) and `EffectCurve.predict` (`src/cleverly/effect_curves.py:573-584`)
compute a per-level df from `phi' IC`. Under cross-fitting no own-row shrinkage exists for HC2
or HC3 to repair (MacKinnon-White §2; Long-Ervin, Fix-2 §5); the leverage pair witnesses it.

### 2.6 The scale rule (bounded targets)

An unclustered estimate with `bounds = (a, b)` (a mean `(0, 1)` or a difference `(-1, 1)` of a
binomial outcome) and no user `transform` forms its interval as

```text
f = range_logit_(a,b),   [f^-1(f(psi) - z se f'(psi)),  f^-1(f(psi) + z se f'(psi))],
```

which is the logit interval for a mean and the `atanh` interval for a difference. This is the same
map the default band uses (`src/cleverly/inference/multiplier.py:291`, `Transform.range_logit`,
`src/cleverly/inference/delta.py:157-191`). The reference is normal (2.4). The interval lies
inside `(a, b)`. The test of a null `h` maps `h` through `f`. A null on or outside the open range
has p-value 0 (1.1 item 4). Ratios are already on the log scale and contrasts with a user
`transform` keep theirs; both take the capped t. A continuous outcome has no `bounds`, even
with declared outcome bounds (`influence.py:165-168`), and takes the capped t on the identity
scale.

### 2.7 What is claimed

As `n -> infinity` with a fixed law, both rules converge to the normal Wald interval, so
validity is unchanged (Slutsky; the delta method for the scale). For unbounded targets the
corrected interval is never narrower than the normal one on the same sample. For bounded targets
the range-logit interval is not nested with the identity one: it is shifted away from the nearer
bound. Calibration at the nominal level is claimed only where the registered study measures it,
conditional on an interval being shown where withholding occurs. A failure the study measures is
a stated limit (the heavy-skew law, DR-TMLE stratum two). No finite-sample guarantee is claimed.

### 2.8 Evidence (exploratory)

**Owner laws and the boundary ladder, rev 1's fits re-read** (`scale_compare.out`). Constant cells
count as misses. The rev 1 rule withholds below 5 df. "rev 2" is range-logit with the normal
reference for bounded targets and capped t otherwise.

| law, estimand (owner) | n | median df | identity normal | rev 1 rule | range-logit normal | logit + t | rev 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| boundary `ey[1][V=2]` (`strata-boundary-mean`) | 2,000 | 17.9 | 0.9247 | 0.9467 | 0.9547 | 0.9610 | **0.9547** |
| boundary `ey[1][V=2]` | 1,000 | 9.2 | 0.8890 | 0.8155 | 0.9410 | 0.7905 | **0.9410** |
| boundary `ey[1][V=2]` | 500 | 5.7 | 0.8340 | 0.4115 | 0.8475 | 0.3865 | **0.8475** |
| boundary `ate[V=2]` | 2,000 / 1,000 / 500 | 76 / 41 / 23 | 0.952 / 0.943 / 0.941 | 0.955 / 0.952 / 0.949 | 0.952 / 0.944 / 0.944 | 0.956 / 0.952 / 0.951 | 0.952 / 0.944 / 0.944 |
| stratified DR-TMLE `ey[1][V=2]` (`X8-drtmle-small-stratum`) | 2,000 | 41 | 0.905 | 0.908 | 0.929 | 0.927 | 0.929 |
| composite `ey[high]` (`composite-high-arm`) | 2,000 | 187 | 0.9467 | 0.9483 | 0.9483 | 0.9490 | 0.9483 |
| multi-arm MAR `ate[low vs high]` (`F4-calibration-draws`) | 2,000 | 778 | 0.9450 | 0.9458 | 0.9450 | 0.9458 | 0.9450 |
| logit MSM `msm[a][V=2]` (`X8-logit-small-stratum`) | 2,000 | 29 | 0.9533 | 0.9607 | n/a | n/a | 0.9700 |
| identity MSM `msm[a][V=2]`, `msm[W][V=2]` (`X8-identity-small-stratum`) | 2,000 | 175, 66 | 0.943, 0.949 | 0.944, 0.954 | n/a | n/a | 0.944, 0.954 |

At n = 500 and 1,000 the rev 2 shortfall is entirely the constant cell. Its shown-only coverage
is 0.951 and 0.956 (`floor_under_logit.out`), and its constant-cell rate equals the exact
probability (0.109 against 0.104; 0.016 against 0.011; `empty_cell_prob.out`). On the logit
scale the fits rev 1 withheld cover 1.000 and 0.969 under the normal reference. A df floor on
bounded targets would withhold good intervals.

**Four laws not used to choose the rule** (`sim_fresh.py`, seeds 880000 + r, n = 2,000;
`fresh_an.out`). All use in-sample stratified TMLE with correct parametric nuisances and a
stratum of 10% to 15%. `rare` is a binary outcome near 0 (about 4 events in the treated stratum
arm, 9 in control). `student` is a continuous outcome with a symmetric t3 error. `lognormal06`
and `lognormal` have lognormal errors of log-scale SD 0.6 and 1.2.

| law, estimand | SE ratio | median df | identity normal | rev 1 rule (shown) | capped t | Kish `max(K,5)` | range-logit normal | logit + t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rare `ey[1][V=2]` | 0.974 | 7.6 | 0.891 | 0.744 (0.997) | 0.929 | 0.930 | **0.957** (0.973 shown) | 0.966 |
| rare `ey[0][V=2]` | 0.990 | 18.1 | 0.918 | 0.940 | 0.941 | 0.956 | **0.956** | 0.974 |
| rare `ate[V=2]` | 1.003 | 25.3 | 0.954 | 0.963 | 0.964 | 0.970 | **0.953** | 0.964 |
| student `ey[1][V=2]` | 0.901 | 20.1 | 0.943 | 0.908 (0.951) | **0.954** | 0.968 | n/a | n/a |
| student `ate[V=2]` | 0.912 | 34.3 | 0.937 | 0.922 (0.947) | **0.948** | 0.959 | n/a | n/a |
| lognormal06 `ey[1][V=2]` | 0.978 | 26.4 | 0.934 | 0.926 (0.943) | **0.944** | 0.955 | n/a | n/a |
| lognormal `ey[1][V=2]` | 0.851 | 9.5 | 0.863 | 0.685 (0.863) | **0.888** | 0.906 | n/a | n/a |

Readings. The range-logit interval calibrates the bounded fresh law where identity plus t does
not, and the t on top over-covers. On the continuous laws the capped t improves on the normal
interval by 0.007 to 0.025, and rev 1's withholding floor lowered coverage on every one. Kish
over-covers on the symmetric law and comes closest on the heaviest skew. The heaviest-skew law,
with an SE ratio of 0.85, is not calibrated by any candidate. Hall's skewness term and the
dependence of `sigma_hat` on `theta_hat`, which Kauermann-Carroll assume away, dominate there. It
is the measured limit the pages state.

**Stratified DR-TMLE** (rev 1 2.7, unchanged): `ey[1][V=2]` SE ratio 0.937, bias 0.11 SD,
oracle-SD coverage 0.947. Its red is the variance estimate's and the pooled bias's; the logit scale
lifts it from 0.905 to 0.929, short of the band.

**Committed owner rows re-read (post hoc)**: as rev 1 2.7. The composite, F4, X8-identity and
X8-logit readings sit at the unlucky end of their draw sets. The X8-drtmle reading reproduces.

### 2.9 Fix-2 and the shared function

Settled with Fix-2 rev 2 (D6, D7): one function `kish_count`, no shared df value. The band reads
`max(K, 5)`; the pointwise rule reads `max(2K/(1 - K/m), 5)` on unbounded targets and no df on
bounded ones. With no df-triggered withholding, Fix-2's D7 case (a) for a df-floored estimate
never arises. Its constant-cell case applies as written. On a bounded target the pointwise
interval and the default band share the range-logit scale, so the band's slice contains the
pointwise interval exactly whenever the band's critical value is at least 1.96. Fix-2's
statement that Fix-3 chose the identity scale with withholding below 5 df (its rev 2, 5.7) is
superseded by this revision; section 7 tells Fix-2.

## 3. Code

### 3.1 New and changed functions

| file | change |
| --- | --- |
| `src/cleverly/inference/influence.py` | `kish_count`, `satterthwaite_df`, `constant_outcome_cells` beside `minimum_reference_df` (`:648`), in `__all__` and `cleverly.inference`. `ParameterEstimate` (`:672-1192`): field `small_sample_df` (init=False) and `__post_init__` computing it with `rows = curve != 0`; `None` when `n_clusters < n` or the variance is not positive and finite; no status logic. Property `effective_df` (1.1 item 3). Property `interval_scale`. `_wald_interval` (`:814-834`), `_plugin_wald_test` (`:869-889`), `_null_inference_value` (`:836-867`): the range-logit path for bounded unclustered estimates, `effective_df` otherwise (PR 2). Under `"constant_arm_cell_plugin"`, `plugin_interval` returns `(nan, nan)`. `to_dict()` (`:1088-1145`) and `WaldTest` (`:378-465`) carry `df` and the scale |
| `src/cleverly/inference/delta.py` | float `df` (`:214-380`) |
| `src/cleverly/_inference_status.py` | `"constant_arm_cell_plugin"` in `InferenceStatus` (`:59-73`), its `StatusRecord`, `PARAMETER_STATUSES` (`:712-715`), constant `CONSTANT_ARM_CELL_STATUS` beside `CONSTANT_NODE_STATUS` (`:705`) |
| `src/cleverly/estimators/tmle.py` | `_estimates_for` (`:5912`), `_stratum_estimates` (`:6048`): the constant-cell call. Band gate (`:2310-2337`): a band family holding a constant-cell estimate refuses with Fix-2's band status (shared hunk with Fix-2, 1.2) |
| DR-TMLE, composite, multi-arm MAR, MSM builders | the constant-cell call, located under T18 |
| `src/cleverly/inference/results.py` | contrast and ratio builders (`:198-270`, `:315-360`, `:795-897`): inherit the status |
| `src/cleverly/longitudinal/structural.py` | `_satterthwaite_df` `count == 1` calls `satterthwaite_df` (PR 1) |
| `src/cleverly/inference/sparse.py` | module text and warning: the interval of an unbounded target now uses the capped Satterthwaite t; the warning still flags skewness. Threshold `:66` unchanged |
| `src/cleverly/inference/_summaries.py`, `src/cleverly/_summary/_estimates.py` (`:158`, `:219-222`), `src/cleverly/estimators/_point_summary.py` (`:951`, `:1064`) | `reference_text`, the `df` column (below 250), the scale footnote, the t note reading `effective_df` |
| `src/cleverly/msm.py` (`:1700-1717`), `src/cleverly/effect_curves.py` (`:573-584`) | per-level capped df when unclustered |
| `src/cleverly/sensitivity/omitted_variable.py` | `:2689`, `:2709`, `:2797`, `:3410`: the bounds and the robustness values read one reference, `effective_df`, so they stay consistent (finding 11). Sensitivity bounds stay on the identity scale (3.3) |
| `tests/studies/evidence/simultaneous.py` | `kish_count` imported from the package |
| `tests/studies/evidence/properties.py` | the row columns of 1.1 item 8 |

### 3.2 What does not change

`std_error`, `variance`, `influence_curve`, every point estimate; `multiplier_critical_value`,
`T_REFERENCE_BAND_REFUSAL` (`src/cleverly/inference/multiplier.py:194-201`, `:691-692`) and
`has_t_reference` (`influence.py:615-629`): the default band gate
(`src/cleverly/estimators/tmle.py:2326-2335`, `src/cleverly/longitudinal/estimator.py:5872`,
`:6315`, `src/cleverly/longitudinal/structural.py:1864`) changes only by the constant-cell
refusal. Also unchanged: `ClusterReference`, `stamp_inference`, `minimum_reference_df` (still the
cluster policy for derived estimates, `docs/architecture-invariants.md:244`), and `support_for`
(`src/cleverly/_support.py:1290`).

### 3.3 Every other place a critical value or reference is read

| site | decision | test |
| --- | --- | --- |
| `src/cleverly/sensitivity/omitted_variable.py:2689`, `:2709`, `:2797`, `:3410` | bounds and robustness values read `effective_df`, identity scale. A one-sided limit takes the t widening as a conservative adjustment, with no one-sided calibration claim under skew (finding 16) | T20 |
| `src/cleverly/effect_curves.py:178-202` joint heterogeneity test | stays chi-squared unclustered, Hotelling clustered. A set holding a constant-cell coefficient refuses with the status reason instead of returning a statistic. A q-dimensional moment df needs the fourth-moment tensor of the curves, which no source read gives for IC estimators; Pustejovsky-Tipton's AHT is for working-model regression | T21 |
| `src/cleverly/estimators/base.py:1588` `ProjectionCurve` | unchanged: `minimum_reference_df` is the cluster policy | T8 |
| `src/cleverly/estimators/_point_summary.py:951`, `:1064` | the summary's t note reads `effective_df` and the scale | T22 |
| `src/cleverly/longitudinal/estimator.py:4173` repeated draws | `reference_df` keeps its cluster meaning; the capped df is computed from the combined stored curve; the constant-cell status applies when the cell occurs in at least one draw, as `"constant_node_plugin"` does | T23 |
| fold-level estimates (`src/cleverly/estimators/tmle.py:6493-6503`) | compute a df over their own carrying rows; no status from it; the constant cell reads whole-sample rows | T23 |
| `src/cleverly/fluctuation/_score.py:510`, `src/cleverly/targeting_curves.py:1138`, `src/cleverly/inference/sparse.py:238`, `src/cleverly/sensitivity/marginal.py:1181`, `src/cleverly/estimators/ctmle.py:5458`, `src/cleverly/validation/_readings.py:337`, `src/cleverly/bootstrap.py:448, 516`, `src/cleverly/inference/multiplier.py:310, 481` | unchanged, reasons as rev 1 3.3 (diagnostics stated for the normal reference, study instruments, BCa maps, bands) | none |

## 4. Tests (fast tier)

New file `tests/unit/test_small_sample_reference.py` unless stated.

| # | witness | catches |
| --- | --- | --- |
| T1 | `kish_count` and `satterthwaite_df` on hand curves: `[1,-1,1,-1]` gives `inf`; `[3,-1,-1,-1]` written out; a 10,000-term normal draw gives `nu/m` within 0.05 of 1; one dominant term gives `nu` near `2m/(m-1)`; `satterthwaite_df == 2K/(1 - K/m)` | a wrong formula, centring, factor |
| T2 | **mutation: df set to infinity.** An unbounded fixture with `nu = 10.0`: `ci` half-width over `std_error` is `t_{0.975,10}`; patched `effective_df -> None` fails | the t dropped on unbounded targets |
| T2b | **mutation: scale set to identity.** A bounded fixture (`psi = 0.93`, `se = 0.02`, bounds `(0,1)`): `ci` equals the range-logit interval written out and is asymmetric about `psi`; patched to identity fails | the scale rule dropped |
| T2c | **mutation: t stacked on the logit scale.** The same bounded fixture with a heavy curve (`nu = 8`): `ci` uses `z`; patched to `t_8` fails | the rejected logit + t composition shipped |
| T3 | **mutation: Kish as the df.** `m/kappa` substituted fails T1 and T2 | the conservative df shipped |
| T4 | **mutation: the cap removed.** A curve with `nu = 3`: quantile is `t_{0.975,5}`; uncapped `t_3` fails; nothing is withheld | the cap missing, or a floor that withholds |
| T5 | **carrying rows (mask)**, as rev 1 T5, including the non-zero witness (10-row light stratum: 10, not 6.7) | the mask dropped |
| T6 | **constant cell (guard).** A fixture estimate built with the status: `ci`, `std_error`, `pvalue`, `wald_test()` raise with the reason; `plugin_interval` is `(nan, nan)`; `reported_inference` gives a row with `covered = False`. A fit's band refuses with `"constant_arm_cell"` (Fix-2 test 11 shares it). Mutation: status removed gives a shown interval that misses the truth | the guard removed |
| T7 | the df never sets a status: an estimate with `nu = 2.1` keeps `"influence_curve"` | a df floor reintroduced |
| T7b | `replace(constant-cell estimate, influence_curve=<healthy curve>)` keeps the status; an inheriting contrast keeps it after `replace` | the status laundered by `replace` |
| T7c | an `"estimated_weight_plugin"` estimate with `nu = 3` keeps its status and shows a t5 interval; a constant cell over it sets the constant-cell status; one over `"constant_node_plugin"` keeps `"constant_node_plugin"` | precedence wrong; a label dropped |
| T8 | clustered estimates: identity scale and `reference_df` exactly as `ClusterReference` returns it (Fix-4 may change that number); `small_sample_df is None` | Fix-3 leaking into Fix-4 |
| T9 | duality on 200 fixtures, float df, level, difference, ratio, range-logit and user-transform scales; a bounded level estimate's default null 0 gives `pvalue == 0` and an interval excluding 0 | interval and test on different references or scales |
| T10 | **bands unchanged except the constant cell.** `simultaneous_bands` on heavy-column fixtures returns the stored base-commit critical value and endpoints to rtol 1e-12; a stratified TMLE fit builds its default band; a fit with a constant-cell member builds none with `"constant_arm_cell"` | band studentization moved; a member silently dropped |
| T11 | structural refactor at relative tolerance 1e-12 | a result-moving refactor |
| T12 | `working_model_means` and `EffectCurve.predict` per-level df equal `max(satterthwaite_df(phi' IC), 5)` | wrong curve |
| T13 | scale invariance of `K` and `nu`; a ratio's df reads its log-scale curve | unit dependence |
| T14 | `reference_quantile(0.05, 17.5) == t.ppf(0.975, 17.5)`; `inf` gives 1.95996; `0.5` raises | float df |
| T15 | status registry and refusal-code tests gain the status and F41 | registry drift |
| T16 | `replicate_row` writes `df`, `curve_kurtosis`, `carrying_rows`, `interval_scale` | controls not recomputable |
| T17 | PR 2 A/B replay: `estimate` and `std_error` exact (`tests/canonical/replay_committed.py:80-81`) | an estimate or SE moved |
| T18 | constant cell per family, as rev 1 T18 (hand arrays with weight-zero and unobserved tie-breakers; a seed-searched witness at n = 500 on `stratified_law` for TMLE, and witnesses for stratified DR-TMLE, composite, multi-arm MAR and a discrete-level MSM; the builder call patched out shows an interval narrower than 1e-3 that excludes the truth). An estimate on its bound without a constant cell also takes the status | a sparse arm whose curve hides its variance |
| T19 | `kish_count` unchanged by appended zero rows; `satterthwaite_df` with `rows` unchanged, without `rows` moved | the band's and interval's inputs drifting |
| T20 | omitted-variable bounds and robustness values read the same reference; unbounded fixture at `nu = 10` | inconsistent sensitivity references |
| T21 | the joint heterogeneity test refuses when a selected coefficient carries the constant-cell status | a withheld coefficient inside a joint test |
| T22 | the point summary prints the df note and the scale footnote by the 1.1 item 7 rule | summary drift |
| T23 | repeated draws: the status applies when one draw has the cell; fold-level estimates take no status from their df | the repeat and fold rules |

Mutation coverage: the mask (T5), the guard (T6, T18), the cap (T4), the t (T2), the scale
(T2b) and the rejected composition (T2c) each has a non-zero witness that fails when that
component is wrong. Tests of the df use fixtures with `nu` between 3 and 30, never a large-n law.
The docstring example of `satterthwaite_df` uses `[3., -1., -1., -1.]`; `ParameterEstimate`'s
example gains `effective_df` and `interval_scale`.

## 5. Studies

### 5.1 The study `small-sample-wald`

Slug `small-sample-wald`, modules `tests/studies/small_sample_wald.py` and
`tests/studies/small_sample_wald_properties.py`, artifacts `tests/canonical/small_sample_wald/`,
page `docs/technical-reference/method-evidence/small-sample-wald-intervals.md`. No external
comparator implements either rule for a TMLE curve, so the study records a valid empty
equivalence artifact and names the independent evidence: exact or Monte Carlo truths, the
section 4 witnesses, the controls and the falsifiers. `publication_policy="reporting"` with the
declared reading of 5.4. Seed streams: `stream_seed("small-sample-wald", "property_sample",
<cell>, r)`, disjoint from every owner study's and from this plan's exploratory seeds. Each owner
law uses the owner study's fit function and arguments. The fresh laws are moved from
`rows/Fix-3/exploratory/sim_fresh.py` into `tests/studies/small_sample_laws.py` unchanged, with
Monte Carlo truths at 4,000,000 draws (`rare`) or closed form (the continuous laws).

**In PR 1** the shipped default is unchanged, so the study computes the rev 2 interval through
the public functions the default will read: `Transform.range_logit(*estimate.bounds)` with
`wald_ci` on that scale for bounded targets, and `wald_ci(..., df=max(estimate.small_sample_df,
5))` otherwise. A constant cell is found by `constant_outcome_cells` on the rows the estimate
reads. A fast test pins these against `estimate.ci` after PR 2 flips the default.

**Rule of a gated coverage cell (finding 3).** Both legs at 99% Clopper-Pearson inside
`Margins().calibration_coverage = (0.92, 0.98)` (`tests/studies/evidence/registry.py:59`). The
lower leg reads coverage with withheld fits counted as misses, which is what a user receives. The
upper leg reads shown-only coverage, the interval's own width. A cell whose predicted withheld
share exceeds 0.5% is reported, not gated (5.2). Reported beside every cell: shown-only and
withheld-as-miss coverage, the constant-cell rate against its exact probability, the SE ratio with
a 99% bootstrap interval, lower and upper miss rates (the one-sided reading), coverage at 0.80,
0.90 and 0.99, the df's median and 10-90% range, and the four candidates of 2.8 on the same fits.

**Paired-gain clause (finding 2).** On the same fits, with `b` the fits the corrected interval
covers and the normal identity interval misses, and `c` the reverse: the exact conditional 99.5%
one-sided lower bound of `b/(b + c)` lies above 1/2. An owner closes by the correction only on a
passing coverage cell and a passing paired-gain clause.

**Why the SE-ratio leg is reported, not gated** (rev 1 5.1): the correction does not change the
SE. The one exception is the leverage pair, which is about the SE.

### 5.2 Cells

Owner cells are fitted at the owner study's law, configuration and n, on fresh seeds. The
boundary cells re-measure the rule on the law it was diagnosed on (finding 7). The fresh-law
cells are its out-of-sample test.

| family | cell | law and fit | n | estimands | role | R | rule |
| --- | --- | --- | ---: | --- | --- | ---: | --- |
| `corrected_coverage` | `boundary_mean` | `stratified_law`, in-sample TMLE (`canonical-stratified-tmle`, `fit_cleverly`, `tests/studies/canonical_stratified_tmle.py:219-243`) | 2,000 | `ey[1][V=2]` | positive (`strata-boundary-mean`) | 2,000 | coverage band and **paired gain** over identity normal |
| `corrected_coverage` | `boundary_mean_n8000` | as above | 8,000 | `ey[1][V=2]` | positive | 2,000 | coverage band |
| `corrected_coverage` | `logit_msm_v2_a` | L1 logit MSM (`fit_msm`, `tests/studies/stratified_incremental_msm_properties.py:310-331`) | 2,000 | `msm[a][V=2]` | positive (`X8-logit-small-stratum`) | 2,000 | coverage band |
| `corrected_coverage` | `identity_msm_v2_a`, `identity_msm_v2_w` | L1 identity MSM (`tests/studies/canonical_stratified_msm_identity.py:187-203`) | 2,000 | `msm[a][V=2]`, `msm[W][V=2]` | positive (`X8-identity-small-stratum`) | 2,000 | coverage band |
| `corrected_coverage` | `composite_high` | L3 composite, law tables (`tests/studies/canonical_composite_drtmle.py:222-275`) | 2,000 | `ey[high]` | positive (owner not closed, 5.5) | 2,000 | coverage band |
| `corrected_coverage` | `mar_multi_arm_ate` | L3 multi-arm MAR (`tests/studies/canonical_multi_arm_mar_drtmle.py:174-`) | 2,000 | `ate[low vs high]` | positive (owner not closed) | 2,000 | coverage band |
| `fresh_bounded` | `rare_ey0`, `rare_ate` | `rare` (2.8) | 2,000 | `ey[0][V=2]`, `ate[V=2]` | positive, out of sample | 2,000 | coverage band |
| `fresh_unbounded` | `student_ey1`, `student_ate` | `student` | 2,000 | `ey[1][V=2]`, `ate[V=2]` | positive, out of sample | 2,000 | coverage band; `student_ey1` also **paired gain** over identity normal |
| `fresh_unbounded` | `lognormal06_ey1` | `lognormal06` | 2,000 | `ey[1][V=2]` | positive, out of sample | 2,000 | coverage band |
| `leverage` | `leverage_crossfit` | stratified law, plain TMLE, random-forest outcome learner (`min_samples_leaf=5`, 200 trees), correct logistic mechanism, ten folds | 2,000 | `ey[1][V=2]` | positive | 4,000 | coverage band and SE ratio one-sided: 99% lower bound at least 0.93 |
| `reported` | `rare_ey1` | `rare` | 2,000 | `ey[1][V=2]` | reported: 1.6% constant cells; predicted shown-only 0.973 | (2,000) | all readings of 5.1 |
| `reported` | `lognormal_ey1` | `lognormal` | 2,000 | `ey[1][V=2]` | reported limit: no candidate reaches the band | 2,000 | all readings |
| `reported` | `boundary_mean_n1000`, `boundary_mean_n500` | stratified law | 1,000; 500 | `ey[1][V=2]`, `ate[V=2]` | reported (finding 8) | 2,000 each | all readings; claim limit text (6.1) |
| `reported` | `drtmle_v2_ey1`, `drtmle_v2_ate`; `drtmle_v2_ey1_foldwise` | stratified paper law, cross-fitted DR-TMLE, pooled and the foldwise default, same draws (`tests/studies/canonical_stratified_drtmle.py:280-310`) | 2,000 | `ey[1][V=2]`, `ate[V=2]` | reported (`X8-drtmle-small-stratum`) | 2,000 | readings plus the decomposition (SE ratio, bias/SD, oracle-SD coverage, centred coverage) |
| `witness` | `constant_cell_witness` | `boundary_mean_n500` fits | 500 | `ey[1][V=2]` | witness | (2,000) | among constant-cell fits, the range-logit plug-in interval covers with 99% upper bound below 0.50 |
| `control` | `trigger_off_control` | `boundary_mean_n500` rows with the trigger off (from rows) | 500 | `ey[1][V=2]` | control | (2,000) | must fail: coverage 99% lower bound below 0.92 |
| `control` | `normal_reference_control`, `kish_control`, `logit_t_control` | `boundary_mean`, `student_ey1`, `rare_ey0` rows recomputed with identity normal, Kish `max(K,5)`, logit + t (from rows) | | | reported | | the falsifiers of 5.3 read them |
| `non_h1` | `nonh1_glm_g_cf` | law L, outcome wrong, GLM mechanism, cross-fitted (`tests/studies/drtmle_one_wrong.py`, `q_wrong_g_glm_cf`) | 4,000 | `ey[1]`, `ey[0]` | positive: the family's non-H1 cell, not a masking test (2.3) | 2,000 | one-sided: 99% lower bound at least 0.92 |
| `non_h1` | `nonh1_slow_g_control` | law L, mechanism wrong, slow outcome error (`q_slow_g_wrong_n4000`) | 4,000 | `ate` | control: the term is visible | 1,000 | must fail: 99% upper bound below 0.90 |
| `leverage` | `leverage_in_sample_control` | the forest pair in sample | 2,000 | `ey[1][V=2]` | control | 1,000 | must fail: SE-ratio 99% upper bound below 0.93 |

### 5.3 Controls, falsifiers and what each targets

| clause | failure it targets | predicted reading and power |
| --- | --- | --- |
| paired gain, `boundary_mean` | a correction that does not move the owner's reading (finding 2) | 159 against 69 discordant fits in rev 1's 3,000; power 0.987 at R = 2,000 (bootstrap, `rev2_sizing.out`) |
| paired gain, `student_ey1` | the t dropped on unbounded targets | `c = 0` by nesting; expected `b` about 21; the bound clears 1/2 at `b >= 8`; power above 0.999 **[derivation]** |
| `constant_cell_witness` | a trigger that fires on cells whose intervals were fine | 0 of 215 covered at n = 500; power 1.0 |
| `trigger_off_control` | an instrument blind to the constant cell | 0.848 predicted; power 1.0 |
| `nonh1_slow_g_control` | an instrument blind to a first-order term on law L | 0.789 registered by the owner; power 1.0 at R = 1,000 |
| `leverage_in_sample_control` | an instrument blind to own-row shrinkage | the design smoke records the predicted ratio on 50 fits before the declaration |
| `normal_reference_control` | reported | 0.9247; power against the lower bound 0.966 |
| `kish_control` | reported | power against the band at 0.974 is 0.78 (finding 18) |

**Declared falsifiers, with consequences, before any run (finding 7).**

- **Scale.** If `rare_ey0` or `rare_ate` fails its lower leg while the identity-plus-capped-t
  reading on the same fits passes both legs, the scale rule is falsified. PR 2 then does not
  switch bounded targets to the range-logit scale, and the plan returns to review.
- **df.** If `student_ey1`, `student_ate` or `lognormal06_ey1` fails its lower leg while the
  `kish_control` reading on the same fits passes both legs, the moment df is falsified for
  unbounded targets. PR 2 then does not flip them, and the plan returns to review.
- **Composition.** If `logit_t_control` on `rare_ey0` passes both legs while `rare_ey0` fails, the
  no-t rule for bounded targets is falsified, with the same consequence.

### 5.4 Sizing, pass probabilities and the declared reading

Every gated clause at perfect calibration (shown coverage 0.95, predicted withheld share), exact
Clopper-Pearson by Monte Carlo over 40,000 sets (`rev2_sizing.py`):

| clause | pass probability |
| --- | ---: |
| each of the 12 two-sided coverage cells at R = 2,000 | 0.9976 to 0.9984 |
| `leverage_crossfit` coverage and SE leg at R = 4,000 | 1.0000, 0.9999 (0.968 at R = 2,000, hence 4,000) |
| the 13 coverage cells together | 0.977 |
| paired gain `boundary_mean`, `student_ey1` | 0.987, above 0.999 |
| `nonh1_glm_g_cf` one-sided | 0.998 |
| witness and the three must-fail controls | 1.0 each (predicted readings) |
| **family product** | **0.962** |

R = 2,000 is the smallest multiple of 400 at which the family product is at least 0.95.
`rare_ey1`, with 1.6% constant cells, would pass with probability 0.49 at perfect calibration,
which is why it is reported.

**Predicted readings (exploratory), with pass probability at that reading.** `boundary_mean`
0.955 (1.00); `logit_msm_v2_a` 0.970 (**0.63**: an over-coverage risk, named); `identity_msm_v2_a`
0.944 (0.95); `identity_msm_v2_w` 0.954 (1.00); `composite_high` 0.948 (0.99);
`mar_multi_arm_ate` 0.945 (0.97); `rare_ey0` 0.956 (1.00); `rare_ate` 0.953 (1.00); `student_ey1`
0.954 (1.00); `student_ate` 0.948 (0.99); `lognormal06_ey1` 0.944 (0.94); `boundary_mean_n8000`
and `leverage_crossfit` not simulated (the design smoke records 200 fits before the declaration).
Product at the predicted readings of the simulated cells: 0.55, carried mostly by
`logit_msm_v2_a`.

**Declared red-cell reading.**

- A red positive cell with its lower bound below 0.92: a defect suspect in the correction.
  Diagnose with the decomposition (SE ratio, bias/SD, oracle-SD coverage), the candidates of 2.8
  on the same fits, and the constant-cell rate against its exact probability. If the oracle-SD
  coverage is consistent with 0.95 and the SE-ratio interval lies below 0.95, the red is the
  variance estimate's and goes to the owner of that SE leg. The falsifiers of 5.3 are read first.
- A red positive cell with its upper bound above 0.98 on shown-only coverage: an over-coverage
  reading. It goes to the ledger under `reporting` with owner `F3-conservative` (8.3); the
  correction stays (harm tier a ranks under-coverage first). `logit_msm_v2_a` is the named
  candidate.
- A red control or witness means the instrument cannot discriminate; it is reported and not
  re-declared. No replication is added after a verdict, no margin moves, no cell is dropped.

### 5.5 Owners (finding 12)

| owner | red leg | disposition |
| --- | --- | --- |
| `strata-boundary-mean`, pointwise cells | `ey[1][V=2]` coverage (0.9208, 0.917) | closes on `boundary_mean` passing with its paired gain (predicted 0.955; gain power 0.987). The committed red rows move to standing-record owner `F3-normal-reference`. The band cell stays with Fix-2 |
| `composite-high-arm` | coverage 0.9225 | **not closed** by Fix-3: df about 187 and arm mean far from the bounds, so no paired gain is possible (0.9483 against 0.9467). Standing record with the fresh-draw reading |
| `F4-calibration-draws` | SE-ratio interval | not closed (SE leg) |
| `X8-logit-small-stratum` | SE ratio 0.901 | not closed (SE leg) |
| `X8-identity-small-stratum` | SE ratio; re-declared cell only | not closed (its acceptance names a re-declared cell, and the study does not gate its SE leg) |
| `X8-drtmle-small-stratum` | coverage 0.900; SE ratio | not closed; stays in fix order beside Fix-6. The reported cells give the corrected reading (0.929 predicted) and the decomposition |

Each of the four SE-ratio or spread owners gains one sentence: "the correction route requires
this owner's red leg to pass; neither a t reference nor a change of scale moves an SE ratio or a
spread at df of this size". The existing red cells keep their recorded verdicts.

### 5.6 PR 2: the audit and the regeneration

134 `properties.csv` files sit in 148 directories under `tests/canonical/` (finding 19). The
family counts of rev 1 stand: 107 with `interval_calibration`, 51 `power`, 48
`type_i_error`, 44 `targeting_necessity`.

**Unbounded targets: monotone.** With no withholding by df, the capped t is never narrower than
the normal interval on the same fit. Coverage floors, lower coverage legs and size cells stay
valid as lower bounds. The verdicts that can move are upper coverage legs, power cells and
must-fail controls. The shift is `t_{max(nu,5)}/z - 1 ~ 1.24/nu`.

**Bounded targets: not monotone, so recomputed exactly.** The range-logit interval and its test
are deterministic functions of `estimate`, `std_error`, `bounds` and the null. Committed rows hold
`estimate`, `std_error` and `truth` (`REPLAYED`, `tests/canonical/replay_committed.py:80-81`), and
`bounds` follows from the estimand's kind and the study's outcome family (one refit per cell
reads it). So every bounded row's `covered` and `rejected` are recomputed from the committed rows
with no refit, and every verdict re-derived.

**Constant cells: data-only scan.** Each study's draw function is deterministic in its seed. The
audit regenerates every committed replicate's data, without fitting, and runs
`constant_outcome_cells` on the rows each estimand reads. It reports the exact count of committed
fits that become withheld (finding 9). Those rows count as misses in the recomputation.

**Unbounded df: refits.** For studies with unbounded estimands, 20 refit replicates per cell
classify each estimand's df. A study is **neutral** when every unbounded estimand has
`nu >= 250` in at least 19 of 20, the worst-case shift (coverage +0.0014, rejection -0.005)
flips no committed verdict, and the recomputed bounded rows flip none. A neutral study keeps its
committed rows, with a page line. Otherwise it is **moved**: its Python phases are regenerated
under the shipped default (R comparator phases are not rerun). The A/B replay (T17) runs first.
The six owner studies keep their committed rows as records (8.2). A moved study holding another
open row's red cell (Fix-5's `X40-sdr-heavy-ratios`, `mtp-pricing-calibration`; Fix-6's unit S)
is regenerated only after that row agrees through the coordinator.

### 5.7 Budget

| cells | fits | CPU-hours |
| --- | ---: | ---: |
| boundary cells (500; 1,000; 2,000; 8,000) | 8,000 | 0.3 |
| fresh laws (four) | 8,000 | 0.2 |
| logit and identity MSM | 4,000 | 0.3 |
| stratified DR-TMLE pooled and foldwise | 4,000 | 12.2 |
| composite, multi-arm MAR | 4,000 | 1.5 |
| law L pair | 3,000 | 0.8 |
| forest pair (4,000 cross-fitted at about 5 s; 1,000 in sample at about 1 s) | 5,000 | 5.9 |
| analysis, bootstraps, smoke | | 1.0 |
| **study total** | | **about 22; declared budget 45 (a cost tolerance)** |
| PR 2 audit: bounded recomputation and the constant-cell scan (no fits) | | under 2 |
| PR 2 audit: unbounded refits (20 per cell) | | about 10 to 30 |
| PR 2 regeneration of moved studies | | stated by the audit file before any run |

Wall time: cloud (4 cores) about 6 hours; local (16 cores) about 1.5 hours. The regeneration goes
to the local queue last.

## 6. Docs

### 6.1 Pages and files that change

| file | change |
| --- | --- |
| `docs/technical-reference/inference.md` | new section "Small-sample reference and scale" after "Influence-curve variance" (`:10`): the two rules, the cap, the constant cell, the claim and its limits (heavy skew, DR-TMLE stratum two). The claim limit: "on the boundary law at n of 500 to 1,000, an interval is withheld in about 11% and 2% of samples, when the stratum's treated rows hold no non-event; the coverage claim is conditional on an interval being shown". Also: the withholding decision reads the data and is itself random (finding 20); the status row (`:116`); "Few clusters" (`:324`); "Simultaneous bands" (`:456`), with the constant-cell refusal |
| `docs/technical-reference/method-evidence/small-sample-wald-intervals.md` | new evidence page, values through `tests/studies/evidence/claims.py` |
| `docs/technical-reference/method-evidence/red-cells.md` | owner readings; "Who owns each red row" (`:51`) |
| the six owner method-evidence pages | a line under each owner cell naming the new cell |
| `docs/technical-reference/method-evidence/validation-grid.md`, `docs/technical-reference/index.md`, `docs/technical-reference/evidence.md`, `docs/technical-reference/scope-and-refusals.md` | the study row; the interval-type column ("Wald, range-logit" or "Wald, Satterthwaite t"); the status and its reopen route |
| `docs/technical-reference/sensitivity*` page holding the omitted-variable bounds | the one-sided caveat (finding 16) |
| `docs/architecture-invariants.md` | `:234` row "a band": the constant-cell exception, with Fix-2; `:237-244` derived-estimate policy: contrasts' capped df comes from their own curve, `minimum_reference_df` stays the cluster policy |
| `docs/workflow.md:176-177` and `docs/user-guide/results-assessment.md` | the data-scientist text: "For a yes/no outcome, cleverly computes the interval of a group mean or a difference on a scale that keeps it inside the possible range. For other estimates, when a few observations carry most of the uncertainty, it widens the interval with a t distribution; the df column says how much. When a treatment group in a subgroup shows only one outcome value, it reports no interval." |
| `docs/references.md` | Kauermann-Carroll (SFB version), Fay-Graubard App. A-B, Brown-Cai-DasGupta |
| `tests/studies/evidence/red_cells.py:429-575` | owners `F3-normal-reference`, `F3-conservative` |
| `tests/studies/evidence/support_dispositions.py:56-82, 202-572`, `src/cleverly/_support_rows.py:1863, 2441-2552` | the owner readings quoted in support limits |
| `tests/unit/test_composite_high_arm_reading.py`, `tests/unit/test_band_shortfall_reading.py` | the readings they pin |
| doctests and notebooks | every summary of a binary-outcome mean or difference changes its endpoints. PR 2 updates them and runs `pytest -q tests/unit/test_documentation_runtime.py -m slow` |
| every audited study page | the one-line interval statement (5.6) |

Each doc edit follows the documentation procedure (`python -m tests.prose`, judge, `--update`,
`accepted:` reasons) and `nox -s docs`.

### 6.2 Roadmap and TRACKER

- Fix table row 2 leaves at the PR 2 merge.
- Owners as 5.5: `strata-boundary-mean` keeps only the band cell; `F3-normal-reference` takes its
  committed pointwise reds; `composite-high-arm`, `F4-calibration-draws`, `X8-logit-small-stratum`,
  `X8-identity-small-stratum` gain the clarifying sentence and move to the not-scheduled list;
  `X8-drtmle-small-stratum` stays in fix order with a sentence giving the reported reading.
- F41 "intervals for a constant arm cell" gets its section (8.1).
- TRACKER row Fix-3 gains: "closes at PR 2 on `small-sample-wald`; owners close only by their own
  text".

### 6.3 Support label

The range-logit and capped-t intervals keep the support kind `"wald"`. For unbounded targets every
registered row measured an interval no wider than the shipped one. For bounded targets the audit
recomputes every row exactly, so no support row rests on an interval it did not measure. The
constant-cell status is withheld, so its estimates take kind `"point"` (`src/cleverly/_support.py:1290`).
No support row is added. If a review adds one, it must avoid T52-T54, C12 and G55-G57.

## 7. Order of work and dependencies

1. **Tell Fix-2** (coordinator, before either declaration): rev 2 withholds no estimate on its df,
   so D7 case (a) never arises. The only withheld status is `"constant_arm_cell_plugin"`, which
   refuses the band under `"constant_arm_cell"` as D7 states. Bounded pointwise intervals move to
   the band's range-logit scale. Fix-2's 5.7 sentence on Fix-3's rule is out of date. Fix-2's study
   is declared on a commit before Fix-3 PR 2, as agreed.
2. **Tell Fix-5 and Fix-6** (coordinator): PR 2 moves heavy-weight laws (Fix-5's cells) and
   stratified DR-TMLE intervals (Fix-6's unit S, which re-reads after PR 2); regeneration waits
   for their agreement.
3. **Fix-4**: clustered estimates are unchanged; T8 pins whatever `reference_df` returns.
4. **Fix-8**: Fix-3 PR 1 and Fix-8 PR 0 in either order. The second of Fix-3 PR 2 and Fix-8 PR A
   adds a unit test of the composed half-width. On a bounded target Fix-8's widening `|r_n|` must
   be applied on the interval's scale, as `|r_n| f'(psi)`; on an unbounded one the half-width is
   `t SE + |r_n|`. Neither study measures the composition. Fix-8's plan is told.
5. **PR 1**: `kish_count` (unless Fix-2 landed it), `satterthwaite_df`, `constant_outcome_cells`,
   the estimate field and properties, float df, the structural refactor, the row columns; T1, T3,
   T5, T11, T13, T14, T16, T19; the study modules, design test (recomputing every probability of
   5.4), smoke, declaration commit, design review, runner brief, run, registration.
6. **PR 2**: the default flip, the status and builders, the band refusal (shared hunk with
   Fix-2), the sites of 3.3; T2-T2c, T4, T6-T10, T12, T15, T17, T18, T20-T23; the audit; docs,
   ledger, support files, notebooks; then the regeneration, last. PR 2 is not opened if a
   falsifier of 5.3 fired.
7. Close Fix-3 after PR 2 merges.

## 8. Open questions, each with a recommended answer

**8.1 Reopen route.** Reserve **F41** "intervals for a constant arm cell" in this plan's plans PR.
Fix-8's open question 4 names F41 conditionally; whichever lands first takes it. A constant cell
needs an interval that does not rest on the curve, for example a score or exact construction,
and no source read gives one for a TMLE.

**8.2 The owner studies' committed rows.** Keep them as records of the normal identity interval.
Their bounded rows are recomputed by the audit (5.6) and reported beside the committed verdicts.
The committed red rows whose owner closes move to `F3-normal-reference`.

**8.3 Over-coverage owner.** A standing-record owner `F3-conservative`, declared before the run,
reading the upper leg on shown-only coverage.

**8.4 Acceptance texts.** Unchanged, plus the sentence of 5.5. Closing an SE-ratio red on a
coverage cell would make the test easier to pass, which the red-cell rule forbids.

**8.5 PRs.** Two.

**8.6 The df column.** Printed when any effective df is below 250, where the widening exceeds
0.5%. The scale footnote is printed when any interval is on the range-logit scale.

**8.7 `SparseInfluenceWarning`.** Keep its threshold (`nu < 128`) and reword it: on an unbounded
target the interval carries the capped t; on any target the warning flags the skewness the
reference does not correct.

**8.8 Band membership.** Settled with Fix-2 (2.9, 7).

**8.9 E1, for Eric: the range-logit pointwise interval as the default for binary-outcome means
and differences.** *Recommendation: yes.* It changes the interval, never the estimate or the SE,
of every unclustered binary-outcome mean and difference in the library, so every such summary
changes its endpoints, slightly at large n. The case for it: it removes the coupling that drives
the boundary reds, it calibrates the boundary law across the ladder and a fresh rare-event law
where the alternatives do not **(exploratory, 2.8)**, it is the scale the default band already
uses for the same reason, and it keeps intervals inside the possible range. The case against: it
departs from the identity Wald interval of R `tmle3`, `tmle` and `drtmle` (the equivalence
artifacts compare estimates and SEs, which do not move; any artifact that compares an endpoint is
"moved" in 5.6). The alternative, identity plus capped t on every target, under-covers the
fresh rare-event law (0.929, 0.941). If Eric declines, the scale clauses are reported rather than
gated, bounded targets take the capped t, and `strata-boundary-mean` closes on that reading
(0.948 predicted) with its paired gain.

**8.10 Fix-2's `max(Kish, 5)` for pointwise intervals.** Settled: the shared function is
`kish_count`, and the cap at 5 is shared. The df values differ (2.5, 2.9). The `kish_control` and
the df falsifier test the choice on registered fresh-law fits.
