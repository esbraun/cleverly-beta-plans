# X125 design: registered study of `variable_importance`

Status: design draft, 2026-11-26. Nothing is declared, registered or run. Code read at
cleverly-tmle `origin/main` `d09c3ce2d` (worktree `/home/user/x125-plan`). The source verdicts
(`rows/X125/sources.md`) have not landed; section 2 states what each outcome changes. Probe
scripts are in `rows/X125/probes/` (they are probes, not the study module).

## 1. The claim and what the code does

`variable_importance` (`src/cleverly/variable_importance.py:625-800`) refits one point-treatment
TMLE per candidate column. With `adjust_for_other_candidates=True` the other candidates join the
covariates (`:595-599`). Each fit gives a two-sided normal Wald p-value from its influence-curve
SE. All rows (one per binary candidate, one per non-reference level of a multi-level candidate)
are adjusted together by BH step-up in `_bh_adjust` (`:490-501`). The family size m is the number of rows, not candidates.

Claims at stake:

| claim | today | where it is said |
| --- | --- | --- |
| C1. The BH-adjusted p-values control the FDR at the chosen level q | unchecked, no theorem cited | `docs/user-guide/variable-importance.md` "The adjusted p-values"; notebook `ranking-exposures.ipynb` cells 17, 29, 31 |
| C2. Each candidate's Wald interval keeps its coverage when the other, correlated candidates are adjusted for | carried by the per-estimate support row of the fit (probe: `T01.binary`, `T08`, `T02.binary`) | `to_frame()` `support` column |
| C3. Power: the adjusted test detects real effects | not stated as a guarantee | reader pages narrate detections |

The probe confirmed the per-estimate labels at n = 2,000 (`probes/cftime.py`, `probe2` in the
transcript): in-sample binary outcome gives `T01.binary` for binary candidates and `T08` for the
three-level candidate. Cross-fitted (5 folds) gives `T02.binary` for binary candidates and **no row
(experimental)** for the three-level candidate. A continuous outcome in sample gives
`T01.continuous` for binary candidates and **no row** for a three-level one. So the study uses a
binary outcome: it is what both reader pages use, and it keeps every in-sample per-estimate
label supported.

## 2. Two outcomes of the source read

| | (A) a theorem covers BH for two-sided jointly normal statistics with this correlation | (B) no theorem covers it |
| --- | --- | --- |
| FDR cells on the three dependence laws (section 3) | role `positive`, gated by the FDR ceiling | role `diagnostic`: interval and FDP distribution published, no verdict |
| FDR cells on the two independence laws | gated in both outcomes (the BH theorem under independence, BH 1995 / Benjamini and Yekutieli 2001, holds in the limit; sources.md Q2 must confirm the asymptotic transfer) | same |
| power, coverage, controls, identity gate | gated | gated |
| family used for sizing | 166 cells | 154 cells |
| label of C1 on the covered configuration | `supported` when every gated cell passes | `experimental` whatever the study measures, with the measured FDR in the reason |
| `publication_policy` | `gated` | `gated` (the theorem-backed cells still gate the record; the stress cells report) |

Under (B) a measured inflation (99% lower bound of a dependence-law FDR above q) is a finding.
Diagnose it as a red cell would be diagnosed (`guide/studies.md`, red cells), publish it on the
evidence page, and open the follow-up (switch to BY or a joint-IC step-down) in the roadmap. It
does not turn the record red.

**What a switch to Benjamini-Yekutieli changes.** BY (Benjamini and Yekutieli 2001, Theorem 1.3,
to be confirmed first-hand in sources.md) controls FDR under any dependence. The asymptotic
argument then needs only the joint normal limit at fixed m. The switch would make C1
theorem-backed under (B), so its label could become `supported` after the regenerated study
passes. Cost at m = 12: the threshold divides by c(12) = 3.10. The Gaussian oracle at n = 2,000
(`probes/design_calc.py`) gives these figures:

