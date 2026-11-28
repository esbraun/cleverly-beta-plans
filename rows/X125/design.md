# X125 design, rev 3: step-down max-T for `variable_importance`, and its registered study

Status: rev 3, 2026-11-28 (§9a changes the sizing after the pilot, the primary count (1,600) and declares the red-cell reading; everything else is rev 2, and §9a overrides §6, §9 and §12 where they differ).
The pilot has run (`claude/x125-max-t` `69e2ad302`); nothing is declared, registered or run
beyond it. Rev 2 status line: rev 2, 2026-11-26. This revision applies the
design review (`reviews/design-review.md`, blocking findings B1 to B4 and the non-blocking ones
that hold against the code) and the source verdicts (`sources.md`, plans `origin/main` `8fedc30`).
It also applies the coordinator's decision of 2026-11-26: **outcome (B) for BH**, so the row
becomes a code change plus a study. Code read at cleverly-tmle `origin/main` `ece0ee6de`
(worktree `/home/user/x125-plan`; review read the same SHA). Probe scripts and their outputs sit in
`rows/X125/probes/`.

Rev 1 to rev 2 in one paragraph. BH stays as an option and its FDR claim reads experimental: no
theorem covers BH for two-sided Gaussian tests with mixed-sign correlation, and Dobriban (2026)
gives a counterexample (`sources.md` §1.4). A studentized step-down max-T built from the joint
influence curves becomes the default. It controls the family-wise error rate (FWER), which bounds
the FDR, under a published asymptotic theorem whose conditions hold here (`sources.md` §2, §3b).
The study now gates max-T's FWER, power and interval calibration. BH and BY are report-only cells
on the same draws. The study runs at n = 4,000 instead of 2,000 (§6), with R = 3,200 per scenario.

## 1. What the code does today, and what changes

Today (`src/cleverly/variable_importance.py`): one point-treatment TMLE per candidate. With
`adjust_for_other_candidates=True` the other candidates join the covariates (`:592-595`). Each row
(one per binary candidate, one per non-reference level of a multi-level candidate) gets the
estimate's own two-sided p-value, and `_bh_adjust` (`:486-497`, called at `:775`) adjusts them.

The shipped p-value is not always the plain Wald `2Φ(−|ψ̂/SE|)`. On a binary-outcome ATE it inverts
the MOVER interval (`interval_scale == "mover"`; probe: X1 p = 5.58e-7 against plain 4.94e-7), and
`wald_statistic` reduces the distance by `residual_margin` (`inference/delta.py:617-657`,
`inference/influence.py:1820-1853`). The max-T design below is built so it uses the row's own
p-value and stays consistent with it.

Facts checked by probe (`probes/icprobe.py` in the scratchpad, rerun in the transcript):

| question | answer |
| --- | --- |
| does `keep_fits=False` keep the influence curves? | yes. Each entry keeps its `ParameterEstimate`, whose `influence_curve` is the full length-n array (12 × 2,000 in the probe, identical under both settings) |
| do all candidate fits use the same rows? | yes. Candidate missing values are refused (`:601-607`), and a covariate with missing values is refused by `_prepare` (`DataError`), so no candidate's adjustment set drops rows. Every estimate had `n = 2,000` |
| covariance rule | `"centered"` on every row, in sample and cross-fitted |
| `variance == mean(IC²)/n` | yes (rtol 1e-2) |
| clustered `id=` | the curve stays per row; `n_clusters` is set; the fit's own label is experimental (no row) |
| fixed `weights=` | per-row curve; label supported (the fixed-weight row) |

## 2. The code change (one PR, with the study's support rows)

### 2.1 Procedure

Let the m rows be indexed by j, with influence curves φ_j (length n), shipped two-sided p-values
p_j, and cluster codes when `id=` is given.

1. **Correlation.** Σ̂ = `influence_covariance(ic, cluster)` (`inference/cluster.py:360`): the
   centred covariance at the row or cluster unit. R̂ = the correlation matrix of Σ̂.
2. **Statistics.** t_j = Φ⁻¹(1 − p_j / 2), the normal quantile of the row's own p-value. For a
   plain Wald row this is |ψ̂_j / SE_j| (less the margin). For a MOVER or skew-t row it differs by
   o_P(1) under the null. **[derivation]** Statistics that differ by o_P(1) have the same limit, so
   the theorems below apply unchanged. This choice makes every adjusted p-value at least the row's
   own p-value, and it keeps the residual margin and the interval scale of each row.
3. **Null draws.** B = `multiplier_draws` (default 10,000) draws of |N(0, R̂)|, by Cholesky, from
   `numpy.random.default_rng(multiplier_seed)`. This is the exact conditional law of the
   Gaussian-multiplier bootstrap on the studentized, centred curves: a multiplier sum
   n⁻¹ Σ_i ξ_i (φ_ij − φ̄_j) with ξ_i ~ N(0, 1) is N(0, Σ̂) given the data. Drawing it directly costs
   O(B m²) instead of O(B n m). The probe measured 0.06 s per run at m = 12, B = 10,000. With
   clusters, the multipliers act per cluster, and Σ̂ is the cluster-sum covariance, which gives
   the same identity.
4. **Step-down adjustment** (Romano-Wolf / Westfall-Young form). Order the rows by t descending.
   For step k, p̃_(k) = (1/B) Σ_b 1{max over the rows ranked k..m of the draw b ≥ t_(k)}. Then make
   them monotone by a running maximum in rank, and floor each at the row's own p_j. The floor only
   absorbs Monte Carlo error: the probe saw p̃ below p by up to 0.009 at B = 10,000. Cap at 1.
5. **Error rate.** A row is rejected at level α when p̃_j ≤ α. The procedure controls the FWER
   asymptotically. Because FDP ≤ 1{V ≥ 1}, the FDR is at most the FWER **[derivation, elementary]**.

Which source supports which choice (`sources.md` §2, §3b):

- **Multiplier bootstrap with Gaussian multipliers:** Chernozhukov, Chetverikov and Kato (2013)
  Theorem 5.1, step-down with multiplier-bootstrap critical values, uniform FWER control under
  condition (M). Comment 5.1: no restriction on the dependence. Two-sided tests are handled as
  pairs of inequalities.
- **Gaussian limit with an estimated null distribution:** Dudoit, van der Laan and Pollard,
  Part II, Theorems 1, 3 and 6 (working paper 139 locators): step-down max-T with a consistent
  estimate of the null distribution Q0.

The implementation is both at once: the Gaussian-multiplier bootstrap computed through its exact
conditional Gaussian law. **Studentization:** CCK state Theorem 5.1 for unstudentized
√n(θ̂ − θ). Rescaling each curve by a fixed constant is harmless at fixed m **[derivation,
`sources.md` §3b]**. Romano and Wolf (2005) was not read, so the evidence page states this step as
a derivation.

### 2.2 API

```python
variable_importance(
    data, *, outcome, candidates, covariates, estimand="ate", estimator=None,
    adjust_for_other_candidates=True, adjustment="max_t", multiplier_draws=10_000,
    multiplier_seed=0, delta=None, weights=None, weights_type="probability",
    weights_estimated=False, id=None, keep_fits=True, protocol=None,
)
```

