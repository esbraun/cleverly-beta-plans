# Fix-5 plan: heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`)

Rev 1, 2026-11-12. Planner: Opus (cloud thread "Fix heavy inverse-weight intervals", rjlmr8).
Code read at cleverly-tmle `1136744` (origin/main). Every `file:line` below is at that commit.

Probe scripts and outputs are in
`rows/Fix-5/probes/` on the
planning VM, outside both repositories: `committed.py` and `varratio.py` (the committed draws),
`kappa_b_quad.py` and `kappa_b_quad2.py` (exact-law moments of law B), `kappa_p.py` and
`k*.log` (Monte Carlo own-curve moments of law P), `probe_ic_boot.py` with `primary.parquet`
and `property.parquet` (probes 1 and 3), `fullrefit.py` with `fullrefit.parquet` (probe 2),
`probe_proj.py` (probe 4) and `analyze.py`. They are not committed. Section 4.6 commits a
diagnostic that rebuilds the readings the docs cite. Probe compute: about 2.2 CPU-hours on
4 vCPU (section 2.7).

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| cleverly-tmle `docs/technical-reference/longitudinal-tmle.md` | 2180-2222 ("rate condition", "exact or known ratios", "The interval under heavy cumulative density ratios") | the shipped contract of `LTMLE` and `SDR` for modified treatment policies (MTP): product remainder, remainder 0 under an exact ratio, the current SDR caveat this plan rewrites |
| cleverly-tmle `docs/roadmap.md` | 36-60 (fix order), 455-485 (owner prose), 517 (`X39-below-tail-size`), 533, 535 (the two owners), 536 (`X20-bootstrap`) | the owners' texts and the tail-size rule as the project states it |
| `tests/long_horizon_sampling_sd.py` | 403-412 | `kappa = E D^4 / (E D^2)^2`, `n_kappa = ceil((kappa - 1) / C_KAPPA^2)` |
| `tests/discrete_law_longitudinal_horizon.py` | 55-57 | `C_KAPPA = 0.25`: the relative SD of the plug-in variance, `sqrt((kappa - 1) / n)`, is at most 0.25 at `n_kappa` |
| `tests/long_horizon_design.py` | 63-68, 355-382 | `WALD_REGIME_FACTOR = 2`; Wald gated only at `n >= 2 n_kappa`; BCa at B = 199 gated below it on single-fold rows |
| `tests/studies/longitudinal_sdr_properties.py` | 69-82, 222-225, 321-345 | the study-wide form of the rule (X4): below-rule cells keep their verdicts and report; a gated twin joins at the least multiple of `WALD_GATED_STEP = 400` at or above `2 n_kappa` |
| `src/cleverly/inference/sparse.py` | 1-41, 72, 219-246, 365-391 | `SparseInfluenceWarning` at `variance_rel_sd > 0.125`, the Edgeworth coverage-loss formula, the BCa advice texts |
| archived X4 plan, `git -C cleverly-beta-plans show 329f5d8:X4-finite-sample-plan.md` | sections 1-4 | the precedent: a below-tail-size red cell is a study-design cause, it stays published red under `X39-below-tail-size`, and in-regime gated twins join; routes weighed |
| `band-finite-sample-sources.md` (plans repo root) | sections 3 and 3a | a first-hand read, by the local research session, of Hall (1988), *Ann. Statist.* 16(3):927-953, eq. (4.14)-(4.15), and Hall (1986), *Ann. Statist.* 14(4):1431-1452, Thm 2.1 and Sec. 3.3: the equal-tailed percentile-t and the normal interval both keep a two-sided coverage error of order n^-1, with the bootstrap-t coefficient proportional to kappa - 1.5 gamma^2; only an explicit moment correction reaches O(n^-2) |

I read no external paper first-hand in this step. The decision rests on the repository's own rule
and on the probes of section 2, not on an unread source. Sources not read, none blocking:

| source | locators to read | why it would matter |
| --- | --- | --- |
| Tran, Petersen, Schwab and van der Laan (2023), "Robust variance estimation and inference for causal effect estimation", *J. Causal Inference* 11 (DOI not known here) | the definition of the targeted (substitution) variance estimator; the theorem for its consistency; the simulation section on near-positivity violations | only if candidate (b1) of section 2.6 is reopened. Section 2 rejects it on the diagnosis: the plug-in variance is not biased on average here |
| Hall (1988), "On symmetric bootstrap confidence intervals", *J. R. Statist. Soc. B* 50; Hall (1992), *The Bootstrap and Edgeworth Expansion*, Sec. 3.6 | the coverage order of the plain symmetric percentile-t | only if the symmetric bootstrap-t were proposed. Probe 1 rejects it empirically |
| Rothe, IZA DP 8758, Proposition 1 | the two-sided Edgeworth coverage term of the studentized mean | `sparse.py:20-25` cites it for `edgeworth_loss`. Section 2.5 uses that function for an order-of-magnitude check only |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | published Theorem 2 (EIF), Section 5 (SDR), Theorems 3 and 4 | already the cited source of the repository pages above. This plan changes no estimator, so it cites the pages, not the paper |

## 1. Scope

**Diagnosis in one line.** Both owners' cells measure the Wald interval at an n far below the
exact-law tail size of their quantity: `n / (2 n_kappa)` is 0.04 for the `p4` contrast of
`mtp-boundaries` and about 0.04 to 0.11 for the five-node `price_down` quantities of
`mtp-pricing`. The influence-curve variance is unbiased on average; the interval misses in the
draws that hold none of the rare rows with huge cumulative ratios. No estimator defect, and no
interval built from the sample, repairs that (section 2).

**What ships.**

1. **The tail-size rule in both studies** (the X39 rule as X4 applied it). Every Wald-verdicted
   cell and truth row of `mtp-boundaries` and `mtp-pricing` is classified by exact-law (law B) or
   declared Monte Carlo (law P) `n_kappa`. Cells below `2 n_kappa` keep their committed verdicts
   and artifacts; their Wald clauses read as reporting. The two studies are **not** regenerated:
   both owners' cells already publish under `reporting`, and no committed byte moves.
2. **A new registered study, `mtp-tail-size`**, holding one gated in-regime twin for each
   below-rule exact-ratio quantity of the two studies, at the least multiple of 400 at or above
   `2 n_kappa`, plus a declared Wald control at the committed n and BCa reporting cells (section 6).
3. **Owner routing.** When the twins pass, the 8 `mtp-pricing-calibration` rows and the `p4_sdr`
   cell move to `X39-below-tail-size`, stay published red as standing records, and the two owners
   retire. Support rows `G39.ltmle.tau5` and `G39.sdr.tau5` change from experimental to supported
   with a stated limit (section 7.3).