| law, q = 0.05 | BH FDR | BY FDR | BH power (weakest gated row / moderate row) | BY power |
| --- | --- | --- | --- | --- |
| independent_mixed | 0.0251 | 0.0081 | 0.98 (Z:2) / 0.79 (Z:1) | 0.95 / 0.66 |
| nulls_beside_signals | 0.0333 | 0.0108 | 0.988 (X1) | 0.968 |

The study computes a BY arm from the same raw p-values on every fit, as a `diagnostic` cell. It
then holds the evidence for the switch before any code changes. The switch itself changes the
shipped `p_value_adjusted`, which is a result-determining change. The switch PR regenerates the
property phase, and the BY cells become the gated ones. The fits do not move, but the harness has
no targeted rerun that refits nothing. A joint-IC max-T step-down (reading-brief Q3b) is out of
scope for this row and would need its own study.

## 3. Data-generating laws

### Construction (one family, exact truths)

`probes/vi_law2.py`. Covariate W ~ N(0, 1). Ten binary candidates X1..X10 and one three-level
candidate Z in {0, 1, 2} follow a pairwise log-linear (Ising-type) law given W:

P(x, z | W) ∝ exp( Σ_j x_j (a_j + 0.5 W) + z (−0.3 + 0.4 W) + d_z[z] + Σ_{j<k} J_jk x_j x_k + Σ_j K_j x_j z ),  d_z = (0, 0, −0.5).

Every conditional is then exactly a main-terms logistic or multinomial logistic in (W, the other
candidates, Z as a number). So `LogisticRegression` is a correctly specified treatment learner for
every candidate. The outcome is Y ~ Bernoulli(expit(−0.4 + Σ β_j X_j + β_z Z + 0.8 W)), so
`LogisticRegression` on (treatment, covariates) is a correctly specified outcome learner. Sampling
enumerates the 3 × 2^10 = 3,072 states per row, which is exact and needs no MCMC.

Truths: a null candidate (β_j = 0) has ATE exactly 0. A non-null ATE is the marginal risk
difference, computed exactly by state enumeration and 40-node Gauss-Hermite quadrature in W. The
exact efficient-IC covariance of the 12 rows is computed in the same way
(Σ_jk = E[H_j H_k Q(1−Q)] + Cov of the plug-in contrasts). This gives the exact asymptotic
correlation of the 12 test statistics. The design test uses it for every planning value through
a "Gaussian oracle": BH applied to N(μ_n, R) draws.

Pairs of candidates with J > 0 (positively associated candidates) give **negatively** correlated
statistics, and J < 0 gives positively correlated ones. This is the OLS analogue
corr(β̂_j, β̂_k) = −partial corr(X_j, X_k), and the computed exact values confirm it (pair J = 3:
ρ = −0.51; J = −3: ρ = +0.65). An equicorrelated block gives only weak correlations (|ρ| ≤ 0.09
for a 6-block with J = ±0.5), so the stress laws use pairs. The two Z contrasts share the
reference arm, so ρ ≈ +0.33 in every law. The intercepts a_j = −J/2 per pair centre the margins.

### The five laws (m = 12 rows each: X1..X10, Z[1 vs 0], Z[2 vs 0])

| law | non-null rows (β) | dependence | m0 | exact asymptotic BH FDR at q | role |
| --- | --- | --- | --- | --- | --- |
| `independent_null` | none | J = 0, K = 0 (statistics independent except the two Z contrasts) | 12 | q (BH equality under independence) | calibration: FDR = q, the p-values are uniform |
| `independent_mixed` | X1..X3 = +0.6, X4 = −0.6, Z: β_z = 0.35 (both contrasts) | J = 0, K = 0 | 6 | q · 6/12 | calibration with signals, power, a negative effect |
| `negative_pairs_null` | none | five disjoint pairs, J = +3 (ρ = −0.51 within pairs) | 12 | oracle 0.0494 / 0.0983 | BH stress: negatively correlated two-sided nulls |
| `positive_pairs_null` | none | five pairs, J = −3 (ρ = +0.65) | 12 | oracle 0.0481 / 0.0959 | positive dependence (the PRDS-like case) |
| `nulls_beside_signals` | X1..X3 = +0.6, X4 = −0.6 | null pairs (X5,X6), (X7,X8), (X9,X10) at J = 3; each signal tied to a null at J = 1.5; Z tied to X1 by K = 0.6. ρ from −0.43 to +0.44 | 8 | oracle 0.0333 / 0.0663 (= q · 8/12) | block of correlated nulls beside strong non-nulls; the nulls are confounded by the signals unless the others are adjusted for |