- `adjustment : {"max_t", "bh"}`, default `"max_t"`. `"max_t"`: the step-down max-T above,
  controlling the FWER. `"bh"`: Benjamini-Hochberg as today, whose FDR claim reads experimental.
- `multiplier_draws : int`, default 10,000, at least 1,000. Read only under `"max_t"`.
- `multiplier_seed : int`, default 0. The result is deterministic for a given seed.
- `variable_importance_plan` takes `adjustment` too and refuses what the run refuses. The draws fit
  no model, so the plan's fit count does not change.

`VariableImportanceResult` fields (frozen dataclass, numpydoc `Parameters`):

| field | type | meaning |
| --- | --- | --- |
| `method` | str | `"step-down max-T"` or `"Benjamini-Hochberg"` (exists today; the default value changes) |
| `error_rate` | `Literal["fwer", "fdr"]` | what the adjusted p-values control |
| `correlation` | ndarray (m × m) or None | R̂ in entry order under `"max_t"`, `None` under `"bh"` |
| `multiplier_draws`, `multiplier_seed` | int or None | as passed under `"max_t"`, `None` under `"bh"` |
| `adjustment_support` | `Support` | the label of the multiplicity claim (§8); a property, documented under `Attributes` |

`VariableImportanceEntry.adjusted_pvalue` and `to_frame()`'s `p_value_adjusted` keep their names.
Entries stay sorted by adjusted p-value. Per the compatibility rule, there is no alias and no
migration: the default changes, and callers, tests and docs change in the same PR.

**Summary wording** (`_summary/vocabulary.py`; the header line "Adjustment" exists):

- Header: `Adjustment: step-down max-T, 12 tests (family-wise error)` or
  `Adjustment: Benjamini-Hochberg, 12 tests (false discovery rate)`.
- Note `multiple_testing` for max-T: "The adjusted p-values control the family-wise error rate,
  the chance of any false finding among the {count} tests. They use the correlation of the
  candidates' fits, and they also bound the false discovery rate. The intervals and the unadjusted
  p-values are each candidate's own."
- A new note `multiple_testing_bh` for BH replaces today's text at `vocabulary.py:4015-4018`: "The
  adjusted p-values aim at a false discovery rate over the {count} tests (Benjamini-Hochberg). No
  theorem guarantees that rate for two-sided tests that share rows, and correlated two-sided tests
  can exceed it, so this claim is experimental. adjustment='max_t' controls the family-wise error
  rate instead." This is the X124-type message change review finding 9 names, folded into this
  PR.
- When `adjustment_support` is experimental, the note adds its reason, as the per-estimate notes
  do.

**Refusals**, raised before the first fit wherever the configuration decides them, so the plan
raises them too:

| case | refusal | why |
| --- | --- | --- |
| `adjustment` not in `{"max_t", "bh"}` | `ValueError` | |
| `multiplier_draws < 1000` | `ValueError` | the Monte Carlo error of p̃ at 0.05 would exceed 0.007 |
| `"max_t"` with `weights_estimated=True` | `CapabilityError` (`INFERENCE_GAP`), alternative: "Pass known weights, or adjustment='bh' (experimental)." | the curves omit the weight-estimation term (status `estimated_weight_plugin`), so Σ̂ misses a component of the joint law; the theorem needs consistent curves |
| `"max_t"` with any row whose `reference_df` is set (fewer than 40 clusters, or a clustered fold-evaluated fit) | `CapabilityError` (`INFERENCE_GAP`), decided after the fits (the first point where the reference is known) | the theorem is asymptotic in the number of independent units; with few clusters neither CCK nor DvdLP applies, and a t-reference p-value has no Gaussian joint law |
| `"max_t"` when Σ̂ is not positive definite (a row with zero curve variance, or two identical rows) | `CapabilityError`, naming the rows | R̂ has no Cholesky factor; two identical candidates are one test |
| a mixed covariance rule across rows | the existing `estimate_covariance` refusal | |

Covered by the theorem, but with no study cell, so they run and their `adjustment_support` reads
experimental (§8): clustered `id=` with at least 40 clusters (the cluster as the unit is a
listed natural extension, `guide/science.md`), fixed `weights=`, `delta=`, `estimand="rr"` (log
scale), stopping-rule fits (`rule_widened`; their p-values are conservative and stay so), and
flexible learners. BH runs under all of these, as today, with its experimental label.

The joint curves need the fits on the same rows. Section 1 shows that they are, under both
`keep_fits` settings. The PR adds a guard that every entry's curve has length n and the same
cluster codes, which raises `RuntimeError` if a later change breaks this.

### 2.3 Fast-tier tests in the code PR

- Identity: the step-down equals a brute-force implementation (an explicit loop over steps on a
  fixed draw matrix) to `rtol = 1e-12`. A 2-row case with known R matches `scipy.stats`
  bivariate-normal probabilities within Monte Carlo error.
- Deliberate mutations, each of which must change a fixed-seed result: drop the running maximum,
  drop the floor at p_j, use the identity correlation (it must reproduce Šidák-step-down), and use
  a single step instead of step-down.
- Each refusal, plus the plan's identical refusals; `keep_fits=False` gives the same p̃.
- The BH path unchanged (`tests/unit/test_variable_importance.py:27` keeps passing).

## 3. Outcomes and the BH claim (B1, B2)

**B2. Definition.** Outcome (A) for a procedure means a theorem that covers every correlation
matrix of two-sided Gaussian statistics at fixed m, with both signs allowed, and that carries to
asymptotically normal estimated statistics. A partial result counts as (B): PRDS or MTP2
structures only, m = 2 only, or a known-Σ result. The test was written before the reading landed,
and the reading now decides it:

| procedure | outcome | basis (`sources.md`) | label of its error-rate claim |
| --- | --- | --- | --- |
| step-down max-T (FWER) | (A) | CCK Thm 5.1 (any dependence, Comment 5.1); DvdLP Part II Thms 1, 3, 6 | `supported` on the covered key once the study passes (§8) |
| BH (FDR) | (B) | no theorem; PRDS proven only for one-sided nonnegative correlation (BY 2001 Thm 1.2, Case 1; Sarkar 2002); Dobriban (2026) Thm 1 counterexample | `experimental`, always |
| BY (FDR) | (B) for the shipped claim | BY 2001 Thm 1.3 holds for the limit law; the step to estimated p-values is this project's derivation (§3a), not a published theorem | not shipped; report-only cell |

**B1. Which laws stress BH.** The study's laws were checked against the known BH guarantees by the
Karlin-Rinott sign-balance test of MTP2 for |Z| on the exact R (`probes/frustrated.py`). Where
|Z| is MTP2, the two-sided p-values are PRDS and BY 2001 Theorem 1.2 covers BH. The review cites
Karlin-Rinott and Abdel-Hameed-Sampson, and `sources.md` §1.1 (BY Case 3) gives the all-null MTP2
case, so this reading follows the sources.