4. **A committed diagnostic** `tests/diagnostics/fix5_heavy_ratios/` that rebuilds the readings
   of section 2 that the docs cite, with a fast reading test (X4 pattern).
5. **One new test helper**: an exact-ratio classifier for law B on the classifier route
   (`OracleRatio` in `tests/studies/mtp_boundaries_common.py`), because the density route cannot
   run at n ≈ 10^5 (section 4.3).

**What is refused (not built), with the text the docs carry.**

| candidate | refusal text (docs, `longitudinal-tmle.md` heavy-ratio section) |
| --- | --- |
| a small-sample variance correction of the influence-curve SE (including a substitution or targeted variance estimator) | "No variance correction is offered. On these laws the influence-curve variance is unbiased on average (root-mean-square SE over empirical SD 0.965 to 0.990, each 99% interval containing 1). The interval falls short in samples that hold none of the rare rows with large cumulative ratios, and a variance estimated from such a sample cannot contain their contribution." |
| a skew-corrected or bootstrap interval as the fix for these fits (percentile, BCa, equal-tailed or symmetric bootstrap-t, logit or `atanh` Wald) | "No interval computed from the sample restores nominal coverage below twice the tail size on these laws: the measured coverage of each is given in [the tail-size study]. The BCa interval is reported, not validated, for these fits." |
| weight truncation (`ratio_trim=`) as a fix | "Truncating the ratio changes the estimand; it is not a correction of the interval for the declared policy." |

No new user-facing refusal is raised in code. No `ValueError` or `CapabilityError` changes.

**Out of scope.**

- The `SDR` pseudo-outcome projection hazard that probe 4 found (section 2.6 (c2)). It is a
  defect candidate outside these cells, and fixing it by default moves every `lmtp`-paired SDR
  study. Open question 1 routes it.
- `mtp-pricing-learned-density` (conservative, not fix work) gets no twin; its below-rule
  classification is recorded only.
- The R comparator at the twin sizes. `lmtp` agrees with `cleverly` within 1e-8 on these
  configurations (`mtp-pricing.md`, `mtp-boundaries.md`, agreement sections); a missing
  comparator blocks nothing (`docs/architecture-invariants.md#theory-and-comparators`).
- Any change to margins, laws, budgets or verdicts of committed cells.

## 2. Diagnosis

### 2.1 What the committed draws show (no new fits)

`committed.py` and `varratio.py` read `tests/canonical/mtp_pricing/replicates.parquet` and
`tests/canonical/mtp_boundaries/{replicates,property-replicates}.parquet`. "RMS ratio" is
`sqrt(mean(SE^2)) / SD(estimate)`, which reads the bias of the variance estimator; the SE ratio
`mean(SE) / SD` adds the Jensen gap of a noisy SE. 99% intervals are a percentile bootstrap over
replications (4,000 resamples).

| cell | R | coverage | SE ratio (99%) | RMS ratio (99%) | corr(error, SE) | misses: estimate above / below the interval | coverage by SE quartile, low to high | CV of SE |
| --- | ---: | ---: | --- | --- | ---: | --- | --- | ---: |
| `pricing_ltmle_tau5` `ey[price_down]` | 1,000 | 0.917 | 0.948 (0.898, 1.005) | 0.983 (0.933, 1.039) | -0.77 | 0.078 / 0.005 | 0.70, 0.99, 1.00, 0.99 | 0.275 |
| `pricing_ltmle_tau5` `ate[price_down]` | 1,000 | 0.916 | 0.931 (0.881, 0.985) | 0.965 (0.916, 1.018) | -0.75 | 0.079 / 0.005 | 0.70, 0.98, 1.00, 0.98 | 0.272 |
| `pricing_sdr_tau5` `ey[price_down]` | 1,000 | 0.923 | 0.952 (0.905, 1.010) | 0.987 (0.939, 1.043) | -0.76 | 0.073 / 0.004 | 0.72, 0.98, 1.00, 0.99 | 0.273 |
| `pricing_sdr_tau5` `ate[price_down]` | 1,000 | 0.919 | 0.934 (0.888, 0.984) | 0.968 (0.921, 1.017) | -0.75 | 0.077 / 0.004 | 0.71, 0.98, 1.00, 0.99 | 0.271 |
| `pricing_*_tau5` `ey[price_up]` (passes) | 1,000 | 0.943 | 0.989 | 0.991 | -0.03 | 0.035 / 0.022 | 0.92 to 0.95 | 0.073 |
| `p4_sdr__correctly_specified` (n = 4,000) | 3,000 | 0.936 | 0.941 (0.907, 0.977) | 0.978 (0.947, 1.012) | +0.12 | 0.030 / 0.035 | 0.92, 0.93, 0.94, 0.96 | 0.283 |
| `p4__correctly_specified` (LTMLE, passes) | 26,400 | 0.939 | 0.957 (0.946, 0.968) | 0.990 (0.978, 1.001) | +0.11 | 0.030 / 0.031 | 0.91, 0.93, 0.95, 0.97 | 0.262 |
| `boundaries_sdr` `ate[p4]` (n = 5,000, passes) | 1,000 | 0.937 | 0.916 | 0.944 | +0.15 | 0.035 / 0.028 | 0.92 to 0.95 | 0.247 |

Readings:

- **The variance estimator is not biased on average.** Every RMS-ratio interval contains 1. The
  SE ratio sits lower by the Jensen gap of a dispersed SE, `E[SE] / sqrt(E[SE^2]) ≈ 1 - CV^2/2`:
  with CV 0.27 to 0.28 that is 0.962 to 0.964, and the measured ratios of SE ratio to RMS ratio
  are 0.962 to 0.966. Under the red-cell rule (guide/studies.md) the SE-ratio interval of each red
  cell excludes 1, so the cells are defect suspects until diagnosed; the diagnosis is the rest of
  this section.
- **Pricing: one-sided misses tied to the SE.** The error and the SE correlate at -0.75. All but
  0.4 to 0.5% of the misses put the estimate above the interval, and the lowest SE quartile covers
  0.70. The draws that hold none of the rare large-ratio rows read a small SE and a high estimate.
- **`p4`: SDR and LTMLE behave alike.** SDR 0.941 against LTMLE 0.957 is within the SDR
  interval (0.907 to 0.977), and the RMS ratios are 0.978 and 0.990. The SDR cell is red because
  3,000 replications give a wide interval around a Jensen-depressed ratio, not because SDR differs.
  The roadmap and `longitudinal-tmle.md:2210-2222` call this an SDR limit; it is not SDR-specific.
- `lmtp` reads the same numbers to 1e-8 on the pricing rows, so the shortfall is not an
  implementation difference.