Positivity: across 20,000 draws × 12 rows the minimum conditional propensity is 0.011. Its 0.1%
quantile is 0.023 to 0.039 by law (`propensity_quantiles`), so no g-bound binds and overlap holds.

The one negative non-null (X4) is a nonzero witness for the sign of the two-sided test. The
historical `tmle3_vim` one-tail p-value (`variable_importance` docstring) would lose X4. A derived
one-sided control (section 5) reads that loss.

Why the Gaussian oracle matters for (B): if the study's FDR on a dependence law departs from the
oracle FDR at the same Σ, the departure is finite-sample (SE estimation, non-normality). If the
oracle itself exceeds q, the inflation is a property of BH under this dependence. The oracle
already shows BH at or below q · m0/m on all five laws. The source read may report other
structures. Only a structure the law family can produce, at an achievable correlation, enters
this study.

### `adjust_for_other_candidates`: `True`

Use the default `True` for every gated cell. Under it each row's estimand is the controlled ATE
of that candidate given W and the other candidates. In this law that ATE is exactly 0 for every
null candidate, however strongly it is associated with a signal. That is what makes the
correlated nulls real nulls, and it is the interpretation the reader pages document. With
`False`, a null candidate tied to a signal has a nonzero adjusted-for-W-only association. That
row is then not a null, the FDR is no longer about the declared estimand, and the truth is a
different parameter.

`False` enters once, as a deliberate-mutation control (section 5) on `nulls_beside_signals`, on the
same draws. Probe (`probes/mut.py`, 30 replicates): FDR 0.31 at q = 0.05, against 0.033 under
`True`. This is the nonzero witness that the adjustment set does work. `False` is not covered by
the label (section 9).

## 4. Estimand

Per-candidate ATE (`estimand="ate"`), the default, a risk difference on a binary outcome. No
ratio. `variable_importance` takes one estimand per run, so `"rr"` is a separate run and a separate
BH family. Its log-scale Wald test adds no multiplicity structure that the ATE run does not
exercise. Per-candidate RR intervals are already the per-estimate rows' business (`T01.binary` and
`T08` list kind `derived`). Leave RR out and say so in the limitations.

## 5. Scenarios, cells, margins and gates

### Fitting configurations (scenario = law × configuration, 10 scenarios)

| configuration | estimator | reader page it backs |
| --- | --- | --- |
| `in_sample` | `TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=2000), treatment_learner=LogisticRegression(C=1e6, max_iter=2000), cross_fit=False, simultaneous=False, random_state=0)` | user guide example (X114 a) |
| `cross_fitted` | same learners, `n_folds=5` (cross-fit on, the default) | notebook `ranking-exposures.ipynb` (X122 d), which fits 5 folds |

Each `cross_fitted` scenario owns no stream. `scenario_seed_owners` maps it to its law's `in_sample`
scenario, so both configurations fit identical samples. `covariates=["W"]`, all 11 candidates, and
`keep_fits=False`, which changes no estimate. With unpenalized logistic regression the learners
are correctly specified. The claim is about the multiplicity step and the adjustment, not about
learner choice. The notebook's `LogisticRegression()` (C = 1) falls in the same parametric
learner family of the support key (open question 4).

### Primary rows (standard truth gates)

10 scenarios × 12 estimands, R_primary = 1,000 replicates, n = 2,000. The default `Margins()`
applies: standardized bias ≤ 0.25 SD, coverage 99% lower bound ≥ 0.90, SE ratio inside
[0.80, 1.20]. Every gate passes with probability > 0.999 per row at the pilot values. The primaries
carry the per-candidate point and interval evidence on the exact truth.

