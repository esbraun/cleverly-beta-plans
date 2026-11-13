# Fix-3 plan: Wald intervals in small strata and sparse arms

Status: **rev 5**, 2026-11-13 (after the first run). Code base: cleverly-tmle `origin/main` =
`1136744` for every `file:line` of sections 1 to 8 (unchanged from rev 4); PR 1 on branch
`claude/project-thread-ehxpx0` (`8a94b61`), the study `small-sample-wald` declared at `34ed366` and
run at `550f4ae` (`tests/canonical/small_sample_wald/`). Inputs: `TRACKER.md` row Fix-3 and "Fixes
first"; cleverly-tmle `docs/roadmap.md` "Red-cell owners" (lines 406-521); `rows/Fix-3/sources.md`
(plans #563), `rows/Fix-2/sources.md` (plans #568) and `rows/Fix-3/sources-2.md` (plans #578), all
first-hand reads; the guide files `science.md`, `studies.md`, `process.md`, `decisions.md`; the
reviews of rev 1 to rev 3 (`rows/Fix-3/plan-review.md`, `-2`, `-3`); `rows/Fix-3/progress.md` (PR 1)
and `rows/Fix-3/postrun-review.md` (the run, plans `ae98f8e`); the Fix-2 plan rev 2 (plans branch
`claude/project-thread-obrtl5-fix2`, `a023772`) and its diagnosis; `band-finite-sample-plan.md`
rev 2.2.

Every number marked **(exploratory)** comes from this planning session's simulations on
undeclared seeds or from a post hoc re-read of committed rows. None is registered evidence and
none decides a verdict. Scripts and their printed outputs are in `rows/Fix-3/exploratory/`; the
parquet files they read were not kept. Rev 1 to rev 4 scripts are listed in their revisions (git
`0066716`, `f2f73f1`, `d0a54b2`, `024051d`). **Rev 5 adds `rows/Fix-3/exploratory/rev5/`,
every script on diagnosis laws only (the four planning laws and H1 to H3, which became diagnosis
laws when the run read them):** `withheld_diffs.py` (identity-normal coverage of differences at the
run's withheld fits, from `property-replicates.parquet`), `probe.py` (per-fit estimate, SE, df,
curve acceleration and its delta-method variance, 3,000 fits per diagnosis group, seeds
`2**41 + offset + r`), `candidates.py` (every candidate interval of 9.4 on those fits),
`shrink_grid.py` (shrunk and widen-only skew corrections), `pooled_accel.py` (a pooled-shape
acceleration), `witness_inputs.py` (owner-cell readings, paired-gain rates and mutation tails for
the sizing), `rev5_design.py` (exact design quantities of the new held-out laws: finite sums and
quadrature, **no sampling and no fit**) and `rev5_sizing.py` (exact multinomial sizing), each with
a `.out` file.

**Held-out laws.** Study 1's laws H1 to H3 (5.2.2) were chosen before any simulation on them, and
the run was their first look. They are now diagnosis laws. PR 3's laws D1, D2, C1, C2 and C3
(9.5) are written into this revision before any simulation on them. No estimator has been fitted
on them; their numbers come from `rev5_design.py` only.

## Rev 5

**What the run showed** (`postrun-review.md`; artifacts `550f4ae`). No defect in any estimator,
curve or rule implementation. Four classes:

| class | run reading | verdict |
| --- | --- | --- |
| bounded binary means, range-logit normal | `boundary_mean` 0.951 with paired gain (b = 110, c = 55, lower bound 0.565); `boundary_mean_n8000` 0.952; `rare_ey0` 0.9525; primary 0.954 against shipped 0.917; held-out `ho_sparse_treat_ey1` 0.9595; witness 0 of 191 constant-cell fits covered; neither means falsifier fired | **supported** |
| bounded differences, range-logit (`atanh`) normal | held-out `ho_sparse_treat_ate` 0.9285 (identity normal 0.930); composition falsifier fired. Mechanism: the arm near its bound carries about 90% of the difference's variance and its coupling passes into the difference (`corr(se, err) = -0.86`, misses 0.055 against 0.014); `atanh` does nothing far from ±1 | **refuted**; logit-t passes on the same fits but stays one-sided (0.040 against 0.012) and its pass is selection |
| continuous targets, moment t at `max(nu, 5)` | held-out `ho_hurdle_ey1` 0.9304 (Kish 0.9459), df falsifier fired; `lognormal06_ey1` 0.9335. Mechanism: skewness (misses about 0.05 on one side against 0.01), plus on H2 a learner-leverage SE shortfall (SE ratio 0.934; an HC2 diagnostic moves it to 0.966 and coverage by only 0.006 to 0.008) | **refuted** for skewed targets; Kish only widens and over-covers symmetric laws (0.9615) |
| binary working-model coefficients, normal | `ho_logit_msm_w` 0.8835 (SE ratio 0.889), `ho_logit_msm_a` 0.935; binary-coefficient falsifier fired, but its comparison is confounded by the same SE leg (oracle-SD coverage consistent with 0.95; O(1/n) behaviour) | SE leg, `X8-logit-small-stratum`; keep normal, decline the capped t (8.12) |

**Eric's decision (2026-11-13).** PR 2 flips only bounded binary means. Differences and skewed
continuous targets are fixed inside Fix-3: this rev 5 plan, a fresh declaration on new held-out
laws, and a PR 3. H1 to H3 are diagnosis laws from now on.

**What changes.**

1. **PR 2 is reduced to bounded means** (1.1, 2.6, 3.1, 4, 5.5, 5.6, 6). Bounded binary means take
   the range-logit normal interval. Differences keep today's identity normal interval and
   **inherit both withheld statuses already in PR 2** (1.2): at the run's constant-cell fits their
   identity interval covers only 0.82 to 0.86 (209 of 245, `withheld_diffs.out`) because the SE
   omits the constant arm's variance, and PR 3's interval cannot repair that. Continuous targets
   keep today's normal reference: no t ships in PR 2. The audit drops its continuous refits and
   the bound `B`. `strata-boundary-mean` closes its pointwise cells; `X8-logit-small-stratum` takes
   H3; two new owners register with study 1.
2. **PR 3** (new section 9) fixes the two refuted classes with constructions chosen on theory and
   the sources before any new simulation:
   - **bounded differences:** a correlated MOVER interval built from the two arms' range-logit
     intervals, the shipped means rule (9.2);
   - **continuous-outcome targets:** a skew-widened t, the convex hull of the capped-t interval and
     its Cornish-Fisher correction with the curve's acceleration, so each side moves out and never
     in (9.3).

   A new study `asymmetric-wald` on five new held-out laws (two for differences, two skewed, one
   symmetric control), with a tail clause on every gated cell, falsifiers that can fire, two
   deliberate-mutation witnesses, R = 4,000 per cell and a declared budget of 12 CPU-hours (9.5 to
   9.8).
3. **Coordination** (7): Fix-2 learns that PR 2 moves no continuous pointwise interval and that
   the skew problem it shares is handled pointwise only; Fix-5 and Fix-6 learn which PR moves
   their cells; Fix-8's composed half-width is restated per PR.

Sections 2.8 and 5.1 to 5.4, 5.7 stay as the record of study 1 as declared at `34ed366`; their
predictions are superseded by the run. Every other section changed by rev 5 says so at its head.
Rev 4's disposition table stands in git (`bf9ace4`).

## Decision summary

| question | decision |
| --- | --- |
| PR 2 correction | **Bounded binary means only.** An unclustered estimate with `bounds` and scale `"level"` (a binary-outcome mean, `src/cleverly/inference/influence.py:151-172`) takes the Wald interval on the logit scale with the normal reference (2.6). Every other estimate keeps today's interval: binary differences (identity, normal), binary coefficients, ratios and transforms (normal on their scale), continuous-outcome targets (normal) |
| PR 2 withheld | two statuses, `"constant_arm_cell_plugin"` and `"out_of_range_plugin"` (1.2), set on bounded means; contrasts and differences inherit them from the means they read, even though a difference's interval stays identity normal (8.11) |
| PR 3 differences | **correlated MOVER** on the arms' range-logit intervals, correlation from the arm curves (9.2). A difference without both arm estimates of one fit keeps the identity normal interval, labelled `interval_scale="identity"` |
| PR 3 continuous | **skew-widened t** for every unclustered estimate with `outcome_family == "gaussian"`: `[psi - se max(t, t - a K), psi + se max(t, t + a K)]`, `t = t_{0.975, max(nu, 5)}`, `a` the curve's acceleration (DiCiccio-Efron (6.6)), `K = 2 z^2 + 1` (9.3). A missing family keeps the normal reference |
| tests and p-values | p-values and tests invert the shown interval (bisection on the level), so a test and its interval never disagree (9.9) |
| rejected | logit-t for differences (symmetric, one-sided misses remain, selected on the triggering fits); the moment t alone and Kish for continuous targets (refuted, or only wider); a two-sided Cornish-Fisher or acceleration-only BCa shift with the per-fit acceleration, shrunk or not, and a pooled-shape acceleration (9.4, exploratory); the targeted-bootstrap BCa as a default (cost; no evidence beyond `n = 100`); HC2/HC3 leverage factors (SE leg, out of scope) |
| default or gated | **default.** Both PR 3 constructions reduce to the PR 2 interval or the normal interval as `n` grows: MOVER to the Wald interval as both arm intervals become symmetric, the widening `|a| K se` to `O_p(n^-1/2) se` on a skewed law and `O_p(n^-1) se` on a symmetric one |
| clustered estimates | unchanged (Fix-4) |
| band | PR 2 as rev 4 (a constant-cell member refuses under Fix-2's `"constant_arm_cell"`; an out-of-range member keeps today's rule). PR 3 changes no band; bands share the skew problem and stay Fix-2's (7) |
| claim | asymptotic validity unchanged. Finite-sample calibration where a registered study measures it, conditional on an interval being shown. PR 3 adds a per-tail claim: no one-sided miss rate shown to exceed 1.5 times nominal on the registered laws. The skew-widened interval is conservative on the light side by design |
| what it does not fix | SE-ratio reds (`X8-*`, leverage); a heavily skewed outcome in a tiny stratum (lognormal 1.2: 0.918 widened, exploratory), which stays a stated limit under the new skew owner; the median-bias term of the studentized statistic (9.3) |
| studies | study 1 `small-sample-wald` registers as run (`reporting`, red rows with owners). Study 2 `asymmetric-wald`: 12 gated cells at R = 4,000 (nine on five new held-out laws, three on owner laws) under the 5.1 legs and a tail clause; family pass probability at perfect calibration 1.0000 (0.972 at R = 2,000); designed chance of no red row 0.978; witness powers 0.9997 and 1.0; about 4 CPU-hours, declared budget 12 (9.7, 9.8) |
| PRs | PR 1 (landed on its branch; study 1 declared and run). PR 2: means flip, both statuses with inheritance, band rule, audit of bounded means and withheld rows, docs, study 1 registration. PR 3: `curve_acceleration`, arm components on differences, MOVER, skew-widened t, inverted tests, study 2, audit, docs. Fix-3 closes at the PR 3 merge |
| for Eric | 8.11 difference withholding ships in PR 2 (recommended yes); 8.12 decline the binary-coefficient falsifier's capped t (recommended); 8.13 accept the skew-widened interval's width cost on symmetric laws, about 3% to 6% (recommended) |

## 0. Sources read

All source claims come from `rows/Fix-3/sources.md`, `rows/Fix-2/sources.md` or (rev 5)
`rows/Fix-3/sources-2.md` at the locators given. **[derivation]** marks this plan's own reasoning.

| source (version read) | locator | what it gives this plan |
| --- | --- | --- |
| Bell and McCaffrey 2002, *Survey Methodology* 28(2) | Fix-3 §4; §5-6; Discussion | Satterthwaite df for a variance that is a weighted sum of chi-squares; a df from residual-based `V` "extremely conservative"; the approximation "may overcompensate", and the problem "does not seem noteworthy until the Satterthwaite degrees of freedom drop below 5" |
| Imbens and Kolesar 2016 (NBER WP 18478; March 2016 draft) | Fix-3 §1, §2 (eq. 2.6), §2.6, §3.3; Fix-2 §8 | HC2 with a BM df; the feasible Welch df "often leads to substantially conservative confidence intervals"; normal interval 0.77 at `N = 30, N_1 = 3` |
| Pustejovsky and Tipton 2018 (arXiv v2) | Fix-3 §3.1 display (11), §6 | Type I error at or below nominal "so long as the degrees of freedom are larger than 4 or 5" |
| Fay and Graubard 2001 (author copy) | Fix-3 §2.2-2.3, §3.1-3.2; **Fix-2 §7, App. A and B** | App. A: the moment df by matching a Gamma to the first two moments of the sandwich quadratic form, under condition (3) that numerator and denominator are approximately independent. App. B: with realised terms, `d_hat = R / (1 + (R-1)/(K-1)^2)`, `R` the Kish count of the squared centred terms; size 0.034 against 0.055 for the smoothed df at `K = 20` (conservative) |
| Kauermann and Carroll (SFB 386 Paper 189, 2000; JASA version not read) | **Fix-2 §4**, Theorem 2 display (8), §4.2 display (9), pp. 11-13 | coverage of `theta_hat +- z sigma_hat / sqrt(n)` is `1 - alpha - phi(z) var(sigma_hat^2)(z^3 + z)/(8 sigma^4) + O(n^-3/2)`, assuming `sigma_hat^2` independent of `theta_hat - theta`; t quantiles do not correct the deficit in general; "slight overcoverage" on logistic and Poisson data |
| Hall 1986, 1988 (*Ann. Statist.*), via `band-finite-sample-sources.md` §3, §3a as cited in Fix-2 §3 | one-sided coverage error of the studentized mean carries `-(3/2) gamma^2` | skewness enters the coverage error of a studentized mean; Kauermann-Carroll's display omits it |
| Rothe 2017 (IZA DP 8758) | Fix-3 §3 Props 1-2, §4.1.2-4.1.3, §6.1 | coverage error of the normal interval driven by the thinnest cell's count |
| Brown, Cai and DasGupta 2001 | Fix-3 §10 | Wald coverage worst near 0 or 1; the Wilson interval inverts a score test whose null variance is a function of `p` alone, the mean-variance coupling the scale rule addresses. A TMLE curve has no such variance function, so the Wilson interval has no direct analogue **[reader's derivation]** |
| MacKinnon and White 1985; Long and Ervin (1999 draft) | Fix-3 §2-5; Fix-2 §5 | HC corrections repair least-squares leverage; no source read gives a leverage factor for a TMLE curve. The forest smoke (5.2) shows an SE ratio below 1 with and without cross-fitting, so this plan does not claim there is nothing to repair; SE ratios are outside its scope |
| Tran et al. 2023; Coyle 2017 ch. 1; van der Laan 2017 | Fix-3 §3-6, §1.1-1.5; Fix-2 §6 | the targeted bootstrap: evidence at n = 500 with correct parametric nuisances only; no df rule |
| Benkeser et al. 2017 | Fix-3 §4-5 | DR-TMLE's reduced-dimension correction is a bias correction |
| Chernozhukov, Chetverikov and Kato 2013, 2017; Pallmann, Ritz and Hothorn 2018 | Fix-3 §11; Fix-2 §2 | band theory, Fix-2's |
| DiCiccio and Efron 1996, *Statistical Science* 11(3) (rev 5) | sources-2 §5: (2.3), (2.5), (2.10), §6 (6.5)-(6.7), §5, §8 | BCa endpoints and their motivation; `z_0` and `a` are `O(1/sqrt(n))` with estimates erring by `O(1/n)`; second-order accuracy `Prob{theta < theta_BCa[alpha]} = alpha + O(1/n)` against `alpha + O(1/sqrt(n))` for the standard interval; the nonparametric acceleration `a_hat = (1/6) sum U_i^3 / (sum U_i^2)^{3/2}` from the empirical influence values; bootstrap-t "can be numerically unstable, resulting in very long confidence intervals" |
| Hall 1988, *Ann. Statist.*, eq. (4.14), via sources-2 Verdict item 2 (rev 5) | as cited | a one-sided coverage error is `O(n^-1/2)` unless the critical point is second-order correct; the two-sided equal-tailed error is `O(n^-1)` either way. **[derivation, sources-2]** a symmetric repair cannot move mass between tails |
| Coyle 2017 ch. 1, Figure 1.6 re-read (rev 5) | sources-2 §6 | joint targeted bootstrap on a TMLE, binary `Y`: two-sided at `n = 100` bootstrap-t 0.97, BCa 0.94, percentile 0.92, Wald 0.93 |
| Agresti and Caffo 2000 (rev 5) | sources-2 §7 | the add-two interval and the Newcombe hybrid-score interval for independent binomial differences, with their coverage tables |
| Tang 2021, arXiv:2110.12636 v1, §2.1 display (1) (rev 5) | sources-2 §8 | the MOVER interval `[d - sqrt((t1 - l1)^2 + (u0 - t0)^2), d + sqrt((u1 - t1)^2 + (t0 - l0)^2)]` for **independent** groups from one-sample intervals `(l_j, u_j)`, restated from Howe 1974 |
| Chen 1995 as documented in `EnvStats::chenTTest` (documentation only, rev 5) | sources-2 §9 | the modified t `t + a(1 + 2t^2) + ...` with `a = sqrt(b1)/(6n)` as documented; one-sided only, "not applicable to testing the two-sided alternative". Cited only for the form of the polynomial, never for a coverage claim |

Kauermann and Carroll's "slight overcoverage" on logistic data is the closest source reading to
finding A4. It is reported for their sandwich with their adjusted quantile, not for a TMLE curve,
so this plan cites it only as consistent with, not as the basis of, the binary-outcome rule.

Not read, and nothing here rests on them: the JASA version of Kauermann-Carroll, Hall 1988
*JRSS B* and Hall 1992 (paper and book), Johnson 1978, the original Chen 1995, Zou and Donner 2008
(the correlated MOVER), Newcombe 1998, Howe 1974, Zhou and Gao 2000, Zhou and Dinh 2005, Boos and
Hughes-Oliver 2000, Carone et al. and Diaz et al. on higher-order TMLE intervals, Pipper et al.
2012, Lipsitz-Ibrahim 1999, Kish 1965, the published versions of Rothe, Imbens-Kolesar,
Pustejovsky-Tipton and Long-Ervin. Section 9 marks every step that a read source does not give as
**[derivation]**; in particular the correlated MOVER and the Edgeworth inversion are derivations.

## 1. Scope

### 1.1 What ships

**Rev 5.** Items 1, 2, 5, 6 and 8 landed in PR 1 as written, and item 3 landed with
`effective_df`, which `ci` does not read. Item 4 ships in PR 2 for **bounded means only**: an
unclustered estimate with `bounds` and scale `"level"`. A bounded difference keeps today's identity
normal interval until PR 3 (9.2). No estimate reads `effective_df` in PR 2, so no t ships there;
PR 3 reads it for continuous-outcome targets (9.3). Item 7's `df` column and t note move to PR 3;
PR 2 prints the `interval_scale` field and the range-logit footnote only. Item 9: study 1 registers
as run in PR 2, and PR 2's audit is 5.6 as rev 5 reduces it.

1. **Shared helper** `kish_count(curve, *, rows=None, centered=True) -> float` in
   `src/cleverly/inference/influence.py`: `(sum u^2)^2 / sum u^4` over the rows given (default
   all), centred when asked, `inf` for a zero curve, no floor. It moves the study helper
   `tests/studies/evidence/simultaneous.py:333-339`. The signature is Fix-2's (rev 2 D6), and
   whichever row lands first adds it.
2. **The df** `satterthwaite_df(curve, *, rows=None, centered=True) -> float` beside it:
   `2K / (1 - K/m)` over the carrying rows (2.5). The model check's private
   `_satterthwaite_df` (`src/cleverly/longitudinal/structural.py:1151-1189`, `count == 1`) calls
   it, a result-neutral refactor pinned at a relative tolerance of 1e-12.
3. **The estimate's family and df.** `ParameterEstimate` gains a field
   `outcome_family: Literal["binomial", "gaussian"] | None = None`, also a keyword of
   `make_estimate` (`src/cleverly/inference/influence.py:1349`). Builders that know the fit's
   resolved family (`src/cleverly/data/validate.py:474-495`) pass it; the list, with the decision
   for every estimate builder in the package, is in 3.1. A contrast or ratio keeps the family when
   all its inputs share it and takes `None` otherwise. It also gains an `init=False,
   compare=False, repr=False` field `small_sample_df` set in a new `__post_init__` from its own
   curve (`replace` recomputes it), and a property `effective_df`: `reference_df` on a clustered
   estimate; `max(small_sample_df, 5.0)` when `outcome_family == "gaussian"`; `None` (normal)
   otherwise, for a binomial family and for a missing one alike. **The t is opt-in (finding
   A-2):** an estimate whose builder does not say the outcome is continuous keeps today's normal
   reference, so a builder missed in PR 2 cannot silently widen an interval. `__post_init__` sets
   no status.
4. **The range-logit interval (PR 2).** `_wald_interval` and `_plugin_wald_test`
   (`src/cleverly/inference/influence.py:814-889`): an unclustered estimate with `bounds`, no
   `transform` and scale level or difference builds its interval and test through
   `Transform.range_logit(*bounds)` with the normal reference. Every other unclustered estimate
   reads `effective_df`. The out-of-range check (1.2) runs first, so the map is never evaluated
   at or beyond a bound. A null on or outside the open range has p-value 0 and an infinite
   statistic (T9).
5. **The constant cell (PR 1 detector, PR 2 status).** `constant_outcome_cells(outcome,
   treatment, rows, *, weights=None, observed=None) -> frozenset` returns the arms whose observed
   outcomes over `rows`, among rows of positive weight, take one value.
6. **Fractional df.** `reference_quantile`, `one_sided_quantile`, `wald_ci`, `wald_statistic`,
   `two_sided_pvalue` (`src/cleverly/inference/delta.py:214-380`) take `df: float | None`, with
   `math.inf` as normal and `df < 1` refused as today.
7. **Reporting.** `to_dict()` and frames gain `df` (`inf` for normal) and `interval_scale`
   (`"identity"`, `"log"`, `"range_logit"` or the transform's name). `summary()` prints a `df`
   column when any estimate's effective df is below 250, where the widening exceeds 0.48%
   (`t_250/z - 1 = 0.0048`), and one footnote line when any interval is on the range-logit
   scale. `reference_text` (`src/cleverly/inference/_summaries.py:65-78`) prints
   `t, 17.5 df (Satterthwaite)`, `t, 5 df (Satterthwaite, floor)` or `t, 18 df (clusters)`.
8. **Study rows.** `replicate_row` (`tests/studies/evidence/properties.py:493-531`) and the
   primary rows record `df`, `curve_kurtosis`, `carrying_rows`, `interval_scale`,
   `outcome_family` and the withheld trigger (`constant_cell`, `out_of_range` or empty), so that
   every control and falsifier is recomputed from rows.
9. **The registered study** `small-sample-wald` (section 5) and the PR 2 audit (5.6).

### 1.2 What is withheld, with text

**Rev 5.** Both statuses ship in PR 2 as written. They are set on bounded means; a difference or
other contrast takes them only by inheritance from the means it reads, although in PR 2 its own
interval stays identity normal (decided on merit below, 8.11). A difference on `-1` or `1` has both
arms on their bounds, so it inherits the status and needs no trigger of its own.

Both statuses join `STATUS_RECORDS` and `PARAMETER_STATUSES`
(`src/cleverly/_inference_status.py:712-715`), modelled on `"constant_node_plugin"` (`:578-616`),
code `RefusalReason.INFERENCE_GAP`, `interval="withheld"`, `reopened_by="F41"` (8.1),
`alternative`: `NO_ALTERNATIVE`.

**Constant arm cell, `"constant_arm_cell_plugin"`.** Set only when a treatment arm the estimate
reads holds a single observed outcome value in its stratum.

- `reason`: "An estimate reports no confidence interval, no p-value and no standard error when a
  treatment arm it reads holds a single observed outcome value within its stratum, for example
  no events. The arm's term of the influence curve is then close to zero although the true
  outcome variance there can be positive, so the plug-in standard error leaves that arm's
  variance out, and no degrees-of-freedom rule can detect it. On the registered boundary law
  such intervals covered in none of 218 samples. A contrast or ratio that reads such an estimate
  takes this status too, and a fit with such an estimate reports no simultaneous band. The
  plug-in standard error remains as a diagnostic under plugin_std_error. F41 in docs/roadmap.md
  holds the route that reopens it."
- `plain_reason`: "One treatment group in this estimate's subgroup shows a single outcome value
  (for example, no events), so the data say nothing about that group's spread and no standard
  error or interval can be estimated. More data in that group, or a coarser question, is
  needed."
- `assessment_note`: "the reported spread is a constant-cell diagnostic: an arm the estimate
  reads shows one outcome value, so the spread leaves that arm's variance out".
- `bootstrap_note`: "a diagnostic; a resample has the same constant cell, so the bootstrap
  spread leaves the same variance out". `diagnostic_noun`: "constant-cell plug-in diagnostic".

**Out of range, `"out_of_range_plugin"`.** Set when an estimate with `bounds = (low, high)` has
`not (low < psi < high)` in float arithmetic, which includes a value that rounds onto a bound
(`1 - 1e-17 == 1.0`). The range-logit map returns `(nan, nan)` there silently (`oor.py` in
the review), so the check runs before any interval is formed.

- `reason`: "An estimate of a mean or a difference of a yes/no outcome reports no confidence
  interval, no p-value and no standard error when its value lies on or outside the range the
  parameter can take. The interval is formed on a scale that maps that range onto the real line,
  and the scale is undefined at or beyond its ends. A contrast or ratio that reads such an
  estimate takes this status too. The plug-in standard error remains as a diagnostic under
  plugin_std_error. F41 in docs/roadmap.md holds the route that reopens it."
- `plain_reason`: "This estimate sits at the edge of the possible range (for example exactly 0%
  or 100%), where cleverly cannot form an interval that stays inside the range."
- `assessment_note`: "the reported spread is an out-of-range diagnostic: the estimate lies on or
  outside the parameter's range". `bootstrap_note`: "a diagnostic; the bootstrap does not repair
  an estimate on the edge of its range". `diagnostic_noun`: "out-of-range plug-in diagnostic".

**[derivation]** A TMLE mean of a binary outcome lies strictly inside `(0, 1)` unless its fitted
values saturate, so the out-of-range trigger is expected mainly with a constant cell, where the
constant cell wins (below). Its own cases are saturation in float arithmetic and estimators not
bounded by construction. Just inside a bound, an SE larger than the distance to the bound gives
the full range as the interval, whose endpoints equal the bounds; that interval covers and is
shown (T24).

**Where each is set.** Builders, not the curve. Each point-treatment builder with a discrete
treatment calls `constant_outcome_cells` on the rows an estimate reads; the TMLE sites are
`_estimates_for` and `_stratum_estimates` (`src/cleverly/estimators/tmle.py:5912`, `:6048`), and
the DR-TMLE, composite, multi-arm and MSM builders are located in PR 2 under T18a's per-family
cases. The out-of-range check is made where `bounds` is attached. `stamp_inference` keeps a built
status (`src/cleverly/inference/influence.py:559-565`). A contrast or ratio built from estimates
(`src/cleverly/inference/results.py:198-270`, `:315-360`, `:795-897`) takes the status of any
input that has one. Repeated cross-fitting and fold-level estimates (`tmle.py:6493-6503`) read
the whole-sample rows.

**Precedence.** If both triggers fire, the constant cell wins, because it is the cause. A
builder sets either status over `"influence_curve"` and over any status that shows its interval
(`"estimated_weight_plugin"`, `"low_dose_support_plugin"`, `"working_model_projection"`,
`src/cleverly/_inference_status.py:395, 571, 680`). It never overrides a status that already
withholds. Nothing recomputes the status, so `replace` keeps it (T7b), and the df never changes
a status (T7c).

**What the accessors return.** Under either status, `std_error`, `ci`, `pvalue` and
`wald_test()` raise `CapabilityError` with the reason. `plugin_std_error` returns the plug-in
number. `plugin_interval` returns `(nan, nan)` and `_plugin_pvalue()` returns `nan`
(`tests/studies/evidence/schema.py:80-98`), so every study row records `covered = False` and
`rejected = 0` (`tests/studies/evidence/properties.py:518-531`): what the user receives is no
interval and no test (finding A5). A constant-cell fit's plug-in SE is near 1e-4 (median 8.0e-5
at n = 500, review `witness.py`), so without the `nan` its p-value would count as a rejection in
every power cell.

**Evidence for inheritance (finding A2).** At a constant arm cell, the contrast's own range-logit
interval covers 173 of 218 fits at n = 500 (0.79), 14 of 32 at n = 1,000 (0.44) and 38 of 47 on
the rare diagnosis law (0.81) **(exploratory, `inherit_contrasts.out`)**, all below nominal.
Withholding the contrast is therefore defensible, and the plan counts its cost: withheld-as-miss
contrast coverage drops to 0.857 at n = 500 and 0.937 at n = 1,000 (2.8).

**Rev 5: inheritance while the difference stays identity normal.** PR 2 keeps the difference's
identity interval, so the question is whether that interval is sound at a constant arm cell. On the
run's replicates it is not: it covers 164 of 191 at n = 500 (0.859), 14 of 17 at n = 1,000 (0.824)
and 31 of 37 on the rare law (0.838), against 0.946 to 0.964 on the other fits of the same cells
(`withheld_diffs.out`, from `550f4ae`'s `property-replicates.parquet`). The cause is the one the
status names: the constant arm's term of the curve is about zero, so the SE leaves that arm's
variance out, and no interval built on that SE (identity, MOVER or any other) can repair it.
Shipping the inheritance in PR 2 keeps one rule for means, contrasts and the band refusal, and PR 3
then changes no status. Its cost is stated on the evidence page: withheld-as-miss difference
coverage at n = 500 on the boundary law falls from about 0.953 to 0.872 (191 of 2,000 fits
withheld), with shown-only coverage 0.9635.

**The band.** A fit whose band family holds a constant-cell estimate builds no band and records
Fix-2's band status `"constant_arm_cell"`, with Fix-2's text (Fix-2 rev 2, 1.2). This replaces,
for that status only, the rule that a withheld estimate leaves the band
(`src/cleverly/estimators/tmle.py:2323-2329`). An out-of-range member keeps today's rule: the
logit band refuses (`_refuse_out_of_range`, `src/cleverly/inference/multiplier.py:789-806`) and
the fit's default band skips itself (`tmle.py:2336`). An identity band is still built, and it
studentizes that member by its `plugin_std_error`, as Fix-2 D7 does for a withheld member that
stays in the band. Fix-2's PR or this row's PR 2, whichever lands second, carries the band change
with Fix-2's test 11.

**Not withheld.** No estimate is withheld on its df. Below 5 the t reference reads 5 df (2.5).
Clustered estimates keep today's interval. In-sample flexible learners are neither refused nor
repaired. The design smoke of the forest pair (5.2) found the SE ratio short of 1 with and
without cross-fitting (0.940 and 0.915, 400 fits each, exploratory), so cross-fitting alone is not
shown to restore the SE there; neither the df nor the scale changes an SE ratio.

### 1.3 Out of scope

Rev 5 adds: simultaneous bands for skewed targets (Fix-2, 7); a median-bias (`z_0`) correction of
the studentized statistic (9.3); the targeted bootstrap as a default (9.4). Unchanged from rev 2: SE-ratio legs; bands and their studentization (Fix-2), clustered intervals
(Fix-4), linear-remainder bias and the pooled one-correct bias (Fix-6); joint tests over several
coefficients (3.3); the targeted bootstrap as a default; intervals for a constant cell (F41).

## 2. Theory

### 2.1 Estimands and identification

Unchanged. Fix-3 changes no estimand, identification condition, estimator, influence curve or
variance. It changes the reference distribution, and for bounded targets the scale on which the
Wald interval is formed.

### 2.2 Influence curves

Unchanged. A stratum parameter's curve is `I(V = s) D_s(O) / p_s` embedded with `n_s / n`
(`tests/studies/stratified_law.py:16-26`, `src/cleverly/estimators/_strata.py:737-748`). `K` and
`kappa` are scale-invariant, so the df is the same on every scale.

### 2.3 Remainders and the linear-remainder check

Unchanged from rev 2. The correction has no remainder. Law L of
`drtmle-one-inconsistent-nuisance` supplies the DR-TMLE family's non-H1 cell (5.2); it is not a
masking test of the correction. **[derivation]** At large `n` the range-logit and identity
intervals agree to first order, and the capped t widens by `O(1/nu)`; neither can hide an
`O_P(1)` bias of the studentized statistic.

### 2.4 Two mechanisms, and which targets each reaches

**[derivation]** A Wald interval of an influence-curve estimator can fail in finite samples for
two reasons with different remedies.

1. **Dependence of the SE on the error (coupling).** Kauermann and Carroll's display (8) and
   Fay and Graubard's App. A condition (3) assume `sigma_hat^2` independent of
   `theta_hat - theta`. For a binary outcome that fails: given the design, the plug-in variance
   and the estimate are functions of the same Bernoulli draws. For an arm mean the IC terms are
   `A/g (Y - Q) + Q - psi`, and near a bound a sample with too few rare outcomes has an estimate
   pushed toward the bound and an SE pushed toward 0. On the identity scale the SE then shrinks
   as the error grows, and the normal interval under-covers. On the logit scale the SE is
   `se / (p(1-p))`, which grows as `p_hat` nears the bound, so the dependence changes sign: large
   errors come with large SEs, and the normal interval is already widened where it needs to be.
   `parameter_bounds` keys the logit band on the same coupling
   (`src/cleverly/inference/influence.py:165-168`).
2. **Noise of the variance estimate.** When the SE is approximately independent of the error,
   the coverage deficit is linear in `var(sigma_hat^2)/sigma^4` (Kauermann-Carroll Theorem 2), and
   a t reference with matched df repairs it (Fay-Graubard App. A). For IC terms
   `var(sigma_hat^2)/sigma^4 = (kappa - 1)/m = 2/nu`.

**What the diagnosis fits show (exploratory, `noise_vs_df.out`).** Per estimand over replicates:
the noise ratio (the empirical relative variance of `se^2` over the mean of `2/nu`, which is 1
when the moment df measures the variance noise), two dependence measures (`corr(se^2, err^2)`,
the quantity the sources' independence condition concerns, and the signed `corr(se, err)`), and
the coverage of the normal interval and of the capped t on the identity or coefficient scale.

| law, target | outcome, estimator | median df | noise ratio | corr(se^2, err^2) | corr(se, err) | normal | capped t |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| boundary `ey[1][V=2]` | binary, TMLE | 18 | 0.88 | 0.10 | -0.92 | 0.925 | 0.948 |
| boundary `ey[0][V=2]` | binary, TMLE | 110 | 1.09 | -0.02 | -0.89 | 0.945 | 0.948 |
| rare `ey[1][V=2]`, `ey[0][V=2]` | binary, TMLE | 8, 18 | 0.93, 0.89 | 0.30, 0.11 | 0.93, 0.91 | 0.891, 0.918 | 0.929, 0.941 |
| boundary `ate[V=2]`, rare `ate[V=2]` | binary, TMLE | 76, 25 | 1.08, 0.98 | 0.06, 0.13 | -0.26, -0.25 | 0.952, 0.954 | 0.955, 0.964 |
| logit MSM `msm[a]`, `msm[W]`, `msm[(intercept)]` `[V=2]` | binary, TMLE MSM | 29, 46, 78 | 1.60, 0.75, 1.05 | 0.67, 0.17, 0.33 | 0.79, 0.27, 0.69 | 0.953, 0.951, 0.949 | 0.970, 0.957, 0.953 |
| stratified DR-TMLE `ey[1]`, `ate` `[V=2]` | binary, DR-TMLE | 41, 73 | 21.7, 18.8 | 0.07, 0.07 | 0.01, 0.10 | 0.905, 0.930 | 0.917, 0.936 |
| identity MSM `msm[a]`, `msm[W]` `[V=2]` | continuous (Beta), TMLE MSM | 175, 66 | 1.06, 1.16 | 0.02, 0.07 | 0.02, 0.26 | 0.943, 0.949 | 0.944, 0.954 |
| student t3 `ey[1]`, `ate` `[V=2]` | continuous, TMLE | 20, 34 | 48, 39 | 0.88, 0.76 | 0.24, 0.21 | 0.943, 0.937 | 0.954, 0.948 |
| lognormal 0.6 `ey[1]`, `ate` `[V=2]` | continuous, TMLE | 26, 37 | 2.8, 2.6 | 0.21, 0.17 | 0.54, 0.39 | 0.934, 0.944 | 0.944, 0.948 |
| lognormal 1.2 `ey[1]`, `ate` `[V=2]` | continuous, TMLE | 10, 14 | 15.9, 19.4 | 0.78, 0.78 | 0.82, 0.35 | 0.863, 0.936 | 0.888, 0.954 |

Readings (finding A-1). Neither dependence measure separates the outcome families: the signed
correlation overlaps (0.27 to 0.79 on the logit coefficients, 0.39 to 0.82 on the lognormal laws),
and `corr(se^2, err^2)` is largest on the t3 law, where the t helps most. Rev 3's claim that the
correlation separates them is withdrawn. Two things do separate the laws measured:

- **The coverage readings.** On every binary point-TMLE target the t either over-covers a
  calibrated normal interval (logit coefficients, 0.953 to 0.970; rare `ate`, 0.954 to 0.964) or
  is beaten by the range-logit scale with the normal reference (arm means, 0.955 to 0.957 against
  0.929 to 0.948; 2.8). On every continuous target the t raises coverage toward 0.95 or leaves it
  there (0.007 to 0.025).
- **The noise ratio.** It is about 1 on binary point-TMLE laws (0.75 to 1.6) and 2.6 to 48 on the
  continuous point-TMLE laws (the continuous identity MSM reads about 1.1, and the t still helps
  there by the coverage reading above). Where it is about 1, the moment df measures the variance noise, and the normal
  interval nonetheless reaches 0.95 on the targets whose scale is right, so that noise is not what
  limits coverage there. Where it is large, the noise is heavier than any df from the curve says,
  and the t is the only widening the rule has.

The signed correlation still describes the arm means near a bound (-0.92 and +0.93): the
mechanism-1 coupling that the range-logit scale is chosen for. It is not used for anything else.

**Binary stratified DR-TMLE (finding A-1).** This binary target has a large noise ratio (21.7,
18.8) and almost no correlation, which is the mechanism-2 pattern, and on the identity scale the
t moves it from 0.905 to 0.917. The rule gives it the binary treatment: its targets are bounded, so
they take the range-logit scale with the normal reference (0.929 and 0.929). On that scale the t
adds nothing (0.927 and 0.930, `scale_compare.out`). The remaining shortfall is the SE ratio
(0.937) and the pooled bias (0.11 SD), which neither a reference nor a scale moves. It is a stated
exception, owned by `X8-drtmle-small-stratum` (5.5) and reported in the study.

**The rule this supports.** Binary-outcome targets take the normal reference: a bounded mean or
difference on the range-logit scale, a working-model coefficient or a ratio on its own scale (no
change from today). A target whose builder marks the outcome continuous takes the capped t. Any
other target, including one whose family is unknown, keeps today's normal reference (1.1 item 3,
finding A-2). The rule rests on the coverage readings and the noise ratio of exploratory diagnosis
fits; no source read derives it for a TMLE curve. The held-out falsifiers test the rule, not the
mechanism (5.2.2, 5.3).

**Differences (finding A3), refuted by the run.** Rev 5: the paragraph below was rev 4's reasoning.
The held-out H1 law showed a third pattern: a difference far from ±1 whose variance is carried
mostly by one arm near its bound inherits that arm's mechanism-1 coupling, and the `atanh` map does
nothing about it (Rev 5 table). Section 9.2 replaces the rule for differences.

A binary difference is not an instance of mechanism 1: near 0 the
`atanh` map is close to the identity, and its SE is not pushed toward 0 by a sparse arm. The normal reference for bounded differences is an evidence-based choice: range-logit
normal reads 0.952 and 0.953 on the two diagnosis laws at n = 2,000, against 0.956 and 0.964 with
the t (2.8). Kauermann and Carroll's display predicts a normal-interval deficit of about 0.006 at
`nu = 25` under independence, which the rare law's 0.954 does not show. The alternative, the
capped t on the `atanh` scale, is measured on the same held-out fits and the composition
falsifier decides between them (5.3).

### 2.5 The df rule (continuous-outcome targets)

**Rev 5.** The run refuted this df as the whole rule for skewed continuous targets: the misses stay
on one side, which no symmetric reference moves (sources-2, Verdict 2). It remains the reference of
PR 3's skew-widened interval (9.3), whose symmetric part it is, and its own evidence on the
symmetric t3 law stands (0.954). Nothing in PR 2 reads it.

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

**Where the t applies (findings A4, A-1).** Only to targets whose builder marks the outcome
continuous. On the logit MSM coefficient the moment df measures the noise (noise ratio 1.6, 0.75,
1.05; the shipped carrying-rows df reproduces 0.970, review `lmsm_refit.py`), yet the normal
interval is already calibrated, so the t's widening is not needed there. Restricting the t is
preferred to keeping it with a measured over-coverage limit. The over-coverage is systematic (three
coefficients, 0.953 to 0.970), it is the same size as the over-coverage for which Kish is rejected
below, and the restriction leaves every binary-outcome coefficient on today's interval. The
two-sided df falsifier (5.3) can reject the rule in either direction.

**Why moment, not Kish.** `K` is the realised-term df of Fay and Graubard App. B, conservative in
their simulations (size 0.034 against 0.055), and the "feasible" df Bell-McCaffrey and
Imbens-Kolesar found conservative. Exploratory: Kish over-covers on the symmetric heavy-tailed law
(0.9675 against 0.9535). The `kish_control` reads it on the held-out continuous law (5.3).

**The cap at 5, not a withholding floor.** As rev 2: no source read calibrates a t reference below
about 5 df (Bell-McCaffrey Discussion; Pustejovsky-Tipton §3.1), and the fits a floor of 5 would
withhold covered 0.968 to 1.000 under the normal interval on the continuous diagnosis laws
(`fresh_an.out`). The pointwise df `max(nu, 5)` is at least the band's `max(K, 5)`, since
`nu >= 2K`, so Fix-2's containment argument holds.

**Predicting the df of a law (used for the held-out laws).** The population moment df
`nu_pop = 2 m / (kappa - 1)`, with `kappa` the kurtosis of the true influence curve over the
carrying rows and `m = n P(V = s)`, reproduces the median fitted df on every binary diagnosis
law: ratios 0.97 to 1.04 at `nu >= 17`, 1.10 to 1.28 below (`heldout_design.out`, part 1). On
continuous laws the sample kurtosis is biased downward and the median fitted df exceeds `nu_pop`
(ratio 4.5 for lognormal 0.6, 66 to 87 for lognormal 1.2, and `nu_pop = 0` for t3 against a median
of 20). For a continuous held-out law the plan therefore states `nu_pop` as a lower end.

**Rows that carry the curve; centring; cross-fitting, repeats, contrasts.** Unchanged from rev 2:
`m` counts rows with a non-zero term (T5, non-zero witness 10 against 6.7); the df centres `u`
within the carrying rows, which differs from the stratum variance's uncentred sum by `O(1/m)`; the
rule reads the stored curve, including the fold-evaluated curve; a contrast or ratio reads its own
delta-method curve; `working_model_means` (`src/cleverly/msm.py:1700-1717`) and
`EffectCurve.predict` (`src/cleverly/effect_curves.py:573-584`) compute a per-level df from
`phi' IC` when the outcome is continuous.

### 2.6 The scale rule (bounded targets)

**Rev 5.** PR 2 applies this rule to bounded **means** only (`bounds == (0, 1)`, scale
`"level"`). A difference keeps the identity normal interval in PR 2 and takes 9.2's MOVER interval
in PR 3, which reads its arms' intervals from this rule.

An unclustered estimate with `bounds = (a, b)` (a mean `(0, 1)` or a difference `(-1, 1)` of a
binomial outcome) and no user `transform`, inside its range, forms its interval as

```text
f = range_logit_(a,b),   [f^-1(f(psi) - z se f'(psi)),  f^-1(f(psi) + z se f'(psi))],
```

the logit interval for a mean and the `atanh` interval for a difference, the map of the default
band (`src/cleverly/inference/multiplier.py:291`). The reference is normal: for a mean by
mechanism 1, for a difference by the evidence of 2.4 (finding A3). The interval lies inside
`(a, b)`. The test of a null `h` maps `h` through `f`; a null on or outside the open range has
p-value 0. An estimate on or outside its range is withheld (1.2). A continuous outcome has no
`bounds`, even with declared outcome bounds (`influence.py:165-168`).

### 2.7 What is claimed

**Rev 5.** For PR 2: bounded means as below; every other target unchanged. PR 3's claims are in 9.3
and 9.10. The sentence on continuous-outcome targets below becomes true at PR 3, where the
skew-widened interval contains the normal one on every sample.

As `n -> infinity` with a fixed law, every rule converges to the normal Wald interval, so validity
is unchanged. For continuous-outcome targets the corrected interval is never narrower than the
normal one on the same sample. Binary-outcome targets other than bounded means and differences are
unchanged. For bounded targets the range-logit interval is shifted away from the nearer bound and
is not nested with the identity one. Calibration is claimed only where the registered study
measures it, conditional on an interval being shown where withholding occurs; a failure the study
measures is a stated limit.

### 2.8 Evidence (exploratory)

**Owner laws and the boundary ladder, rev 1's fits re-read** (`scale_compare.out`,
`inherit_contrasts.out`). Constant cells count as misses, and a contrast inherits its arms'
constant cells. "rev 3" is the rule of the Decision summary.

| law, estimand (owner) | n | median df | identity normal | range-logit normal | logit + t | **rev 3** | rev 3 shown-only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| boundary `ey[1][V=2]` (`strata-boundary-mean`) | 2,000 | 17.9 | 0.9247 | 0.9547 | 0.9610 | **0.9547** | 0.955 |
| boundary `ey[1][V=2]` | 1,000 | 9.2 | 0.8890 | 0.9410 | 0.7905 | **0.9410** | 0.956 |
| boundary `ey[1][V=2]` | 500 | 5.7 | 0.8340 | 0.8475 | 0.3865 | **0.8475** | 0.951 |
| boundary `ate[V=2]`, inherited | 2,000 | 76 | 0.9517 | 0.9520 | 0.9557 | **0.9520** | 0.9523 |
| boundary `ate[V=2]`, inherited | 1,000 | 41 | 0.9425 | 0.9440 | 0.9520 | **0.9370** | 0.9522 |
| boundary `ate[V=2]`, inherited | 500 | 23 | 0.9410 | 0.9435 | 0.9535 | **0.8570** | 0.9618 |
| stratified DR-TMLE `ey[1][V=2]` (`X8-drtmle-small-stratum`) | 2,000 | 41 | 0.905 | 0.929 | 0.927 | 0.929 | |
| composite `ey[high]` (`composite-high-arm`) | 2,000 | 187 | 0.9467 | 0.9483 | 0.9490 | 0.9483 | |
| multi-arm MAR `ate[low vs high]` (`F4-calibration-draws`) | 2,000 | 778 | 0.9450 | 0.9450 | 0.9458 | 0.9450 | |
| logit MSM `msm[a][V=2]` (`X8-logit-small-stratum`) | 2,000 | 29 | 0.9533 | n/a | n/a | **0.9533** (rev 2: 0.9700) | |
| identity MSM `msm[a][V=2]`, `msm[W][V=2]` (`X8-identity-small-stratum`) | 2,000 | 175, 66 | 0.943, 0.949 | n/a | n/a | 0.944, 0.954 | |

The rev 1 rule column is dropped; git keeps it. At n = 500 and 1,000 the rev 3 shortfall is the
constant cell, at rates equal to the exact probability (0.109 against 0.104; 0.016 against 0.011;
`empty_cell_prob.out`). The rates here use the exploratory proxy "estimate within 1e-3 of a
bound", which merges the two triggers of 1.2; since the proxy rate matches the exact constant-cell
probability within Monte Carlo error, the out-of-range share without a constant cell is at most
that gap on these laws. The study reports the two rates separately.

**Diagnosis laws, fresh seeds** (rev 2's "fresh" laws, relabelled: they chose rev 2's rule;
`sim_fresh.py`, `fresh_an.out`, `inherit_contrasts.out`).

| law, estimand | SE ratio | median df | identity normal | capped t | Kish `max(K,5)` | range-logit normal | logit + t | **rev 3** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rare `ey[1][V=2]` | 0.974 | 7.6 | 0.891 | 0.929 | 0.930 | 0.957 (0.973 shown) | 0.966 | **0.957** |
| rare `ey[0][V=2]` | 0.990 | 18.1 | 0.918 | 0.941 | 0.956 | 0.956 | 0.974 | **0.956** |
| rare `ate[V=2]`, inherited | 1.003 | 25.3 | 0.954 | 0.964 | 0.970 | 0.953 | 0.964 | **0.9407** (0.9556 shown) |
| student `ey[1][V=2]` | 0.901 | 20.1 | 0.943 | 0.954 | 0.968 | n/a | n/a | **0.954** |
| student `ate[V=2]` | 0.912 | 34.3 | 0.937 | 0.948 | 0.959 | n/a | n/a | **0.948** |
| lognormal06 `ey[1][V=2]` | 0.978 | 26.4 | 0.934 | 0.944 | 0.955 | n/a | n/a | **0.944** |
| lognormal `ey[1][V=2]` | 0.851 | 9.5 | 0.863 | 0.888 | 0.906 | n/a | n/a | **0.888** |

Readings. These laws are not evidence that the rule generalises; they chose it. The heaviest-skew
law is not calibrated by any candidate and is the stated limit. The held-out laws (5.2.2) carry
the out-of-sample test.

**Stratified DR-TMLE and committed owner rows**: as rev 2.

### 2.9 Fix-2 and the shared function

**Rev 5.** Unchanged for the band. The pointwise `max(2K/(1 - K/m), 5)` ships only in PR 3, as the
symmetric part of the skew-widened interval, so in PR 2 no continuous pointwise interval moves. The
containment argument below holds a fortiori at PR 3: the widened interval contains the capped-t
one. The band's own one-sided behaviour on skewed members is Fix-2's (7).

Settled with Fix-2 rev 2 (D6, D7): one function `kish_count`, no shared df value. The band reads
`max(K, 5)`; the pointwise rule reads `max(2K/(1 - K/m), 5)` on continuous-outcome targets and no
df on binary-outcome ones. No estimate is withheld on its df, so D7 case (a) never arises; its
constant-cell case applies as written. Rev 3 adds the out-of-range member's band rule (1.2), which
section 7 records with Fix-2. On a bounded target the pointwise interval and the default band share
the range-logit scale, so the band's slice contains the pointwise interval whenever the band's
critical value is at least 1.96.

## 3. Code

### 3.1 New and changed functions

**Rev 5: what each PR carries.** PR 1 landed the `influence.py` functions and fields, float `df`
in `delta.py`, the structural refactor and the row columns. **PR 2** carries: the range-logit path
in `_wald_interval`, `_plugin_wald_test` and `_null_inference_value` restricted to `bounds == (0,
1)` and scale `"level"`; the out-of-range guard; both statuses, their builders and the inheritance
in `results.py`; the band gate; the scale footnote and `interval_scale` in reports. **PR 3** carries
9.9's changes and these rows of the table, which rev 4 had put in PR 2: the `effective_df` reading
in `_wald_interval`; `sparse.py`'s text; the `df` column and t note in the summaries; the per-level
df in `msm.py` and `effect_curves.py`. The omitted-variable rows are dropped: sensitivity limits
keep today's identity normal reference in both PRs, and the sensitivity page states that at zero
strength they equal the identity-normal interval, not the reported CI. The `outcome_family`
stamping rows ship in PR 2, because the statuses' builders are the same sites and T25 then holds
before PR 3 reads the family.

| file | change |
| --- | --- |
| `src/cleverly/inference/influence.py` | `kish_count`, `satterthwaite_df`, `constant_outcome_cells` beside `minimum_reference_df` (`:648`), in `__all__` and `cleverly.inference`. `ParameterEstimate` (`:672-1192`): field `outcome_family`, field `small_sample_df` (init=False) and `__post_init__` computing it with `rows = curve != 0` (`None` when `n_clusters < n` or the variance is not positive and finite); properties `effective_df` and `interval_scale`. `_wald_interval` (`:814-834`), `_plugin_wald_test` (`:869-889`), `_null_inference_value` (`:836-867`): the out-of-range guard first, then the range-logit path for bounded unclustered estimates, `effective_df` otherwise (PR 2). Under either withheld status, `plugin_interval` returns `(nan, nan)` and `_plugin_pvalue()` returns `nan`. `to_dict()` (`:1088-1145`) and `WaldTest` (`:378-465`) carry `df` and the scale |
| `src/cleverly/inference/delta.py` | float `df` (`:214-380`) |
| `src/cleverly/_inference_status.py` | `"constant_arm_cell_plugin"` and `"out_of_range_plugin"` in `InferenceStatus` (`:59-73`), their `StatusRecord`s, `PARAMETER_STATUSES` (`:712-715`), constants beside `CONSTANT_NODE_STATUS` (`:705`) |
| `src/cleverly/estimators/tmle.py` | `_estimates_for` (`:5912`), `_stratum_estimates` (`:6048`): the constant-cell call, the out-of-range check and `outcome_family` at the bounds site (`:6033`), stamped only on built-in targets (that loop also builds custom targets, which stay `None`; T25 checks a custom target on a continuous outcome has no df). Band gate (`:2310-2337`): a constant-cell member refuses with Fix-2's band status; an out-of-range member keeps the existing skip, and the identity band reads its `plugin_std_error` (shared hunk with Fix-2) |
| `src/cleverly/longitudinal/estimator.py` | `:4136`, `:4161` (means and differences): `outcome_family` and the out-of-range check beside `bounds`. `:4305` (regimen MSM coefficients): `outcome_family` from the fit |
| DR-TMLE, composite, multi-arm MAR builders | the constant-cell call; `outcome_family` from the same bounds site they inherit (`tmle.py:6033`), located under T18a |
| `src/cleverly/estimators/_strata.py:737`, `src/cleverly/longitudinal/structural.py:1798`, `src/cleverly/effect_curves.py:1579` | stratum embedding, structural MSM coefficient, effect-curve level: `outcome_family` from the fit (T25) |
| `src/cleverly/estimators/iptw.py:1826`, `:1859`, `src/cleverly/estimators/atmle_result.py:888` | IPTW and A-TMLE estimates: `outcome_family` from `data.family` (T25) |
| `src/cleverly/estimators/dose_response.py:829`, `src/cleverly/targets/base.py:680`, `:716`, `src/cleverly/sensitivity/_tilt_targeting.py:558` | **left `None`, so normal as today**: a dose-response estimate has a continuous treatment, outside the measured scope; a custom target's functional need not be an outcome mean; a sensitivity tilt is a sensitivity quantity. Each is named in T25 so a later change is deliberate |
| `src/cleverly/inference/results.py` | contrast and ratio builders (`:198-270`, `:315-360`, `:795-897`): inherit either status; keep `outcome_family` when shared |
| `src/cleverly/longitudinal/structural.py` | `_satterthwaite_df` `count == 1` calls `satterthwaite_df` (PR 1) |
| `src/cleverly/inference/sparse.py` | module text and warning: a continuous-outcome interval uses the capped Satterthwaite t; the warning still flags skewness. Threshold `:66` unchanged |
| `src/cleverly/inference/_summaries.py`, `src/cleverly/_summary/_estimates.py` (`:158`, `:219-222`), `src/cleverly/estimators/_point_summary.py` (`:951`, `:1064`) | `reference_text`, the `df` column (below 250), the scale footnote, the t note reading `effective_df` |
| `src/cleverly/msm.py` (`:1700-1717`), `src/cleverly/effect_curves.py` (`:573-584`) | per-level capped df when unclustered and continuous |
| `src/cleverly/sensitivity/omitted_variable.py` | `:2689`, `:2709`: the df of a limit is `satterthwaite_df` of the combined curve the limit uses (estimate's curve plus the bias term's), capped at 5, on targets with `outcome_family == "gaussian"`; normal on every other target, where bounded targets keep the identity scale. `:2797`, `:3410`: the robustness values read the same reference (finding A8) |
| `tests/studies/evidence/simultaneous.py` | `kish_count` imported from the package |
| `tests/studies/evidence/properties.py` | the row columns of 1.1 item 8 |

### 3.2 What does not change

`std_error`, `variance`, `influence_curve`, every point estimate; `multiplier_critical_value`,
`T_REFERENCE_BAND_REFUSAL` (`src/cleverly/inference/multiplier.py:194-201`, `:691-692`) and
`has_t_reference` (`influence.py:615-629`), which reads only `reference_df`, so the band gate is
untouched by `small_sample_df`; `ClusterReference`, `stamp_inference`, `minimum_reference_df`
(still the cluster policy for derived estimates, `docs/architecture-invariants.md:244`), and
`support_for` (`src/cleverly/_support.py:1290`). Every binary-outcome target without `bounds`
keeps today's interval.

### 3.3 Every other place a critical value or reference is read

**Rev 5.** The omitted-variable row reads: unchanged in both PRs (3.1 note). The point-summary row
splits: PR 2 prints the scale footnote, PR 3 the df and skew note. The other rows apply to the PR
that first changes the interval they read.

| site | decision | test |
| --- | --- | --- |
| `src/cleverly/sensitivity/omitted_variable.py:2689`, `:2709`, `:2797`, `:3410` | as 3.1. On a bounded target the omitted-variable bounds stay on the identity scale with the normal reference, so at zero confounding strength they equal the identity-normal Wald interval, not the reported range-logit CI; the sensitivity page says so. A one-sided limit takes the t widening as a conservative adjustment, with no one-sided calibration claim under skew | T20 |
| `src/cleverly/effect_curves.py:178-202` joint heterogeneity test | stays chi-squared unclustered, Hotelling clustered. A set holding a withheld coefficient refuses with that status's reason | T21 |
| `src/cleverly/estimators/base.py:1588` `ProjectionCurve` | unchanged: `minimum_reference_df` is the cluster policy | T8 |
| `src/cleverly/estimators/_point_summary.py:951`, `:1064` | the summary's t note reads `effective_df` and the scale | T22 |
| `src/cleverly/longitudinal/estimator.py:4173` repeated draws | `reference_df` keeps its cluster meaning; the capped df is computed from the combined stored curve; a withheld status applies when its trigger occurs in at least one draw, as `"constant_node_plugin"` does | T23 |
| fold-level estimates (`src/cleverly/estimators/tmle.py:6493-6503`) | compute a df over their own carrying rows; no status from it; the constant cell reads whole-sample rows | T23 |
| `src/cleverly/fluctuation/_score.py:510`, `src/cleverly/targeting_curves.py:1138`, `src/cleverly/inference/sparse.py:238`, `src/cleverly/sensitivity/marginal.py:1181`, `src/cleverly/estimators/ctmle.py:5458`, `src/cleverly/validation/_readings.py:337`, `src/cleverly/bootstrap.py:448, 516`, `src/cleverly/inference/multiplier.py:310, 481` | unchanged, reasons as rev 1 3.3 | none |

## 4. Tests (fast tier)

**Rev 5: assignment.** Landed in PR 1: T1, T3, T5, T11, T13, T14, T16, T19. **PR 2:** T2b, T2c
(on a bounded mean), T6, T7, T7b, T7c, T8, T9 (level and ratio scales; a difference on the identity
scale), T10, T15, T17, T18a, T18b (a difference reading an out-of-range mean inherits), T21, T22
(scale footnote only), T23, T24, T25 (stamping; `effective_df` is not read by `ci`, asserted), and
**T2e**: a gaussian-family estimate with `nu = 8` and a bounded difference both show today's normal
identity interval in PR 2 (mutation: reading `effective_df` fails). **PR 3:** T2 and T4 rewritten
for the skew-widened interval with `a = 0`, T2d, T12, T22 (df and skew note) and T26 to T33 (9.9).
T20 is dropped with the omitted-variable rows.

New file `tests/unit/test_small_sample_reference.py` unless stated.

| # | witness | catches |
| --- | --- | --- |
| T1 | `kish_count` and `satterthwaite_df` on hand curves: `[1,-1,1,-1]` gives `inf`; `[3,-1,-1,-1]` written out; a 10,000-term normal draw gives `nu/m` within 0.05 of 1; one dominant term gives `nu` near `2m/(m-1)`; `satterthwaite_df == 2K/(1 - K/m)` | a wrong formula, centring, factor |
| T2 | **mutation: df set to infinity.** A gaussian-family fixture with `nu = 10.0`: `ci` half-width over `std_error` is `t_{0.975,10}`; patched `effective_df -> None` fails | the t dropped on continuous targets |
| T2b | **mutation: scale set to identity.** A bounded fixture (`psi = 0.93`, `se = 0.02`, bounds `(0,1)`): `ci` equals the range-logit interval written out and is asymmetric about `psi`; patched to identity fails | the scale rule dropped |
| T2c | **mutation: t stacked on the logit scale.** The same bounded fixture with a heavy curve (`nu = 8`): `ci` uses `z`; patched to `t_8` fails | the rejected logit + t composition shipped |
| T2d | **mutation: t on a binary coefficient.** A binomial-family working-model coefficient fixture with `nu = 8`: `ci` uses `z`; patched `effective_df` ignoring the family fails. A gaussian-family twin with the same curve uses `t_8`; a family-less contrast of the two uses `z` (the t is opt-in) | the family rule dropped or inverted; the t applied to a missing family |
| T3 | **mutation: Kish as the df.** `m/kappa` substituted fails T1 and T2 | the conservative df shipped |
| T4 | **mutation: the cap removed.** A gaussian curve with `nu = 3`: quantile is `t_{0.975,5}`; uncapped `t_3` fails; nothing is withheld | the cap missing, or a floor that withholds |
| T5 | **carrying rows (mask)**, as rev 1 T5, including the non-zero witness (10-row light stratum: 10, not 6.7) | the mask dropped |
| T6 | **withheld (guard), both statuses.** Fixture estimates built with each status: `ci`, `std_error`, `pvalue`, `wald_test()` raise with the reason; `plugin_interval` is `(nan, nan)`; `_plugin_pvalue()` is `nan`; `replicate_row` gives `covered = False` and `rejected = 0` against a null the plug-in SE would reject. A constant-cell fit's band refuses with `"constant_arm_cell"` (Fix-2 test 11 shares it). Mutation: status removed gives a shown interval that misses the truth and a rejection | the guard removed; a withheld fit counted as a rejection |
| T7 | the df never sets a status: an estimate with `nu = 2.1` keeps `"influence_curve"` | a df floor reintroduced |
| T7b | `replace(withheld estimate, influence_curve=<healthy curve>)` keeps the status; an inheriting contrast keeps it after `replace` | the status laundered by `replace` |
| T7c | an `"estimated_weight_plugin"` gaussian estimate with `nu = 3` keeps its status and shows a t5 interval; a constant cell over it sets the constant-cell status; one over `"constant_node_plugin"` keeps `"constant_node_plugin"`; both triggers on one estimate give `"constant_arm_cell_plugin"` | precedence wrong; a label dropped |
| T8 | clustered estimates: identity scale and `reference_df` exactly as `ClusterReference` returns it; `small_sample_df is None` | Fix-3 leaking into Fix-4 |
| T9 | duality on 200 fixtures, float df, level, difference, ratio, range-logit and user-transform scales; a bounded level estimate's default null 0 gives `pvalue == 0` and an interval excluding 0 | interval and test on different references or scales |
| T10 | **bands unchanged except the withheld members.** `simultaneous_bands` on heavy-column fixtures returns the stored base-commit critical value and endpoints to rtol 1e-12; a stratified TMLE fit builds its default band; a constant-cell member gives no band with `"constant_arm_cell"`; an out-of-range member gives today's logit refusal and an identity band studentized by `plugin_std_error` | band studentization moved; a member silently dropped |
| T11 | structural refactor at relative tolerance 1e-12 | a result-moving refactor |
| T12 | `working_model_means` and `EffectCurve.predict` per-level df equal `max(satterthwaite_df(phi' IC), 5)` on a gaussian fit and `None` on a binomial one | wrong curve; family ignored |
| T13 | scale invariance of `K` and `nu`; a ratio's df reads its log-scale curve | unit dependence |
| T14 | `reference_quantile(0.05, 17.5) == t.ppf(0.975, 17.5)`; `inf` gives 1.95996; `0.5` raises | float df |
| T15 | status registry and refusal-code tests gain both statuses and F41 | registry drift |
| T16 | `replicate_row` writes `df`, `curve_kurtosis`, `carrying_rows`, `interval_scale`, `outcome_family`, the withheld trigger | controls not recomputable |
| T17 | PR 2 A/B replay: `estimate` and `std_error` exact (`tests/canonical/replay_committed.py:80-81`) | an estimate or SE moved |
| T18a | **constant cell per family**: hand arrays with weight-zero and unobserved tie-breakers; a seed-searched witness at n = 500 on `stratified_law` for TMLE, and witnesses for stratified DR-TMLE, composite, multi-arm MAR and a discrete-level MSM; the builder call patched out shows an interval narrower than 1e-3 that excludes the truth | a sparse arm whose curve hides its variance |
| T18b | **out of range without a constant cell**: an estimate built at `psi = high` exactly, and one at `psi = 1 - 1e-17`, both with healthy arms, take `"out_of_range_plugin"` and its text; a contrast reading one inherits it; the constant-cell text never appears | the two triggers conflated |
| T19 | `kish_count` unchanged by appended zero rows; `satterthwaite_df` with `rows` unchanged, without `rows` moved | the band's and interval's inputs drifting |
| T20 | omitted-variable limits: a gaussian fixture at `nu = 10` reads the df of the combined curve, not the estimate's alone (a fixture where the two differ); bounds and robustness values read one reference; on a bounded target at zero strength the bound equals the identity-normal Wald interval | inconsistent sensitivity references; the stated relation broken |
| T21 | the joint heterogeneity test refuses when a selected coefficient carries either status | a withheld coefficient inside a joint test |
| T22 | the point summary prints the df note and the scale footnote by the 1.1 item 7 rule | summary drift |
| T23 | repeated draws: a status applies when one draw has its trigger; fold-level estimates take no status from their df | the repeat and fold rules |
| T25 | **family registry (finding A-2).** For every builder of 3.1 that passes the family, a fit on a gaussian fixture gives `outcome_family == "gaussian"` and a fit on a binomial fixture `"binomial"`; for every builder left `None`, the estimate's `effective_df` is `None` on a gaussian fixture, including a custom target built in the `tmle.py:6033` loop. A source scan asserts that every `make_estimate(` and `ParameterEstimate(` call site in `src/cleverly` is on one of the two lists | a builder that drops the family, or a new builder with no decision |
| T24 | **the bound edge.** `Transform.range_logit` is never called with `psi` at or beyond a bound on any path of `_wald_interval`, `_plugin_wald_test` and `_null_inference_value` (a spy asserts it over a grid including `low`, `high`, `high - 1e-17`, `high + 0.02`); `ci` never returns `(nan, nan)` under a shown status; `psi = 0.999999999999` with `se = 0.1` gives `ci == (0.0, 1.0)` shown, endpoints equal to the bounds, covering every truth in the range | a silent NaN interval; the near-bound case mishandled |

Mutation coverage: the mask (T5), the guards (T6, T18a, T18b, T24), the cap (T4), the t (T2), the
family rule (T2d), the scale (T2b) and the rejected composition (T2c) each has a non-zero witness
that fails when that component is wrong. Tests of the df use fixtures with `nu` between 3 and 30.
The docstring example of `satterthwaite_df` uses `[3., -1., -1., -1.]`; `ParameterEstimate`'s
example gains `effective_df` and `interval_scale`.

## 5. Studies

**Rev 5.** Sections 5.1 to 5.4 and 5.7 are the record of study 1 as declared at `34ed366` and run
at `550f4ae`; the run's readings are in the Rev 5 table and `postrun-review.md`, and study 1
registers as run under `reporting` with its red rows and owners (5.5). Its predicted readings
below are superseded by the run. Sections 5.5 and 5.6 are rewritten for rev 5. PR 3's study is
section 9.5.

### 5.1 The study `small-sample-wald`

Slug `small-sample-wald`, modules `tests/studies/small_sample_wald.py` and
`tests/studies/small_sample_wald_properties.py`, artifacts `tests/canonical/small_sample_wald/`,
page `docs/technical-reference/method-evidence/small-sample-wald-intervals.md`. No external
comparator implements the rule for a TMLE curve, so the study records a valid empty equivalence
artifact and names the independent evidence: exact or closed-form truths, the section 4
witnesses, the controls and the falsifiers. `publication_policy="reporting"` with the declared
reading of 5.4. Seeds: `stream_seed(record, "property_sample", <cell>, r)` with `record` the
study's `StudyRecord` (`tests/studies/evidence/seeds.py:58`), disjoint from every owner study's
and from this plan's exploratory seeds. Each owner law uses the owner study's fit function and
arguments. The diagnosis laws move from `rows/Fix-3/exploratory/sim_fresh.py` into
`tests/studies/small_sample_laws.py` unchanged, with Monte Carlo truths at 4,000,000 draws
(`rare`) or closed form; the held-out laws are added there from 5.2.2, with exact truths.

**In PR 1** the shipped default is unchanged, so the study computes the rev 3 interval through
the public functions the default will read: `Transform.range_logit(*estimate.bounds)` with
`wald_ci` on that scale for bounded targets, `wald_ci(..., df=None)` for other binary-outcome
targets, and `wald_ci(..., df=max(estimate.small_sample_df, 5))` for continuous ones. The
withheld triggers are found by `constant_outcome_cells` on the rows the estimate reads and by the
bounds check on the estimate, and each is recorded. A fast test pins these against `estimate.ci`
after PR 2 flips the default.

**Rule of a gated coverage cell.** Both legs at 99% Clopper-Pearson inside
`Margins().calibration_coverage = (0.92, 0.98)` (`tests/studies/evidence/registry.py:59`). The
lower leg reads coverage with withheld fits counted as misses, over all R fits. The upper leg
reads shown-only coverage over the S shown fits. A cell is gated only if its predicted withheld
share, summed over both triggers and every arm its estimand reads, is at most 0.5%; otherwise it
is reported. A cell is also reported, not gated, when every candidate interval of 2.8 reads within
one Monte Carlo SE (0.0049 at R = 2,000) of the others, because it cannot measure the correction
(finding B6); its reading is compared with the existing owner's law and owner. Reported beside
every cell: shown-only and withheld-as-miss coverage; the constant-cell and out-of-range rates,
separately, against the exact constant-cell probability; the SE ratio with a 99% bootstrap
interval; lower and upper miss rates; coverage at 0.80, 0.90 and 0.99; the df's median and 10-90%
range; the correlation of SE and signed error; and the candidates of 2.8 on the same fits.

**Paired-gain clause.** On the same fits, with `b` the fits the corrected interval covers and the
identity normal interval misses, and `c` the reverse: the exact conditional 99.5% one-sided lower
bound of `b/(b + c)` lies above 1/2. An owner closes by the correction only on a passing coverage
cell and a passing paired-gain clause.

**Why the SE-ratio leg is reported, not gated**: the correction does not change the SE.

### 5.2 Cells

#### 5.2.1 Owner, diagnosis and control cells

Owner cells are fitted at the owner study's law, configuration and n, on fresh seeds. The
boundary cells and the diagnosis-law cells re-measure the rule on laws that chose it.

| family | cell | law and fit | n | estimands | role | R | rule |
| --- | --- | --- | ---: | --- | --- | ---: | --- |
| `corrected_coverage` | `boundary_mean` | `stratified_law`, in-sample TMLE (`canonical-stratified-tmle`, `fit_cleverly`, `tests/studies/canonical_stratified_tmle.py:219-243`) | 2,000 | `ey[1][V=2]` | positive (`strata-boundary-mean`), diagnosis law; withheld 0.012% | 2,000 | coverage band and **paired gain** over identity normal |
| `corrected_coverage` | `boundary_mean_n8000` | as above | 8,000 | `ey[1][V=2]` | positive; withheld 0 | 2,000 | coverage band |
| `corrected_coverage` | `logit_msm_v2_a` | L1 logit MSM (`fit_msm`, `tests/studies/stratified_incremental_msm_properties.py:310-331`) | 2,000 | `msm[a][V=2]` | positive (`X8-logit-small-stratum`): binary coefficient, normal reference; withheld 0.012% (arm 1 of V = 2) | 2,000 | coverage band, two-sided |
| `corrected_coverage` | `identity_msm_v2_w` | L1 identity MSM, Beta outcome (`tests/studies/canonical_stratified_msm_identity.py:187-203`) | 2,000 | `msm[W][V=2]` | positive (`X8-identity-small-stratum`): continuous coefficient, capped t | 2,000 | coverage band |
| `diagnosis_bounded` | `rare_ey0` | `rare` | 2,000 | `ey[0][V=2]` | positive, diagnosis law; withheld 0.018% | 2,000 | coverage band |
| `diagnosis_continuous` | `student_ey1`, `student_ate` | `student` | 2,000 | `ey[1][V=2]`, `ate[V=2]` | positive, diagnosis law | 2,000 | coverage band; `student_ey1` also **paired gain** over identity normal |
| `diagnosis_continuous` | `lognormal06_ey1` | `lognormal06` | 2,000 | `ey[1][V=2]` | positive, diagnosis law | 2,000 | coverage band |
| `reported` | `leverage_crossfit`, `leverage_in_sample` | stratified law, plain TMLE, random-forest outcome learner (`min_samples_leaf=5`, 200 trees), correct logistic mechanism; ten folds, and in sample | 2,000 | `ey[1][V=2]`, `ate[V=2]` | reported (B4): smoke SE ratio 0.940 and 0.915 on `ey[1][V=2]`, 0.991 and 0.976 on `ate[V=2]` | 1,000 each | all readings, the SE ratio with its bootstrap interval, and the paired difference of the two arms' SE ratios |
| `reported` | `rare_ey1`, `rare_ate` | `rare` | 2,000 | `ey[1][V=2]`, `ate[V=2]` | reported: withheld 1.54% (arm 1 constant; `rare_ate` inherits it, finding B1) | (2,000) | all readings of 5.1 |
| `reported` | `composite_high`, `mar_multi_arm_ate`, `identity_msm_v2_a` | owner laws as rev 2 | 2,000 | `ey[high]`, `ate[low vs high]`, `msm[a][V=2]` | reported no-harm cells (B6): candidates within 0.0023, 0.0008 and 0.0035 | 2,000 each | readings compared with the owner's law |
| `reported` | `lognormal_ey1` | `lognormal` | 2,000 | `ey[1][V=2]` | reported limit | 2,000 | all readings |
| `reported` | `boundary_mean_n1000`, `boundary_mean_n500` | stratified law | 1,000; 500 | `ey[1][V=2]`, `ate[V=2]` | reported | 2,000 each | all readings; claim limit text (6.1); the paired shown-only reading with the trigger off and on (0.848 against 0.951 at n = 500) |
| `reported` | `drtmle_v2_ey1`, `drtmle_v2_ate`; `drtmle_v2_ey1_foldwise` | stratified paper law, cross-fitted DR-TMLE, pooled and foldwise, same draws (`tests/studies/canonical_stratified_drtmle.py:280-310`) | 2,000 | `ey[1][V=2]`, `ate[V=2]` | reported (`X8-drtmle-small-stratum`) | 2,000 | readings plus the decomposition |
| `witness` | `constant_cell_witness` | `boundary_mean_n500` fits | 500 | `ey[1][V=2]` | witness | (2,000) | among constant-cell fits, the range-logit plug-in interval covers with 99% upper bound below 0.50 |
| `control` | `normal_reference_control`, `kish_control`, `logit_t_control`, `capped_t_binary_control` | rows recomputed with identity normal, Kish `max(K,5)`, logit + capped t, and the capped t on binary targets (from rows) | | | reported | | the falsifiers of 5.3 read them |
| `non_h1` | `nonh1_glm_g_cf` | law L, outcome wrong, GLM mechanism, cross-fitted (`tests/studies/drtmle_one_wrong.py`, `q_wrong_g_glm_cf`) | 4,000 | `ey[1]`, `ey[0]` | positive: the family's non-H1 cell (2.3) | 2,000 | one-sided: 99% lower bound at least 0.92, each estimand |
| `non_h1` | `nonh1_slow_g_control` | law L, mechanism wrong, slow outcome error (`q_slow_g_wrong_n4000`) | 4,000 | `ate` | control | 1,000 | must fail: 99% upper bound below 0.90 |

`trigger_off_control` is removed (finding B5): constant-cell intervals never cover (0 of 218), so
showing them and counting them as misses give the same number. The witness carries the trigger's
evidence.

**How the reported leverage cells are read (review 3, B-2).** They are reported because neither
arm can discriminate (control power 0.03, `rev3_sizing.out`) and their subject, an SE ratio, is
outside what the correction changes; the decision rests on power and scope, not on the expected
verdict. A reported cell is still a row: if either arm's SE-ratio 99% interval excludes 1 at
R = 1,000, or its coverage interval leaves (0.92, 0.98), it is a red row under `guide/studies.md`
("Red cells"). It is diagnosed with the decomposition (SE ratio, bias/SD, oracle-SD coverage) and
proposed through the coordinator for an owner of flexible-learner SE ratios, since no current row
owns them and Fix-3 changes no SE. The smoke's 0.940 (90% interval 0.889 to 1.001) makes that
likely.

#### 5.2.2 Held-out laws, declared before any simulation on them

Each law has exact truths (finite sums over its support, or closed-form moments) and predicted df
and withheld shares from `heldout_design.py`, which evaluates the law without sampling it. No
estimator has been fitted on any of them. Each differs from the diagnosis laws in mechanism. The
design re-review of these laws happens before the declaration commit (7).

**H1 `ho_sparse_treat`: a sparse treated arm by treatment rarity.** No strata, n = 2,000.
`W` in {0, 1, 2, 3} with probabilities (0.4, 0.3, 0.2, 0.1);
`A | W ~ Bernoulli(expit(-3.4 + 0.25 W))` (P(A = 1) = 0.0423, about 85 treated rows; g from
0.032 to 0.066, above the default bound `5/(sqrt(n) log n) = 0.0147`);
`Y | A, W ~ Bernoulli(expit(-0.6 + 2.4 A + 0.35 W))`. Fit: plain TMLE in sample, unpenalized
logistic outcome learner on `(A, W)` and treatment learner on `W` (both correct), default
`g_bounds`. The arm's sparsity comes from heavy weights (`1/g` from 15 to 31), not from a small
stratum, and runs through `_estimates_for` (`tmle.py:5912`) rather than `_stratum_estimates`.

| estimand | truth | `nu_pop` | distance to nearer bound | withheld share (constant cell, every arm read) | role |
| --- | ---: | ---: | ---: | ---: | --- |
| `ey[1]` | 0.891320 | 19.8 | 3.05 efficiency SEs | 1.9e-4 | gated: the scale rule on a bounded mean near 1 |
| `ate` | 0.452176 | 24.2 | 14.7 efficiency SEs; `atanh` slope 2.5 against 2 at 0 | 1.9e-4 | gated: a bounded difference away from 0 with a small df (A3) |
| `ey[0]` | 0.439144 | over 10,000 | | 0 | reported |

On binary laws `nu_pop` reproduced the median fitted df within 4% at `nu >= 17` (2.5).

**H2 `ho_hurdle`: a continuous outcome with a point mass and gamma skew.** Stratified, n = 2,000.
`V` in {0, 1, 2} with probabilities (0.60, 0.34, 0.06); `W | V` in {0, 1, 2} with the rows of
`stratified_law.P_W_GIVEN_V`; `A ~ Bernoulli(expit(-0.2 + 0.5 W - 0.4 V))`; `Y = B G` with
`B ~ Bernoulli(expit(0.4 + 0.5 A - 0.3 W + 0.2 V))` and
`G ~ Gamma(shape 1.5, scale exp(0.3 + 0.4 A + 0.25 W + 0.1 V))`, independent given
`(A, W, V)`. `E[Y | A, W, V] = 1.5 pi theta`. In stratum 2 the zero share is 0.21 to 0.45 and the
error's skewness 1.6 to 1.8 (kurtosis about 7): a semicontinuous outcome, not a lognormal or a t.
Fit: stratified TMLE in sample, outcome learner a saturated cell-mean least-squares regression on
the indicators of the 18 `(A, W, V)` cells (correct), logistic treatment learner on `(W, V)`
(correct). Family `"gaussian"`, so the capped t applies.

**Empty design cells (review 3, B-1).** The smallest stratum-2 cell, `(A = 1, W = 0, V = 2)`,
holds 6.5 rows on average and is empty with probability 0.00156; some stratum-2 cell is empty with
probability 0.0016, about 3 fits at R = 2,000 (exact, review `design_checks.py`). The saturated
learner then has no value for that cell. The declared handling: the learner refuses on an empty
cell instead of falling back, the replicate is recorded as a failed fit with reason
`empty_design_cell`, and it counts as a miss in the lower leg and is absent from the shown-only
upper leg, like a withheld fit. Both H2 cells are sized with a withheld share of 0.0016, and the
count is reported against its exact expectation. The law is not changed.

| estimand | truth | `nu_pop` (lower end, 2.5) | withheld share | role |
| --- | ---: | ---: | ---: | --- |
| `ey[1][V=2]` | 3.651050 | 14.9 | 0.0016 (empty design cell; constant cell 4e-16) | gated: the df rule, two-sided |
| `ate[V=2]` | 1.595838 | 24.4 | 0.0016 (empty design cell) | gated: the df rule, two-sided |
| `ey[0][V=2]` | 2.055211 | 13.5 | 0 | reported |

**H3 `ho_logit_msm`: a binary-outcome working-model coefficient on a new law.** L1's support
(`V`, `W` in {0, 1, 2}, binary `A`, `Y`) with `P(V) = (0.45, 0.40, 0.15)`, `P(W | V)` as L1,
`g = expit(-1.2 + 0.6 W - 0.5 V)` and `Q = expit(-0.4 + 0.9 A - 0.4 W + 0.5 V)`, n = 2,000. In
stratum 2 the treated arm holds about 61 rows. Fit: `fit_msm` (logit MSM `(1, a, W)`, h = 1, in
sample, logistic learners, strata `V`). Truths are exact by
`stratified_alternating_law.msm_beta` on the new probabilities; the working model contains `Q`
inside each stratum, so they equal `Q`'s coefficients. `nu_pop` from the complex-step influence
function; on L1 this method gave 29.7, 45.9 and 81.1 against fitted medians 29.2, 46.2 and 78.3.

**What H3 tests (review 3, B-3).** H3 keeps L1's support, working model, link and fit function, and
its working model is correct in every stratum. It tests whether the normal reference holds for a
binary-outcome logit coefficient at new parameter values and a smaller df, within that model
family. It does not test a misspecified working model, a continuous covariate or another
estimator. The claim for binary coefficients is scoped to that, here and on the evidence page.
Binary coefficients outside it keep today's interval under rule (b), so no claim of a change is
made for them.

| estimand | truth | `nu_pop` | withheld share | role |
| --- | ---: | ---: | ---: | --- |
| `msm[a][V=2]` | 0.9 | 33.6 | 1.1e-8 | gated: normal reference on a binary coefficient |
| `msm[W][V=2]` | -0.4 | 8.6 | 1.1e-8 | gated: the same at a small df, where t and normal differ most |
| `msm[(intercept)][V=2]` | 0.6 | 11.7 | 1.1e-8 | reported |

Held-out cells, R = 2,000 each, gated two-sided: `ho_sparse_treat_ey1`, `ho_sparse_treat_ate`,
`ho_hurdle_ey1`, `ho_hurdle_ate`, `ho_logit_msm_a`, `ho_logit_msm_w`. They have no predicted
reading other than the rule's claim; they are sized at perfect calibration with their exact
withheld shares (H2's including its empty design cells).

### 5.3 Controls, falsifiers and what each targets

| clause | failure it targets | predicted reading and power |
| --- | --- | --- |
| paired gain, `boundary_mean` | a correction that does not move the owner's reading | 159 against 69 discordant fits in rev 1's 3,000; power 0.987 at R = 2,000 (`rev2_sizing.out`) |
| paired gain, `student_ey1` | the t dropped on continuous targets | `c = 0` by nesting; expected `b` about 21; the bound clears 1/2 at `b >= 8`; power 0.9996 (`P(Pois(21) >= 8)`, review `fam.py`) |
| `constant_cell_witness` | a trigger that fires on cells whose intervals were fine | 0 of 218 covered at n = 500; power 1.0 |
| `nonh1_slow_g_control` | an instrument blind to a first-order term on law L | 0.789 registered by the owner; power 1.0 at R = 1,000 |
| `normal_reference_control`, `kish_control`, `logit_t_control`, `capped_t_binary_control` | reported; read by the falsifiers | |

**Declared falsifiers, with consequences, before any run.** Each reads a held-out cell. A
falsifier that fires stops PR 2 for the target class named, and the plan returns to review.

- **Scale (bounded means).** If `ho_sparse_treat_ey1` fails its lower leg while the identity
  interval with the capped t passes both legs on the same fits, the scale rule is falsified:
  bounded means do not move to the range-logit scale.
- **Composition (bounded means and differences, finding A3).** If `ho_sparse_treat_ey1` or
  `ho_sparse_treat_ate` fails its lower leg while `logit_t_control` (range-logit with the capped t)
  passes both on the same fits, the no-t rule for that kind is falsified: it takes the capped t on
  the range-logit scale.
- **df, two-sided (continuous targets, finding A4).** If `ho_hurdle_ey1` or `ho_hurdle_ate` fails
  its lower leg while `kish_control` passes both, the moment df is falsified for continuous
  targets. If either fails its shown-only upper leg while `normal_reference_control` passes both,
  the t is falsified for continuous targets, which stay on the normal reference.
- **Binary coefficients (finding A4).** If `ho_logit_msm_a` or `ho_logit_msm_w` fails its lower
  leg while `capped_t_binary_control` passes both, the normal rule for binary-outcome coefficients
  is falsified: they take the capped t.

The diagnosis-law cells and `logit_msm_v2_a` are read by the declared red-cell reading (5.4) but
fire no falsifier: their laws chose the rule, so their readings are fixed to about plus or minus
0.005 before the run (review B2).

### 5.4 Sizing, pass probabilities and the declared reading

Exact binomial over the withheld share (`rev4_sizing.py`, `rev4_sizing.out`; the per-cell routine
is the review's `fam.py`):

| clause | pass probability at perfect calibration |
| --- | ---: |
| each of the 14 two-sided coverage cells at R = 2,000, at its withheld share (0 to 0.0016) | 0.9952 to 0.9982 |
| the 14 cells together | 0.9686 |
| paired gain `boundary_mean`, `student_ey1` | 0.987, 0.9996 |
| `nonh1_glm_g_cf` one-sided, two estimands | 0.9982 each |
| **family product, withholding included** | **0.952** |

R = 2,000 is unchanged (finding B1); one cell at R = 1,600 passes with probability 0.98872, which
would put the family below 0.95. `rare_ate`, at its inherited 1.54% withheld share, would pass
with probability 0.49 at perfect calibration, which is why it is reported.

**Predicted readings (exploratory) and the designed chance of a red row.** `boundary_mean` 0.955;
`logit_msm_v2_a` 0.9533 under the rev 3 rule (pass 0.9998; it was 0.621 under rev 2's t);
`identity_msm_v2_w` 0.954; `rare_ey0` 0.956; `student_ey1` 0.9535; `student_ate` 0.948;
`lognormal06_ey1` 0.9435. The held-out cells and `boundary_mean_n8000` have no prediction and
enter at perfect calibration; the law L cells at their committed readings (0.964, 0.968). The
product at these readings is **0.906**, so the designed chance of at least one red row is about
**0.09**, most of it from `lognormal06_ey1` (fail 0.057 at 0.9435), the H2 empty cells and
`student_ate` (0.006). `lognormal06_ey1` stays gated: reporting it because its exploratory reading
sits near the margin would select cells on their expected outcome (review 3). The control and witness powers
are listed in 5.3.

**Declared red-cell reading.**

- **Lower-leg red on a positive cell.** Read the falsifiers of 5.3 first. Otherwise a defect
  suspect in the correction, diagnosed with the decomposition (SE ratio, bias/SD, oracle-SD
  coverage), the candidates of 2.8 on the same fits, and each withheld rate against its exact
  probability. If the oracle-SD coverage is consistent with 0.95 and the SE-ratio interval lies
  below 0.95, the red is the variance estimate's and goes to the owner of that SE leg.
- **Upper-leg red on a positive cell (shown-only above 0.98).** On a held-out cell it is read by
  the falsifier declared there. Elsewhere it is a defect suspect: an over-covering rule. It never
  goes to an owner. At R = 2,000 an upper-leg red needs shown coverage of about 0.968 or more, whose
  99% interval excludes 0.95, so the guide's finite-sample owner condition ("consistent with
  0.95", `guide/studies.md`, Red cells) cannot hold; `F3-conservative` is withdrawn (8.3).
- **Reported no-harm cells** are compared with the owner's law and owner, never with the
  correction (B6). **Reported leverage cells** are read as 5.2.1 states.
- A red control or witness means the instrument cannot discriminate; it is reported and not
  re-declared. No replication is added after a verdict, no margin moves, no cell is dropped.

### 5.5 Owners

**Rev 5**, from the run (`postrun-review.md`). Registered with study 1 in PR 2 unless stated.

| owner | red leg | disposition |
| --- | --- | --- |
| `strata-boundary-mean`, pointwise cells | `ey[1][V=2]` coverage (0.9208, 0.917) | **closes at PR 2**: `boundary_mean` 0.951 with its paired gain (lower bound 0.565), no means falsifier fired. The committed red rows move to standing-record owner `F3-normal-reference`. The band cell stays with Fix-2 |
| `X8-logit-small-stratum` | SE ratio 0.901 | not closed (SE leg). **Gains H3's readings**: `ho_logit_msm_w` 0.8835 (SE ratio 0.889), `ho_logit_msm_a` 0.935, `ho_logit_msm_intercept` 0.904, all with oracle-SD coverage consistent with 0.95 |
| **`F3-difference-near-bound`** (new) | `ho_sparse_treat_ate` 0.9285 (identity normal 0.930): a bounded difference with one arm near its bound carrying most of the variance | registered with study 1; **closes at PR 3** on `ho_sparse_treat_ate` passing with its paired gain over identity normal and no MOVER falsifier firing (9.6) |
| **`F3-skewed-small-stratum`** (new) | `ho_hurdle_ey1` 0.9304, `lognormal06_ey1` 0.9335; absorbs `lognormal_ey1` (s = 1.2) 0.899, the plan's stated limit | registered with study 1; **closes at PR 3 for its first two cells** on each passing with its paired gain over the moment t and no skew falsifier firing. `lognormal_ey1` stays under it as a stated limit (0.918 exploratory under 9.3) |
| `composite-high-arm` | coverage 0.9225 | **not closed**, as rev 4: df about 187, arm mean far from the bounds |
| `F4-calibration-draws`, `X8-identity-small-stratum` | SE ratio or spread | not closed (SE leg) |
| `X8-drtmle-small-stratum` | coverage 0.900; SE ratio | not closed; `drtmle_v2_ey1` read 0.9325 in the run (SE ratio 0.949, bias 0.086 SD). Stays in fix order beside Fix-6 |

`ho_hurdle_ate` (run 0.949, fresh draws 0.933, SE ratio 0.944) and the leverage share of
`ho_hurdle_ey1`'s shortfall are an SE leg of a saturated learner in cells of about 6.5 rows. They
are reported in study 2, not owned by the skew owner, and proposed through the coordinator with the
reported leverage cells for an owner of flexible-learner SE ratios (5.2.1). Each SE-ratio owner
keeps rev 4's sentence ("the correction route requires this owner's red leg to pass; neither a t
reference nor a change of scale moves an SE ratio or a spread at df of this size").

### 5.6 PR 2: the audit and the regeneration

**Rev 5: reduced to what PR 2 changes.** PR 2 moves two things: the interval of a bounded mean,
and the shown status of a withheld mean or of a contrast reading one. Continuous-outcome intervals
and difference intervals do not move, so rev 4's continuous refits, the bound `B`, its factor `c`
and the per-estimand continuous records are dropped from PR 2. They return in PR 3's audit (9.8).

134 `properties.csv` files sit in 148 directories under `tests/canonical/`; 107 with
`interval_calibration`, 51 `power`, 48 `type_i_error`, 44 `targeting_necessity`.

**Bounded means: recomputed exactly.** The logit interval and its test are deterministic functions
of `estimate`, `std_error`, `bounds` and the null. Committed rows hold `estimate`, `std_error` and
`truth` (`REPLAYED`, `tests/canonical/replay_committed.py:80-81`), and a mean's `bounds` follow from
the estimand's kind and the study's outcome family (one refit per cell reads it). Every bounded
mean row's `covered` and `rejected` are recomputed with no refit, an estimate on or outside its
bounds counted as withheld.

**Withheld fits: data-only scan.** Each study's draw function is deterministic in its seed. The
audit regenerates every committed replicate's data, without fitting, and runs
`constant_outcome_cells` on the rows each mean reads. Those rows, and the rows of every difference
or contrast that reads such a mean, get `covered = 0` and `rejected = 0` in the recomputation.

**Everything else: unchanged.** Rows of differences that no withheld mean touches, of binary
coefficients, ratios and transforms, and of every continuous-outcome target stand as committed.

**Neutral or moved.** A study is neutral when no recomputed bounded-mean or withheld row flips a
committed verdict. Otherwise it is moved and its Python phases are regenerated under the shipped
default (R comparator phases are not rerun). The A/B replay (T17) runs first. The six owner studies
keep their committed rows as records (8.2). A moved study holding another open row's red cell
(Fix-6's unit S, whose stratified DR-TMLE means move) is regenerated only after that row agrees
through the coordinator. Fix-5's continuous-outcome cells do not move in PR 2.

**Artifacts.** Every audited study commits `tests/canonical/<study>/interval-audit.csv` with one
record per bounded-mean row and per withheld row: `covered_shipped`, `rejected_shipped`, the
withheld trigger and the scale, each an exact function of committed values and regenerated data.
The fast tier recomputes those verdicts from it. A neutral study's committed `properties.csv` stays
as the record of the identity normal interval.

### 5.7 Budget

| cells | fits | CPU-hours |
| --- | ---: | ---: |
| boundary cells (500; 1,000; 2,000; 8,000) | 8,000 | 0.3 |
| diagnosis laws (four) | 8,000 | 0.2 |
| held-out laws (three, plain and stratified TMLE, MSM) | 6,000 | 0.4 |
| logit and identity MSM | 4,000 | 0.3 |
| stratified DR-TMLE pooled and foldwise | 4,000 | 12.2 |
| composite, multi-arm MAR | 4,000 | 1.5 |
| law L pair | 3,000 | 0.8 |
| forest pair, reported (1,000 cross-fitted at 4.2 s; 1,000 in sample at 0.4 s, timed in the smoke) | 2,000 | 1.3 |
| analysis, bootstraps, declaration smoke | | 1.5 |
| **study total** | | **about 19; declared budget 45 (a cost tolerance)** |
| PR 2 audit: bounded recomputation and the constant-cell scan (no fits) | | under 2 |
| PR 2 audit: continuous-outcome refits (20, or 100 where needed) | | about 5 to 30 |
| PR 2 regeneration of moved studies | | stated by the audit file before any run |

Wall time: cloud (4 cores) about 6 hours; local (16 cores) about 1.5 hours.

## 6. Docs

### 6.1 Pages and files that change

| file | change |
| --- | --- |
| `docs/technical-reference/inference.md` | new section "Small-sample reference and scale" after "Influence-curve variance" (`:10`): the rules by outcome family, the cap, both withheld cases, the claim and its limits. The claim limit: "on the boundary law at n of 500 and 1,000, an interval is withheld in about 10% and 1% of samples, when the stratum's treated rows hold no non-event; the out-of-range share without such a cell is reported beside it; the coverage claim is conditional on an interval being shown". Also: the withholding decision reads the data and is itself random; the status rows (`:116`); "Few clusters" (`:324`); "Simultaneous bands" (`:456`), with the constant-cell refusal and the out-of-range member's identity band |
| `docs/technical-reference/method-evidence/small-sample-wald-intervals.md` | new evidence page, values through `tests/studies/evidence/claims.py`; diagnosis laws labelled as such; held-out laws with their declaration commit; the binary-coefficient claim scoped to what H3 tests (correct logit working model, discrete covariates, `fit_msm`); binary stratified DR-TMLE as a stated exception; reported leverage cells with their reading |
| `docs/technical-reference/method-evidence/red-cells.md` | owner readings; "Who owns each red row" (`:51`) |
| the six owner method-evidence pages | a line under each owner cell naming the new cell |
| `docs/technical-reference/method-evidence/validation-grid.md`, `docs/technical-reference/index.md`, `docs/technical-reference/evidence.md`, `docs/technical-reference/scope-and-refusals.md` | the study row; the interval-type column ("Wald, range-logit", "Wald, normal" or "Wald, Satterthwaite t"); both statuses and their reopen route |
| the `docs/technical-reference/sensitivity*` page holding the omitted-variable bounds | the one-sided caveat; the df of a limit from its combined curve; on a yes/no outcome's mean or difference, the bounds stay on the identity scale, so at zero strength they equal the identity-normal interval rather than the reported CI (finding A8) |
| `docs/architecture-invariants.md` | `:234` row "a band": the two withheld members' rules, with Fix-2; `:237-244` derived-estimate policy: contrasts' capped df and family come from their inputs, `minimum_reference_df` stays the cluster policy |
| `docs/workflow.md:176-177` and `docs/user-guide/results-assessment.md` | the data-scientist text: "For a yes/no outcome, cleverly computes the interval of a group mean or a difference on a scale that keeps it inside the possible range. For an outcome measured on a continuous scale, when a few observations carry most of the uncertainty, it widens the interval with a t distribution; the df column says how much. When a treatment group in a subgroup shows only one outcome value, or an estimate sits exactly at 0% or 100%, it reports no interval." |
| `docs/references.md` | Kauermann-Carroll (SFB version), Fay-Graubard App. A-B, Brown-Cai-DasGupta |
| `tests/studies/evidence/red_cells.py:429-575` | owner `F3-normal-reference` |
| `tests/studies/evidence/support_dispositions.py:56-82, 202-572`, `src/cleverly/_support_rows.py:1863, 2441-2552` | the owner readings quoted in support limits |
| `tests/unit/test_composite_high_arm_reading.py`, `tests/unit/test_band_shortfall_reading.py` | the readings they pin |
| doctests and notebooks | every summary of a binary-outcome mean or difference, and of a continuous-outcome estimate below 250 df, changes its endpoints. PR 2 updates them and runs `pytest -q tests/unit/test_documentation_runtime.py -m slow` |
| every audited study page | the shipped-interval verdicts from `interval-audit.csv` (5.6) |

Each doc edit follows the documentation procedure (`python -m tests.prose`, judge, `--update`,
`accepted:` reasons) and `nox -s docs`.

### 6.2 Roadmap and TRACKER

- Fix table row 2 leaves at the PR 2 merge.
- Owners as 5.5: `strata-boundary-mean` keeps only the band cell; `F3-normal-reference` takes its
  committed pointwise reds; `composite-high-arm`, `F4-calibration-draws`, `X8-logit-small-stratum`,
  `X8-identity-small-stratum` gain the clarifying sentence and move to the not-scheduled list;
  `X8-drtmle-small-stratum` stays in fix order.
- F41 "intervals for a constant arm cell or an estimate on its bound" gets its section (8.1).
- TRACKER row Fix-3 gains: "closes at PR 2 on `small-sample-wald`; owners close only by their own
  text".

### 6.3 Support label

The intervals keep the support kind `"wald"`. For continuous-outcome targets every registered row
measured an interval no wider than the shipped one, and a neutral study's verdicts are asserted to
hold within the audit's bound `B`. Bounded and withheld rows are recomputed exactly into
`interval-audit.csv`, which the fast tier reads. So no support verdict rests on an interval it did
not measure or bound (findings A7, A-3). Both withheld statuses give kind `"point"`
(`src/cleverly/_support.py:1290`). No support row is added; if a review adds one, it must avoid
T52-T54, C12 and G55-G57.

## 7. Order of work and dependencies

1. **Tell Fix-2** (coordinator, before either declaration): no estimate is withheld on its df;
   the constant-cell status refuses the band under `"constant_arm_cell"` as D7 states; rev 3 adds
   `"out_of_range_plugin"`, whose member keeps today's logit refusal or skip and enters an
   identity band on its `plugin_std_error`; bounded pointwise intervals move to the band's
   range-logit scale; Fix-2's 5.7 sentence on Fix-3's rule is out of date. Fix-2's study is
   declared on a commit before Fix-3 PR 2.
2. **Tell Fix-5 and Fix-6** (coordinator): PR 2 moves continuous-outcome laws with heavy weights
   (Fix-5's cells) and stratified DR-TMLE bounded intervals (Fix-6's unit S); regeneration waits for
   their agreement.
3. **Fix-4**: clustered estimates are unchanged; T8 pins whatever `reference_df` returns.
4. **Fix-8**: Fix-3 PR 1 and Fix-8 PR 0 in either order. The second of Fix-3 PR 2 and Fix-8 PR A
   adds a unit test of the composed half-width: on a bounded target Fix-8's widening is applied on
   the interval's scale, as `|r_n| f'(psi)`; on a continuous-outcome target the half-width is
   `t SE + |r_n|`; on other binary targets `z SE + |r_n|`. Fix-8's plan is told.
5. **PR 1**: `kish_count` (unless Fix-2 landed it), `satterthwaite_df`, `constant_outcome_cells`,
   the estimate fields and properties, float df, the structural refactor, the row columns; T1, T3,
   T5, T11, T13, T14, T16, T19; the study modules (held-out laws exactly as 5.2.2), the design
   test (recomputing every number of `heldout_design.out` and `rev3_sizing.out` from the modules),
   the declaration smoke (on owner and diagnosis laws only; a held-out law gets no smoke fit
   beyond what the harness's own check needs, and any such fit is reported as such), a **design re-review of the
   held-out laws**, the declaration commit, runner brief, run, registration.
6. **PR 2**: the default flip, both statuses and builders, the band rule (shared hunk with Fix-2),
   the sites of 3.3; T2-T2d, T4, T6-T10, T12, T15, T17, T18a, T18b, T20-T25; the audit and
   `interval-audit.csv`; docs, ledger, support files, notebooks; then the regeneration, last. PR 2
   does not flip a target class whose falsifier fired.
7. Close Fix-3 after PR 2 merges.

## 8. Open questions, each with a recommended answer

**8.1 Reopen route.** Reserve **F41** "intervals for a constant arm cell or an estimate on its
bound" in this plan's plans PR. Fix-8's open question 4 names F41 conditionally; whichever lands
first takes it. Both cases need an interval that does not rest on the curve, for example a score
or exact construction, and no source read gives one for a TMLE.

**8.2 The owner studies' committed rows.** Keep them as records of the normal identity interval,
with `interval-audit.csv` beside them. The committed red rows whose owner closes move to
`F3-normal-reference`.

**8.3 Over-coverage owner.** Withdrawn. An upper-leg red at R = 2,000 is never consistent with
0.95, so under the guide it is a falsifier reading or a defect suspect (5.4).

**8.4 Acceptance texts.** Unchanged, plus the sentence of 5.5.

**8.5 PRs.** Two.

**8.6 The df column.** Printed when any effective df is below 250. The scale footnote is printed
when any interval is on the range-logit scale.

**8.7 `SparseInfluenceWarning`.** Keep its threshold (`nu < 128`) and reword it: on a
continuous-outcome target the interval carries the capped t; on any target the warning flags the
skewness the reference does not correct.

**8.8 Band membership.** Settled with Fix-2 for the constant cell; the out-of-range rule is
recorded with Fix-2 in step 7.1.

**8.9 E1, for Eric (on a decision card): the range-logit pointwise interval as the default for
binary-outcome means and differences.** *Recommendation: yes*, for the reasons of rev 2: it
removes the coupling that drives the boundary reds, it calibrates the boundary law and the rare
diagnosis law where the alternatives do not, it is the default band's scale, and it keeps
intervals inside the range. It departs from the identity Wald interval of R `tmle3`, `tmle` and
`drtmle`; equivalence artifacts compare estimates and SEs, which do not move. **Rev 3 changes the
fallback if he declines:** bounded binary means and differences then take the identity interval
with the capped t, the one place a t applies to a binary outcome, because on the identity scale
the coupling is uncorrected and the t is the only widening available (0.948 on the boundary law,
0.929 and 0.941 on the rare law, exploratory). Every other binary-outcome target stays normal.
The scale and composition falsifiers are then reported, and `strata-boundary-mean` closes on that
reading only with its paired gain.

**8.10 Fix-2's `max(Kish, 5)` for pointwise intervals.** Settled: the shared function is
`kish_count`, and the cap at 5 is shared. The df values differ (2.5, 2.9). The `kish_control` and
the df falsifier test the choice on the held-out continuous law.