| law | full \|Z\| MTP2 | null sub-vector MTP2 | BH status |
| --- | --- | --- | --- |
| `independent_null` | yes | yes | PRDS-covered (the Z contrasts have ρ = 0.33) |
| `independent_mixed` | no | yes | nulls independent of the non-nulls: BY Case 3 |
| `negative_pairs_null` | yes | yes | PRDS-covered (independent 2 × 2 blocks) |
| `nulls_beside_signals` | no | yes | **outside** every known guarantee |
| `dobriban_like` (new) | no | yes | **outside** every known guarantee; the counterexample's sign pattern at m = 12 |
| `collinear_pair` (new, reported) | yes | yes | PRDS-covered |

So `nulls_beside_signals` and `dobriban_like` are the only laws outside known BH guarantees. The
law family cannot produce a BH counterexample at m = 12. The Gaussian oracle gives BH FDR at or
below q·m0/m on every law. Triangles of mutually associated candidates (not MTP2) reach only
|ρ| ≤ 0.17. Mixed-sign triangles (J = −2, −2, +2) reach ρ = 0.23, 0.23 and −0.20, and their oracle
FDR equals q (`probes/frustrated.py`). Dobriban's excess appears from m ≈ 10⁴ and is
4% of q certified (16% in the limit by the source reader's float computation). A TMLE-level study
at m = 12 cannot resolve it, and `sources.md` §5 says the same. The evidence page says this
plainly and does not claim that BH was stress-tested into failure. The pairs laws are labelled
"dependence covered by PRDS for BH". For max-T they are ordinary laws with strong correlation,
where max-T's use of R̂ matters.

## 4. Data-generating laws

### Construction (unchanged from rev 1, review-checked)

`probes/vi_law2.py`. W ~ N(0, 1). Ten binary candidates X1..X10 and Z ∈ {0, 1, 2} follow a
pairwise log-linear law given W:

P(x, z | W) ∝ exp( Σ_j x_j (a_j + 0.5 W) + z (−0.3 + 0.4 W) + d_z[z] + Σ_{j<k} J_jk x_j x_k + Σ_j K_j x_j z ), d_z = (0, 0, −0.5).

Every conditional is a main-terms logit (multinomial for Z) in W, the other candidates and Z as a
number. The outcome is Y ~ Bernoulli(expit(−0.4 + Σ β_j X_j + β_z Z + 0.8 W)). `LogisticRegression`
is therefore correctly specified for all four learner roles, and at any C it is the exact
parametric class (`src/cleverly/_support.py:625-649`; review Q4). Sampling enumerates the 3,072
states.

Truths and the exact efficient-IC covariance come from enumeration plus 40-node Gauss-Hermite
quadrature: Σ_jk = E[H_j H_k Q(1−Q)] + Cov(plug-in contrasts), with the cross term zero. The
review confirmed the truths by a 10⁶-row Monte Carlo and the ρ of the pairs by 600 real fits.
Null truths are exactly 0. The "Gaussian oracle" applies a procedure to N(μ_n, R) draws on the exact R. It
supplies planning values and the oracle columns of the evidence page.

Sign rule: positively associated candidates (J > 0) give negatively correlated statistics (the OLS
analogue, −partial correlation), and J < 0 gives positive ones. The two Z contrasts share the
reference arm, so ρ ≈ +0.33 in every law.

### The six laws (m = 12 rows each: X1..X10, `ate[1.0 vs 0.0]`, `ate[2.0 vs 0.0]` of Z)

| law | non-null rows | dependence | m0 | oracle max-T FWER (α = .05 / .10) | oracle BH FDR (q = .05) | role |
| --- | --- | --- | --- | --- | --- | --- |
| `independent_null` | none | J = K = 0 | 12 | 0.0502 / 0.1001 | 0.0514 | calibration: FWER → α under a complete null |
| `independent_mixed` | X1..X3 β = +0.6, X4 β = −0.6, Z β_z = 0.35 | J = K = 0 | 6 | 0.0488 / 0.0974 | 0.0251 | power, a negative effect, signals of mixed strength |
| `negative_pairs_null` | none | five pairs, J = +3 (ρ = −0.51) | 12 | 0.0513 / 0.1009 | 0.0505 | calibration under strong negative correlation |
| `nulls_beside_signals` | X1..X3 +0.6, X4 −0.6 | null pairs at J = 3, each signal tied to a null at J = 1.5, Z tied to X1 (K = 0.6); ρ from −0.43 to +0.44 | 8 | 0.0522 / 0.1049 | 0.0342 | correlated nulls confounded by signals; outside BH guarantees |
| `dobriban_like` | X1, X2 β = 0.36 (μ = 2.35); X3, X4 β = 0.65 (μ = 4.21) | nulls X5..X10 mutually J = −1 (null-null ρ up to +0.29); each signal tied to every null at J = +1.0 (null-signal ρ = −0.16); a centring | 8 | 0.0454 / 0.0881 | 0.0339 | the Dobriban sign pattern at m = 12: positive null-null ρ, negative null-signal ρ, moderate effects (2 to 4.4 SE) |
| `collinear_pair` | X1 β = 0.6 | X1, X2 at J = 6 (corr(X1, X2) ≈ 0.9; null-signal ρ = −0.67) | 11 | 0.0471 / 0.0930 | 0.0393 | **reported**: positivity stress (`sources.md` §4, §5.3); the 0.1% propensity quantile is 0.012, below the default g-bound 0.0147 |

(μ values and oracle figures: `probes/maxt.py` at n = 2,000, 8,000 to 20,000 datasets. The design
test recomputes them at the declared n = 4,000.)

Positivity: the 0.1% quantile of the conditional propensities is 0.014 to 0.039 on the five gated
laws (`propensity_quantiles`). The default `g_bounds="auto"` is 5/(√n log n), which is 0.0147 at
n = 2,000 and 0.0095 at n = 4,000. It rarely binds on the gated laws and does bind on
`collinear_pair`, which is why that law is reported only.

`positive_pairs_null` (rev 1) is dropped. It is PRDS-covered for BH and adds nothing for max-T
beyond `negative_pairs_null`, and `dobriban_like` takes its slot.

### `adjust_for_other_candidates=True` (unchanged), and the adjustment witness

Every gated cell uses `True`, under which the null rows are exact nulls of the declared estimand
(the controlled ATE; `sources.md` §4 confirms the parameter and its standard influence curve, with
an interior null). The `False` refit on `nulls_beside_signals` stays, re-described per review
finding 5. It is an **estimand witness**, not an FWER failure control: under `False` the
"discoveries" of the confounded nulls are true discoveries of that run's own W-only-adjusted
estimand. The design test computes the `False` truths exactly by enumeration (the W-adjusted risk
difference for each candidate). The page publishes them with the run's estimates and coverage
against those truths, and the rejection rate of the rows whose `True` truth is 0. Probe:
rev 1 `mut.py` gave 0.31 of rejections on those rows at q = 0.05.

## 5. Estimand

ATE only, a risk difference on a binary outcome. No ratio: `"rr"` is a separate run and family
whose log-scale test adds no multiplicity structure, and the per-estimate rows already list the
`derived` kind (`_support_rows.py:196-197`). `"rr"` under max-T runs with an experimental label.

## 6. Configurations and sample size

| configuration | estimator | reader page |
| --- | --- | --- |
| `in_sample` | `TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=2000), treatment_learner=LogisticRegression(C=1e6, max_iter=2000), cross_fit=False, simultaneous=False, random_state=0)` | user guide example |
| `cross_fitted` | the same learners with `n_folds=5` | `ranking-exposures.ipynb` (5 folds, `LogisticRegression()`, same parametric class) |

The scenarios are law × configuration: 6 × 2 = 12, of which 10 are gated and 2 (`collinear_pair`)
are reported. Each `__cross_fitted` scenario maps to its law's `__in_sample` scenario in
`scenario_seed_owners`, so both configurations fit the same samples. Every scenario uses
`covariates=["W"]`, all 11 candidates and `keep_fits=False`.

**n = 4,000** (one n for the record). At n = 2,000, the rev-2 probe (`probes/maxt_pilot.py`,
400 replicates, in sample) found that the null rows of `nulls_beside_signals` reject at a pooled
0.0616 at α = 0.05, and max-T's FWER was 0.080 (`dobriban_like`: 0.070). That is finite-sample
liberality of the per-candidate test on the rows tied to signals. At n = 4,000 the same law gave
pooled size 0.0509 and FWER 0.050 (`dobriban_like` 0.037 / 0.090). The planning FWER at n = 2,000
would put the 1.5α ceiling (§7) at a pass probability near 0.3, so n moves before any
declaration. This is design, not gaming, because nothing is declared yet. The declared pilot
(§9) runs at n = 4,000 and confirms it. If the pilot's pooled planning FWER on a gated law still
gives a family pass below 0.95 at R ≤ 4,800, the row thread stops and reports to the
coordinator before any declaration. It does not raise n again by itself.

## 7. Cells, margins and gates

The FWER of a replicate is 1{V ≥ 1} on `p_value_adjusted ≤ α`, for α ∈ {0.05, 0.10}. The margin is
δ = 0.5, relative.

| family | cells (× 2 configurations) | role | statistic | gate | accounting |
| --- | --- | --- | --- | --- | --- |
| `fwer_calibration` (new) | `independent_null`, `negative_pairs_null` × α | positive | rejection-of-any rate, Clopper-Pearson 99% | interval inside [α(1 − δ), α(1 + δ)]: the complete-null FWER equals α in the limit, by the theorem with the step-down's first step | S3 support |
| `family_wise_error` (new) | `independent_mixed`, `nulls_beside_signals`, `dobriban_like` × α | positive | as above | upper bound ≤ α(1 + δ) | S3 |
| `family_wise_error` controls | `unadjusted` (raw p ≤ α) and `shrunken_se` (t/0.8, then the same step-down on R̂) on the 2 complete-null laws × α | control | as above | lower bound > α(1 + δ) | S3 |
| `power` (existing) | rows with oracle max-T power ≥ 0.90 at α = 0.05: X1..X4 and Z:2 of `independent_mixed`, X1..X4 of `nulls_beside_signals`, X3, X4 of `dobriban_like` (11 rows) | positive | rejection rate | lower bound ≥ 0.80 (`MINIMUM_POWER`) | S3 |
| `power` control | `one_sided` (one-tail p from the shipped statistic, then max-T) on X4 (β < 0) of `independent_mixed` and `nulls_beside_signals` | control | rejection rate | upper bound < 0.80 | S3 |
| `interval_calibration` (existing, with `calibration_controls`) | X1 (the signal tied to Z and a null) and X5 (a null tied to a signal) of `nulls_beside_signals` | positive, with derived `shrunken_se_control` and `noise_control` | SE ratio (S5) and coverage (S2) | SE-ratio 99% interval in [0.93, 1.07] and coverage in [0.92, 0.98] (`Margins.calibration_*`) | S5, S2 |
| report-only, BH | every law × config × q ∈ {0.05, 0.10}: FDR (mean FDP), P(FDP > 0), P(FDP > q), P(FDP > 2q), FDP quantiles 0.5 / 0.9 / 0.95 / 0.99, power; beside the oracle FDR and q·m0/m | `diagnostic` | bootstrap 99% on the mean FDP | none | none |
| report-only, BY | the same on BY | `diagnostic` | | none | none |
| report-only, max-T | FDR of max-T (≤ its FWER by construction), moderate-row power (Z:1 of `independent_mixed`, X1, X2 of `dobriban_like`), and every cell of `collinear_pair` | `diagnostic` | | none | none |
| report-only | empirical correlation of the statistics against the exact R; mean ‖R̂ − R‖ per law | `diagnostic` | | none | none |

Per-candidate coverage (C2) is gated by the primaries on every row of every scenario (review
finding 10: no duplicate floor cells). The default `Margins()` apply: standardized bias ≤ 0.25 SD,
coverage 99% lower bound ≥ 0.90 and SE ratio in [0.80, 1.20], at R_primary = 1,000. The
`interval_calibration` cells add the tight band where adjustment for correlated candidates matters
most. `collinear_pair` primaries are `reported_scenarios`.

Rows of the three-level candidate in `cross_fitted` scenarios have no per-estimate support row.
None of their cells is gated, and the sizing counts none of them (B3). They stay in the max-T
family, because the shipped procedure adjusts them.

Derived controls use the shipped arithmetic (review finding 8). `shrunken_se` and `one_sided`
are built from each row's `wald_test()` statistic with its `residual_margin`, never from
2Φ(−|ψ̂/SE|).

Gates read by code on every replicate, where a failure stops the run:

- identity: max-T recomputed in the study module by an independent loop on the stored draws equals
  cleverly's `p_value_adjusted` (`rtol = 1e-12`). BH and BY recomputed by an independent rank loop
  equal `_bh_adjust` on the same raw p and the BY formula. scipy's `false_discovery_control`
  cross-checks when scipy ≥ 1.11 is installed (the floor is 1.10);
- shape: 12 rows, with parameter names `ate` (×10), `ate[1.0 vs 0.0]` and `ate[2.0 vs 0.0]`, every
  estimate inferential, and every curve of length n.

Stored per row and replicate in `property-replicates.parquet`: ψ̂, SE, `residual_margin`, raw p,
max-T p̃, the BH value, and the replicate's R̂ (66 upper-triangle entries in a side column). Then BY,
or any later adjustment, can be recomputed by a re-summary without a refit, though not certified
that way (B4, §10).

### Why these margins

FWER at α is the claim the theorem makes. δ = 0.5 matches rev 1's FDR margin, and the review
answered keep (finding 6). At R = 3,200 the complete-null band passes with probability ≥ 0.995
per cell at FWER = α, and it fails a 50% relative inflation. The BH ceiling q·m0/m·(1 + δ) of
review finding 6 is published as a reference line on the BH report cells, with no gate, because
BH is report-only now.

## 8. Support rows (minimal change, review finding 9)

No new support kind, family or `FAMILY_THEORY` key:

- **`variable_importance_support(...) -> Support`**, a function in `cleverly/variable_importance.py`
  modelled on `continuous_survival_support` (`src/cleverly/survival/result.py:293`). It is exposed
  as `VariableImportanceResult.adjustment_support`. It reads `supported` with evidence
  `("variable-importance",)` exactly when all of these hold:
  - `adjustment="max_t"`;
  - engine `TMLE`, binary outcome, `estimand="ate"`, `adjust_for_other_candidates=True`;
  - no `id=`, `weights=` or `delta=`;
  - at most 12 rows;
  - in sample: candidates binary or three-level;
  - cross-fitted (stacked, 5 folds): **binary candidates only (B3)**;
  - **and every entry's own `estimate.support.label == "supported"` (B3, as `combine_support`
    reads)**.

  Otherwise it reads `experimental`, with every reason that applies, such as "Benjamini-Hochberg
  has no theorem for two-sided tests that share rows, and correlated two-sided tests can exceed
  its rate (sources: Dobriban 2026)", "no registered study covers clustered data under
  adjustment='max_t'", "a candidate's own estimate is experimental", or "more than 12 rows".