### 2.2 Exact-law tail sizes, law B (quadrature)

`kappa_b_quad.py` integrates the moments of the EIF of `mtp_boundaries_common.eif`
(`tests/studies/mtp_boundaries_common.py:645-663`) over `W1`, `W2`, `A1`, `L2`, `A2` and `Y`, by
composite Gauss-Legendre split at every break of the plan and of the ratio (doses 1, 1.5, 3, 4,
`u - 1.5`, `u - 1`, 4.615), graded on the first segment. Orders 40 and 60 agree to every printed
digit; total mass is 1 to 1e-10.

| plan | quantity | SD | skewness | kappa | `n_kappa` | `2 n_kappa` | committed n | n / (2 n_kappa) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `p4` | `ate[p4 vs natural]` | 1.6949 | 8.68 | 3,260.86 | 52,158 | 104,316 | 4,000 (cells), 5,000 (rows) | 0.038, 0.048 |
| `p4` | `ey[p4]` | 1.7708 | 7.42 | 2,764.97 | 44,224 | 88,448 | 5,000 | 0.057 |
| `p1` | `ate` | 0.3790 | -0.06 | 4.92 | 63 | 126 | 2,000 / 5,000 | gated |
| `p2` | `ate` | 0.6264 | -2.32 | 16.89 | 255 | 510 | 2,000 / 5,000 | gated |
| `p3` | `ate` | 0.4997 | -0.54 | 14.90 | 223 | 446 | 2,000 / 5,000 | gated |

The `ate[p4]` SD 1.6949 matches the pinned `BOUNDS["p4"]` = 1.6238 only loosely because the pin
is a 200,000-draw Monte Carlo (`mtp_boundaries_common.py:666-679`); two 10^6-draw Monte Carlo
runs gave kappa 2,979 and 5,215, which is why law B uses quadrature. The cumulative ratio
`r1 r2` reaches 482 to 710 in 10^6 draws while its 99.9% quantile is 37.7. `p5` (law B') is not
computed here; the implementer computes it (section 4.1).

### 2.3 Tail sizes, law P (Monte Carlo own curves)

`kappa_p.py` fits one sample of 10^6 rows and reads the kurtosis of the fit's influence curve,
an estimate of the own curve `D(Q_inf, r_0)`. The heavy tail makes this noisy: ten chunks of
10^5 rows of one fit range 833 to 8,570.

| fit (seed) | `ey[price_down]` kappa | `ate[price_down]` kappa, `n_kappa` | `ate[price_up]` kappa, `n_kappa` | skewness of `ate[price_down]` |
| --- | ---: | --- | --- | ---: |
| tau 5, LTMLE primary learners (13) | 1,369 | 1,362, 21,775 | 154, 2,442 | -26.1 |
| tau 5, SDR primary learners (11) | 1,736 | 1,733, 27,706 | 148, 2,358 | -28.0 |
| tau 5, SDR primary learners (12) | 3,644 | 3,682, 58,893 | 154, 2,440 | -38.7 |
| tau 5, SDR property learners (14), an EIF proxy | 1,780 | 1,782, 28,495 | 172, 2,732 | -29.7 |
| tau 3, SDR primary (21), `ey` | 158 (`n_kappa` 2,515) | | `ey[price_up]` 20 (309) | |
| tau 2, SDR primary (22), `ey` | 43 (679) | | `ey[price_up]` 9 (124) | |

So `2 n_kappa` of the five-node `price_down` quantities lies between about 43,600 and 118,000
against n = 5,000. Two further quantities sit at the border and need the declared precise
computation of section 4.1: `price_up` at five nodes (`2 n_kappa` 4,700 to 5,500 against 5,000)
and `price_down` at three nodes (about 5,030 against 5,000). The `up_*_tau5` calibration cells
at n = 2,000 are below the rule on the EIF bound alone.

### 2.4 The warning already fires, with in-sample kurtosis far below the law's

On the 1,000 committed `tau5` draws (probe 1), the fit's own curve has median kurtosis 451 to
479 and median skewness -15.7 to -16.8; the law's own-curve values are 1,362 to 3,682 and -26 to
-39. `SparseInfluenceWarning` fires on 99.4 to 100% of the fits (`variance_rel_sd` above 0.125,
`sparse.py:72`). Its advice for these in-sample fits is the BCa interval (`sparse.py:367-377`).

### 2.5 Edgeworth order-of-magnitude check

`cleverly.inference.sparse.edgeworth_loss` with the law P moments of 2.3 at n = 5,000 predicts a
Wald shortfall of 0.029 (LTMLE, seed 13), 0.033 and 0.062 (SDR, seeds 11 and 12); the measured
shortfalls are 0.027 to 0.034. At twice the tail size it predicts 0.003. The term is driven by
`gamma^2`, not by kappa. For law B the formula predicts over-coverage (-0.008), against a measured
0.936: at n/κ ≈ 1 the expansion is not informative, which is what the tail-size rule says.

### 2.6 Candidates weighed

**Probe 1 (linearized bootstrap on the committed draws).** Each of the 1,000 committed `tau5`
draws is refitted (estimates equal the committed ones to the printed digit) and four intervals are
built from the fit's influence curve `D`, by resampling `D` (B = 1,999): percentile, BCa (`z0` from
the draws, acceleration `sum D^3 / (6 (sum D^2)^1.5)` as `bootstrap.py:398`), and the equal-tailed
and symmetric bootstrap-t of the studentized mean. A logit Wald (`ey`) and `atanh` Wald (`ate`)
interval reads the committed SE.

| interval | LTMLE `ey` | LTMLE `ate` | SDR `ey` | SDR `ate` | lowest SE quartile | width / Wald |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Wald (committed) | 0.917 | 0.916 | 0.923 | 0.919 | 0.70 to 0.72 | 1 |
| percentile | 0.922 | 0.917 | 0.924 | 0.918 | 0.72 to 0.74 | 0.99 |
| BCa | 0.923 | 0.913 | 0.921 | 0.908 | 0.74 to 0.79 | 1.05 |
| bootstrap-t, equal-tailed | 0.937 | 0.917 | 0.935 | 0.918 | 0.76 to 0.81 | 1.08 to 1.09 |
| bootstrap-t, symmetric | 0.929 | 0.923 | 0.929 | 0.924 | 0.71 to 0.73 | 1.13 to 1.14 |
| logit / `atanh` Wald | 0.933 | 0.915 | 0.935 | 0.921 | | |

BCa and the equal-tailed bootstrap-t move misses from below to above (BCa upper misses 2.2 to
2.7%, against 0.4 to 0.5% for Wald). None reaches the floor-safe region on the contrasts.