### Property cells (one fit per law, replicate and configuration writes every cell of that scenario: a multi-cell key)

FDP is computed per replicate as V / max(R, 1) on the shipped `p_value_adjusted`. Margin
δ = 0.5 q: ceilings 0.075 at q = 0.05 and 0.15 at q = 0.10.

| family (new unless noted) | cells | role | statistic and interval | gate | accounting |
| --- | --- | --- | --- | --- | --- |
| `false_discovery_rate` | 5 laws × 2 configs × q ∈ {0.05, 0.10}, BH | positive under (A); on the 3 dependence laws `diagnostic` under (B) | mean FDP. Complete-null laws: FDP ∈ {0, 1}, Clopper-Pearson 99%. Mixed laws: percentile bootstrap 99%, 10,000 draws | upper bound ≤ q(1 + δ) | S10, share, support fill (lost FDP = 1) |
| `fdr_calibration` | 2 independence laws × 2 configs × 2 q | positive, both outcomes | as above | interval inside [0.5, 1.5] × q · m0/m (two-sided: the exact value under independence) | S10 support, both bounds |
| `false_discovery_rate` controls | (i) `unadjusted`: raw p ≤ q, on the 3 complete-null laws. (ii) `shrunken_se`: z / 0.8 then BH, on the 3 complete-null laws. (iii) `adjustment_mutation`: refit with `adjust_for_other_candidates=False` on `nulls_beside_signals`, both configs, both q | control | as above | lower bound > q(1 + δ). Oracle: (i) 0.42 to 0.46, (ii) 0.22 to 0.24 at q = 0.05; probe: (iii) 0.31 | S10 support |
| `power` (existing family) | non-null rows whose oracle BH power at q = 0.05 is ≥ 0.90: X1..X4 and Z:2 of `independent_mixed`, X1..X4 of `nulls_beside_signals`, × 2 configs (18 cells) | positive | rejection rate, CP 99% | lower bound ≥ 0.80 (`MINIMUM_POWER`) | S3 |
| `power` control | `one_sided`: the one-tail p-value 1 − Φ(z), then BH, on X4 (β < 0) of both mixed laws × 2 configs | control | rejection rate | upper bound < 0.80 (it is near 0) | S3 |
| `candidate_coverage` | every row of the 2 independence laws × 2 configs (48 cells) | positive | per-row Wald coverage, CP 99% | inside [0.92, 0.98] (`calibration_coverage`) | S2 |
| `candidate_coverage` | every row of the 3 dependence laws × 2 configs (72 cells) | positive | as above | lower bound ≥ 0.90 (coverage floor); band published | S2 |
| `candidate_coverage` control | `shrunken_se` intervals (SE × 0.8) on the rows of `independent_null` × 2 configs | control | as above | upper bound < 0.92 (oracle 0.88) | S2 |
| `false_discovery_rate`, BY arm | every law × config × q, BY on the raw p-values | `diagnostic` | FDR, power, FDP distribution | none (evidence for the switch) | none |
| reported only | Z:1 power (oracle 0.79, BY 0.66); FDP distribution per cell (mean, P(FDP > 0), P(FDP > q), P(FDP > 2q), quantiles 0.5 / 0.9 / 0.95 / 0.99) beside the Gaussian-oracle values; empirical statistic correlation vs the exact R | no verdict | | | |

The three-level candidate's rows in `cross_fitted` scenarios have no per-estimate support row.
Their coverage cells are `diagnostic` and license nothing (open question 5). They stay in the BH
family because the shipped procedure adjusts them.

Two deterministic gates are read by code on every replicate. A failure stops the run:

- identity: BH and BY recomputed from the raw p-values by an independent rank-loop implementation
  in the study module (not `_bh_adjust`) equal cleverly's `p_value_adjusted` and the BY arm at
  `rtol = 1e-12`. `scipy.stats.false_discovery_control` cross-checks when scipy ≥ 1.11 is present;
  the project floor is 1.10, so it cannot be the only check;