- **`EXEMPT_STUDIES["variable-importance"]`** (`_support_rows.py:7150`), naming that function as
  the record of what the study licenses, in the form of the `continuous-time-survival` entry
  (`:7320-7324`).
- **`docs/technical-reference/evidence.md`**: one row for the max-T adjustment. Its theorem anchor
  is CCK Theorem 5.1 and DvdLP Part II Theorems 1, 3 and 6, with the studentization and
  p-to-quantile steps marked as derivations. Its instruments are the identity and mutation tests of
  §2.3 and the Gaussian-oracle fast test on the exact R of one law. The BH and BY identity check is
  listed on the same row as a deterministic instrument, whatever the theorem says.
- Per-estimate rows: no change (`T01.binary`, `T08`, `T02.binary` stay as they are).

| outcome of the study | `adjustment_support` on the covered key |
| --- | --- |
| every gated cell passes | `supported` |
| a gated cell red, diagnosed finite-sample (no defect) | `experimental`, with the measured interval in the reason, the cell under `reporting` with an owner row; declared now, before the pilot |
| a gated cell red from a defect | fix, fresh declaration, rerun of the affected cells (red-cell rules) |
| `adjustment="bh"`, any study result | `experimental` (no theorem; outcome B) |

## 9. Replication counts and sizing