**Probe 2 (full-refit BCa, B = 199, the shipped `SDR(n_bootstrap=199, bootstrap_interval="bca")`)**
on the 81 committed `pricing_sdr_tau5` draws whose Wald interval for `ate[price_down]` missed and
30 random covered draws. The full-refit lower limit sits 0.25 SE below the linearized one (the
refit carries more skew); the upper limit 0.05 SE above. Full-refit BCa covers 31 of the 81 Wald
misses and misses 1 of the 30 covered draws (`ey`: 23 of 63, and 1 of 48). Projected over all
1,000 draws, with the linearized upper-miss rate less the 0.05 SE shift, BCa covers about 0.927
against 0.919. The projection is uncertain by about ±0.015; section 6 measures it.

**Probe 3 (correct learners).** 1,000 fresh draws of law P at n = 5,000 fitted with the property
learners (`FinalOutcome` and `SplinePseudo`, `mtp_pricing_common.py:404-475`), exact ratio,
plans `natural_prices` and `price_down`. Wald covers 0.936 to 0.944, SE ratio 0.988 to 0.997,
RMS ratio 1.02 to 1.03, corr(error, SE) -0.71 to -0.74, misses 0.050 to 0.056 above and 0.006
to 0.008 below, lowest SE quartile 0.78 to 0.81. The coupling is a property of the law's tail;
the primary main-terms learners (least squares at nodes 1 to 4) deepen it, because their residuals
are systematically negative where the cumulative ratio is large (low prices, purchase probability
near 1, a linear fit above it). That is a property of the own curve, which is why `n_kappa` takes
the larger of the EIF and the own curve.

