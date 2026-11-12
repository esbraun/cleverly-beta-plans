# Fix-3 plan: Wald intervals in small strata and sparse arms

Status: **rev 1**, 2026-11-12 (planning step). Code base cleverly-tmle `origin/main` = `1136744`.
Inputs: `TRACKER.md` row Fix-3 and the "Fixes first" priority text; cleverly-tmle
`docs/roadmap.md` "Red-cell owners" (lines 406-521); `rows/Fix-3/sources.md` (first-hand read,
plans #563); the guide files `science.md`, `studies.md`, `process.md`, `decisions.md`; the band
thread's `band-finite-sample-plan.md` (rev 2.2) for the owner decision on pointwise scale; the
Fix-2 diagnosis and plan rev 1 (unreviewed; plans branch `claude/project-thread-obrtl5-fix2`,
commit `3b20ad9`, `rows/Fix-2/diagnosis.md`, `rows/Fix-2/plan.md`).

Every number marked **(exploratory)** comes from this planning session's own simulations on fresh,
undeclared seeds, or from a post-hoc re-read of committed rows. None is registered evidence, and
none decides a verdict. Scripts and outputs: `rows/Fix-3/exploratory/` (scripts and logs; the parquet outputs were not kept)
(`cells.py`, `cov_t_rows.py`, `primary.py`, `nu_strat.py`, `sim_strat.py`, `sim_gen.py`,
`sim_ladder.py`, `ladder_an.py`, `analyze.py`, `size.py`). They write nothing to either repository.

## Decision summary

| question | decision |
| --- | --- |
| correction | a Satterthwaite-type Student t reference on the existing influence-curve Wald interval, with the moment-matched df `nu = 2 m / (kappa_hat - 1)` of the plug-in variance, computed from the estimate's own curve over the rows that carry it (section 2.5). The point estimate and the standard error do not change |
| rejected alternatives | the realized-normal plug-in df `(sum D^2)^2 / sum D^4` (the reader's formula with realized terms: twice too small, over-covers 0.974); a logit-scale pointwise interval (owner decision Q1 of the band thread, and it over-covers 0.973 when combined with the df); leverage factors HC2/HC3/CR2 (nothing to repair under cross-fitting, O(p/n_s) in sample with fixed-dimension GLMs); the targeted bootstrap (Tran et al. 2023; Coyle 2017) as a default (section 1.3) |
| default or gated | **the default for every unclustered influence-curve Wald interval, p-value and test** that a `ParameterEstimate` or a linear combination of its curves reports. It is self-gating: `nu` grows like `n` when the curve is light-tailed, so `t_nu` is within 0.2% of `z` on every ordinary cell measured here, and it is active only where few units carry the variance. A gate to strata or arms would need an arbitrary threshold and would miss the same mechanism in sparse arms, sparse regimens and heavy weights |
| clustered estimates | unchanged. `n_clusters < n` keeps today's rule (`reference_df = J - 2` below 40 clusters, normal above). Fix-4 owns clustered intervals |
| floor | `nu < 5`, **or an arm the estimate reads holds one observed outcome value in its stratum** (a constant cell, which no df can see: section 2.6): the estimate takes a new withheld **parameter status** `"sparse_influence_plugin"`; `std_error`, `ci`, `pvalue` and `wald_test()` refuse with the text in section 1.2, and `plugin_std_error` and `plugin_interval` stay as diagnostics |
| band studentization | **unchanged.** Bands read `std_error` (unchanged) and the multiplier critical value, and never `nu`. `has_t_reference` and `T_REFERENCE_BAND_REFUSAL` keep reading `reference_df` only, so no default band is skipped by the t reference. **One band change, flagged:** an estimate the floor withholds leaves the band under the existing rule for withheld statuses (`tmle.py:2323-2329`), so on fits with an estimate below 5 df (1.2% of the stratified boundary fits at n = 2,000) the band is joint over the others. Fix-2 is told before the declaration commit (section 7, open question 8.8) |
| shared df rule with Fix-2 | share the function, not one df value: Fix-2's `kish_count` K moves into the package and the pointwise interval reads `2K / (1 - K/m)`, about twice it. The floor differs: pointwise withholds below 5 where Fix-2's band floors K at 5 (open question 8.10). On exploratory evidence Kish over-covers pointwise (0.974) and the moment df under-widens a band (section 2.8) |
| claim | asymptotic validity is unchanged (`nu -> infinity` and `t_nu -> z`). Finite-sample calibration of the corrected interval is shown by the registered study only, on the laws it measures. No finite-sample guarantee is claimed |
| what it does not fix | stratified DR-TMLE `ey[1][V=2]`: SE ratio 0.94 and pooled bias, corrected coverage 0.917 **(exploratory)**; the DR-TMLE cells are reported, and `X8-drtmle-small-stratum` stays open |
| study | `small-sample-wald`: the six owners' laws at their registered configurations and n, a boundary-law ladder, a floor witness, a non-H1 DR-TMLE pair and a cross-fitting leverage pair. R = 2,000 per cell; 8 two-sided coverage cells (family pass probability 0.986), 4 one-sided shown-only ladder cells, a floor witness and a constant-cell witness with their controls; the three DR-TMLE cells (pooled and the foldwise default) are reported, not gated, because their red is the variance estimate's. About 20 CPU-hours, declared budget 40 (section 5.7) |
| PRs | PR 1: the df function, the estimate property, the row column and the study, measuring the correction through one public function. PR 2: the default flip, the floor status, the docs, and the regeneration of the studies a declared audit finds moved (section 5.6). Fix-3 closes at the PR 2 merge |

## 0. Sources read

All source claims below are from `rows/Fix-3/sources.md` at the locators it gives. The plan cites
nothing that file does not record as read. **[derivation]** marks this plan's own reasoning.

| source (version the reader read) | locator | what it gives this plan |
| --- | --- | --- |
| Bell and McCaffrey 2002, *Survey Methodology* 28(2) (published) | §4; §5-6; Discussion | Satterthwaite df `f = (sum lambda)^2 / sum lambda^2` for a variance that is a weighted sum of chi-squares. A df from residual-based `V` "produced tests that were extremely conservative", so they set a working `V`. BRL with Satterthwaite df holds about 5% at 20 PSUs where linearization with n - 1 df reaches 16%. The approximation "may overcompensate" and the problem "does not seem noteworthy until the Satterthwaite degrees of freedom drop below 5" |
| Imbens and Kolesar 2016 (NBER WP 18478) | §1; §2 (eq. 2.6); §2.6; §3.3 | HC2 with a t quantile at the BM df; the feasible Welch df "often leads to substantially conservative confidence intervals"; at `N = 30, N_1 = 3` the normal interval covers 0.77 and only Welch or BM df come close to nominal |
| Pustejovsky and Tipton 2018 (arXiv v2) | §3.1 display (11); §6 | model-assisted Satterthwaite df; prior studies found Type I error at or below nominal "so long as the degrees of freedom are larger than 4 or 5" |
| Fay and Graubard 2001 (author copy) | §2.2-2.3; §3.1-3.2 | `F(1, d)` reference with Satterthwaite-type `d` for any estimating equation of `K` independent terms; exact in the balanced normal case; `V_a` with `F(1, d~)` "quite conservative" in unbalanced designs, while `V_s` with `F(1, d~)` is "not overly conservative even for unbalanced equations" |
| Rothe 2017 (IZA DP 8758) | §3 Props 1-2; §4.1.2-4.1.3; §6.1 | the coverage error of the normal interval is driven by the count of observations in the thinnest cell; a Welch-Satterthwaite t interval has coverage error `O(n^-2)` for normal outcomes against `O(n^-1)`; the standard interval falls by almost 25 points at `N_1(1) <= 24` |
| MacKinnon and White 1985 (QED WP 537) | §2; §3-5 | HC1-HC3 repair the shrinkage `E u_hat^2 = (1 - h_tt) sigma^2` of least squares; least squares only |
| Tran, Petersen, Schwab, van der Laan 2023, *J Causal Inference* 11(1) (published) | §3, display after (8); §4; §5.3; §6 | the robust EIF variance over-covers by construction (0.98 to 1.00); the targeting-step bootstrap held 0.95 to 0.97 at n = 500 with correct parametric nuisances and `B = 1000`; no df or leverage correction; no mean near 1 |
| Coyle 2017 dissertation ch. 1 (the Springer chapter was not read) | §1.1, §1.4, §1.5 | targeted bootstrap; joint targeting of parameter and variance needed for non-Wald intervals; at n = 100 all methods under-cover by at least 2.5% |
| Brown, Cai and DasGupta 2001, *Statist. Sci.* 16(2) | the reader's §10 | Wald worst-case coverage 0.905 (np >= 10) and 0.870 (np >= 5) for a Bernoulli mean, Wilson 0.938 and 0.936; the error is worst near 0 or 1; the Wilson interval inverts a score test whose null variance is a function of `p` alone, and a TMLE curve has no such variance function, so a direct analogue does not exist **[reader's derivation]** |
| Benkeser, Carone, van der Laan and Gilbert 2017, *Biometrika* 104(4) (PMC, published pagination) | §4-5 | the reduced-dimension correction of DR-TMLE; a bias correction, not a small-sample one |
| Chernozhukov, Chetverikov and Kato 2013, 2017 | reader's §11 | the band theory is asymptotic only at this size; relevant to Fix-2, not used here |

Not read, and nothing rests on them: Kauermann and Carroll (2001), Long and Ervin (2000), Hall
(1992), the published versions of Rothe, MacKinnon-White, Imbens-Kolesar and Pustejovsky-Tipton,
the Coyle-van der Laan chapter, Tran et al. Appendix B, Fay-Graubard Appendix A. The shipped
structural model check cites Satterthwaite (1946) (`docs/technical-reference/structural-dynamic-effects.md:474`);
this plan does not rely on that citation, which the Fix-3 reading did not cover.

## 1. Scope

### 1.1 What ships

1. **One df function.** `cleverly.inference.satterthwaite_df(curve, *, rows=None)` returns the
   moment-matched Satterthwaite degrees of freedom of the plug-in variance of a mean of
   independent unit terms (section 2.5). The shipped model check's private
   `_satterthwaite_df` (`src/cleverly/longitudinal/structural.py:1151-1189`) already computes
   the same quantity for one contrast (`count == 1`: `2 v^2 / var(v)` with the empirical variance
   of the squared centred unit terms). PR 1 makes that branch call the new function, a
   result-neutral refactor proved bit-for-bit by a unit test.
2. **The estimate's df.** `ParameterEstimate` computes `small_sample_df` from its own curve at
   construction (an `init=False` field, so `dataclasses.replace` recomputes it from the new curve
   and it never goes stale), and exposes `effective_df`: `reference_df` on a clustered estimate,
   `small_sample_df` otherwise.
3. **The corrected interval as the default (PR 2).** `_wald_interval` and `_plugin_wald_test`
   (`src/cleverly/inference/influence.py:814-889`) read `effective_df` instead of `reference_df`.
   So `ci`, `pvalue`, `wald_test()`, `plugin_interval`, `spread_columns()`, `to_dict()`, every
   contrast and ratio (`results.py:198-270`, `:315-360`, `:795-897`, which build estimates and so
   compute their own curve's df), `CoverageStudy`, and every sensitivity tool that reads an
   estimate's reference take it. The sites that read a critical value outside the estimate are
   listed in section 3.3 with a decision each.
4. **Fractional df.** `reference_quantile`, `one_sided_quantile`, `wald_ci`, `wald_statistic`
   and `two_sided_pvalue` (`src/cleverly/inference/delta.py:214-380`) accept a float `df >= 1`
   and `math.inf` (normal). The Satterthwaite df is real-valued and is not rounded.
5. **The floor (PR 2).** A new withheld parameter status `"sparse_influence_plugin"` when
   `small_sample_df < 5`, or when the estimate reads a constant arm cell (section 1.2). The
   detector `constant_outcome_cells` ships in PR 1 without a default change, so the study reads
   the same function.
6. **Reporting.** `to_dict()` and frames gain `df` (the effective df, `inf` for the normal
   reference). `summary()` prints a `df` column whenever an estimate's effective df is below
   1,000, to one decimal place. `reference_text` (`inference/_summaries.py:65-78`) prints
   `t, 17.5 df (Satterthwaite)` or `t, 18 df (clusters)`.
7. **Study rows.** `replicate_row` (`tests/studies/evidence/properties.py:493-531`) and the
   primary rows record `df` (effective) and `curve_kurtosis` so a control can be recomputed from
   rows and every future regeneration records what the interval read.
8. **The registered study** `small-sample-wald` (section 5) and the PR 2 audit (section 5.6).

### 1.2 What is refused or withheld, with text

**Floor, `nu < 5`: withheld, parameter status.** The record joins `STATUS_RECORDS`
(`src/cleverly/_inference_status.py`) and `PARAMETER_STATUSES` (`:712-715`), modelled on
`"constant_node_plugin"` (`:578-616`), code `RefusalReason.INFERENCE_GAP`, `interval="withheld"`,
`reopened_by` the item of open question 8.1.

- `reason`: "An estimate reports no confidence interval, no p-value and no standard error when
  the Satterthwaite degrees of freedom of its plug-in variance fall below 5, or when a treatment
  arm it reads holds a single observed outcome value within its stratum (for example, no events).
  In the first case its influence curve is carried by about two units: the Kish count of the
  squared curve, n / kappa, is about half the degrees of freedom. The variance estimate rests on
  those few terms, and the t reference rests on their kurtosis. In the second case the curve's
  term for that arm is close to zero although the true outcome variance there can be positive,
  so the plug-in standard error leaves that arm's variance out and the degrees of freedom cannot
  show it. Bell and McCaffrey (2002, Discussion) and Pustejovsky and
  Tipton (2018, Section 3.1) report the Satterthwaite reference as reliable only above 4 or 5
  degrees of freedom, and no source read here calibrates an interval below that. A contrast that reads
  such an estimate, or whose own curve falls below the floor, takes this status too, and the
  simultaneous band leaves it out.
  The plug-in standard error and its normal-reference interval remain as diagnostics under
  plugin_std_error and plugin_interval. F41 in docs/roadmap.md holds the route that reopens it."
- `plain_reason`: "Almost all of this estimate's uncertainty comes from two or three
  observations, or one treatment group in its subgroup shows a single outcome value (for example,
  no events), so no standard error or interval can be estimated reliably. More data in the
  sparse group, or a coarser question, is needed."
- `assessment_note`: "the reported spread is a sparse-influence diagnostic: the variance rests on
  about two units, or an arm it reads shows one outcome value, and no interval is reported below
  5 Satterthwaite degrees of freedom or for a constant arm".
- `bootstrap_note`: "a diagnostic; a resample can hold the units that carry the variance or miss
  them, and no result validates the bootstrap at so few contributing units".
- `diagnostic_noun`: "sparse-influence plug-in diagnostic". `alternative`: `NO_ALTERNATIVE`.

**The constant-cell trigger.** It is detected from the data, not from the curve: the curve of
an arm whose outcomes all equal the bound is a set of near-zero residual terms plus the spread of
the fitted means, so its df reads moderate (median 68 in the n = 500 fits below) while its
standard error is about 1e-4. A new public helper `constant_outcome_cells(outcome, treatment,
rows, *, weights=None, observed=None) -> frozenset` in `src/cleverly/inference/influence.py`
returns the arms whose observed outcomes over `rows` (positive weight, outcome observed) take
one value. Each point-treatment builder with a discrete treatment calls it on the rows an
estimate reads and builds that estimate with `inference="sparse_influence_plugin"`; the TMLE
sites are `_estimates_for` (`tmle.py:5912`) and `_stratum_estimates` (`:6048`), and the DR-TMLE
and MSM builders are located in PR 2 under test T18's per-family cases. `stamp_inference` keeps a
status an estimate was built with (`influence.py:559-565`). A contrast or ratio takes the status
when any estimate it reads has it, the rule `"constant_node_plugin"` states for longitudinal
contrasts. **[derivation]** A continuous outcome cannot trigger it except in a cell of one
distinct value; a cell of two rows is caught by the df floor instead, since its curve is carried
by two terms. Continuous treatments are out of scope.

The plug-in interval that `plugin_interval` returns under this status uses the normal reference,
because the t reference is the claim being withheld. A summary prints the status's
`plain_reason`, as for any withheld status.

**Clustered estimates.** Not refused: they keep today's reference. The roadmap and
`docs/technical-reference/inference.md` say that the Satterthwaite df is not applied to cluster
totals and that Fix-4 (X54 parts (d), (f), (g)) owns clustered small-sample intervals.

**In-sample flexible learners.** Not refused by Fix-3 and not repaired by it. The df corrects the
reference distribution of an honest variance; it does not repair a variance shrunk by own-row
overfitting. The inference page says so beside the existing cross-fitting advice.

### 1.3 Out of scope

- The SE-ratio leg of any calibration cell. A t reference does not change the standard error, so
  it cannot move a reading of `mean SE / empirical SD`. Section 5.5 says which owners this leaves
  open.
- Simultaneous bands and their studentization (Fix-2, the band thread).
- Clustered intervals (Fix-4).
- Bias from a linear remainder (DR-TMLE one-wrong routes; `docs/technical-reference/dr-tmle/theorem.md:528-571`)
  and the one-correct bias of the pooled construction (Fix-6).
- The boundary coupling between a bounded estimate and its standard error. The correction
  calibrates marginal coverage; it does not make coverage uniform across samples (section 2.6).
  A Wilson-type score inversion has no influence-curve analogue (sources §10, **[reader's
  derivation]**); a logit-scale pointwise interval is excluded by the owner's decision Q1
  (`band-finite-sample-plan.md` §3.2).
- The targeted bootstrap as a default. Tran et al.'s targeting-step bootstrap is evidenced at
  n = 500 with correct parametric nuisances only (§5) and is conservative relative to refitting
  `g_n` (§4); Coyle's needs joint targeting of the variance for non-Wald intervals (§1.5). Each
  would add `B` targeting refits to every fit and gives no rule for strata or for the DR-TMLE
  alternation. It stays out of the default; the library's bootstraps stay diagnostic
  (`X20-bootstrap`). Choosing it would rest on less evidence for this regime, not more.

## 2. Theory

### 2.1 Estimands and identification

Unchanged. Each owner cell is a parameter the package already reports under the theory on its
page: the stratum mean `E[Y^1 | V = 2]` (`stratified-point-treatment-tmle.md`), the stratum
logit-link and identity-link MSM coefficients (`stratified-incremental-msm.md`,
`stratified-msm-identity.md`), the stratum DR-TMLE mean and ATE (`stratified-dr-tmle.md`), the
composite missing-data DR-TMLE arm mean `E[Y^high]` (`observational-missing-data-dr-tmle.md`), and
the multi-arm missing-outcome DR-TMLE contrast `ate[low vs high]`
(`randomized-multi-arm-missing-outcome-dr-tmle.md`). Fix-3 changes no estimand, no
identification condition, no estimator, no influence curve and no variance.

### 2.2 Influence curves

Unchanged. A stratum parameter's curve is `I(V = s) D_s(O) / p_s`, embedded with `p_hat_s =
n_s / n` (`tests/studies/stratified_law.py:16-26`, `_strata.py:737-748`). The df reads whatever
curve the estimate stores, on its inference scale (log scale for a ratio, the transform's scale
for a transformed contrast). `kappa` is scale-invariant, so the df is the same on every scale.

### 2.3 Remainders and the linear-remainder check

**The correction has no remainder.** It is a reference distribution for the studentized
statistic of an existing asymptotically linear estimator. It changes neither the estimator nor its
expansion.

**The estimators it applies to keep theirs** (`guide/linear-remainder-audit.md`, verdict table):

| family in an owner cell | remainder | linear-remainder form? | where the interval ships |
| --- | --- | --- | --- |
| stratified TMLE (`strata-boundary-mean`) | product `P_0[(g_0 - g_n)/g_n (Q_0 - Q_n)]` per stratum | no | `influence_curve` |
| stratified logit and identity MSM projections (`X8-logit-small-stratum`, `X8-identity-small-stratum`) | product (Rosenblum and van der Laan); estimated designs refused (`msm.py:313-389`) | no | `influence_curve` |
| stratified DR-TMLE (`X8-drtmle-small-stratum`) | `R_3`, `R~_5` | **yes**, in each one-wrong branch (`theorem.md:462-507`) | `influence_curve` on every route (`theorem.md:557-561`): valid when both nuisances are consistent at the product rates, under a known mechanism, or under H1/H2 (case table `theorem.md:531-540`). The owner cell is both-correct on the stratified paper law, which is H1 by symmetry (`tests/unit/test_drtmle_h1_symmetry.py`) |
| composite missing-data DR-TMLE (`composite-high-arm`) | the same theorem on `(W, C_a, C_a Y)` | **yes** (`theorem.md:566`) | as above; the owner cell hands every nuisance its exact law table (`canonical_composite_drtmle.py:222-275`), which is H2 |
| randomized multi-arm missing-outcome DR-TMLE (`F4-calibration-draws`) | Díaz and van der Laan (2017) eq. (21) step | **yes** (`theorem.md:139`, `:211`) | as above; the owner cell uses exact law tables (H2) |

So three of the six owners sit on a family whose remainder has the linear form, and each of their
cells is in a case where the term vanishes (H1 or H2). Fix-3 changes no status. The rule of
`guide/science.md` ("The linear-remainder check") then requires one registered cell on a non-H1
law with an estimated index, so the evidence can see the term. Section 5.3 adds two: a positive
cell where the term is a projection (conservative), and a masking control where the term is first
order. The control checks that the t reference does not hide a first-order bias behind a wider
interval.

### 2.4 Why a t reference, and why on the existing variance

**[derivation]** The plug-in variance is `V_hat = n^-2 sum_i (D_i - D_bar)^2`. Its relative noise
is `sqrt((kappa - 1)/m)` on `m` carrying units, which `cleverly.inference.sparse` already reports
as `variance_rel_sd` (`src/cleverly/inference/sparse.py:1-41`). When a few units carry the curve,
`kappa` is large, `V_hat` is noisy and the studentized statistic has heavier tails than normal.
The Satterthwaite reference matches the first two moments of `V_hat` to a scaled chi-square and
reads the studentized statistic against `t_nu` (Bell and McCaffrey §4; Fay and Graubard §2.3;
Rothe §4.1.3). This is the count-of-contributing-units mechanism Rothe identifies (§3), and it is
the one common to the six owners: about 9 expected non-events in `strata-boundary-mean`, about 400
stratum rows in the X8 cells, a composite mechanism of 0.070 in `composite-high-arm`.

The point estimate, the standard error and the band stay as they are. Of the corrections the
sources read, this is the only one that applies to a general influence curve without a working
regression (`HC2`/`CR2` need a hat matrix; the Wilson inversion needs a variance function of the
parameter alone), and the only one with evidence across many designs (sources, Verdict item 1).

### 2.5 The df rule

**[derivation]** Let `u_1, ..., u_m` be the curve's terms on the rows that carry it, centred at
their mean for `covariance_rule="centered"` and uncentred for `"second_moment"`. Treat them as
independent with common second and fourth moments (units are an i.i.d. sample). Then
`E V_hat = sigma^2 / m'` up to the embedding constant, and `Var(sum u_i^2) = m (mu_4 - sigma^4)`.
Matching `nu V_hat / E V_hat ~ chi^2_nu` gives

```text
nu = 2 (sum u_i^2)^2 / sum (u_i^2 - mean(u^2))^2 = 2 m / (kappa_hat - 1),
kappa_hat = m sum u_i^4 / (sum u_i^2)^2.
```

This is the shipped `_satterthwaite_df` with one contrast (`structural.py:1177-1188`), and
`nu = 2 / variance_rel_sd^2` in the terms of `sparse.py`. `nu = inf` when `kappa_hat <= 1` (all
`|u_i|` equal, so `V_hat` has no sampling variance). `nu >= 2m/(m - 1)` always, since
`kappa_hat <= m`.

**Why not the reader's formula with realized terms.** `(sum D_i^2)^2 / sum D_i^4 = m /
kappa_hat` is the normal-working-model df `(sum s_i^2)^2 / sum s_i^4` with `D_i^2` plugged in for
`s_i^2`. Under that model `E D_i^4 = 3 s_i^4`, so the plug-in is about a third of the model value
for normal terms and half of the moment-matched value for heavy-tailed ones. That is the
"feasible" df Bell and McCaffrey (§4) and Imbens and Kolesar (§2) found conservative. On the
boundary law it gave a median df of 8.7 against 17.5 and over-covered, 0.974 **(exploratory,
section 2.7)**. The moment-matched rule estimates `Var(u^2)` directly and needs no per-unit
working model, which a general influence curve does not have.

**Why not a model-assisted df.** Bell and McCaffrey and Pustejovsky and Tipton take the df from a
working model to cut its noise. For a TMLE the model-assisted version would integrate `D_i(y)` over
`Y | A_i, W_i` under the fitted `Q_n*` (sources, "What the pick needs" (a)). That needs each
family's curve split into its `Y`-linear parts (point treatment, MSM, DR-TMLE reduced terms,
composite, missing-outcome, longitudinal), a working model for continuous outcomes, and a
separate derivation per family. On the boundary law the moment-matched df is already unbiased for
the population value in median (17.5 against 17.4, section 2.7), so the gain is noise reduction
only. Rejected for generality; the study's `df` reporting columns show the df's spread.

**Rows that carry the curve.** `m` counts the rows whose curve term is non-zero. **[derivation]**
A stratum estimate's curve is exactly zero off its stratum (`np.where(mask, curve, 0)`,
`stratified_law.py:188`, and the builders in `_strata.py`). With the `p_hat` embedding,
`V_hat = sum_{i in s} D_i^2 / n_s^2`, so conditional on `n_s` the studentized statistic is the
within-stratum one, with `nu_s = 2 n_s / (kappa_s - 1)`. Counting all `n` rows instead gives
`kappa_full = (n / n_s) kappa_s` and `nu_full = 2 n_s / (kappa_s - n_s/n)`, which counts the
randomness of `n_s` that the embedding conditions away: conservative, by the factor
`(kappa_s - 1)/(kappa_s - p_s)`. It is negligible for heavy tails (17.5 against 17.8 on the
boundary cell) and material for a small light-tailed stratum (`n_s = 10`: 6.7 against 10). The same
rule gives a split-sample estimate the rows of its evaluation split. A non-stratum curve has an
exact zero only by coincidence, which removes one term from both sums and changes `nu` by
`O(1/m)`. `satterthwaite_df(curve, rows=...)` takes an explicit mask for callers that know it; the
estimate passes `curve != 0`. Section 4 pins the stratified-against-subset equality.

**Cross-fitting.** Under pooled cross-fitting the curve terms are evaluated with out-of-fold
nuisances; units are still rows and the rule applies unchanged. Under the fold-evaluated
variance of Zheng and van der Laan (`cross_validated_variance`, `inference/cluster.py:162-210`)
the stored curve is scaled by `n / (V n_v)` inside fold `v` (`tmle.py:6497-6503`), so
`n^-2 sum D_i^2` of the stored curve equals the reported variance for rows as units, and the rule
reads that curve. Centring `u^2` globally rather than per fold differs by `O(1/n)`. The leverage
corrections (HC2, HC3, CR2) repair `E u_hat^2 = (1 - h_tt) sigma^2`, the shrinkage of a residual
by its own row's fit (MacKinnon and White §2). **[derivation, sources Verdict item 2]** Under
cross-fitting a row's residual never enters its own nuisance fit, so that shrinkage is absent and
the df is the only small-sample piece left. In sample with a fixed-dimension parametric nuisance of
`p` parameters, the shrinkage of `sum u^2` is `O(p / n_s)`: at most 1.5% of the variance in the six
owner cells (GLMs of at most 6 parameters per stratum, `n_s` about 400), well inside the SE-ratio
band. Section 5.3 adds the witness pair the reader asks for.

**Repeated cross-fitting.** The median-over-draws estimate stores the central draw's curve and
the adjusted variance `median{sigma_r^2 + (t_r - t~)^2}` (`influence.py:1587-1729`,
`:1446-1476`). Its df is the df of the stored curve. The between-draw term is not modelled; it
only adds to the reported variance. Section 5.6 audits the repeated studies like any other.

**Contrasts and linear combinations.** A contrast or ratio estimate stores its own delta-method
curve, so it takes that curve's df, not the minimum of its inputs' (the cluster policy
`minimum_reference_df`, `influence.py:648-669`, stays for `reference_df`). The contrast's curve is
what its variance sums, so its kurtosis is the right input. `working_model_means`
(`msm.py:1700-1706`) and `EffectCurve.predict(..., interval=True)` (`effect_curves.py:573-584`)
compute one df per level or point from `phi' IC`, the curve their standard error sums.

**What is claimed.** As `n -> infinity` with a fixed law, `kappa_hat -> kappa < infinity` and
`nu -> infinity`, so `t_nu / z -> 1` and the corrected interval has the asymptotic coverage of the
normal one: validity is unchanged, by Slutsky. In finite samples the corrected interval is never
narrower than the normal interval on the same sample, so on the same draws its coverage is at
least the normal interval's and its size at most the normal test's. Calibration at the nominal
level is claimed only where the registered study measures it. No finite-sample coverage
guarantee is claimed: Rothe's finite-sample result needs scale mixtures of normals (Prop 3), and
no source covers a TMLE curve.

### 2.6 What the correction does not do

**(exploratory)** On the boundary law the per-fit df tracks the error. Fits with a small df are
those where the treated stratum saw too few non-events: the estimate is high and its standard
error small. Fits with a df between 12 and 40 over-cover. Coverage by df band (n = 2,000, R =
3,000, in-sample fits):

| df band | fits | normal coverage | corrected coverage |
| --- | ---: | ---: | ---: |
| below 5 | 35 | 0.000 | 0.114 |
| 5 to 8 | 128 | 0.297 | 0.539 |
| 8 to 12 | 437 | 0.851 | 0.899 |
| 12 to 20 | 1,296 | 0.988 | 0.995 |
| 20 to 40 | 1,072 | 0.994 | 0.998 |
| 40 and above | 32 | 0.531 | 0.562 |

So the correction calibrates marginal coverage (0.9480 against 0.9247), not conditional coverage.
The pages say so. The floor withholds exactly the fits whose interval is worst (0.114 corrected
coverage below df 5), which is the statistical case for withholding rather than showing a
conservative-looking interval there.

**(exploratory) The boundary ladder: what the floor and the constant-cell trigger do at smaller
n.** Same law and fit, `ey[1][V=2]`, R = 2,000 per rung (`sim_ladder.py`, `ladder_an.py`); the
df is over the carrying rows.

| n | normal coverage | withheld by df < 5 | constant cell | shown-only corrected coverage | corrected, withheld as miss | floored fits, plug-in normal coverage | floored fits, t at own df |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 500 | 0.834 | 0.474 | 0.109 | 0.986 (0.782 with the trigger off) | 0.412 | 0.892 | 1.000 |
| 1,000 | 0.889 | 0.163 | 0.016 | 0.993 (0.974 with the trigger off) | 0.816 | 0.500 | 0.819 |
| 2,000 | 0.925 | 0.012 | 0.0003 | 0.958 | 0.947 | 0.000 | 0.114 |

Three readings follow. First, the df cannot see a constant cell: at n = 500 one fit in nine has
no non-event among the treated rows of the stratum, the estimate sits at the outcome bound
(0.9995), its standard error is about 1e-4, and its df reads 35 to 130. Those 215 intervals cover
0 times, so the trigger is the only guard against them. Second, below 5 df the coverage of a t
interval at the fit's own df is erratic across n on one law (0.114, 0.819, 1.000), which is the
behaviour the floor exists for and agrees with the sources' "above 4 or 5 df". Third, the shown
intervals over-cover at n = 500 and 1,000: the outcome is binary and the stratum has 100 to 200
rows, so the estimate lives on a coarse lattice and the df tracks the count of non-events. The
user receives an interval in 42% (n = 500) and 82% (n = 1,000) of samples, and those intervals are
conservative. That is the honest finite-sample behaviour of this construction, and the study
reports it rather than gating marginal coverage at those rungs (section 5.2).

### 2.7 Sizing the effect (exploratory)

Fresh draws, this session's seeds, shipped fits at the owner studies' configurations. "df" is the
per-fit moment-matched df; "corrected" uses it; "withheld as miss" counts a df below 5 as a miss.

| law and estimand (owner) | R | SE ratio | normal | corrected | withheld as miss | median df (q10-q90) | share df < 5 |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| stratified law, in sample, `ey[1][V=2]` (`strata-boundary-mean`) | 3,000 | 0.992 | 0.9247 | 0.9480 | 0.9467 | 17.5 (9.9-28.3) | 0.012 |
| same fits, `ate[V=2]` | 3,000 | 1.011 | 0.9517 | 0.9553 | 0.9553 | 70.8 (50.5-94.9) | 0 |
| same fits, `ey[1][V=0]` | 3,000 | 0.990 | 0.9527 | 0.9533 | 0.9533 | 852 | 0 |
| same fits, marginal `ate` | 3,000 | 1.007 | 0.9533 | 0.9533 | 0.9533 | 2,561 | 0 |
| composite three-arm, `ey[high]` (`composite-high-arm`) | 3,000 | 1.009 | 0.9467 | 0.9483 | 0.9483 | 187 (148-226) | 0 |
| composite three-arm, `ey[mid]` | 3,000 | 0.963 | 0.9383 | 0.9400 | 0.9400 | 201 | 0 |
| stratified DR-TMLE, pooled, ten folds, `ey[1][V=2]` (`X8-drtmle-small-stratum`) | 1,000 | 0.937 | 0.905 | 0.917 | 0.908 | 40.6 (15.4-72.9) | 0.009 |
| same fits, `ate[V=2]` | 1,000 | 0.957 | 0.930 | 0.936 | 0.931 | 72.7 (24.0-135) | 0.005 |
| same fits, `ey[0][V=2]` | 1,000 | 1.015 | 0.953 | 0.954 | 0.954 | 146 | 0 |
| logit MSM, `msm[a][V=2]` (`X8-logit-small-stratum`) | 1,500 | 0.963 | 0.9533 | 0.9697 | 0.9607 | 29.2 (13.8-55.7) | 0.009 |
| same fits, `msm[W][V=2]` | 1,500 | 0.996 | 0.9513 | 0.9573 | 0.9573 | 46.2 | 0 |
| identity MSM, `msm[a][V=2]` (`X8-identity-small-stratum`) | 2,000 | 0.986 | 0.9430 | 0.9440 | 0.9440 | 175 (107-227) | 0 |
| same fits, `msm[W][V=2]` | 2,000 | 1.007 | 0.9490 | 0.9540 | 0.9540 | 66.1 (30.6-102) | 0 |
| multi-arm MAR, `ate[low vs high]` (`F4-calibration-draws`) | 1,200 | 1.007 | 0.9450 | 0.9458 | 0.9458 | 778 (653-902) | 0 |
| same fits, `ey[high]` | 1,200 | 1.012 | 0.9492 | 0.9508 | 0.9508 | 292 | 0 |

The population df of the boundary cell, from the exact law (`stratified_law.eif`), is 17.4
(`nu_strat.py`), and its median per-fit estimate is 17.5. Alternatives on the same 3,000 boundary
fits: the realized-normal df, which is the Kish count (median 8.7), covers 0.9740; the logit-scale normal interval 0.9547;
logit scale with the df 0.9727.

For these estimators the df column is computed over all `n` rows, not the carrying rows (the
runs did not record the stratum size); for a stratum curve the two differ by `2m (1 - m/n) /
((kappa_m - 1)(kappa_m - m/n))`, a few percent at the kurtosis seen here.

**(exploratory) Stratified DR-TMLE does not reach 0.95 with the correction.** On the pooled
fits, `ey[1][V=2]` has SE ratio 0.937 and bias 0.11 SD; coverage of `estimate +- 1.96 SD`
(the oracle spread) is 0.947, coverage of the interval centred at the mean estimate with the
reported SE is 0.911, and the misses are lopsided (0.068 below, 0.027 above). So its red is the
variance estimate's and, partly, the bias's (Fix-6 D4 reads the pooled bias at `v2` as 0.33 SD in
the treatment-correct regime), not the reference distribution's: with a median df of 41 the t
reference widens the interval by 3%, and the corrected coverage is 0.917. The study therefore
reports the DR-TMLE cells instead of gating them (section 5.2), and `X8-drtmle-small-stratum`
does not close by this correction (section 5.5). The foldwise default was not simulated here.

**Re-read of the committed owner rows (post hoc).** The committed rows hold `estimate`,
`std_error` and `truth` but not the curve, so only a fixed df can be applied. The df at which the
committed draws would reach 0.95 coverage: `v2_ey1` 9, `v2_ate` (stratified TMLE) 32, `v2_ate`
(stratified DR-TMLE) 13, `identity_v2_a` 28, `ate` (composite) 29, `ate` (multi-arm MAR) 44;
`logit_v2_a` already covers 0.951 (its SE ratio of 0.901 comes from a heavy tail: skewness 7.6,
excess kurtosis 152 of the studentized statistic). Paired with the fresh-draw table, the committed
`composite-high-arm`, `F4-calibration-draws`, `X8-identity-small-stratum` and
`X8-logit-small-stratum` readings sit at the unlucky end of their draw sets: the fresh draws read
SE ratios of 0.96 to 1.01 and normal coverage 0.943 to 0.953 on those cells. The
`X8-drtmle-small-stratum` reading does not: the fresh draws reproduce it (SE ratio 0.937,
coverage 0.905). That agrees with the owners' own
readings (the Bartlett p = 0.20 of `F4-calibration-draws`; the X8-identity interval 0.926 to
1.004).

### 2.8 One df rule for the band and the pointwise interval? (exploratory)

Fix-2's post hoc diagnosis (`rows/Fix-2/diagnosis.md` at `3b20ad9`; committed seeds, not
registered) reads the band loss in `canonical-stratified-tmle` as heavy-tailed estimates, with
per-coordinate tail mass beyond the band's critical value 1.3 to 1.5 times nominal, and finds the
best band screen with a per-coordinate t reference at the **Kish effective count** of the squared
curve, `(sum u^2)^2 / sum u^4 = m / kappa_hat` (band coverage 0.942 to 0.946). That quantity is
the "realized-normal df" of this plan. The df this plan ships, `2m / (kappa_hat - 1)`, is about
twice it, which is the band thread's "1.5 to 2.4 times Kish" working-model df.

| pointwise interval, boundary `ey[1][V=2]`, n = 2,000 (this plan's fresh draws, R = 3,000) | coverage |
| --- | ---: |
| identity scale, normal | 0.9247 |
| identity scale, t at `2m / (kappa_hat - 1)` (this plan) | 0.9480 |
| identity scale, t at Kish `m / kappa_hat` | 0.9740 |
| logit scale, normal | 0.9547 |
| logit scale, t at `2m / (kappa_hat - 1)` | 0.9727 |

The band thread reads the same pattern on the committed `v2_ey1` draws (logit alone 0.950, logit
with t at Kish 0.970). On the other cells Kish over-covers too: logit MSM `msm[a][V=2]` 0.975
against 0.970 here (pass probability of the band falls from 0.99 to 0.16), identity MSM
`msm[W][V=2]` 0.960 against 0.954.

**Position on a shared rule.** Share the **function and its input**, not one df value.
**[derivation]** The df that calibrates a quantile depends on how far in the tail the quantile
sits. A moment-matched df matches the variance of the variance estimate, which fixes the 0.975
quantile of the studentized statistic to first order; a band's critical value near 2.9 reads the
0.998 quantile of each coordinate, where the excess kurtosis of the estimate itself (which no
variance-moment df models) carries more weight, so a smaller df (Kish, about half) is what a band
needs on the same curve. On the present exploratory evidence each row's df calibrates its own
interval and over- or under-covers the other's: Kish pointwise over-covers (0.974), the moment
df in the band widens too little (the band thread's 0.937 to 0.940). **[derivation]** The two rules are one function of the same two
numbers. With `K = (sum u^2)^2 / sum u^4` over the `m` carrying rows, `kappa_hat = m / K`, so

`nu = 2m / (kappa_hat - 1) = 2K / (1 - K/m)`.

`K` is unchanged by rows whose curve is zero, so Fix-2 can read it over all `n` rows; `nu` needs
`m`, which is why `satterthwaite_df` counts the carrying rows. Fix-2 plan rev 1 (section 2.1)
moves the existing `kish_count` (`tests/studies/evidence/simultaneous.py:333-339`, centred, `inf`
for a zero curve) into the package. PR 1 here uses that function: `satterthwaite_df(curve, *,
rows=None)` is `2K / (1 - K/m)` on top of `kish_count`, in `src/cleverly/inference/influence.py`.
Whichever row lands first adds `kish_count` there and the other imports it; Fix-2's plan already
anticipates a `rule=` argument if the rows differ, and this layout makes it unnecessary. Each
row's own registered study decides its own interval's calibration.

**Logit scale for bounded arm means.** The owner's decision Q1 (`band-finite-sample-plan.md`
§3.2) keeps pointwise intervals on the identity scale, and this plan does not reopen it. The
evidence for reopening is real but partial: logit alone reaches 0.955 on the boundary cell and
moves stratified DR-TMLE `ey[1][V=2]` from 0.905 to 0.929 (0.936 with the df). Against it, a logit
interval covers only bounded arm means, not contrasts, MSM coefficients or unbounded outcomes; it
does not help a constant cell (at the bound 0.9995 with SE 1e-4 the logit interval is 7.6 +- 0.39
and still misses); and logit with the df over-covers (0.973). The study reports logit-scale
coverage of every bounded arm-mean cell from the same fits at no extra cost, so the owner can
decide with registered numbers (open question 8.9).

## 3. Code

Anchors at `1136744`.

### 3.1 New and changed functions

| file | change |
| --- | --- |
| `src/cleverly/inference/influence.py` | new public `satterthwaite_df(curve, *, rows=None, centered=True) -> float`, `kish_count(curve, *, rows=None, centered=True) -> float` (the same `kappa_hat`, for Fix-2, section 2.8) and `constant_outcome_cells` (section 1.2), beside `minimum_reference_df` (`:648`), exported in `__all__` (`:116` region) and from `cleverly.inference`. `ParameterEstimate` (`:672-1192`): new `init=False, compare=False, repr=False` field `small_sample_df: float | None`, set in a new `__post_init__` from `influence_curve` with `rows = curve != 0`, `centered = covariance_rule == "centered"`; `None` when `n_clusters < n` or the variance is not positive and finite. New property `effective_df` (`reference_df` if clustered, else `small_sample_df`, with `inf` mapped to `None` for the normal path). `_wald_interval` (`:814-834`) and `_plugin_wald_test` (`:869-889`) pass `df=self.effective_df` (PR 2). The floor: in `__post_init__`, when `supplies_inference(self.inference)` and `small_sample_df < SATTERTHWAITE_FLOOR` (5.0), set `inference` to `"sparse_influence_plugin"` with `object.__setattr__`; when the incoming status is already that status and the df is at or above 5, set `"influence_curve"`. `_plugin_wald_test` and `_wald_interval` use the normal reference under that status (the diagnostic). `to_dict()` (`:1088-1145`) adds `df`. `WaldTest` (`:378-465`) adds `df` |
| `src/cleverly/inference/delta.py` | `reference_quantile` (`:214-244`), `one_sided_quantile` (`:247-264`), `wald_ci` (`:303-334`), `wald_statistic` (`:337-366`), `two_sided_pvalue` (`:367-`): `df: float | None`, accepting `math.inf` as the normal reference and refusing `df < 1` as today |
| `src/cleverly/_inference_status.py` | `"sparse_influence_plugin"` in `InferenceStatus` (`:59-73`), a `StatusRecord` (section 1.2 texts) in `STATUS_RECORDS`, and in `PARAMETER_STATUSES` (`:712-715`); a constant `SPARSE_INFLUENCE_STATUS` beside `CONSTANT_NODE_STATUS` (`:705`) |
| `src/cleverly/longitudinal/structural.py` | `_satterthwaite_df` (`:1151-1189`): the `count == 1` branch calls `satterthwaite_df` on the cluster sums (PR 1, result-neutral, pinned bit-for-bit) |
| `src/cleverly/inference/sparse.py` | the module text (`:1-41`) and `warn_sparse_influence` say that the Wald interval now uses the Satterthwaite reference `nu = 2 / variance_rel_sd^2` and that the warning still flags skewness, which the reference does not correct. Threshold `SPARSE_INFLUENCE_THRESHOLD = 0.125` (`:66`) unchanged |
| `src/cleverly/inference/_summaries.py` | `reference_text` (`:65-78`) and the `df` column rule of section 1.1 item 6 |
| `src/cleverly/_summary/_estimates.py` | the `df` column (`:158`, `:219-222`) reads `effective_df` |
| `src/cleverly/msm.py` | `working_model_means` (`:1700-1717`): per-level df from `phi' IC` when unclustered |
| `src/cleverly/effect_curves.py` | `predict(..., interval=True)` (`:573-584`): per-point df from `phi_i' influence` (`EffectCurveModel.influence`, `:263-282`) when `cluster is None` |
| `src/cleverly/sensitivity/omitted_variable.py` | `:2689`: `_one_sided_quantile(level, estimate.effective_df)` |

### 3.2 What does not change

`std_error`, `variance`, `influence_curve`, every point estimate; `simultaneous_bands`,
`multiplier_critical_value`, `T_REFERENCE_BAND_REFUSAL` (`multiplier.py:194-201`, `:691-692`);
`has_t_reference` (`influence.py:615-629`), so the default band gate (`tmle.py:2326-2335`,
`longitudinal/estimator.py:5872`, `:6315`, `structural.py:1864`) is untouched;
`ClusterReference` (`influence.py:467-548`), `stamp_inference` (`:551-612`) and
`minimum_reference_df`; `support_for` (`_support.py:1290`) keeps `"wald_t"` for a cluster
reference only, so the corrected interval keeps the row kind `"wald"` (justified in section 6.3).

### 3.3 Every other place a critical value is read

| site | today | decision |
| --- | --- | --- |
| `fluctuation/_score.py:510` `wald_coverage_bound` | normal | unchanged: a diagnostic of the coverage lost to a residual score, stated for the normal reference |
| `targeting_curves.py:1138` | normal | unchanged: rows of a targeting diagnostic, not an interval of a reported parameter |
| `inference/sparse.py:238` Edgeworth term | normal | unchanged: the Edgeworth expansion is about the normal interval by definition |
| `sensitivity/marginal.py:1181` | normal | unchanged: the bound's variance is not a `ParameterEstimate` curve; a df there needs the bound's own unit terms. Recorded on the sensitivity page |
| `multiplier.py:310`, `:481` | normal | unchanged (bands, Fix-2) |
| `ctmle.py:5458` `plugin_logistic_interval` | normal | unchanged: a diagnostic of R `ctmle`'s variance |
| `validation/_readings.py:337` | 1.96 | unchanged: a study instrument with a truth variance |
| `bootstrap.py:448`, `:516` | `normal_quantile` | unchanged: BCa maps, not Wald |
| `longitudinal/structural.py:1192-1205` Hotelling | own Satterthwaite | unchanged apart from the refactor |

## 4. Tests (fast tier)

Each test names the error class it catches. New file `tests/unit/test_satterthwaite_df.py` unless
stated.

| # | witness | catches |
| --- | --- | --- |
| T1 | hand-computed curves: `[1, -1, 1, -1]` gives `inf`; `[3, -1, -1, -1]` gives `kappa_hat` and `nu` written out; a 10,000-term normal draw gives `nu/m` within 0.05 of 1; a curve with one dominant term gives `nu` near `2m/(m-1)` | a wrong formula, a wrong centring, a missing factor 2 |
| T2 | **mutation: df set to infinity.** On a heavy-tailed fixture with `nu = 10.0` exactly (constructed), `ci` half-width over `std_error` equals `t_{0.975,10} = 2.2281`, not 1.96, and `pvalue` equals the t tail; the test runs the property and a patched `effective_df -> None` and asserts the patched one fails | the df silently dropped, the default path not switched |
| T3 | **mutation: the reader's realized-normal df.** The same fixture with `m / kappa_hat` substituted fails T1 and T2 by a factor of about 2 | the conservative plug-in shipped by mistake |
| T4 | **mutation: the row count instead of kurtosis** (`nu = m - 1`) fails T1 on the dominant-term fixture | a df that ignores the tails |
| T5 | **carrying rows (mask).** A stratified in-sample TMLE on `stratified_law` with fixed nuisances: `small_sample_df` of `ey[1][V=2]` equals the df of the unstratified fit on the `V = 2` subset to `1e-12`, reusing the fixed-nuisance harness of `tests/unit/test_stratified_msm_exact.py`. Non-zero witness: a constructed light-tailed stratum of 10 rows in 2,000, where counting all rows would give 6.7 and the rule gives 10 | the mask dropped (a term that is small at heavy tails) |
| T6 | **floor (guard).** Curves with `nu = 4.9` and `5.1`: the first takes `"sparse_influence_plugin"`, `ci`, `std_error`, `pvalue`, `wald_test()` raise `CapabilityError` with the record's reason, `plugin_interval` uses the normal reference; the second shows a t interval. A contrast of two `nu > 5` estimates whose own curve has `nu < 5` takes the status. A fit's default band leaves a floored estimate out (`supplies_inference` False). Mutation: floor constant set to 0 fails | the guard removed or misplaced |
| T7 | the floor is not sticky: `replace(estimate, influence_curve=<curve with nu = 20>)` of a floored estimate returns `"influence_curve"`; a withheld fit status stamped by `stamp_inference` over a floored estimate stays withheld | a stale status after `replace` |
| T8 | clustered estimates: `n_clusters < n` gives `small_sample_df is None`; 20 clusters give `t(18)`, 50 clusters the normal reference, exactly as today | Fix-3 leaking into Fix-4's scope |
| T9 | duality: for float `nu`, `pvalue < alpha` exactly when the null is outside `ci`, on 200 random fixtures, for level, difference, ratio and transformed scales | an interval and test on different references |
| T10 | **bands unchanged above the floor.** `simultaneous_bands` on a fixture with heavy columns, every column at 5 df or more, returns the same critical value and endpoints bit-for-bit as at the base commit (stored), and a stratified TMLE fit still builds its default band. A second fixture with one column below 5 df builds the band over the other columns, and `summary()` names the left-out estimate | band studentization or the band gate moved (Fix-2's cells), or a floored estimate left inside a band |
| T11 | structural refactor: `_satterthwaite_df` with one contrast equals `satterthwaite_df` of the cluster sums bit-for-bit on the fixtures of the existing structural tests | a result-moving refactor |
| T12 | `working_model_means` and `EffectCurve.predict` per-level df equal `satterthwaite_df(phi' IC)` computed by hand | a combined output on the wrong curve |
| T13 | scale invariance: the df of `c * curve` equals the df of `curve`; a ratio's df reads its log-scale curve | a df that depends on units |
| T14 | `reference_quantile(0.05, 17.5)` equals `scipy.stats.t.ppf(0.975, 17.5)`; `df=math.inf` gives 1.95996; `df=0.5` raises | float df broken |
| T15 | `tests/unit/test_inference_status_registry.py` gains the status; `tests/unit/test_refusal_codes.py` the refusal and its roadmap id | registry drift |
| T16 | rows: `replicate_row` writes `df` and `curve_kurtosis`; schema test in `tests/unit/test_study_schema.py` (or the existing schema test) | a control that cannot be recomputed from rows |
| T17 | PR 2, the **A/B replay** of `docs/architecture-invariants.md` ("Option defaults keep the shipped code path"): `replay --all --replicates 20` at the base and at the branch, `compare --rtol 0`. The compared columns are `estimate` and `std_error` (`tests/canonical/replay_committed.py:80-81`), so the replay must be exact: the correction moves no estimate and no standard error | an estimate or SE moved by the change |
| T18 | **constant cell (guard), per family.** `constant_outcome_cells` on hand-built arrays (one arm all 1, one arm mixed, a weight-zero row that would break the tie, an unobserved outcome that would break it). Non-zero witness: a stratified TMLE fit on `stratified_law` at n = 500 with a seed whose treated `V = 2` rows hold no non-event (found by the test's own search over seeds, recorded) gives `ey[1][V=2]` and `ate[V=2]` the status while its df is above 5; the same for a stratified DR-TMLE, a composite missing-data DR-TMLE (an arm with every observed outcome equal), a multi-arm MAR fit and an MSM over discrete levels. Mutation: with the builder's call patched out, the witness estimate shows an interval of width below 1e-3 that excludes the law's truth, and the test asserts the patched run fails the status check | a sparse arm whose curve hides the missing variance; a builder that skips the check |
| T19 | `satterthwaite_df(curve)` equals `2K / (1 - K/m)` with `K = kish_count(curve)` on the T1 fixtures; `kish_count` is unchanged by appending zero rows and `satterthwaite_df` with `rows` is too, while without `rows` it moves (the mask's witness) | the band's and the interval's df drifting apart in input |

No sign or counterfactual block is introduced. The mask (T5), the floor (T6) and the
constant-cell trigger (T18) are the components that can vanish at a convenient law (the trigger
vanishes at every n = 2,000 owner law, where it fires once in 3,000 fits); each has a non-zero
witness and a mutation. The df
itself vanishes as `n` grows (`t_nu -> z`), so every test of the df uses a fixture with `nu`
between 5 and 30, never a large-n law.

Docstring examples: `satterthwaite_df` gets a smallest-normal-use example (`[3., -1., -1., -1.]`);
`ParameterEstimate`'s example keeps working and gains `estimate.effective_df`. `satterthwaite_df`
is not on the task spine, so no `See Also` is required.

## 5. Studies

### 5.1 The study `small-sample-wald`

`StudyRecord` slug `small-sample-wald`, module `tests/studies/small_sample_wald.py` with
properties module `tests/studies/small_sample_wald_properties.py`, artifacts
`tests/canonical/small_sample_wald/`, page
`docs/technical-reference/method-evidence/small-sample-wald-intervals.md`. No external comparator:
the study records a valid empty equivalence artifact (no package implements this df for a TMLE
curve; the R comparators of the owner studies use the normal reference and stay where they are).
It names the independent evidence instead: exact laws for every truth, the unit witnesses of
section 4, and the controls below. `publication_policy="reporting"` with the declared reading of
5.4, because three owner laws already carry declared finite-sample reds and every red must still
reach the ledger with a diagnosis.

Named seed streams: `stream_seed("small-sample-wald", "property_sample", <cell>, r)`, one stream
per cell, disjoint from every owner study's stream. Every fit uses the owner study's own fit
function and arguments, imported from its module, so the configuration is the registered one
(table 5.2). Fits record `estimate`, `std_error`, `truth`, `df`, `curve_kurtosis`, the shown
interval under the corrected reference, and the status.

**In PR 1** the shipped default is still normal, so the study computes the corrected interval
through the public function the default will read: `wald_ci(estimate.inference_value,
estimate.plugin_std_error, estimate.alpha, df=estimate.small_sample_df)`, with `df < 5`, or a
constant cell by `constant_outcome_cells` on the rows the estimate reads, counted as withheld. A fast test pins that this function equals `estimate.ci` once PR 2 flips the default
(in PR 1 it pins the function against `satterthwaite_df` directly), so the evidence binds to the
interval users get.

**The rule of a gated coverage cell** (`corrected_coverage`): the 99% Clopper-Pearson interval of
the corrected coverage lies inside `Margins().calibration_coverage = (0.92, 0.98)`
(`tests/studies/evidence/registry.py:59`), where a withheld fit counts as a miss. Withheld as a
miss is the user's probability of receiving an interval that covers, and it is the convention
the band thread declared for refused bands. Reported beside it, not gated: shown-only coverage,
the withholding share, the SE ratio with its 99% bootstrap interval, the lower and upper miss
rates, coverage at the 0.80, 0.90 and 0.99 levels (same fits), the median and 10% to 90% range
of the df, and the median `t_nu / z`.

**Why the SE-ratio leg is reported and not gated.** The calibration rule of the owner studies has
two legs (`property_verdicts.py:1174-1227`). The correction does not change the standard error,
so a gated SE leg here would re-measure the owner studies' SE claim on fresh draws, which is a
rerun of their cells, not a measurement of the correction. The corrected interval's claim is its
coverage. An "effective SE ratio" `mean(t_nu SE / z) / SD` is not used: for an exactly
t-distributed statistic it exceeds 1 by design (about 1.11 at `nu = 10`), so it would fail a
calibrated t interval.

### 5.2 Cells

Law, configuration and estimand of each cell are the owner study's, at its registered n.

| family | cell | law and fit (owner study, function) | n | estimands read | role | R | rule |
| --- | --- | --- | ---: | --- | --- | ---: | --- |
| `corrected_coverage` | `boundary_mean` | `stratified_law`, in-sample TMLE, logistic learners, `("ey","ate","att","atc","par")` (`canonical-stratified-tmle`, `fit_cleverly`, `canonical_stratified_tmle.py:219-243`) | 2,000 | `ey[1][V=2]` | positive (`strata-boundary-mean`) | 2,000 | coverage band |
| `corrected_coverage` | `logit_msm_v2_a` | L1, in-sample logit MSM `(1, a, W)` (`canonical-stratified-incremental-msm`, `fit_msm`, `stratified_incremental_msm_properties.py:310-331`) | 2,000 | `msm[a][V=2]` | positive (`X8-logit-small-stratum`) | 2,000 | coverage band |
| `corrected_coverage` | `identity_msm_v2_a`, `identity_msm_v2_w` | L1 bounded outcome, in-sample identity MSM (`canonical-stratified-msm-identity`, `fit_cleverly`, `canonical_stratified_msm_identity.py:187-203`) | 2,000 | `msm[a][V=2]`, `msm[W][V=2]` (one fit) | positive (`X8-identity-small-stratum`) | 2,000 | coverage band |
| `drtmle_reported` | `drtmle_v2_ey1`, `drtmle_v2_ate` | stratified paper law, cross-fitted DR-TMLE, ten fixed folds, `reduced_crossfit="pooled"` (`canonical-stratified-drtmle`, `fit_cleverly`, `canonical_stratified_drtmle.py:280-310`) | 2,000 | `ey[1][V=2]`, `ate[V=2]` (one fit) | reported (`X8-drtmle-small-stratum`): predicted 0.917 and 0.936, below the band for reasons the reference cannot reach (section 2.7) | 2,000 | reported with the decomposition: SE ratio, bias over SD, oracle-SD coverage, mean-centred coverage, lower and upper misses, logit-scale coverage of `ey[1][V=2]` |
| `drtmle_reported` | `drtmle_v2_ey1_foldwise` | the same law, folds and draws with the shipped default `reduced_crossfit="foldwise"` (since #492; Fix-6 D2) | 2,000 | `ey[1][V=2]`, `ate[V=2]` (one fit) | reported (the default users get; not simulated here) | 2,000 | as `drtmle_v2_*`, plus the paired foldwise-minus-pooled coverage difference |
| `corrected_coverage` | `composite_high` | L3 three-arm composite, law-table nuisances (`composite-missing-drtmle`, `fit_cleverly`, `canonical_composite_drtmle.py:222-275`) | 2,000 | `ey[high]` | positive (`composite-high-arm`) | 2,000 | coverage band |
| `corrected_coverage` | `mar_multi_arm_ate` | L3 randomized multi-arm MAR (`multi-arm-mar-drtmle`, `fit_cleverly`, `canonical_multi_arm_mar_drtmle.py:174-`) | 2,000 | `ate[low vs high]` | positive (`F4-calibration-draws`) | 2,000 | coverage band |
| `df_ladder` | `boundary_mean_n8000` | as `boundary_mean` | 8,000 | `ey[1][V=2]` | positive | 2,000 | coverage band; also reported: median `t_nu/z - 1` below 0.01 (the correction vanishes with n) |
| `df_ladder` | `boundary_mean_n1000`, `boundary_mean_n500` | as `boundary_mean` | 1,000; 500 | `ey[1][V=2]`, `ate[V=2]` | positive, one-sided | 2,000 each | **shown-only** corrected coverage: 99% lower bound at least 0.92. Reported: withholding share by cause, coverage withheld as miss (predicted 0.82 and 0.41), the 0.98 leg (predicted over-coverage, section 2.6) |
| `df_controls` | `boundary_mean__normal_reference_control` | the `boundary_mean` rows with `df := inf` (derived from rows, no fit) | 2,000 | `ey[1][V=2]` | control | (2,000) | must fail: 99% lower bound below 0.92 |
| `df_controls` | `boundary_mean__plugin_df_control` | the same rows with the Kish count `m / kappa_hat` as df, plain and floored at 5 (Fix-2's rule), derived from `curve_kurtosis`; the same two readings are reported on every positive cell's rows | 2,000 | `ey[1][V=2]` | control, reported | (2,000) | reported: predicted over-coverage (0.974) |
| `df_controls` | `boundary_mean_n500__trigger_off_control` | the `boundary_mean_n500` rows with the constant-cell trigger off (derived from rows, no fit) | 500 | `ey[1][V=2]` | control | (2,000) | must fail: shown-only 99% lower bound below 0.92 (predicted 0.782) |
| `floor_witness` | `boundary_mean_n1000` (same fits) | as `boundary_mean` | 1,000 | `ey[1][V=2]` | witness | (2,000) | gated: among fits floored by `df < 5`, the t interval at the fit's own df covers with 99% upper bound below 0.92 (predicted 0.819 on 326 fits, interval 0.755-0.868). Reported at every rung: the floored fits' plug-in normal and own-df coverage |
| `constant_cell_witness` | `boundary_mean_n500` (same fits) | as `boundary_mean` | 500 | `ey[1][V=2]` | witness | (2,000) | gated: among fits with a constant cell, plug-in normal coverage 99% upper bound below 0.50 (predicted 0 of 215, upper bound 0.024) |
| `non_h1` | `nonh1_glm_g_cf` | law L of `drtmle-one-inconsistent-nuisance`, outcome wrong, correct GLM mechanism, cross-fitted (`q_wrong_g_glm_cf`, `tests/studies/drtmle_one_wrong.py`) | 4,000 | `ey[1]`, `ey[0]` | positive (conservative by `c'I^-1 c`, `theorem.md:536`) | 2,000 | one-sided: 99% lower bound of corrected coverage at least 0.92, and corrected minus normal coverage on the same fits at most 0.01 |
| `non_h1` | `nonh1_slow_g_masking_control` | law L, mechanism wrong, slow level-set-breaking outcome error (`q_slow_g_wrong_n4000`) | 4,000 | `ate` | control | 1,000 | must show the term: corrected-coverage 99% upper bound below 0.90 |
| `leverage` | `leverage_crossfit` | stratified paper law, plain TMLE, random-forest outcome learner (`min_samples_leaf=5`, 200 trees, `random_state` per fold) and the correct logistic mechanism, ten folds | 2,000 | `ey[1][V=2]` | positive | 2,000 | coverage band and, here only, the SE-ratio band `(0.93, 1.07)` gated (the witness is about the variance) |
| `leverage` | `leverage_in_sample_control` | the same learners, `cross_fit=False` | 2,000 | `ey[1][V=2]` | control | 1,000 | must fail: SE-ratio 99% upper bound below 0.93 (own-row shrinkage is visible to the instrument) |

The `boundary_mean` cell reads the in-sample calibration fit of the owner study; the owner's two
primary truth rows of `ey[1][V=2]` come from the same estimator and law, so the cell covers them.
The X8-drtmle cell reads both owner estimands from one cross-fitted fit, as the owner study does.
The owner cells fit `reduced_crossfit="pooled"` (the R `cvFolds` construction), so `drtmle_v2_*`
matches them; `drtmle_v2_ey1_foldwise` measures the correction on the default construction, on
the same draws (paired, so the two cells' difference is read without draw noise).

### 5.3 Controls and what each targets

| control | failure it targets | predicted reading and power |
| --- | --- | --- |
| `normal_reference_control` | a df that has no effect (the mutation "df set to infinity") | normal coverage 0.9247 **(exploratory)**; exact probability that its 99% lower bound falls below 0.92 at R = 2,000: **0.965** (`size.py`) |
| `plugin_df_control` | the conservative direction of a wrong df (the Kish count used as df) | 0.974 predicted; reported, not gated, because its exact power against the 0.98 ceiling is about 0.85 and a reported control cannot be bought up |
| `floor_witness` | a floor that withholds intervals that would have covered | at n = 1,000 the floored fits' own-df t interval covers 0.819 (326 of 2,000 fits floored); probability that the 99% upper bound falls below 0.92 at that rate: above 0.999. At n = 500 the same reading is 1.000 (erratic below 5 df, section 2.6), so the gate sits at n = 1,000 and n = 500 is reported |
| `constant_cell_witness` | a trigger that fires on cells whose intervals were fine | 0 of 215 constant-cell fits covered at n = 500; the gate passes unless a quarter of them covered |
| `trigger_off_control` | an instrument that cannot see the constant cell, which would make the n = 500 shown-only positive vacuous | 0.782 predicted; probability that its 99% lower bound falls below 0.92: above 0.9999 |
| `nonh1_slow_g_masking_control` | a t reference that hides a first-order linear remainder | the owner of law L registered coverage 0.789 at n = 4,000 for this configuration (`tests/canonical/drtmle_one_wrong/properties.csv`); the df on law L is large, so the corrected coverage stays near it. Probability that the 99% upper bound stays below 0.90 at R = 1,000 and true coverage 0.80: above 0.9999 |
| `leverage_in_sample_control` | an instrument that cannot see own-row shrinkage, which would make the cross-fitted positive vacuous | an in-sample forest with leaves of 5 shrinks residuals far below the band; the design test computes the predicted ratio on 50 smoke fits before the declaration and the declaration records it |

### 5.4 Sizing, pass probabilities and the declared reading

**Replications.** Exact Clopper-Pearson pass probability of the coverage band at true coverage
0.95 (`size.py`): 0.947 at R = 1,200, 0.989 at R = 1,600, **0.998 at R = 2,000**. The gated
two-sided coverage cells number 8 (`boundary_mean`, `logit_msm_v2_a`, two identity,
`composite_high`, `mar_multi_arm_ate`, `boundary_mean_n8000`, `leverage_crossfit`). Family-wise at
perfect calibration: 0.913 at R = 1,600 and **0.986 at R = 2,000**, so R = 2,000 is the smallest
multiple of 400 meeting the arm-pooled rule of `guide/studies.md` ("Sizing"). Per cell at true
coverage 0.945 or 0.955: 0.970 and 0.9999. The design test (`tests/unit/test_small_sample_wald_design.py`)
recomputes every probability here, and the controls' powers, from the exact binomial. The four
one-sided shown-only cells (n = 1,000 and 500, two estimands each) fail at perfect calibration
with probability below 1e-4 each, since their predicted shown-only coverage is 0.95 to 0.99. The
`leverage_crossfit` SE-ratio leg at R = 2,000 passes with probability about 0.96 under perfect
calibration (the guide's 0.95 at 2,400 scaled; the design test computes it).

**Predicted readings (exploratory, for the declaration), corrected and withheld as miss, with the
pass probability at that coverage.** `boundary_mean` 0.947 (0.99); `logit_msm_v2_a` 0.961 (0.99);
`identity_msm_v2_a` 0.944 (0.95); `identity_msm_v2_w` 0.954 (1.00); `composite_high` 0.948
(0.99); `mar_multi_arm_ate` 0.946 (0.98; the df is about 780, so the cell measures that the correction leaves a large-df law alone); `boundary_mean_n8000` and `leverage_crossfit` not simulated
(the design smoke records a 200-fit reading before the declaration). The reported DR-TMLE cells:
0.917 and 0.936 pooled. A cell whose predicted coverage is outside `[0.94, 0.96]` is named in the
declaration with its pass probability.

**Declared red-cell reading, before any run.**

- A red positive coverage cell whose 99% coverage interval lies below 0.92 is a defect suspect in
  the correction: diagnose (df distribution against the law's population df from the exact law,
  per-df-band coverage, and the decomposition of the DR-TMLE cells: SE ratio, bias over SD,
  oracle-SD coverage) before any owner routing. If the oracle-SD coverage is consistent with 0.95
  and the SE-ratio interval lies below 0.95, the red belongs to the variance estimate, not the
  reference, and goes to the owner of that cell's SE leg.
- A red positive cell above 0.98 is a finite-sample over-coverage reading of the df when its
  shown-only coverage interval contains 0.95 or lies above it and its median df is below 30. It
  goes to the ledger under `reporting` with the owner of open question 8.3, and the correction
  stays, because over-coverage ranks below under-coverage (`docs/roadmap.md`, harm tier a).
- A red control means the instrument cannot discriminate; it is reported, not re-declared.
- No replication is added after a verdict, no margin moves, no cell is dropped.

### 5.5 What the study closes, owner by owner

| owner | red leg today | what the study can show | recommended acceptance |
| --- | --- | --- | --- |
| `strata-boundary-mean` (pointwise cells only) | coverage of `ey[1][V=2]` (0.9208 calibration, 0.917 primary) | the corrected interval on the same law and n: 0.947 predicted | closes on a passing `boundary_mean` cell; the band cell stays with Fix-2 |
| `X8-logit-small-stratum` | SE ratio 0.901 (heavy tail); coverage 0.951 | coverage of the corrected interval (fresh draws: 0.961 withheld as miss); the SE ratio is reported (fresh draws: 0.963) | **does not close by the correction.** It stays a standing record; open question 8.4 |
| `X8-identity-small-stratum` | SE-ratio interval 0.926-1.004; paired row's calibration leg | coverage of the corrected interval on fresh draws, with the SE ratio reported | its acceptance names a re-declared cell only. The `identity_msm_*` cells are re-declared cells of its law and size on fresh draws, but they gate coverage, not the SE ratio. Open question 8.4 |
| `X8-drtmle-small-stratum` | coverage 0.900 of `ey[1][V=2]` (0.8925 in R); SE-ratio interval ending 0.9294 | corrected coverage of both estimands, reported with the decomposition (fresh draws: 0.917 and 0.936; SE ratio 0.937; oracle-SD coverage 0.947) | **does not close by the correction.** The red is the variance estimate's and the pooled bias's, not the reference's (section 2.7). It stays open in fix order with Fix-6's unit S as the default's reading; open question 8.4 |
| `composite-high-arm` | coverage 0.9225 (0.9237 in R) | corrected coverage; fresh draws read 0.948 corrected, 0.947 normal | closes on a passing `composite_high` cell |
| `F4-calibration-draws` | SE-ratio interval ending 0.9294 | corrected coverage and the SE ratio reported on fresh draws (exploratory: SE ratio 1.007, corrected 0.946, df about 780, so the correction is nearly a no-op here) | does not close by the correction (SE leg); open question 8.4 |

The existing red cells keep their recorded verdicts (decision in the brief). The owner rows that
close lose their `id` only when the ledger no longer holds a red row they own; see section 6.2.

### 5.6 PR 2: the default flip and the studies it moves

Since the correction is never narrower than the normal interval on the same fit, every registered
verdict of these kinds stays valid for the shipped interval: a coverage floor or the lower leg of
a coverage band (coverage can only rise), a type I error or size cell (rejection can only fall),
an SE-ratio leg, an efficiency leg, a bias leg, a band cell. The verdicts that can move against
the new interval are the upper leg of a coverage band (0.98), a power or rejection cell that must
reject, and a control that must miss or reject. The magnitude is set by the df: **[derivation]**
`t_nu / z - 1 ~ (z^2 + 1)/(4 nu)`, so the coverage moves by about `0.28 / nu` and a power near
0.8 by at most about `0.95 / nu`. At `nu >= 200` that is under 0.0014 in coverage and 0.005 in
power.

The family counts that could move: 107 studies with `interval_calibration`, 51 with `power`, 48
with `type_i_error`, 44 with `targeting_necessity`, of 202 canonical directories (count of
`tests/canonical/*/properties.csv`). Whether a study moves is a question of its laws' df, which the
committed rows cannot answer (they hold no curve). So PR 2 declares an audit, then regenerates.

**The df audit (declared diagnostic, PR 2).** For every registered study, run its primary and
property phases at 20 replicates per cell through the existing smoke path, with the new row
columns, on the declared seeds of replicates 0 to 19. Classify each study, by code:

- **neutral**: no fit of any cell takes the new status (by the floor or a constant cell), every
  reported estimate of every cell has `df >= 200` in at least 19 of 20 fits,
  and recomputing each committed verdict at the worst-case shift (coverage +0.0014, rejection
  -0.005, applied to the committed summary) flips none. The committed rows stand; the study page
  states that its rows measured the normal reference and that the shipped interval differs by
  under 0.6% in width on its laws.
- **moved**: anything else. Its Python phases are regenerated in PR 2 under the shipped default
  (R comparator phases are not rerun: they read the comparator's own interval). The regenerated
  rows carry `df`.

Exceptions to regeneration, recorded in the audit file: the six owner studies keep their committed
rows as records of the normal-reference interval (the decision that existing red cells keep their
verdicts; open question 8.2), and a moved study that holds a red cell owned by another open fix
row (for example `X40-sdr-heavy-ratios`, `mtp-pricing-calibration`, Fix-5) is regenerated only
after that row's thread agrees through the coordinator, so two rows never regenerate one study for
different reasons.

The A/B replay of T17 runs before the audit; it proves that estimates and standard errors are
unchanged, so the audit and the regeneration move only `covered`, `rejected` and the derived
verdicts.

### 5.7 Budget

Per-fit single-thread costs measured here: stratified TMLE 0.07 s; composite 0.86 s; stratified
DR-TMLE (ten folds) about 10 s; law L cross-fitted 1.4 s and slow-g 0.18 s
(`drtmle_one_wrong/properties.csv`, `seconds_per_fit`); the forest cells are estimated at 5 s
cross-fitted and 1 s in sample (the design smoke measures them).

| cells | fits | CPU-hours |
| --- | ---: | ---: |
| `boundary_mean`, ladder (1,000; 8,000), floor (500) | 8,000 | 0.3 |
| logit and identity MSM | 4,000 | 0.3 |
| stratified DR-TMLE, pooled | 2,000 | 5.6 |
| stratified DR-TMLE, foldwise (11.8 s per fit, Fix-6 plan section 5 from X83) | 2,000 | 6.6 |
| composite, multi-arm MAR | 4,000 | 1.5 |
| law L positive and masking control | 3,000 | 0.8 |
| forest pair | 3,000 | 3.1 |
| analysis, bootstraps, smoke | | 1.0 |
| **study total** | | **about 20; declared budget 40 (a cost tolerance, not a margin)** |
| PR 2 replay (T17, two sides, 20 reps) and df audit (20 reps per cell) | | about 20 to 40 |
| PR 2 regeneration of moved studies | | set by the audit; the audit file states it before any run |

Wall time: cloud (4 cores) about 5 to 6 hours for the study; local (16 cores) about 1.5 hours. The PR 2
regeneration goes to the local Study queue, run once, last, after every row that could move its
inputs has landed (`guide/studies.md`, "Design rules").

## 6. Docs

### 6.1 Pages that change

| page | change |
| --- | --- |
| `docs/technical-reference/inference.md` | new section "Small-sample reference" after "Influence-curve variance" (`:10`): the df rule, the carrying rows, the floor, what is claimed and not; the `df` column; the status row in "Inference status" (`:116`); "Few clusters" (`:324`) says clustered estimates keep the cluster rule and points to Fix-4; "Simultaneous bands" (`:456`) says bands do not read the df |
| `docs/technical-reference/method-evidence/small-sample-wald-intervals.md` | new evidence page of the study, quoting values through `tests/studies/evidence/claims.py` |
| `docs/technical-reference/method-evidence/red-cells.md` | the owner rows' readings (section 6.2); "Who owns each red row" (`:51`) |
| `stratified-point-treatment-tmle.md`, `stratified-incremental-msm.md`, `stratified-msm-identity.md`, `stratified-dr-tmle.md`, `observational-missing-data-dr-tmle.md`, `randomized-multi-arm-missing-outcome-dr-tmle.md` (method-evidence) | a line under each owner cell: "measured the normal reference; the corrected interval on this law is measured by small-sample-wald" with the cell link |
| `docs/technical-reference/method-evidence/validation-grid.md` and `docs/technical-reference/index.md` | the study's row; the grid's interval-type column names "Wald, Satterthwaite t" |
| `docs/technical-reference/evidence.md` | the instrument row for the corrected interval |
| `docs/technical-reference/scope-and-refusals.md` | the new withheld status and its reopen route |
| `docs/user-guide/results-assessment.md` | the `df` column and the withheld status, in plain words for the data-scientist reader: "When a few observations carry most of the uncertainty, cleverly widens the interval using a t distribution; the df column says how much. Below 5, it reports no interval." |
| every study page the PR 2 audit classifies (neutral or moved) | the one-line interval statement of section 5.6 |
| `docs/roadmap.md` | section 6.2 |

Each page edit follows the documentation procedure of `CLAUDE.md`: `python -m tests.prose`,
judge findings, `--update`, record `accepted:` reasons in `tests/prose-report.md`; `nox -s docs`
before handoff.

### 6.2 Roadmap edit

- Fix table (`docs/roadmap.md:48`), row 2: "Wald intervals in small strata and sparse arms" stays
  until PR 2 merges, then leaves the table; the delivered-items page gains the entry.
- Red-cell owners table (`:513-521`):
  - `strata-boundary-mean`: the pointwise cells' acceptance is met by `boundary_mean`; the row
    keeps only the `strata__simultaneous_band` cell (Fix-2). The two primary truth rows and the
    `v2_ey1` calibration cell stay red in their committed artifacts, so the ledger test needs an
    owner for them: they move to a standing-record owner `F3-normal-reference` (new id, open
    question 8.2) whose text says they measured the normal reference and names the passing cell.
  - `composite-high-arm`: the same treatment on a passing `composite_high` cell.
  - `X8-drtmle-small-stratum`: acceptance unchanged (open question 8.4). A sentence states the
    corrected interval's reported coverage on the pooled and foldwise cells and the decomposition
    (SE ratio and bias, not the reference). It stays in fix order, read with Fix-6's unit S.
  - `X8-logit-small-stratum`, `X8-identity-small-stratum`, `F4-calibration-draws`: a sentence each
    stating the corrected interval's measured coverage on fresh draws and that the correction does
    not move an SE-ratio reading. They stay open as standing records.
  - New owner for any red cell of `small-sample-wald` under the declared reading of 5.4.
- The reopen route of the floor status (open question 8.1) gets its section.
- Not scheduled list under the fix table (`TRACKER.md` text and roadmap paragraph): the SE-ratio
  owners left open by 5.5 (`X8-logit-small-stratum`, `X8-identity-small-stratum`,
  `F4-calibration-draws`) move there with the reason "an SE-ratio reading that no interval
  correction moves". `X8-drtmle-small-stratum` does not: its coverage red is a live estimator
  defect suspect (variance and pooled bias) and stays in fix order beside Fix-6.

### 6.3 The support label

The corrected interval keeps the support kind `"wald"`. Every registered row that licenses a
`"wald"` interval measured an interval no wider than the corrected one on the same draws, so its
coverage-floor and size verdicts hold as lower bounds; the PR 2 audit and regeneration cover the
verdicts that could move the other way. The floor status is withheld, so its estimates take kind
`"point"` through `support_for` (`_support.py:1290`).

This plan adds no row to `src/cleverly/_support_rows.py` and changes no row id. If review adds
one, it must avoid T52-T54, C12 and G55-G57, which another row reserves.

## 7. Order of work and dependencies

1. **Tell Fix-2 now** (through the coordinator, before the declaration commit): Fix-3 does not
   change the SE a band studentizes by, does not set `reference_df`, and does not skip any band.
   One interaction to note for the band thread: where `nu` is small, a pointwise corrected
   interval can be wider than the band's slice for that estimate (t at 5 df is 2.57; a band of 11
   estimates uses about 2.7). On the stratified law the smallest per-fit df of `ey[1][V=2]` in
   the band's 24-parameter family is about 10 in one fit in ten, against a band critical value of
   about 2.9, so the inversion is rare there; the band thread decides whether its pages mention it.
   Second, and a real change to band output: in PR 2 an estimate below the floor is withheld and
   so leaves the band under the existing rule (`tmle.py:2323-2329`). That happens in about 1.2%
   of the stratified boundary fits at n = 2,000 and in more at n = 500 (section 5.3); a band
   study regenerated after PR 2 sees it. Open question 8.8.
2. Tell Fix-5 (coordinator): the default flip widens intervals on heavy-weight laws, which includes
   its `X40-sdr-heavy-ratios` and `mtp-pricing-calibration` cells, and section 5.6 holds their
   studies' regeneration for Fix-5's agreement.
   Fix-4 (plan rev 1) changes `ClusterReference.reference_df` for fold-evaluated names
   (`fold_evaluated_reference_df`). `effective_df` reads `reference_df` whenever `n_clusters < n`,
   so the two compose without a shared hunk beyond `influence.py`'s `ParameterEstimate`; whichever
   PR lands second rebases. T8 pins the clustered path to whatever `reference_df` returns, not to
   today's number.
   Fix-6 (plan rev 2.1): the stratified DR-TMLE default is foldwise (#492). Its unit S reads the
   default's `ey[1][V=2]` and routes a red row there to `X8-drtmle-small-stratum`, and says unit S
   is the study it re-reads when Fix-3 changes stratified DR-TMLE intervals. In PR 2 unit S is
   therefore a "moved" study regenerated after Fix-6 agrees, and `drtmle_v2_ey1_foldwise` is the
   corrected interval's own evidence on the default.
   Fix-8 (plan rev 1) Part A adds `|r_n|` to the half-width in `_wald_interval` under a declared
   stopping rule. The two compose as `t_nu * SE + |r_n|`. Both edit `_wald_interval`; the PR that
   lands second rebases and adds a unit test of the composed half-width. Neither study fits the
   other's configuration.
3. PR 1 on the row branch: `satterthwaite_df`, the estimate field and property, float df in
   `delta.py`, the structural refactor, the row columns, tests T1-T5, T8-T14, T16; the study
   modules, design test, smoke (two replicates per cell), declaration commit, design review, runner
   brief ("PRIORITY: fix study"), run, registration. PR 1 merges when the study's results are
   committed.
4. PR 2: the default flip in `_wald_interval` and `_plugin_wald_test`, the floor status (T6, T7,
   T15), the sites of section 3.1, the A/B replay (T17), the df audit, the docs and roadmap edit,
   then the regeneration of moved studies on the local queue, last.
5. Close Fix-3 after PR 2 merges (`python tools/plans.py close-row Fix-3`).

Fix-2's band cell `strata__simultaneous_band` is independent of PR 1. After PR 2 a band reads
one thing Fix-3 changes, its membership when the floor or the constant-cell trigger withholds an
estimate (open question 8.8); the bands' SE and critical value are untouched. Fix-2's
`kish_count` move and PR 1's `satterthwaite_df` share one module (section 2.8).

## 8. Open questions, each with a recommended answer

**8.1 Which roadmap item reopens the floor status?** `StatusRecord.reopened_by` needs an id with
an anchor. *Recommendation:* reserve **F41** ("intervals when a few units carry the variance") in
the plans PR that carries this plan. Fix-8's open question 4 names F41 conditionally for a
C-TMLE patience gap; whichever reservation lands first takes F41 and the other takes the next
free id (the session hook lists F41 as next free today). F41 is a
future investigation: an interval below 5 Satterthwaite df needs a construction no source read
here supplies (Bell and McCaffrey Discussion; Pustejovsky and Tipton §3.1). It is the reopen
route of an inference gap, not a deferral of Fix-3 work.

**8.2 What happens to the six owner studies' committed rows in PR 2?** They measured the normal
reference, and the six laws are all classified "moved". *Recommendation:* keep their rows as
records (the brief's decision that existing red cells keep their verdicts), label each study page
"normal reference, before Fix-3", and let `small-sample-wald` be the evidence for the corrected
interval on those laws. Their non-red verdicts stay valid as lower bounds by the monotone argument
of 5.6, except power and must-fail cells, which the audit lists; any such cell that the
worst-case shift could flip is named in the audit file and its study is regenerated after Eric's
OK. The red rows whose acceptance is met move to a standing-record owner (`F3-normal-reference`)
so the ledger test keeps an owner for every red row.

**8.3 Who owns a red over-coverage cell of `small-sample-wald`?** *Recommendation:* a new
standing-record owner, `F3-df-conservative`, declared before the run, with the reading rule of
5.4. Over-coverage of a df rule is a known property of the Satterthwaite reference below about 5
df (Bell and McCaffrey), and the floor removes most of that regime.

**8.4 Should the X8-drtmle, X8-identity, X8-logit and F4 acceptance texts change?** *Recommendation:*
no. The SE-ratio legs cannot be moved by any interval correction, and the exploratory DR-TMLE
decomposition (section 2.7) shows that `X8-drtmle-small-stratum`'s coverage red comes from an SE
ratio of 0.94 and a bias of about 0.1 SD, which a t reference with a median df of 41 cannot
offset (0.905 to 0.917). An earlier draft of this plan proposed extending that owner's acceptance
to name a correction; the numbers withdraw it. The SE-ratio owners stay standing records, and
`X8-drtmle-small-stratum` stays open, re-read by Fix-6's unit S on the default construction and by
this study's reported foldwise cell. Changing an acceptance so that a coverage cell closes an
SE-ratio red would make the test easier to pass, which the red-cell rule forbids.

**8.5 One PR or two?** *Recommendation:* two, as the owner approved for the band thread: PR 1
lands the function and the study, PR 2 flips the default and carries the audit and the
regeneration. A single PR would hold the study's evidence until the regeneration wave ends.

**8.6 Should `summary()` always print the df?** *Recommendation:* print the column when any
effective df is below 1,000 (where `t_nu/z - 1` exceeds 0.1%), and always carry `df` in
`to_dict()` and frames. A display rule only; it changes no number.

**8.7 Should the `SparseInfluenceWarning` threshold move?** It is tied to `variance_rel_sd >
0.125`, which is `nu < 128`. *Recommendation:* no. Keep the threshold and reword the warning: the
interval now carries the t reference, and the warning flags the skewness the reference does not
correct.

**8.8 Should a floored estimate leave the simultaneous band?** The existing rule removes every
withheld estimate from the band and makes the band joint over the others (`tmle.py:2323-2329`,
`docs/architecture-invariants.md` row "a band"). *Recommendation:* yes, keep the rule. Keeping
the estimate in would studentize a band column by a variance this plan calls unreliable, and the
multiplier band's own theory is asymptotic (section 0, Chernozhukov, Chetverikov and Kato). The
change is rare at the laws measured (1.2% of boundary fits at n = 2,000) and `summary()` names
the estimate left out. Fix-2 decides how its band cell counts a fit whose band omits a member;
this plan does not define band coverage.

**8.9 Should bounded arm means move to the logit scale (reopen the band thread's Q1)?**
*Recommendation:* not in this row. The exploratory evidence (section 2.8) favours logit alone on
the boundary arm mean (0.955 against 0.948 here) and on stratified DR-TMLE `ey[1][V=2]` (0.929
against 0.917), but the scale covers only bounded arm means, misses the constant cell as badly as
the identity scale, and over-covers once the df is added (0.973). Q1 is the owner's decision.
This study reports logit-scale coverage for every bounded arm-mean cell from its fits, so a later
decision rests on registered numbers. If Eric reopens Q1, the shape to test is the band thread's
suggestion (logit first, the t reference only where the df is small), with its own cell.

**8.10 Should the pointwise interval take Fix-2's rule `nu = max(Kish, 5)`?** Fix-2 plan rev 1
proposes one shared rule for both rows. *Recommendation:* share `kish_count`, but keep the
moment df and the withholding floor for pointwise intervals, for two reasons from this plan's
fresh draws on the boundary arm mean **(exploratory)**.

| reading, boundary `ey[1][V=2]` | n = 500 | n = 1,000 | n = 2,000 |
| --- | ---: | ---: | ---: |
| share of fits with Kish below 5 (Fix-2's floor binds) | 0.748 | 0.569 | 0.108 |
| fits below 5 moment df (this plan withholds), constant cells excluded | 947 | 326 | 34 |
| their coverage under t with 5 df (what `max(., 5)` would show) | 0.979 | 0.669 | 0.088 |
| marginal coverage, constant cells excluded: `max(Kish, 5)` / moment df with withheld fits at t5 | 0.984 / 0.982 | 0.942 / 0.940 | 0.960 / 0.948 |

First, marginal coverage cannot separate the two rules on this law: both land inside the band at
n = 2,000. Second, the floored fits' coverage under a 5-df interval swings from 0.09 to 0.98
across n on one law, so an interval shown there carries no stated level, which is the reading of
Bell and McCaffrey (Discussion) and Pustejovsky and Tipton (§3.1) that both plans cite. For a
band the trade-off differs, and Fix-2's choice of a cap is defensible there: a band is one joint
statement, and withholding would drop a whole band about one time in nine (its section 2.4).
For a pointwise interval the cost of withholding falls on that estimate alone, and a withheld
estimate already leaves the band (open question 8.8). Kish as the pointwise df over-covers on
the cells where the floor rarely binds (logit MSM `msm[a][V=2]` 0.975, pass probability 0.16),
which is the over-coverage risk Fix-2's section 5.6 names. If Eric prefers one rule anyway, the
study's `plugin_df_control` arm already reads Kish on every positive cell's fits, so the choice
can be made on registered numbers without another run.