The rule: the smallest multiple of 400 whose family-wise pass probability (the product over gated
cells of per-cell pass probabilities at planning values) is ≥ 0.95. Primaries ≥ 1,000, one n.

- **Planning values.** FWER and power per row come from the Gaussian oracle (`probes/maxt.py`;
  values in `probes/plan_rev2.json`). Each FWER cell gets its own binomial pass calculation:
  band or ceiling, Clopper-Pearson 99%, `probes/sizing2.py`. Interval calibration uses the
  project's SE-ratio pass curve (0.16 at 800, 0.80 at 1,600, 0.95 at 2,400; `guide/studies.md`),
  fitted as a normal ratio with κ = 0.756, times the coverage band at 0.95.
- **Declared design test.** The test replaces the common coverage value with per-row pilot
  readings shrunk and propagated by `band_t_reference.family_pass(..., pooled=True)`
  (`tests/studies/band_t_reference.py:340-378`; review finding 7). The cross-fitted rows are
  planned from their own pilot rows, and the FWER planning values move to the pilot's pooled
  readings at n = 4,000 where these exceed the oracle. The test also computes the controls' pass
  probabilities.

Provisional sizing (58 gated cells per configuration, 116 in all):

| planning coverage | R = 2,800 | **3,200** | 3,600 |
| --- | --- | --- | --- |
| 0.950 | 0.890 | **0.957** | 0.985 |
| 0.945 | 0.878 | **0.952** | 0.983 |

The 4 interval-calibration cells bind (0.980 each at 2,800). So: `R_property = 3,200` per gated
scenario (provisional until the pilot), `R_property = 1,000` for the reported `collinear_pair`,
`R_primary = 1,000` per scenario, the adjustment witness at 1,000 per configuration (paired with
the first 1,000 property draws of `nulls_beside_signals`), and the declared pilot at 800 per
scenario.

## 9a. Rev 3: sizing after the pilot

**What stopped the declaration.** The pilot (800 per scenario at n = 4,000; committed as
`tests/studies/variable_importance_pilot.csv`) gave no R up to 4,800 with a family pass of 0.95
(0.834 at 4,800). Every FWER, power and control cell sizes by R = 3,600. The single binding cell
was `interval_calibration/X1` in sample: the pilot read coverage 0.935 and SE ratio 0.949 there,
and rev 2's rule plugged in the coverage while still planning the SE ratio at 1.

**Diagnosis** (`probes/coverage_rev3.py`, 3,200 fresh draws per configuration of
`nulls_beside_signals` on the probe stream `probe/rev3-coverage`, disjoint from every study
stream; per-row summary `probes/coverage_rev3_summary.csv`):

| configuration | row | coverage (SE) | SE ratio | standardized bias |
| --- | --- | --- | --- | --- |
| in sample | X1 | 0.943 (0.004) | 0.981 | −0.01 |
| in sample | X5 | 0.939 (0.004) | 0.982 | −0.02 |
| in sample | all 12 rows | 0.939 to 0.953 | 0.974 to 1.014 | ≤ 0.03 |
| cross-fitted | X1 | 0.949 (0.004) | 1.004 | −0.01 |
| cross-fitted | X5 | 0.951 (0.004) | 1.013 | −0.03 |
| cross-fitted | all 12 rows | 0.947 to 0.960 | 0.997 to 1.042 | ≤ 0.03 |

The pilot's 0.935 was mostly noise (its SE is 0.009). What remains is a small in-sample SE
shortfall: the in-sample SE ratios average 0.991 over the 12 rows (0.974 to 1.014; X1, X4, X5
and X10 near 0.98), against 1.016 cross-fitted. Its mechanism is measured, not isolated; the
n-scaling check below tests whether it shrinks with n as a finite-sample effect should.

**n-scaling check** (same probe, in sample, 3,200 draws at each n on the streams
`probe/rev3-coverage/n<N>`; `probes/coverage_rev3_nscaling.csv`):

| n | mean SE ratio over 12 rows | mean coverage | X1 SE ratio | X5 SE ratio |
| --- | --- | --- | --- | --- |
| 2,000 | 0.985 | 0.945 | 1.004 | 0.991 |
| 4,000 | 0.991 | 0.947 | 0.981 | 0.982 |
| 8,000 | 0.993 | 0.947 | 0.978 | 0.980 |

The mean shortfall falls with n (1.5%, 0.9%, 0.7%), slower than 1/n, and a single row's ratio
moves by about ±0.012 from noise, so X1 is not singled out (it reads 1.004 at n = 2,000). This is
consistent with a finite-sample shortfall of the in-sample variance estimate, without isolating
its mechanism, and it does not point at a defect. It is the starting point of any red-cell
diagnosis below. Both
the coverage and the SE ratio sit well inside the gate bands ([0.92, 0.98] and [0.93, 1.07]), so
this is not a departure from the cell's claim, and no estimator or gate changes. The cell is
correct as declared; it only needs enough R to resolve a ratio of 0.975 inside a band whose edge
is 0.93.