**Probe 4 (SDR pseudo learner, projected or not).** 240 paired fresh draws of law B at n = 4,000,
`SDR` under `p4` with `CorrectOutcome`, first node `UnitRangePseudo` (the cell's learner) or
`RichPseudo` (the same basis without the [0, 1] projection), `mtp_boundaries_common.py:794-834`.

| first-node learner | bias / SD | SE ratio | RMS ratio | coverage | SD of estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| projected (the cell's) | -0.04 | 0.982 | 1.005 | 0.950 | 0.0250 |
| unprojected | -0.05 | 0.799 | 0.815 | 0.904 | 0.0305 |

**Verdict on each candidate.**

| candidate | merit | verdict |
| --- | --- | --- |
| (a) tail-size rule: below-rule cells report, gated twins at `n >= 2 n_kappa` | exact-law, outcome-blind, the project's existing rule (X39, X4); the cells are at 0.04 to 0.11 of the rule; Edgeworth predicts 0.003 loss at the rule | **chosen** |
| (b1) a variance correction (substitution or targeted variance, Tran et al. 2023 in spirit; a density-ratio contribution term) | targets a bias of the variance estimator that 2.1 finds absent (RMS ratio intervals contain 1). A substitution estimator of `E[D^2]` over a longitudinal MTP needs the conditional laws of every `L_t`, a full g-computation outside TMLE-first, and no source read here extends it; with exact ratios the ratio contributes no estimation variance | rejected |
| (b2) BCa, percentile, bootstrap-t, logit or `atanh` Wald | built from the sample, so blind to tail mass the sample lacks. Probes 1 and 2: best overall 0.937 on `ey`, 0.927 projected for full-refit BCa on `ate`; lowest SE quartile stays 0.70 to 0.81. Hall (1986, 1988 AoS): the two-sided equal-tailed bootstrap-t keeps an n^-1 error with coefficient in kappa - 1.5 gamma^2, which is huge here | rejected as the fix; BCa is **measured** as a reporting cell, because the shipped warning advises it |
| (b3) X39-style gated BCa rows below the rule | X39 gates BCa where Wald is below the rule. Here probe 2 projects BCa near 0.927, so a gated BCa row at R = 1,000 would pass the 0.90 floor with probability near 0.6: a coin toss, not a validated interval | rejected; reporting instead |
| (c1) estimator defect in the red cells | `LTMLE`, `SDR` and `lmtp` agree to 1e-8; LTMLE and SDR read alike; the SDR cell already projects its pseudo learner; the RMS ratio is 1 | none found |
| (c2) unprojected SDR pseudo-outcome regression | probe 4: a rich unbounded basis on the heavy transform reads RMS ratio 0.815 and coverage 0.904. The `SDR` default `pseudo_learner` is `SuperLearner(task="regression", clip=None)` (`longitudinal-tmle.md` "Choices that differ from LTMLE") | real hazard on a default path, **outside these cells**; open question 1 |
| ratio truncation | changes the estimand | refused |
| more replications at the committed n | the coverage itself is short | refused (never game) |

### 2.7 Probe compute

| probe | fits | wall on 4 workers | CPU |
| --- | --- | --- | --- |
| law B quadrature (5 plans, two orders) | none | 4 min | 0.1 h |
| law B and law P Monte Carlo moments | 7 fits of 10^6 rows | 6 min | 0.2 h |
| probe 1 | 2,000 refits at 5,000 | 232 s | 0.26 h |
| probe 3 | 2,000 fits at 5,000 | 262 s | 0.29 h |
| probe 2 | 111 SDR fits with B = 199 | 1,037 s | 1.15 h |
| probe 4 | 480 SDR fits at 4,000 | 206 s | 0.23 h |
| total | | | about 2.2 h |

## 3. Theory

**Estimand and identification.** `psi = E[Y^d]` for a modified treatment policy `d` applied
at each node (Definition 1 of the source, as `longitudinal-tmle.md` "Modified treatment policies
at a node" states it), identified by the sequential g-formula with the cumulative density ratio
`r_{1:t} = prod_{s<=t} g_s^d / g_s`. Contrasts are differences of two such means.

**Influence curve.** `D = Q_1^d - psi + sum_t r_{1:t} (Q_{t+1}^d - Q_t)`, with `Q_{tau+1} = Y`;
`mtp_boundaries_common.py:645-663` evaluates it on law B. Its variance is the efficiency bound;
`kappa = E D^4 / (E D^2)^2`.

**Remainder.** The `LTMLE` and `SDR` remainders are sums over nodes of products of the ratio error
and the outcome-regression error (`longitudinal-tmle.md:2180-2186`). With the exact ratio of every
cell here the remainder is 0 for any outcome learner, so `psi_n - psi_0 = (P_n - P_0) D(Q_n^*, r_0)`
exactly for `LTMLE`, and the analogous identity holds for `SDR`; the error is a mean of the
estimated curve, whose leading term is a mean of iid copies of the own curve `D(Q_inf, r_0)`.

**Tail size.** The plug-in variance `P_n D_n^2` has relative SD `sqrt((kappa - 1)/n)` to first
order. At `n_kappa = ceil((kappa - 1)/0.25^2)` it is 0.25, at `2 n_kappa` 0.177 (the project's
factor). The two-sided Wald coverage error of a studentized mean is of order `n^-1` with a
coefficient driven by `gamma^2` and kappa (Hall 1986, 1988 AoS, as read in
`band-finite-sample-sources.md` 3 and 3a). These laws have `|gamma|` 26 to 39 for the pricing
contrasts, so at n = 5,000 the term is several points of coverage and at `2 n_kappa` a fraction of
one (section 2.5). Nothing here needs a new limit theorem: the asymptotic contract is unchanged,
and the rule only says where a finite-sample Wald claim is gated.

**Linear-remainder verdict** (`guide/linear-remainder-audit.md`). **Not exposed.** No reduced
regression or mechanism is fitted on an estimated index: each sequential regression regresses an
outcome or transform on the observed history (audit rows "Continuous and point MTP" and "LTMLE
... longitudinal MTP", both "no"). Every twin reads an exact ratio, so the remainder is
identically 0 (an H2-type known mechanism). The new law-B `OracleRatio` is a known ratio, not an
estimated index. No detecting cell is needed.

## 4. Code

No file under `src/cleverly/` changes its numerical behaviour. The `src` edits are support-row
data (section 7.3).

### 4.1 Tail-size machinery

- `tests/studies/mtp_tail_size_common.py` (new). Holds:
  - `law_b_moments(plan, quantity, order)`: the quadrature of `kappa_b_quad.py`, generalised to
    law B' (`p5`, adding the atom term of `mtp_boundaries_common.py:520-545`) and to the **own
    curve** of the primary learners (least squares on `[W1, W2, A1]` at node 1, the quasibinomial
    GLM on the main terms at node 2, `canonical_mtp_boundaries.py:300-342` via `learners`) and of
    the calibration learners (`CorrectOutcome`, `RichPseudo` or `UnitRangePseudo`). The own curve
    needs the population limits of those regressions; compute them by solving the population normal
    equations on the same quadrature grid (and, for `LTMLE`, the limit fluctuation `eps_inf`,
    which is not 0 under a wrong outcome model). Return SD, skewness, kappa and `n_kappa`.
  - `law_p_moments(tau, quantity, fit, draws=10**8, seed)`: Monte Carlo moments of the own curve
    of law P. Fit the limit nuisances once on 10^7 rows with a numpy re-implementation of the
    declared learners and of the `LTMLE` fluctuation and `SDR` recursion (the pattern of
    `tests/long_horizon_sampling_sd.py`), then evaluate `D` on fresh chunks totalling `draws`.
    Report kappa with the 99% upper bound of a chunk bootstrap; `n_kappa` is declared at that
    upper bound. Fits: primary learners (`LTMLE` with `PRIMARY_ALPHA`, `SDR`), property learners
    as the EIF proxy. `canonical_mtp_pricing.py:262-310` is the configuration to match.
  - `classify(cells) -> (gated, below, not_computed)` with `WALD_REGIME_FACTOR = 2` and
    `WALD_GATED_STEP = 400`, imported from `tests/studies/longitudinal_sdr_properties.py:222-225`
    so the constants have one home.
- `tests/studies/mtp_boundaries_properties.py` and `tests/studies/canonical_mtp_boundaries.py`:
  add `BELOW_TAIL_SIZE`, `WALD_GATED_CELLS` and `TAIL_SIZE_NOT_COMPUTED` (the X4 names,
  `longitudinal_sdr_properties.py:321-345`) and a docstring paragraph stating the rule. Expected:
  below = the `p4` and `p4_sdr` calibration cells and the four `p4` truth rows of
  `boundaries_ltmle` and `boundaries_sdr`. `GATING_CELLS` (`mtp_boundaries_properties.py:182-191`)
  drops the Wald clauses of below-rule cells exactly as X4 did; the committed verdicts do not move.
- `tests/studies/mtp_pricing_properties.py` and `tests/studies/canonical_mtp_pricing.py`: the same
  three constants. Expected below: the four `tau5` `price_down` rows; `up_oracle_tau5`,
  `up_learned_classifier_tau5`, `up_learned_density_tau5` (n = 2,000); and, if the declared
  computation puts them there, the `tau5` `price_up` rows and the `tau3` `price_down` rows.
  The `lmtp` rows follow their `cleverly` rows.
- `tests/studies/evidence/red_cells.py:138-156` (`REPORTING_ROWS`): add the 8 pricing rows with
  "its truth gate; a reporting row, with n below the tail size" and the `p4_sdr` cell with
  "its calibration band; a reporting cell, with n below the tail size". Move their keys from
  `mtp-pricing-calibration` (676-692) and `X40-sdr-heavy-ratios` (703-705) to
  `X39-below-tail-size` (650-665), and delete the two owner entries.

### 4.2 The new study `mtp-tail-size`

- `tests/studies/canonical_mtp_tail_size.py` (new): `STUDY = StudyRecord(...)` with
  `slug="mtp-tail-size"`, `reference=None`, `publication_policy="gated"`, primary scenarios
  `pricing_ltmle_tau5_tail` and `pricing_sdr_tau5_tail` on law P at `N_P` (section 6.1), plans
  `natural_prices` and `price_down`, the primary learners and `PRIMARY_ALPHA` of
  `canonical_mtp_pricing.py:94-120, 262-310`, exact ratio (`mtp_pricing_common.OracleRatio`,
  `mtp_pricing_common.py:549-580`), `G_BOUNDS = (0.001, 1)`. `scenario_seed_owners` pairs the SDR
  scenario with the LTMLE draw, as `canonical_mtp_pricing.py:178-180` does. Estimands
  `ey_regimen[natural_prices]`, `ey_regimen[price_down]`, `ate_regimen[price_down vs natural_prices]`.
- `tests/studies/mtp_tail_size_properties.py` (new): the property families of section 6.
- `tests/canonical/mtp_tail_size/regenerate.py` (new; no `Reference`), and the registry entry
  beside `tests/studies/evidence/registry.py:671-672`.
- `tests/unit/test_mtp_tail_size_design.py` (new): every size, `R` and pass probability of
  section 6, computed, and the guard of section 5.

### 4.3 Law-B exact ratio on the classifier route

`tests/studies/mtp_boundaries_common.py`: add `OracleRatio`, the law-B twin of
`mtp_pricing_common.OracleRatio` (`mtp_pricing_common.py:549-580`): `fit` reads which plan the
label-1 block holds by applying each map of `MAPS` (`mtp_boundaries_common.py:357-363`) to the
label-0 doses; `predict_proba` returns `u = r / (1 + r)` with `r = node_ratio(plan, node, a,
mean, u)` (`:601-616`), the node read from the design width (node 1 `[A1, W1, W2]`, node 2
`[A2, W1, W2, L2, A1]`; check the stacked column order against `cleverly`'s classifier route before
relying on it). Why: the twins need n ≈ 104,400. The density route with the study's bin rule
`ceil(320 (n/2000)^(2/3))` (`canonical_mtp_boundaries.py:254, 322`) gives 4,471 bins there, and the
pooled-hazard design is rows times bins, about 4.7e8 rows a node, beyond 16 GB. The exact ratio is
the limit the binned oracle approximates, so the twin tests the same estimator property with a
remainder of exactly 0; it is a change of the ratio input, declared before the run, not a weaker
law. The fit key then reads `ratio="classifier"` (section 7.3).

### 4.4 Support rows and dispositions (after the twins pass)

- `src/cleverly/_support_rows.py:2408-2419`: delete the two `SHORTFALLS` entries for
  `G39.ltmle.tau5` and `G39.sdr.tau5`. Add `MEASURED_LIMITS` entries (`:2426-`) for both rows and
  for `G24.mtp.in_sample`, in the X39 form of `:2510-2516`, e.g. "X39-below-tail-size: the Wald
  interval is validated only at n of at least twice the exact-law tail size of the quantity. At
  n = 5,000, below the tail size <n_kappa> of ate_regimen[price_down vs natural_prices], coverage
  is 0.9160; bias -0.000974 to 0.0024, SE ratio 0.9310".
- `src/cleverly/_support_rows.py:4158-4255` (`_continuous_dose_rows`): add `"mtp-tail-size"` to the
  studies of `G39.ltmle.tau5` and `G39.sdr.tau5` and their twin cells; add the law-B twins to
  `G39.ltmle.tau2` and `G39.sdr.tau2` (their key: two nodes, classifier, in sample, binary); add a
  first note to each changed row stating the gated n, as `_lh_note` does (`:4613-4630`). Update the
  docstring (`:4159-4170`), which says the two-node density rows stand on `G10.continuous` and
  `G24.mtp.in_sample`.
- `tests/studies/evidence/support_dispositions.py`: remove `mtp-pricing-calibration` and
  `X40-sdr-heavy-ratios` from `FLAGGED_EXPERIMENTAL` (`:82-95`); delete `_X40_PRICE_DOWN`,
  `_PRICE_DOWN_LIMIT` and their comment (`:1340-1350`); rewrite `_X40_PRICING` (`:1351-1366`) and
  `_X40_BOUNDARIES` (`:1406-1417`) as `LIMIT` dispositions with the X39 texts; delete the
  `mtp-boundaries` entry of `NO_SHORTFALL` (`:1656-1660`), since the disposition now carries a
  stated limit. `X39-below-tail-size` is already in `LIMIT_OWNERS` (`:77`).

### 4.5 What does not change

`src/cleverly/inference/sparse.py` keeps its threshold and texts (open question 3). No estimator,
learner, refusal or default changes. `mtp-boundaries` and `mtp-pricing` artifacts and manifests
stay byte-identical; their module hash lists stay complete (`tests/unit/test_study_provenance.py`).

### 4.6 Committed diagnostic

`tests/diagnostics/fix5_heavy_ratios/` (`run.py`, `reading.csv`, small row files), the
pattern of `tests/diagnostics/x4_both_correct/`: the committed-draw readings of 2.1, the law-B
quadrature of 2.2, probe 1 on the committed draws, probe 4 on 240 paired draws, and the full-refit
BCa subset of probe 2. `tests/unit/test_heavy_ratio_reading.py` (new) rebuilds the numbers the
docs cite from `reading.csv` and the committed artifacts, like
`tests/unit/test_sdr_below_tail_size_reading.py`. Run time of `run.py`: about 2 CPU-hours, run
once, outside the fast tier.

## 5. Tests

Exact-law witnesses (fast tier unless marked):

1. **Quadrature convergence.** `law_b_moments` at orders 40 and 80 agree to 1e-8 relative; mass is
   1 to 1e-10; the pinned `p4` values are kappa 3,260.86 (contrast) and 2,764.97 (`ey`).
2. **Nonzero witness for the second inverse branch.** The `p4` ratio sums two branches
   (`mtp_boundaries_common.py:588-591`). Dropping the second branch in `law_b_moments` must move
   kappa of the contrast by more than 10% (a term that would vanish if the branch were lost).
3. **Nonzero witness for the cumulative product.** Replacing `r1 * r2` by `r1` in the last term
   must lower kappa below 1,000; this keeps the second node's ratio in the tail computation.
4. **Monte Carlo against quadrature.** At `tau = 2`, law P admits the quadrature of
   `mtp_pricing_common._quadrature` (`:257-285`). `law_p_moments(2, ...)` must agree with a
   quadrature of the same own curve within its reported 99% Monte Carlo bound. This validates the
   machinery used at `tau = 5`. Marked `study_design` if it exceeds the fast budget.
5. **Own curve against `cleverly`.** The numpy own-curve evaluator, fitted on a 5,000-row sample,
   reproduces `result[name].influence_curve` of the shipped fit to 1e-8 for `LTMLE` and `SDR`
   (the check `tests/unit/test_long_horizon_sampling_sd.py` makes for its laws).
6. **`OracleRatio` (law B).** On 2,000 rows its classifier-route `node_ratio` equals
   `mtp_boundaries_common.node_ratio` to 1e-12; the classifier-route estimate equals the
   density-route estimate within the binning error measured at n = 2,000 (declare the tolerance
   from a 50-draw pilot before the declaration commit); a mutation control (one-branch ratio, the
   `branch_necessity` defect of `mtp_boundaries_properties.py:229-280`) moves the estimate by more
   than 3 MC SE under the wrong outcome model.
7. **Guard.** `test_each_wald_cell_gates_only_at_twice_its_tail_size` for each of the three
   studies, as `tests/unit/test_longitudinal_sdr_design.py:779-811`: every below-rule cell is in
   `BELOW_TAIL_SIZE`, every gated n is the least multiple of 400 at or above `2 n_kappa`, and a
   mutation that sets one twin's n one step lower fails the check.
8. **Ledger.** `tests/unit/test_red_cell_ledger.py` passes with the moved keys; a check that each
   `REPORTING_ROWS` entry from these studies is in its study's `BELOW_TAIL_SIZE`.
9. **Support.** `tests/unit/test_support_dispositions.py` passes with the new dispositions; the
   G39 rows' notes name the gated n.
10. **Controls can fail.** The design test computes that each derived control of section 6 fails
    its band with probability at least 0.99 under the pilot's readings, and that the Wald control
    at n = 5,000 shows the shortfall (section 6.2).

## 6. Studies

One new study, `mtp-tail-size`, `gated`, Python only, no comparator. Fresh named seed streams
(`stream_seed(STUDY, ...)`), disjoint from both source studies. Sizes below are planner
estimates; the declaration commit fixes them from the declared computations of section 4.1 and
from pilots on the `diagnostic` stream.

### 6.1 Cells

| family / scenario | law and fit | n | R | role |
| --- | --- | --- | --- | --- |
| primary `pricing_ltmle_tau5_tail`, `pricing_sdr_tau5_tail` | law P, 5 nodes, primary learners, exact ratio, plans `natural_prices`, `price_down` | `N_P` = least multiple of 400 ≥ `2 n_kappa,upper` over `ey[price_down]`, `ate[price_down]` and the three fits of 2.3; planner range 43,600 to 118,000 | 1,000 | gated truth rows (bias, coverage floor, SE screen): the twins of the 8 red rows |
| `tail_coverage/p4_{ltmle,sdr}__primary` | law B, `p4`, primary learners, exact ratio (classifier route) | `N_B` ≥ 104,400 (own curve may raise it) | 1,600 | gated coverage cells, X4 clause shape (bias, SE screen 0.1 to 10, coverage floor 0.90 by 99% Clopper-Pearson): twins of the four passing `p4` rows |
| `interval_calibration/p4_{ltmle,sdr}__correctly_specified` with `__shrunken_se_control`, `__noise_control` | law B, `p4`, `CorrectOutcome`; SDR first node `UnitRangePseudo`; exact ratio | `N_B'` ≥ 104,400 | pooled rule, about 2,800 | gated calibration: the SDR cell is the twin of `p4_sdr` (closes `X40-sdr-heavy-ratios`); LTMLE twins the passing `p4` cell |
| `interval_calibration/up_oracle_tau5__…`, `up_learned_classifier_tau5__…` with controls | law P, `price_up`, the property learners of `mtp_pricing_properties.py:283-320` | least multiple of 400 ≥ `2 n_kappa,upper` (planner: 5,600) | pooled rule, about 6,400 | gated calibration twins of the two passing below-rule cells |
| `tail_coverage/price_up_tau5_*`, `price_down_tau3_*` | law P, primary learners | as computed | 1,000 | **only if** 4.1 classifies the committed rows below the rule |
| `below_tail_control/price_down_tau5_{ltmle,sdr}` | law P at n = 5,000, primary learners, `n_bootstrap=199`, `bootstrap_interval="bca"` | 5,000 | 1,000 | each fit writes a Wald row (the **control**) and a BCa row (**reporting**) |

The truth of every law P cell is the pinned Monte Carlo truth of `mtp_pricing_common.TRUTHS`
(`:141-163`) and of law B the quadrature `contrast("p4")`.

### 6.2 Controls and their target failure

| control | target failure | rule |
| --- | --- | --- |
| Wald at n = 5,000 (`below_tail_control`, Wald rows) | the below-tail-size shortfall the rule exists for: shows the study can see what the twins must not show | the 99% Clopper-Pearson upper bound of coverage must lie below 0.95. Planner pass probability at a true coverage of 0.92: the bound at R = 1,000 is about 0.941 when 920 cover, so the control passes unless 931 or more cover, probability about 0.89; the design test computes it from the committed rate and raises R in steps of 400 until it is at least 0.95 |
| `__shrunken_se_control` (SE × 0.70) of each calibration twin | an SE that is too small | the SE-ratio interval lies wholly below 0.93 |
| `__noise_control` of each calibration twin | an estimate noisier than its SE | the same; noise SD from the EIF SD of 2.2 (law B) or 2.3 (law P) |
| a coverage-floor control for each `tail_coverage` cell and the primary twins: the same draws with the SE × 0.70 | a coverage clause with no power | coverage's 99% upper bound below 0.90 |

### 6.3 Replications and pass probabilities

- **Truth twins (R = 1,000).** Pass needs at least about 923 of 1,000 covered (99% Clopper-Pearson
  lower bound ≥ 0.90), `|bias| / SD ≤ 0.25 - 2.576/sqrt(R)` and the SE screen. At a pilot coverage
  of 0.945 the coverage clause passes with probability about 0.995; the design test averages over
  a Jeffreys posterior from a 400-draw pilot per scenario (the X4 method, archived plan 4.3).
- **Coverage twins (R = 1,600).** As X4: 1,835 of 2,000 or 1,380 of 1,500; at 0.945, above 0.99.
- **Calibration twins.** The SE-ratio rule needs the 99% bootstrap interval of the SE ratio
  inside [0.93, 1.07]; under perfect calibration that passes with probability about 0.95 at
  R = 2,400 (guide/studies.md, "Sizing"). R is the smallest multiple of 400 with family-wise pass
  probability at least 0.95 and per-cell at least 0.90 by the arm-pooled predictive rule
  (`tests/studies/mtp_study_tools.py:replicates_from_pilot`), computed in the design test from
  400-draw pilots. At `2 n_kappa` the SE's CV is near 0.09, so the Jensen gap is near 0.004 and
  does not move the band.
- **Family-wise.** The design test states the joint pass probability of every gated clause of the
  study, which must be at least 0.95.

### 6.4 Declared red-cell reading

Declared in the module docstring before any run. A gated twin that fails is a red cell at an
in-regime n, so it is a defect suspect: diagnose with paired arms on fresh seeds, never rerun to
change a verdict, and the owner it would have closed stays open. A BCa row is `reporting`:
predicted coverage 0.91 to 0.94 (probe 2), stated before the run, gating nothing. If the Wald
control fails (covers at nominal), the study's premise is wrong: diagnose before registering.

### 6.5 Budget and where it runs

Per-fit seconds measured here on one core: law P `tau5` at 5,000, `LTMLE` 0.67 s and `SDR` 0.19 s
(three plans); at 10^6 rows, 49 s and 50 s. Two plans and linear scaling give the twin figures.

| part | CPU-hours |
| --- | ---: |
| declared `n_kappa` computations (law B quadrature, law P 10^8 draws) | 4 |
| pilots, 400 draws per gated cell | 4 |
| primary twins, R = 1,000 at about 118,000 | 3 |
| `p4` coverage twins, R = 1,600 at about 104,400 | 3 |
| `p4` calibration twins, about 2,800 each | 6 |
| `price_up` calibration twins at about 5,600 (oracle 1, learned classifier 14) | 15 |
| conditional `price_up` and `tau3` coverage twins | 1 |
| BCa control cells, B = 199, R = 1,000, `LTMLE` and `SDR` | 48 |
| total | about 84 |

Runs on the **local 16-core machine** through the local Study queue: about 6 hours wall with
16 jobs. A 4-core cloud runner would need about 21 hours, too close to the 24-hour limit with
restarts. The brief is headed "PRIORITY: fix study". Peak memory per worker at 118,000 rows is
below 1 GB (the 10^6-row fits ran four at a time in 15 GB).

## 7. Docs

### 7.1 Roadmap (`docs/roadmap.md`)

- Line 50: the fix row "heavy inverse weights" reads done when the owners retire (or is removed,
  as the other finished fixes are).
- Lines 463-468: delete the `mtp-pricing-calibration` and `X40-sdr-heavy-ratios` sentences.
- Lines 480-485: the `X39-below-tail-size` prose adds the price rows and the `p4_sdr` cell.
- Line 517 (`X39-below-tail-size` owner row): add the 8 rows and the cell, each with its tail
  size, its committed reading, and its gated twin in `mtp-tail-size` with the twin's reading.
- Lines 533 and 535: delete both owner rows.

### 7.2 Technical reference

- `docs/technical-reference/longitudinal-tmle.md:2210-2222`: retitle "The interval under heavy
  cumulative density ratios" stays as a heading (anchors link to it), rewrite the body: the
  shortfall is shared by `LTMLE` and `SDR`, the Wald interval is gated at `n >= 2 n_kappa`, the
  `p4` contrast has kappa 3,261 and `n_kappa` 52,158, the twin readings, the committed readings
  below the rule, the BCa reporting reading, and the refusal texts of section 1.
- `docs/technical-reference/method-evidence/mtp-boundaries.md:218-221, 277-278`: the `p4` cells
  and rows are below the tail size; link the new page.
- `docs/technical-reference/method-evidence/mtp-pricing.md:63-67`: the n = 2,000 to 5,000 history
  is re-read as below the tail size; link the new page.
- New `docs/technical-reference/method-evidence/mtp-tail-size.md` (statistician reader), with the
  generated sections of the other evidence pages; add it to the method-evidence index or toctree.
- `docs/technical-reference/method-evidence/red-cells.md`: the generated owner table and rows
  (lines 144-147 and the `mtp-pricing`/`mtp-boundaries` rows) regenerate from `red_cells.py`.
- `docs/technical-reference/method-evidence/validation-grid.md` and
  `docs/technical-reference/index.md:30`: add the new study.
- The support-row reference page that lists `G39` and `G24` notes, if generated, regenerates.

### 7.3 Labels, stated plainly

| label | before | after (twins pass) |
| --- | --- | --- |
| `G39.ltmle.tau5`, `G39.sdr.tau5` | Wald `experimental` (X40 shortfall) | Wald supported with a stated limit: validated at n ≥ `N_P`; at n = 5,000 coverage 0.916 to 0.923 |
| `G24.mtp.in_sample` (the SDR `p4_sdr` label) | disposition experimental, no shortfall applied (`NO_SHORTFALL`: the key cannot read the plan) | supported with a stated limit naming the `p4` tail size and the SDR twin |
| `G39.ltmle.tau2`, `G39.sdr.tau2` | unchanged kinds | cite the law-B twins as extra cells |
| `bootstrap_bca` on any G39 or G24 row | not licensed | not licensed (BCa is reporting) |

If a twin fails, its owner stays, the label stays as before, and the row reports the failure.

### 7.4 Procedure

`python -m tests.prose`, judge every finding, `python -m tests.prose --update`, record
`accepted: <reason>` in `tests/prose-report.md`; `nox -s docs` before hand-off. No data-scientist
page changes. The sequential-pricing tutorial reads `G39.ltmle.tau3`, which stays supported.

## 8. Order of work

1. `mtp_tail_size_common.py` with witnesses 1 to 5 (section 5). Compute and pin every `n_kappa`.
2. Guard constants in the two source studies, witness 7; no regeneration (check
   `git status -s tests/canonical/` is empty).
3. Law-B `OracleRatio` and witness 6.
4. `tests/diagnostics/fix5_heavy_ratios/` and its reading test.
5. The new study: module, properties, design test; pilots on the `diagnostic` stream; sizes and R
   fixed by the design test; declaration commit; design review (step-prompts section 7); smoke
   with two replicates per group; local-queue brief.
6. Run, read, register. Then, only on green twins: `red_cells.py`, dispositions, support rows,
   docs, roadmap. One PR, which merges once the study's gated cells pass.

Dependencies: none on other fix rows. Fix-8 part (e) (`ratio_trim=`) does not touch this design.

## 9. Open questions

1. **The SDR pseudo-outcome projection (probe 4).** An unprojected rich regression of the SDR
   transform under heavy ratios reads RMS ratio 0.815 and coverage 0.904 on 240 draws; the default
   `pseudo_learner` is unclipped. *Recommendation:* add it to the fix table as its own item (a
   confirmed interval shortfall on a default path ranks above experimental intervals), to study a
   `pseudo_bounds` projection onto the outcome range as the default with its own registered pair
   (projected positive, unprojected control). Projection onto a set that contains every true
   sequential regression is a contraction toward the truth, a standard step; but it moves every
   `lmtp`-paired SDR study, so it does not belong inside Fix-5.
2. **Study-wide twins for passing below-rule cells.** *Recommendation:* yes for every exact-ratio
   quantity and for `up_learned_classifier_tau5` (the route users take), as X4 did after its
   review (MAJOR 1); no twin for `up_learned_density_tau5`, whose owner is not fix work.
3. **The `SparseInfluenceWarning` advice.** It fires on almost every one of these fits and
   advises BCa. *Recommendation:* keep the text until the BCa reporting cells read; if BCa covers
   no better than Wald there, a follow-up edits `_IN_SAMPLE_ADVICE` for fits whose row licenses no
   `bootstrap_bca`, with the measured number.
4. **Classifier route for the law-B twins.** *Recommendation:* exact ratio on the classifier
   route (4.3). The alternative, the density route with the bins fixed at the n = 4,000 count
   (508), runs at about 100 s a fit (about 130 CPU-hours for the two calibration twins) and keeps a
   binning error that the study's bin rule was built to remove; it is not better on merits.
5. **G39 tau5 as supported with a stated limit.** It follows the X39 and X4 precedent
   (`X39-below-tail-size` is a `LIMIT_OWNERS` member). *Recommendation:* adopt, with the gated n in
   the row's first note, because the user then reads where the interval is validated; the
   alternative of keeping `experimental` would contradict the rule applied to `G23.in_sample`.
6. **Tell the owner plainly** that the 8 rows and the cell stay published red as standing records
   (as X4's cell did); what changes is that each quantity gets a gated in-regime claim and the
   red rows become explained, not unexplained, failures.