- shape: 12 rows per run, with keys `X1..X10`, `Z[1 vs 0]` and `Z[2 vs 0]`, and every estimate
  supplying inference.

### Margin rationale

δ = 0.5 q is relative, so it scales with q. It is far tighter than the single-test
`type_i_margin` of 0.05 absolute, which would accept FDR 0.10 at q = 0.05. At R = 2,400 it
separates exact control (pass probability ≥ 0.99 per complete-null cell at FDR = q) from a 50%
relative inflation. If sources.md Q5 names a different practical inflation, change δ in the
declaration commit, before any run.

## 6. Sample size and replication counts

n = 2,000 for every scenario (one n per record). Pilot reported SE / exact efficient SD = 0.99 to
1.02 on every row, and coverage was about 0.95 (`probes/pilot.py`, `probes/analyse.py`, 100
replicates × 5 laws and 600 × 2 laws, in sample). Pilot FDR at q = 0.05 on `independent_null` was
0.057 (SE 0.0095, R = 600), consistent with 0.05. The pilot is a probe, not evidence.

The rule is the smallest multiple of 400 whose family-wise pass probability (the product of
per-cell pass probabilities at planning values) is ≥ 0.95. Primaries are ≥ 1,000. Planning values
are FDR and power from the Gaussian oracle, and coverage from the pilot. `probes/sizing.py`
computes the products, with controls at ≈ 1:

| planning coverage per row | (A) 166 cells | (B) 154 cells |
| --- | --- | --- |
| 0.952 | 2,400 (0.965) | 2,400 (0.976) |
| 0.950 | 2,400 (0.955) | 2,400 (0.966) |
| 0.945 | 3,600 (0.985); 3,200 gives 0.944 | 3,600 (0.985) |

The 48 coverage-band cells of the independence laws are the binding term. The FDR cells pass with
probability ≥ 0.99 each at R ≥ 2,400.

Declared counts (provisional until the declared pilot below):

- `R_property` = 2,400 per scenario, raised to 3,600 if the declared pilot's pooled coverage falls
  to 0.945. Use the per-row pilot coverage in the design test, never a sibling's R.
- `R_primary` = 1,000 per scenario.
- `adjustment_mutation`: 1,000 per configuration. It is a control with oracle distance ≫ margin.
  It shares the first 1,000 draws of `nulls_beside_signals`, so it pairs by replicate index.
- Declared pilot: 800 replicates per scenario on a salted pilot stream (as `band-t-reference`
  did). The pilot fixes the coverage planning values, and its draws enter no verdict.
- Smoke: 2 scenarios (`independent_null__in_sample`, `nulls_beside_signals__cross_fitted`) × 12
  replicates, plus the identity gate.

## 7. Compute estimate

Probe timings on this cloud container (4 vCPU; `OMP/OPENBLAS` threads 1; n = 2,000; 11 candidate
fits per run):

| item | measured |
| --- | --- |
| one candidate fit, in sample | 0.039 s (0.424 s per 11-candidate run) |
| one candidate fit, 5-fold cross-fitted | 0.072 s (0.795 s per run) |
| one replicate end to end in a process pool, in sample (draw + 11 fits + overhead) | 0.68 CPU-s (1,200 runs in 203 s on 4 processes) |
| the same, cross-fitted (scaled) | ≈ 1.27 CPU-s |

| phase | replicate-runs | cloud vCPU-hours |
| --- | --- | --- |
| declared pilot, 800 × 5 laws × 2 configs | 8,000 | 2.2 |
| primaries, 1,000 × 10 scenarios | 10,000 | 2.7 |
| properties, 2,400 × 10 scenarios (3,600) | 24,000 (36,000) | 6.5 (9.8) |
| adjustment mutation, 1,000 × 2 configs | 2,000 | 0.5 |
| summaries, bootstraps (about 60 bootstrapped cells × 10,000 draws), smoke | | < 0.3 |
| total, before harness overhead | | 12.2 (15.5) |
| budget with 25% harness overhead (checkpoints, workers) | | **≈ 15 (≈ 19)** |