**The rule, from `guide/studies.md` ("Calibration budgets across arms").** An arm is a
(configuration, calibration row) pair: four arms.

1. Size every gated cell with the calibration arms at target (coverage 0.95, SE ratio 1, the
   pilot's largest kappa). This gives R = 3,600 (pass 0.969).
2. Any arm whose plug-in pass at that R is below 0.90 needs a pilot extension before the
   declaration. On the committed pilot: X1 in sample 0.165, X1 cross-fitted 0.652, X5
   cross-fitted 0.772. `declared_replicates` now raises with this list.
3. **Pilot extension** (runner brief 1b): `nulls_beside_signals`, both configurations, 4,000
   fresh draws, replicates 800 to 4,799 on the new stream `variable-importance/pilot-extension`.
   It leaves out the pilot's 800 draws, which were selected for reading low (review rev 3, S3).
   4,000 draws per arm meets the 3,000-draw rule for reading a coverage ("Coverage readings").
   It writes `tests/studies/variable_importance_pilot_extension.csv` in the pilot's format.
4. With the extension, the four arms are sized by the **arm-pooled predictive rule**: the
   coverages, and separately the SE ratios, are pooled by a normal-normal model with tau at its
   one-sided 80% Q-profile upper bound (the `band_t_reference` pooling), **within each
   configuration** (two arms per pool): in-sample SE ratios sit systematically below
   cross-fitted ones, so the configurations are not exchangeable (review rev 3, S1),
   each arm's planning value is drawn from the predictive law (SE-ratio variance kappa²/4,000
   per arm, with the arm's own kappa), then the study's Monte Carlo noise is drawn, and a draw
   passes when every arm's CP coverage interval lies in [0.92, 0.98] and its SE-ratio interval
   in [0.93, 1.07] (`calibration_pass`, 40,000 draws). The guide's condition for this rule holds:
   the predictive SD of each arm's SE ratio at 4,000 draws is about 0.011, a sixth of the band's
   half-width. The other cells keep rev 2's planning (FWER at the largest of oracle, pilot and
   extension readings; power at the oracle). **The 120 gated primary coverage floors** (10
   gated scenarios × 12 rows, 99% CP lower bound ≥ 0.90) join the product, planned at 0.946 in
   sample and 0.952 cross-fitted (the probe's row means, rounded down; review rev 3, B1). The
   family pass is the product of all of these.
5. The smallest multiple of 400 up to the raised ceiling of 8,000 with family pass ≥ 0.95 is the
   declared R. **If none, the thread stops and reports to Eric** with the readings and the R
   each option needs. It does not raise the ceiling, change n, drop a cell or move a margin by
   itself. The chance of a stop, on readings like the probe's, is about 0.13 (review rev 3, S3).

**Primaries: R_primary = 1,600** (was 1,000). At 1,000 the 120 primary floors alone fail with
probability 0.12 at the probe's in-sample coverage; at 1,600, 0.0002. The guide's "1,000 or
more" is a floor, not a size.

**Expected R.** On the probe's fresh readings alone the rule gives R = 5,600; on probe plus
pilot (4,000 draws per arm) it gives 6,800 (pass 0.956; 6,400 fails). Pooling across all four
arms would give 6,000 and no pooling 7,200. Pooling within configuration is the guide's rule
applied to exchangeable arms only, and it propagates each arm's measured uncertainty. The
extension decides the number; **5,600 to 6,800** is the forecast.

**Red-cell reading, declared before the run (review rev 3, S2).** The guide's reading applies
unchanged ("Red cells"): a red calibration cell is a finite-sample red only when the 99%
interval of its SE ratio contains 1, its coverage is consistent with 0.95, and the diagnosis
finds no defect; it then goes to `reporting` with an owner. Any other red calibration cell is a
defect suspect, and an unfixed defect never ends as an owner row. Because the in-sample arms'
true SE ratio is near 0.98, an in-sample arm red on its SE ratio would have an interval that
excludes 1, so it is a defect suspect. Its diagnosis starts from this section's readings and the
n-scaling check, and asks whether the in-sample variance estimator of `TMLE` (not the max-T
step) is at fault. A defect found there is fixed in the estimator under a fresh declaration; the
max-T label's outcome follows §8. A red FWER, power or primary cell is read by the same rule:
diagnose, fix a defect, never move a margin or buy replications after the run.

**Other rev-3 changes, all result-neutral for the pilot:**

- The replicates record is split into `variable-importance-replicates-in-sample.csv` and
  `…-cross-fitted.csv` (`REPLICATES_FILES`). At R = 6,000 one file would be about 115 MB, over
  GitHub's 100 MB limit; each half is about 58 MB.
- `MAXIMUM_REPLICATES` 4,800 → 8,000; `PRIMARY_REPLICATES` 1,000 → 1,600; the declared-run CPU
  ceiling 35 → 50 vCPU-hours.
- The design test drops rev 2's "no pilot yet" assertion (the pilot is committed) and gains:
  the extension trigger on the committed pilot, the pooled rule's R on probe-like readings
  (6,800; 6,400 fails), pooled above unpooled, a stop when the arms' SE ratio is 0.945, the
  primary factor (1,600 fits, 1,000 does not), the seed distinctness over the extension stream,
  and the split record.

**Compute at R = 6,800, R_primary = 1,600** (per-run costs of §12; review rev 3, N1): about 31
vCPU-h, ≈ 39 with 25% overhead, about 10 hours of wall time on a 4-vCPU runner; at the 8,000
ceiling ≈ 44. Under 24 hours either way, so it runs in the cloud. The CSVs split by
configuration project to 59 MB each at 6,000 and 77 MB at 8,000, under the 90 MB stop. The
extension is 4,000 × 2 configurations ≈ 2.7 vCPU-h, about 45 minutes on 4 vCPUs.

## 9b. Rev 3.1: the declaration (2026-11-28)

**Extension 1** (brief 1b, `287cbcf8c`, 4,000 fresh draws) read cross-fitted X5 at SE ratio
1.040 and stopped the rule (best pass 0.72 at 8,000). At that reading's own uncertainty no R up
to 20,000 sized the family, so Eric chose a second extension. **Extension 2** (brief 1c,
`6098a9d86`, 8,000 fresh draws, replicates 800 to 8,799) reads:

| arm | coverage | SE ratio | kappa |
| --- | --- | --- | --- |
| X1 in sample | 0.9465 | 0.984 | 0.725 |
| X5 in sample | 0.9485 | 1.003 | 0.699 |
| X1 cross-fitted | 0.9506 | 1.001 | 0.731 |
| X5 cross-fitted | 0.9544 | 1.034 | 0.750 |

`nulls_beside_signals` FWER at α = 0.05 / 0.10 on the same 8,000 draws: 0.0546 / 0.1098 in
sample, 0.0446 / 0.0938 cross-fitted; it enters the planning as the largest reading.

The cross-fitted X5 arm's SE reads 3.4% high on 8,000 draws. It sits inside [0.93, 1.07] and
binds only because the band edge is 0.036 away; its mechanism is not isolated. Every arm is
inside both bands. **Declared reading of its likeliest red** (re-review S1b): if cross-fitted
X5 crosses the 1.07 edge, its SE-ratio interval excludes 1, so under the guide it is a defect
suspect, not a finite-sample red. Its diagnosis starts from these readings and asks whether the
fold-wise variance estimate of the per-candidate TMLE overstates the variance; a defect is fixed
in the estimator under a fresh declaration, and an unfixed one never ends as an owner row. The
same reading is in `tests/canonical/variable_importance/regenerate.py` (`013b36b86`).

**Declared R = 12,000** (`declared_replicates`, pass 0.954; 10,000 gives 0.930). Eric's choice
of 2026-11-28 covered R up to about 19,000, so `MAXIMUM_REPLICATES` is now 20,000. Changes in
the declaration commit:

- `DECLARED_REPLICATES = 12_000`; the design test checks it equals the rule on the committed
  pilot and extension.
- The replicates record is split by configuration and law (12 files, each about 24 MB at
  12,000); one file per configuration would be about 115 MB.
- The run's CPU ceiling is 75 vCPU-hours.

**Compute**: properties 12,000 × 5 gated laws × (0.79 + 1.6) CPU-s ≈ 39.8 vCPU-h;
`collinear_pair` 0.7; primaries 1,600 × 6 laws ≈ 6.4; witness 0.7; summaries 0.5; total ≈ 48,
≈ 60 with 25% overhead, about 15 hours of wall time on a 4-vCPU runner. Under 24 hours, so it
runs in the cloud (brief 2). The pre-run smoke projects each replicates file at 21.6 to
23.4 MB and `property-replicates.parquet` at 35 MB.

## 10. Method switches (B4)

Any later change of the shipped adjustment (BH to BY, max-T to another procedure, or a change of
the max-T statistic, studentization or draws) is result-determining. Its PR declares the new
procedure's cells `positive` on a **fresh property stream**: a new label, for example
`stream_seed(STUDY, "property_sample/<procedure>", law, r)`. It regenerates them there, and it
never certifies on the draws that motivated it. This study's BH and BY cells stay `diagnostic`
forever. The choice between procedures is made on theory (§3), never on this study's readings.
Stored p-values and R̂ let a re-summary show what another procedure would do on these draws. Such a
re-summary is descriptive and licenses nothing.

## 11. Seeds

Entropy unused anywhere under `tests/`: `seed = 2026112601`, `resampling_seed = 2026112602`.

| stream | derivation | used by |
| --- | --- | --- |
| primary samples | `replicate_seed(STUDY, "<law>__in_sample", r)`; `__cross_fitted` mapped by `scenario_seed_owners` | primaries |
| property samples | `stream_seed(STUDY, "property_sample", "<law>", r)` | both configurations and the adjustment witness (paired) |
| declared pilot | `stream_seed(STUDY, "variable-importance/pilot", "<law>", r)` | pilot only |
| max-T draws inside a fit | `multiplier_seed=0`, the API default, the same in every fit | the shipped procedure as a user runs it |
| derived max-T controls | the same draws as the fit (re-drawn from `multiplier_seed`) | `shrunken_se`, `one_sided` |
| FDR bootstrap (report cells) | `stream_seed(STUDY, "fdr_bootstrap", "<scenario>", "<q>", "<procedure>")` | BH, BY, max-T FDR intervals |
| Gaussian oracle | `stream_seed(STUDY, "gaussian_oracle", "<law>", "<n>")` | planning values, oracle columns |
| sizing | `stream_seed(STUDY, "sizing")` | design test |
| reserved for switches (§10) | `stream_seed(STUDY, "property_sample/<procedure>", ...)` | none in this study |

A fixed `multiplier_seed` across replicates is correct here: the procedure under test is the
shipped one at its default, and the replicate's data vary. The review checked 27,000 seeds with no
collision. The design test asserts distinctness over every pilot, property and primary key. It
asserts that the record's entropy appears in no other `StudyRecord` and in no module-level
`PILOT_SEED` constant (review finding 12). The two existing `PILOT_SEED` collisions the review
found (`20261115`, `20261131`) are reported to their owners, not fixed here.

## 12. Compute estimate

Timings on this 4-vCPU cloud container, threads pinned to 1:

| item | measured |
| --- | --- |
| one candidate fit, in sample, n = 2,000 | 0.039 s (0.42 s per 11-candidate run) |
| one candidate fit, 5-fold, n = 2,000 | 0.072 s (0.80 s per run) |
| one replicate end to end in a pool, in sample, n = 2,000, with the max-T step | 0.61 CPU-s (1,200 runs in 182 s on 4 processes) |
| the same at n = 4,000 | 0.79 CPU-s (800 runs in 157 s) |
| max-T step (R̂, 10,000 draws, step-down), m = 12 | 0.06 s |
| cross-fitted, n = 4,000 (scaled from the n = 2,000 ratio 1.9, review measured 1.6) | ≈ 1.6 CPU-s |

| phase | runs (in sample + cross-fitted) | cloud vCPU-hours |
| --- | --- | --- |
| declared pilot, 800 × 6 laws | 4,800 + 4,800 | 3.2 |
| primaries, 1,000 × 6 laws | 6,000 + 6,000 | 4.0 |
| properties, 3,200 × 5 gated laws + 1,000 × `collinear_pair` | 17,000 + 17,000 | 11.3 |
| adjustment witness, 1,000 per configuration | 1,000 + 1,000 | 0.7 |
| summaries, bootstraps (about 200 report cells × 10,000 draws), oracle | | 0.5 |
| **total** before overhead | | **19.7** |
| with 25% harness overhead | | **≈ 25** (brief ceiling 35) |

Local machine: the coordinator's conversion of 2026-11-26 (a local CPU-hour does about 1/3 of a
cloud vCPU-hour; unmeasured, review finding 13) gives about 75 local CPU-hours, roughly 5 hours
wall on 16 cores. On a 4-vCPU cloud runner the pilot takes about 1 hour of wall time and the
declared run about 5. No R is involved, so both go to cloud runners.

## 13. Registration (the study PR, after the code PR)

- `tests/studies/variable_importance_law.py`: the law, exact truths (both `True` and `False`
  adjustment), exact IC covariance, and the Gaussian oracle for BH, BY and max-T (from
  `probes/vi_law2.py`, `probes/maxt.py`).
- `tests/studies/variable_importance.py`: `StudyRecord(name="variable importance with step-down
  max-T adjustment", slug="variable-importance", n=4000, replicates=1000, scenarios={12 scenarios:
  12 estimands}, scenario_seed_owners=..., reported_scenarios={the two collinear_pair scenarios},
  seed=2026112601, resampling_seed=2026112602, reference=None, failure_bound={...: 0.01},
  publication_policy="gated", modules=("tests/studies/variable_importance.py",
  "tests/studies/variable_importance_law.py", "tests/studies/variable_importance_properties.py",
  "tests/studies/band_t_reference.py", ...framework modules as band-t-reference lists), property_cells=...)`.
  It also holds `draw_from_seed`, the fit, primary rows and `DECLARATION`.
- `tests/studies/variable_importance_properties.py`: the multi-cell property loop, the pilot entry
  point (`--pilot --raw <dir> --jobs J`, checkpointed per scenario and replicate under
  `<dir>/checkpoints/`, writing `tests/studies/variable_importance_pilot.csv` and printing the
  declared R), `--smoke` (the first 12 replicates of `independent_null__in_sample` and
  `nulls_beside_signals__cross_fitted` on the declared pilot stream, printing only; never into the
  committed directory), `DERIVED_CELLS` for `unadjusted`, `shrunken_se`, `one_sided` and the
  calibration controls, the adjustment witness as its own multi-cell key paired by replicate id,
  `summarize_properties`, `PROPERTY_RULES` (S3 for the FWER and power families, S5/S2 through
  `calibration_rule`), `FAILURE_BOUND = 0.01`, `PROPERTY_WITNESS`, and `DIFFERENTIAL_BUDGET = 200`
  with `differential_cells()` naming whole groups up front (review finding 11; the
  property-differential job is at 91% of its timeout).