Laptop: a local CPU-hour does about 1/3 of a cloud vCPU-hour, so the same work takes about
45 local CPU-hours (57 at R = 3,600). On the 16-core local machine that is about 3 to 3.6 hours of
wall time. On a 4-vCPU cloud runner it is about 4 to 5 hours of wall time. No R comparator is
needed (section 10), so either place can run it. Recommend a cloud runner, keeping the queue for R
work. Put a CPU ceiling of 25 cloud vCPU-hours in the brief.

## 8. Seed streams

New record entropy, unused anywhere under `tests/` (checked by grep): `seed = 2026112601`,
`resampling_seed = 2026112602`.

| stream | derivation | used by |
| --- | --- | --- |
| primary samples | `replicate_seed(STUDY, "<law>__in_sample", r)`; each `<law>__cross_fitted` scenario mapped to it by `scenario_seed_owners` | primary rows |
| property samples | `stream_seed(STUDY, "property_sample", "<law>", r)` | both configs and, for `nulls_beside_signals`, the adjustment mutation (paired by replicate) |
| declared pilot | `stream_seed(STUDY, "variable-importance/pilot", "<law>", r)` | pilot only |
| FDR bootstrap | `stream_seed(STUDY, "fdr_bootstrap", "<scenario>", "<q>", "<procedure>")` | mixed-law FDR intervals (BH, BY, controls) |
| Gaussian oracle | `stream_seed(STUDY, "gaussian_oracle", "<law>", "<n>")` | planning values, oracle columns |
| sizing | `stream_seed(STUDY, "sizing")` | design-test pass probabilities |
| estimator | `random_state=0` in every fit (fold assignment of the cross-fitted fits) | fits |

The design test asserts three things. Every seed over pilot × property × primary keys is distinct.
No label of one stream is a prefix-collision of another. The record's entropy appears in no other
`StudyRecord` (`test_each_study_draws_from_the_seed_it_publishes` covers the published seed).

## 9. Support rows and labels

Today a support row licenses per-estimate kinds (`src/cleverly/_support.py:113`). No kind
covers a multiplicity-adjusted p-value, and the docstring there says a test "carries the support
of that interval". C1 needs its own record. The proposal for the implementation part of this row,
to be settled at plan review:

- A new procedure family (working id `VI`) with rows `VI01.in_sample` and `VI02.cross_fitted`,
  and kind `fdr` (the BH-adjusted p-values of one `variable_importance` run). Key: engine `tmle`,
  binary outcome, complete outcome, iid, unweighted, no `id=`/`delta=`/`weights=`, parametric
  learners, candidates binary or three-level, m ≤ 12 rows, `adjust_for_other_candidates=True`,
  `estimand="ate"`, every candidate estimate inferential. Cells: the `false_discovery_rate`,
  `fdr_calibration` and `power` cells of its configuration.
- Theory gate through `FAMILY_THEORY` (`_support_rows.py:7394`). The family gets a `TheoryAnchor`
  only under (A), pointing at a new row of `docs/technical-reference/evidence.md` and the exact-law
  instrument (a fast test of the Gaussian-oracle FDR on the exact Σ, plus the BH/BY identity test).
  A family with no anchor is experimental by construction, which is outcome (B).
- Surface: `VariableImportanceResult.adjustment_support` (a `Support`), read by the summary's
  `multiple_testing` note. The per-estimate `support` column is unchanged and keeps describing each
  candidate's interval, as the user guide already says.

| outcome | `VI01` / `VI02` label | reason text (shape) |
| --- | --- | --- |
| (A), all gated cells pass | `supported` | "Row VI01 covers this configuration." Limits: m ≤ 12, binary or three-level candidates, `adjust_for_other_candidates=True` |
| (A), an FDR cell red, diagnosed finite-sample | `experimental` via `SHORTFALLS[("VI01", "fdr")]` with the measured interval; owner row in the roadmap | measured FDR and interval |
| (B), any result | `experimental` (no theory anchor) | "No theorem covers Benjamini-Hochberg for two-sided tests under the dependence between candidate fits; the study variable-importance measured FDR … on its laws." Evidence: `variable-importance`, `X125` (or the follow-up row) |
| (B), then switch to BY and regenerate | `supported` (BY Theorem 1.3 anchor) | as (A) |
| outside the key (`False`, `rr`, continuous outcome, more than 12 rows, flexible learners, weights, clusters, `delta=`) | `experimental` | nearest-row reason, naming the axis |