- `tests/canonical/variable_importance/regenerate.py`: `run(variable_importance,
  variable_importance_properties, here=...)`, the declared-run form.
- `descriptions.py` entries for every scenario, estimand, family and cell, the identity and smoke
  check cells included. `clause-bindings.csv` rows for the two new families. `tests/docs_map.py`.
- Design test `tests/unit/test_variable_importance_design.py`: sizing from the committed pilot with
  pooled `family_pass`, oracle planning values at n = 4,000, seed distinctness, entropy check, and
  the identity of the in-module procedures.
- Comparator survey, all rejected:
  - R `tmle3` `tmle3_vim`: a one-tail p-value with BH (`sources.md` §4);
  - R `varimpact`: a data-adaptive CV-TMLE, a different estimand;
  - R `vimp` (Williamson et al.): a variance-based importance with a boundary null.

  No package found ships a joint-IC step-down over separate TMLE fits.

## 14. Evidence page outline

`docs/technical-reference/method-evidence/variable-importance.md`, H1 "Variable importance with
step-down max-T adjustment", family "Intervals, bands and the bootstrap". Its reader is a
statistician.

1. Claim and verdict: max-T FWER label, BH experimental and why, in one paragraph.
2. Procedure: one fit per candidate; R̂ from the joint curves; t_j from each row's p; Gaussian
   multipliers through their conditional law; step-down; floor; FDR ≤ FWER.
3. Theory: CCK Thm 5.1, DvdLP Part II Thms 1, 3, 6, the two derivation steps. BH: BY 2001 Thm 1.2
   and Case 3, Sarkar 2002, Dobriban 2026, and the MTP2 table of §3 (which laws are PRDS-covered).
   BY Thm 1.3 and the unpublished bridge.
4. Laws: construction, exact truths and R, the six laws, `True` versus `False` adjustment, and the
   adjustment witness with its exact `False` truths.
5. Configurations, n = 4,000 and why (the n = 2,000 liberality).
6. Gates and margins; the role table; the B4 rule.
7. Results: generated blocks for primaries, gated property verdicts, and the report table (BH, BY,
   max-T FDR and FDP distribution beside the oracle and q·m0/m). Values only through `claims.py`.
8. What the study cannot show: no BH counterexample at m = 12; Dobriban's regime is m ≈ 10⁴.
9. Limitations: binary outcome; m ≤ 12; parametric learners; no `rr`, clusters, weights, `delta=`,
   or `False` adjustment in the gated cells; cross-fitted three-level rows unlabelled.
10. Provenance.

Also: a grid row, an implementation-matrix row, `validation-methods.md#variable-importance`
rewritten for max-T and the BH label, `scope-and-refusals.md` rows for the new refusals,
`architecture-invariants.md:287` (the refusal order of `variable_importance`), and X125 leaving
`docs/roadmap.md`.

## 15. Reader pages after the run

They borrow the label by link (writing-for-readers, "Facts a reader page borrows").

- **`docs/user-guide/variable-importance.md`** (X114 a). Rewrite "The adjusted p-values". Default
  max-T: "the chance of any false finding among the rows stays at or below 5%", using how the fits
  move together. It is checked by a simulation study (link), and its label shows in the summary.
  `adjustment="bh"`: a false discovery rate that is unchecked and has a known failure for related
  two-sided tests. Update the code example's narration (the adjusted p-values change) and "Large
  runs" (`multiplier_draws`).
- **`docs/examples/ranking-exposures.ipynb`** (X122 d). Re-execute with the new default. Rewrite
  cells 17 and 29 for FWER. Replace cell 31's plans-repo citation
  (`reviews/notebook-review/probes/ranking-exposures/sweep.py`) with the study link. Cell 35
  gains the row "the adjusted p-values | variable-importance study | six laws, 12 rows, logistic
  learners, 5 folds". The notebook's second run (`adjust_for_other_candidates=False`) is outside
  the label, and its cell must say so. The five binary practices fit the cross-fitted key.
- **Technical reference**: `validation-methods.md#variable-importance`, `scope-and-refusals.md`
  and `inference.md` (if it lists adjustment methods).

## 16. Order of PRs and runs

1. **Code PR** (cleverly-tmle): the max-T adjustment, the API, refusals, summary wording,
   `variable_importance_support` with `adjustment_support`, the `EXEMPT_STUDIES` entry, the
   `evidence.md` row, fast tests, and the study modules **declared but not run** (record, law,
   properties, design test with the oracle planning values). The record holds a pending marker
   until its artifacts exist. Docs touched by the API change are updated, with the label reading
   experimental until the run. **This PR merges first.**
2. **Pilot** (runner brief 1), on the merged commit: commits `variable_importance_pilot.csv`.
3. **Declaration commit**: R from the committed pilot through the design test, and the margins
   frozen. A design re-review of the declaration.
4. **Declared run** (runner brief 2), then the **results and registration PR**: the artifacts, the
   evidence page, the grid, the matrix, and the label flip in `variable_importance_support`.
5. **Reader-page PRs**: the user guide (X114 a) and the notebook (X122 d), after step 4.

## 17. Open questions

1. **Pending registration.** The harness may not accept a declared but unregistered record in the
   code PR. If the registry refuses it, keep the study modules on the row branch until step 4, and
   keep `variable_importance_support` returning experimental for every configuration until then.
2. **Default change.** Making max-T the default changes every existing ranking's adjusted p-values
   (more conservative where many rows are non-null). The coordinator decided this. The release
   notes must say it.
3. **m ≤ 12.** The label covers what the study measures. Larger m (`sources.md` §5 suggests 5 to
   250) would need a block-structured law. Recommend a later row if users run large rankings.
4. **Pilot FWER at n = 4,000.** If the pilot still shows a liberal per-candidate test on the gated
   laws, it is a finite-sample property of the per-candidate Wald test, not of max-T. Recommend
   stopping to report rather than raising n again (§6).