Per-estimate rows: no change. The study's `candidate_coverage` cells support C2 as a statement on
the evidence page ("candidate intervals keep their row's coverage when correlated candidates are
adjusted for, on these laws"). They are not added as cells of `T01.binary`, `T08` or `T02.binary`.

## 10. Comparator

None is planned, and none is pending. The survey for the record:

- R `tmle3` `tmle3_vim` uses a one-tail normal p-value, a different test (the
  `variable_importance` docstring).
- R `varimpact` (Hubbard, Kherad-Pajouh and van der Laan 2016) is CV-TMLE with data-adaptive
  binning, a different estimand and construction. Reading brief Q4 reads the paper.

The BH step is deterministic, so its independent check is the identity gate, not a comparator.

## 11. Registry and artifacts (what the declaration commit adds)

- `tests/studies/variable_importance_law.py`: the law, exact truths, exact IC covariance, and the
  Gaussian oracle (from `probes/vi_law2.py`).
- `tests/studies/variable_importance.py`: the record, `draw_from_seed`, the fit, primary rows and
  `DECLARATION`. `tests/studies/variable_importance_properties.py`: the property loop
  (multi-cell key), derived controls, `summarize_properties`, `PROPERTY_RULES`, `FAILURE_BOUND =
  0.01`, `PROPERTY_WITNESS`, and the `differential_cells()` subset if the differential budget needs
  one.
- `StudyRecord(name="variable importance with Benjamini-Hochberg adjustment",
  slug="variable-importance", n=2000, replicates=1000, scenarios={10 scenarios: 12 estimands},
  scenario_seed_owners=…, seed=2026112601, resampling_seed=2026112602, reference=None,
  failure_bound={…: 0.01}, publication_policy="gated", property_cells=…)`.
- New families need a verdict function, `PROPERTY_RULES` (S10 support for FDR, S2 for coverage,
  S3 for power), `descriptions.py` entries for every scenario, estimand, family and cell, and
  `clause-bindings.csv` rows. An S10 share clause binds through a perturbation of the FDP column.
- Design test `tests/unit/test_variable_importance_design.py`: pass probabilities and R from the
  committed pilot, oracle planning values, seed distinctness, and the identity of the in-module
  BH/BY. Mutation witnesses: flip one null truth to nonzero and the FDR cell must change; drop BH
  and the unadjusted control must fail the ceiling.
- `tests/docs_map.py`: the new modules join the method-evidence area.

## 12. Evidence page outline

`docs/technical-reference/method-evidence/variable-importance.md`, H1 "Variable importance with
Benjamini-Hochberg adjustment". Family: "Intervals, bands and the bootstrap" (rule 1 of
method-benchmarking "Place it in its family": a cross-cutting inference option). Reader: a
statistician.

1. Claim and verdict in one paragraph: which label C1 carries, and why (theorem or none).
2. Procedure: one fit per candidate, two-sided Wald, BH over rows, m = rows.
3. Theory: the sources.md verdict with theorem numbers and conditions. Under independence, BH
   equality FDR = q m0/m. Under this dependence, (A) or (B). BY and its constant.
4. Laws: the log-linear construction, the exact truths and IC covariance, the five laws with their
   exact correlation ranges, and why `adjust_for_other_candidates=True`.
5. Estimators and configurations: the two fits and learners. What the study does not cover.
6. Gates and margins: δ = 0.5 q, the calibration band, power floor, coverage band and floor,
   controls, identity gate. The (A)/(B) role table.
7. Results: generated blocks (`<!-- generated: ... -->`) for the primary truth table, the property
   verdicts, and the FDR and FDP-distribution table beside the Gaussian oracle and the BY arm.
   Measured values only through `claims.py`.
8. What a switch to BY would change: the measured BY FDR and power on the same fits.
9. Limitations: binary outcome only; m ≤ 12; parametric correctly specified learners; no `rr`;
   `adjust_for_other_candidates=False` not covered (the notebook's second run); no weights,
   clusters, missing outcomes or flexible learners; cross-fitted three-level rows have no
   per-estimate row.
10. Provenance: manifest, seeds, commands.

Also: a grid row; implementation matrix row in `docs/technical-reference/index.md`;
`validation-methods.md#variable-importance` gains the label sentence and the link; `X125` leaves
`docs/roadmap.md` in the delivering PR.

## 13. Reader pages that then read the label

Both borrow the label and numbers by link from the evidence page and the owner pages
(writing-for-readers "Facts a reader page borrows"). Neither copies the full case list.

- **X114 (a), `docs/user-guide/variable-importance.md`, "The adjusted p-values".** Today it says no
  study has checked the FDR and links X125. After registration it says what the run reports.
  (A): the adjusted p-values are supported for runs like the guide's (binary outcome, at most 12
  rows, others adjusted for), with a link to the evidence page. (B): the FDR claim stays
  experimental because no theorem covers tests that share rows. A simulation study measured it on
  correlated candidates, and the sentence gives the reading by link: within or above q. Both: say
  where `adjustment_support` (or the summary note) shows the label, and that the `support` column
  still describes each interval. Remove the X125 roadmap link.
- **X122 (d), `docs/examples/ranking-exposures.ipynb`.** Cell 17 (the condition sentence) and
  cell 29 ("How many false leads") read the label. Cell 35 ("How we know the method works") gains
  a row: "the adjusted p-values | variable-importance study | five laws, 12 rows, logistic
  learners, 5 folds". Cell 31 cites a plans-repo path
  (`reviews/notebook-review/probes/ranking-exposures/sweep.py`), a private path in a public page
  (the TR-EV-06 pattern). Replace it with the registered study link, or move the 400-dataset sweep
  after "Go deeper" with its own code. The notebook's second run (`adjust_for_other_candidates=False`)
  is outside the label, and the cell that shows it must say so. The notebook uses `n_folds=5` and
  five binary practices, which the `cross_fitted` configuration covers (m = 5 ≤ 12).

## 14. Open questions and recommendations

1. **Label surface.** No support kind exists for an adjusted p-value. Recommend a procedure family
   `VI` with a `FAMILY_THEORY` anchor only under (A), and `result.adjustment_support`. Otherwise
   the reader pages have nothing to read. This is code in X125's implementation part, not a docs
   change.
2. **Margin δ = 0.5 q.** Recommend keeping it unless sources.md Q5 names a smaller inflation that
   matters. A smaller δ costs replicates fast: δ = 0.25 q needs R ≈ 8,000 on the complete-null
   cells.
3. **One record or two.** Recommend one record with both configurations, which pairs the samples
   and keeps one page. Two records (in sample and cross-fitted) would each need their own seeds and
   page.
4. **Learner family.** The notebook uses `LogisticRegression()` (C = 1), and the study uses
   C = 1e6. Recommend checking at plan review that both map to the `parametric` learner family of
   the key. If they do not, run the study with the notebook's learners in the `cross_fitted`
   configuration.
5. **Cross-fitted three-level rows** have no per-estimate row. Recommend leaving them as
   diagnostic coverage cells, without extending `T02` here.
6. **Planning coverage** decides R (2,400 or 3,600). Recommend running the declared pilot first and
   committing it, as `band-t-reference` did.
7. **Under (B), the follow-up.** If the dependence laws show no inflation, recommend keeping BH,
   labelled experimental, and recording the BY arm's power cost on the page. If they show
   inflation, recommend the BY switch (a one-line change in `_bh_adjust`'s caller, the method name,
   docs, and a regenerated property phase) over a joint-IC max-T, which needs new theory reading
   and a new study.
