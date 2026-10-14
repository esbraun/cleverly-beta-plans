# X39 plan review (rev 1)

**Verdict: amend then implement.** The engine scope, the oracle, the linear-remainder verdict and
most code anchors hold. Two design elements must change before the design test is written: the
MSM pairing compares different estimands, and the calibration-n rule chooses n from the statistic
it then gates.

Counts: **2 blocker, 7 major, 9 minor, 0 nit.**

Reviewer: adversarial statistical and code review, 2026-10-14, cleverly-tmle `bb7a0ce`, plans
`29ff7af`. Scratch: `_x39/review/` (`robust.py`, `sigma_inf.py`, `tail.py`, `sizecheck.py`,
`bias.py`, logs `sigma_5_2*.log`, `tail*.log`, `lmtp/`). Every command ran with
`/home/claude/cleverly-tmle/.venv/bin/python`. No repository file was edited.

**Sources.** I could not read any paper either. Every open host returned a proxy policy 403:
`arxiv.org` (2006.01366, 1705.02459v2, 1705.08582v1), `biostats.bepress.com`, `www.ebi.ac.uk`
(Europe PMC), `pmc.ncbi.nlm.nih.gov` and `web.archive.org`. The status endpoint records
`connect_rejected ... arxiv.org:443`. `gh api repos/nt-williams/lmtp/...` answered "GitHub access
to this repository is not enabled for this session". Only `raw.githubusercontent.com` worked. So
the locator checks below compare the plan with `docs/references.md`, which records first-hand
reads, and not with the papers.

## Verified plan claims

| claim | verdict |
| --- | --- |
| roadmap anchors: X39 652-670, milestone row 216, beta bullets 279-284, Eligibility 372-381, hard stops 393-396, comparison table 410-420 | verified |
| `SDR_REFUSED_SETTINGS` `estimator.py:213-214`; refusal `4241-4243`; `_resolve_tilts` refuses tilts `4271-4293`; `LTMLE` default `alpha=0.9995` at `4035` | verified |
| `refuse_regimen_rules` at `regimen.py:1186` | verified |
| `_fit_node_regression` at `sequential.py:1639`; node regressions use the observed history | verified |
| `sdr.py:1-30` transform and curve $w(\varphi_1-\hat\psi)$; bound acts as a misspecified ratio (26-31); `node_factors` 133; `range(horizon, 0, -1)` at 236 | verified |
| `data.py:343-356` documents the mapping form of `treatment_probabilities=`; `n_times = len(components)` at 384 | verified |
| default `g_bounds` (0.01, 1) | verified, `utils/bounds.py:36` |
| `canonical_ltmle.py` helpers at 175, 260, 304, 323; pins 29-34 | verified |
| `categorical_longitudinal_common.py` `BinaryComplementMechanism` 121-141, `KnownCategoricalMechanism` 144 | verified |
| `property_verdicts.py`: `OVERFIT_SE_FLOOR = 0.85` (163), `calibration_controls` (809-878), positive-suffix rule (834-837), calibration verdict (944-957) | verified |
| `registry.py` `Margins`: calibration bands (0.93, 1.07) and (0.92, 0.98); coverage floor reads the interval's lower bound (`performance.py:194`) | verified |
| `mar_attributable_properties.py:171-179` `independent_se` pattern | verified |
| `canonical_longitudinal_sdr.py:56-61` (reporting with merge-blocking cells) and 139-142 (`EXACT_ROWS`, `mix` G1) | verified |
| `canonical_stochastic_categorical_ltmle.py:16-27` (four copies, `mix` exact, `low` margins) and 34-41 (raise rule) | verified |
| `ltmle_regimen_adapter.R:66-67` "agree to between 1e-10 and 2e-7" | verified |
| `lmtp_crossfit_adapter.R:12-16` `lmtp_internal` | verified |
| `longitudinal_sdr/timing.csv`: `lmtp,all,15.543` | verified |
| weighted support sizes 424 / 1,704 / 6,824 and 1,380 / 8,292 / 49,764; g-formula terms 432 / 2,592 / 15,552 | verified by the formula $\sum_t 4m(2m)^{t-1} + 2\cdot 4m(2m)^{K-1}$ (output below) |
| a K-node exact oracle gives exact truths | verified independently: my own enumeration of the pilot law gives `psi=0.824161182431902` for `high` at K = 5 against the planner's `truth_5_2.json` `0.8241611824319018` |
| K = 3 pilot pooled inputs: $\bar r = 1.0009$, $s = 0.0354$, $\hat\tau = \tau_{80} = 0$; one cell 0.9973 and 17 cells 0.955 at R = 6,000 | reproduced (0.9974, 0.957) |
| K = 5 pilot table (ratios, coverage, median largest weight) | reproduced by re-running `an2.py` |
| `lmtp` audit: `tmle.R` training vs validation fluctuation, `sdr.R` `estimators.R` `theta.R` `make_folds.R` identical, `utils.R` adds `summary.SuperLearner` | verified by a fresh raw fetch; saved copies are byte-identical |
| "I did not find `rbind_depth`" (G0 risk) | moot: `f04a2b4` `R/tmle.R:15-16` already calls it |
| linear-remainder verdict: not exposed | **agreed** (section "Theory") |
| X32a promises end-of-study fits unchanged bit for bit | verified, `X32-plan.md:131` and W8 at 302 |
| declared runs wait for X32a | real: TRACKER row 12b, X32a implementing, not merged |
| X39 references in `docs/` and `tests/` | only `roadmap.md:216, 284, 652`; verified |
| `references.md:781` vdL & Gruber Theorem 2 supports the node-wise LTMLE consistency row | **not supported** (finding 9) |
| `references.md:670-676` states the Theorem 3 product $\sum_t \lVert\hat r_t-r_t\rVert\lVert\hat m_t-m_t\rVert$ | **not supported**: those lines say only "gives the TMLE limit under its stated conditions" (finding 9) |
| `fitprobe.log` ran "on the pilot law" | **not accurate**: `fitprobe.py` main calls `law.draw(K, m, 4000, 7)` with the defaults `c0=3.0, s=0.35`, not (0.10, 3.5) (finding 14) |

## Theory

The estimand, identification and influence curve of section 2.1-2.2 are right, with censoring in
$r_s$ and the known stochastic node inside $\bar Q_t$. The linear-remainder test passes: every node
regression is a regression of a generated outcome on $(H_t, A_t)$. No reduced regression on
$\hat g$ or on a fitted $\bar Q$ index exists. The fluctuation is a one-dimensional parametric
submodel. The audit row and the X4 screen reach the same verdict. The known-mechanism H2 reading
is right: with $\hat R_t = R_{0,t}$ the sum $\sum_t E_0[R_{0,t}(\hat Q_{t+1} - \hat Q^A_t)]$
telescopes to $\psi_0 - E_0\hat Q_1$, so the remainder is exactly zero for any outcome learner.

Two corrections, both in finding 9: the exact remainder carries the data-dependent target
$\tilde Q^A_t = E_0[\hat{\bar Q}_{t+1} \mid A_t, H_t, C_t=1]$, not $\bar Q^A_{0,t}$; and the node-wise
consistency row is miscited.

## Findings

### 1. Blocker: the MSM scenario pairs two different estimands, and G-P cannot hold for it

Evidence.
- Plan 5.4: `binary_k5_msm` against R `ltmleMSM` 1.3-0, "margins and the parity gate".
- `cleverly`'s working-model coefficient solves the least-squares normal equations
  $P_n[\sum h\,(dm/d\eta)\,\varphi\,(\bar Q - m)] = 0$ (`src/cleverly/msm.py:1195-1208`;
  `longitudinal/msm.py:9-17`). `ltmleMSM` fits a quasibinomial logistic projection. The shipped
  pages say so: "Raw `ltmleMSM` coefficients are not compared because they use a quasibinomial
  projection rather than this outcome-scale weighted least-squares parameter"
  (`ordinary-longitudinal-msm-projection.md:7-8`; `evidence.md:381`). With 6 plans and 2 terms
  the model is not saturated, so the two coefficients differ whenever the model is wrong.
- `ltmleMSM` defaults to `msm.weights="empirical"`. The plan's projection uses unit weights.
- `cleverly`'s MSM targeting is one pooled fluctuation over cells (`longitudinal/msm.py:32-44`).
  It is not the projection of per-regimen TMLEs. In the shipped projection study the paired
  differences are not at parity level. Command:
  `python3 -c "...replicates.csv.gz..."` on `tests/canonical/ltmle_msm/` gave
  `msm_regimen[(intercept)] 800 0.000324 5.04e-05` and `msm_regimen[duration] 800 0.000208 2.89e-05`
  (n, max, mean absolute difference). G-P (RMS within 1 percent of R's targeting move) is
  therefore the wrong gate for an MSM pair, in any pairing.

Remediation. Replace `ltmleMSM` with the shipped pattern: a fixed projection of the six per-plan
R `ltmle` fits with their joint influence curves (`tests/canonical/ltmle_msm/run_study.R`). Label
the pair "different estimator of a shared target" (pooled MSM fluctuation against projected
per-plan TMLEs). Read it under margins only, and exclude it from G-P. State the link (identity)
and the unit weights in the declaration.

### 2. Blocker: the calibration-n rule chooses n from the statistic it gates, and its stated outcomes contradict the pilot

Evidence.
- Rule (5.1 conclusion 3): the smallest n in {4k, 8k, 16k, 32k} at which a 400-replicate pilot
  puts every gated arm's SE ratio in [0.98, 1.03]. The window is narrower than the pilot noise
  (bootstrap SD 0.035). Command `python review/sizecheck.py`:
  `P(one arm in [0.98,1.03] | true ratio 1, 400 reps) = 0.516 ; 5 independent arms: 0.036`. A
  perfectly calibrated n is accepted with probability between 0.04 and 0.52, so the rule moves n
  upward on noise. Each upward step is a step to a size where the gate is more likely to pass.
  That is a pass bought with sample size, chosen by the same statistic, even though the final
  run uses fresh seeds.
- The plan's own readings contradict its stated outcomes. At K = 3, `('3','2','ltmle1','respond-low') 0.977 OUT of window`, so the rule does not give 4,000. At K = 5, n = 8,000,
  `respond ratio 1.052` (`an2.py`), so the rule does not give 8,000 for the rule plan either.
- The rule declares nothing for the case where no n in the grid qualifies.
- For the static K = 5 plans the grid cannot reach the asymptotic regime on the pilot law. The
  exact IC kurtosis governs how fast the plug-in variance converges. Command
  `python review/tail.py 5 2 {0,1} 0.1 3.5`, then `0.0 4.5` (`tail3.log`):

  | law $(s, c_0)$ | plan | exact $\sigma_{\mathrm{eff}}$ | $\kappa = E D^4/\sigma^4$ | rel. SD of $\hat\sigma^2$, n = 4k / 8k / 32k / 128k | 1st pct cum. follow prob. |
  | --- | --- | ---: | ---: | --- | ---: |
  | (0.10, 3.5) | `low` | 3.779 | 3,962 | 0.995 / 0.704 / 0.352 / 0.176 | 0.0121 |
  | (0.10, 3.5) | `high` | 3.552 | 4,720 | 1.086 / 0.768 / 0.384 / 0.192 | 0.0071 |
  | (0.0, 4.5) | `low` | 2.928 | 990 | 0.497 / 0.352 / 0.176 / 0.088 | 0.0107 |
  | (0.0, 4.5) | `high` | 2.755 | 1,950 | 0.698 / 0.494 / 0.247 / 0.123 | 0.0079 |

  At 32,000 the plug-in variance of a static K = 5 plan still has a relative SD near 0.35. A gated
  cell there passes or fails on the luck of its pilot.

Remediation. Choose the law and each gated cell's n by an exact-law criterion that does not read
the tested statistic, before any SE-ratio pilot. For example: $\sqrt{(\kappa-1)/n} \le c$ for
every gated plan, with $\kappa$ from `eif()` and $c$ declared (0.25 is a reasonable start). Also
require the minimum cumulative follow probability over the support to exceed the cell's lower
bound (finding 7). Use the pilot only to size R and to compute pass probabilities. If the
"realistic" law needs n above the grid for static K = 5 plans, gate them at that n. The
best-option rule forbids dropping them for cost. Publish n = 4,000 under `support_loss`.
Recompute the section 5.6 budget at that n. Q5's answer changes accordingly.

### 3. Major: the `lmtp` 9996b04 build breaks both shipped `lmtp_tmle` adapters, so G0 fails by construction

Evidence. At `9996b04`, `R/tmle.R:51` stores `fits[[time]] <- summary(fit, time, fold)`. That is
the new `summary.SuperLearner` (`R/utils.R:107-113`), a `data.table` of risk and coefficient. The
call ignores `.return_full_fits`, and line 100 returns `rbindlist(fits)`. The shipped adapters
predict from those objects:
- `lmtp_crossfit_adapter.R` checks `length(regressions$fits[[fold]]) != length(task$vars$A)` and
  calls `predict(regressions$fits[[fold]][[1]], under_shift, 1e-05)` (lines 228 and 234 of the
  file).
- `lmtp_policy_adapter.R:163` does the same.

Every S2 `lmtp_tmle` scenario (one fold and five folds, and the `mix` G1) therefore stops at
9996b04. The declared fallback then returns the row to `f04a2b4`, so the plan's choice in 5.5
point 3 is not what would run. `sdr.R` still honours `.return_full_fits`, so S3 is unaffected.
Commands: `diff lmtp/f04a2b4_tmle.R lmtp/9996b04_tmle.R` and
`diff lmtp/f04a2b4_utils.R lmtp/9996b04_utils.R` in `_x39/review/` (output above in this session;
the hunks are lines 17, 23-24, 50-54, 78-79, 100).

Remediation. Decide before step 4. Either write a 9996b04 variant of both adapters that rebuilds
R's unfluctuated plug-in without `fits` (for example a second `lmtp_sdr` or a refit of the
first-node regression), or drop R's `initial` column for S2 and rely on `untargeted_plugin`.
Otherwise, pin `f04a2b4` with the training-fold label. Then G0 tests a design that can pass.
Strike the `rbind_depth` concern.

### 4. Major: positives and primary rows are not sized, and the stated pass probabilities are wrong

Evidence.
- Section 5.3 says a bias positive with true bias below 0.15 SD passes with probability above
  0.99 at R = 1,000. Command `python review/bias.py`:
  `true bias 0.150 SD: P(pass at R=1000) = 0.721`; `0.095 SD: 0.990`.
- Pilot standardized bias at K = 5, three levels (same command): `ltmle1 high -0.242 respond -0.141`,
  `ltmle5 high -0.224 respond -0.101`. `respond` is a `targeting_necessity` and
  `double_robustness` positive in S2.
- The primary truth rows (5.4) claim pass probability above 0.99 "for a calibrated cell", at
  n = 4,000. The pilot shows K = 5 cells are not calibrated at that n: coverage 0.845 to 0.875
  for the binary static plans, SE ratio 0.468 for three-level `high`. Under
  `coverage_ci_lower >= 0.90` (`performance.py:194`) a true coverage of 0.875 fails with
  certainty at 1,200 replicates, and a red primary row blocks the merge (5.6).
- The same applies to `k5__simultaneous_band`, which spans every K = 5 plan, and to the
  `crossfit_overfitting` positive. Neither has a computed pass probability.

Remediation. The design test computes, from a pilot on the declared law at each cell's n, the
pass probability of every positive: bias, primary truth row, band, overfitting and power. Use
the brief's predictive rule, with a declared floor, before the declaration. Correct the 0.99
sentence. Where a K = 5 primary row cannot pass at n = 4,000, set the primary n by the finding 2
criterion. Do not drop the row.

### 5. Major: the mechanism-side mutations are blind with saturated learners on the exact law

Evidence. Section 4.1 makes saturated cell means the exact-witness learners. With exact
$\bar Q$ the update is zero and the estimate equals the g-formula for any weights. So the
c_t ≡ 1 mutation, the third-arm probability mutation and the dropped-factor mutations move no
estimate there. Section 4.2 asserts only "moves the exact-law estimate by more than 1e-3". This
is the "vanishes at the truth" case of `CLAUDE.md`.

Remediation. Run every mechanism-side mutation with the misspecified main-terms GLM. Assert two
things: the estimate moves, and the curve departs from `eif()`. Have the design test record the
exact-law shift of each mutation above its named floor.

### 6. Major: property-phase checkpoints are not on main, but the cloud plan depends on them

Evidence. Plan 3.3 and 5.6: "every property phase saves its results in parts". The budget is
about 19 hours on four cores with container restarts. On main, `_property_artifacts` has "No
cache, no checkpoint, no record" (`RM39b2-plan.md:71`). Property checkpoints arrive with RM39b2
(`RM39b2-plan.md:403-404`), which TRACKER row 0 lists as IN PROGRESS. Section 7 says only that
X39 follows "whatever contract is on main at step 4".

Remediation. Make the RM39b2 merge a hard dependency of step 8. Otherwise, split each study's
property families into separately declared runs that each fit inside one container lifetime, and
state how a lost part is rerun (same seeds, byte comparison).

### 7. Major: the moderate-support criterion does not do what it says, and it leaves g_bounds unstated

Evidence.
- "1st percentile of the cumulative follow probability ≥ 0.02, so the default lower bound of
  0.01 never binds" does not hold. Up to 1 percent of followers may sit below 0.01.
- The gated cells use a deliberately misspecified GLM. Where a bound binds, the bounded ratio is
  wrong on those paths, so the product term of 2.3 does not vanish. A red cell would then measure
  the bound, not the interval.
- `g_bounds` is not stated for the calibration cells or the primary scenarios. The pilot used
  (1e-8, 1).
- No pilot law meets the criterion. The 1st percentiles are 0.0121 and 0.0071 on (0.10, 3.5) and
  0.0107 and 0.0079 on (0.0, 4.5) (`tail3.log`). Every pilot reading therefore describes a law
  the gated cells cannot use.

Remediation. State the criterion as an exact minimum over the support (or as a bound on the
binding share that is exactly zero), and state `g_bounds` per cell. Use (1e-8, 1) on gated and
primary cells unless the minimum clears the default. Label the pilot readings as
non-declared-law readings.

### 8. Major: the sizing pools K = 3 arms with correlated replicates for K = 4 and 5 cells

Evidence. $k_{\mathrm{eff}} = 8$ treats arms that share replicates within one law as
independent. Within-law arms such as `respond` and `respond-low` are correlated, so the observed
between-arm variance is biased low and $\hat\tau = 0$ is partly an artifact. All 24 arms are
K = 3 at n = 4,000. The gated cells include K = 4 (never piloted) and K = 5, where the pilot
reads 0.87 to 0.95. Command `python review/sizecheck.py`: `k_eff=4 ... R=6000 ... fam17=0.709`,
`k_eff=2 ... fam17=0.238`.

Remediation. Keep the plan's fix (independent replicates per gated arm in the fresh pilot) and
add two things. Pool only arms of the same K and n regime. When $\tau_{80} > 0$, use the per-arm
predictive form (`sizing.py:family`). R = 6,000 is a floor that fits K = 3-like cells only, and
the pages should not quote it as derived for K = 5.

### 9. Major: two theory locators do not say what the plan cites them for

Evidence.
- Section 2.5 row 1 cites "van der Laan & Gruber 2012, Theorem 2, page 13" for "at every node,
  the outcome regression or the cumulative ratio is consistent". `references.md:781` records
  Theorem 2 as the global statement "$P_0 D^* = 0$ if $\bar Q = \bar Q_0$ or $g = g_0$". The
  node-wise ($\tau+1$-robust) property belongs to another source.
- Section 2.3 cites `references.md:670-676` for Theorem 3's product display. Those lines say
  only that Theorem 3 "gives the TMLE limit under its stated conditions".
- The 2.3 display writes $\bar Q^A_{0,t} - \hat{\bar Q}{}^A_t$. Telescoping gives
  $\tilde Q^A_t - \hat{\bar Q}{}^A_t$ with $\tilde Q^A_t = E_0[\hat{\bar Q}_{t+1}\mid A_t,H_t,C_t=1]$.
  The shipped SDR contract states the same distinction (`longitudinal-tmle.md:984`). The rate
  condition still follows, because the difference is a product of the ratio error and the
  next-node error. But the display is not an identity.

These lines go onto three evidence pages.

Remediation. Cite the node-wise consistency to Rotnitzky, Robins and Babino (2017) Section
4.7.1, Lemma 2 (`references.md:735-741`) or Luedtke et al. (2017) Section 2. Phrase it as "the
outcome regression at node t is consistent for the regression of the estimated next-node value".
Write the remainder with $\tilde Q^A_t$. Keep Q1's DOI read for the Díaz Theorem 3 wording.

### 10. Minor: the K = 5 "heavy weight" diagnosis holds for static plans but not shown for `mix`

Evidence. Command `python review/robust.py` and `python review/sigma_inf.py 5 2 1000000 21,22,23`:

| plan | $\sqrt n\,$SD at 4k / 8k | $\sqrt n\,$mean SE at 4k / 8k | $\sqrt n\,$SE at $n=10^6$ (3 seeds) | median max weight |
| --- | --- | --- | --- | ---: |
| `low` | 3.962 / 3.902 | 3.437 / 3.622 | 4.172, 3.890, 3.843 | 355.6 |
| `high` | 3.631 / 3.789 | 3.086 / 3.299 | 3.755, 3.498, 3.887 | 368.3 |
| `mix` | 0.993 / 0.884 | 0.899 / 0.901 | 0.896, 0.906, 0.904 | 28.5 |

The static plans fit the heavy-tail account. The SD is already near $\sigma_\infty$, the mean
SE is low, and $\kappa \approx 4{,}000$. Even at $10^6$ rows the plug-in SE varies by 10 percent
between seeds. The SE at $10^6$ matches the exact efficient SD (3.78 and 3.55) to within that
noise, so I see no missing censoring term. For `mix` the pattern is different: the mean SE is at
$\sigma_\infty$ and the estimator SD is 10 percent above it at 4,000, with modest weights. That
reading is 2.7 Monte Carlo SDs ($0.035 \times 0.9$), so it may be noise, but "heavy weights"
does not explain it.

Remediation. Make step 3 depend on step 2, so that the K-node curve-equals-`eif()` witness
passes before any pilot is read. In the design test, report the decomposition (SD against
$\sigma_\infty$, mean SE against $\sigma_\infty$) per gated arm.

### 11. Minor: G-P needs an absolute floor and a stated scope

Evidence. "1 percent of R's targeting move" applies "for each scenario and estimand". No
criterion keeps the move well above parity noise (2e-7 at two nodes) for static plans and
contrasts. Only `targeting_necessity` plans carry the 3 SD criterion.

Remediation. Gate RMS(diff) ≤ max(0.01 RMS(move), a named floor), for estimands whose design-test
move exceeds 100 times the floor. List the excluded estimands.

### 12. Minor: the noise-control direction and the power SD

Evidence. Section 5.3 says the noise control reads "at most $1/\sqrt2$, lower when the fit is
inefficient". The ratio is $(1+\sigma^2_{\mathrm{eff}}/\sigma^2_\infty)^{-1/2} \ge 1/\sqrt2$. It
rises toward 1 when the misspecified fit is inefficient. The power n uses $\mathrm{SE}_{\mathrm{EIF}}$,
which overstates power when $\sigma_\infty > \sigma_{\mathrm{eff}}$.

Remediation. Compute both from the exact $\sigma_\infty$ of the declared GLM, which the weighted
realization gives. Assert the noise-control ratio's upper limit is below 0.93.

### 13. Minor: saturated learners at K = 5 can meet empty follower cells

Evidence. `double_robustness` and `sequential_double_robustness` use saturated cell means at
n = 2,000 to 8,000. Node-5 follower histories number 64 (binary, dynamic) and more under
categorical plans.

Remediation. The design test computes, from the exact law, the probability that a needed cell is
empty at each n. It declares what the learner does in that case.

### 14. Minor: the probe narrative misnames its law

Evidence. `fitprobe.log` comes from `law.draw(K, m, 4000, 7)` with defaults `c0=3.0, s=0.35`
(`_x39/fitprobe.py:46`; `law.py` defaults). Section 3.1 says "the pilot law".

Remediation. Correct the sentence.

### 15. Minor: categorical SDR has evidence at K = 5 only

Evidence. S3 runs three levels only in `sdr_categorical_k5*` and the K = 5 calibration column.
The beta bullet reads "categorical `LTMLE` and `SDR` ... over three to five decisions".

Remediation. Add three-level SDR calibration at K = 3 and 4, which costs little. Otherwise, state
on the page why K = 5 covers K = 3 and 4.

### 16. Minor: name the paired policy contrast that carries the leakage and covariance controls

Evidence. The roadmap asks for "leakage and covariance controls for the paired policy contrasts".
The `crossfit_overfitting` cells name no estimand. The covariance control uses static plans
(`switch` and `always`).

Remediation. Run `crossfit_overfitting` on `mix_vs_low`. Consider a stochastic pair that shares
nodes 1 to K-1 (`mix` against `mix` then `low`) as a second `inflated_se_control`.

### 17. Minor: two-node statements the page list misses

Evidence. `tests/e2e/test_ltmle.py:236` says "every oracle law in this repository has two nodes".
That becomes false. `evidence.md:378` (end-of-study row, "not covered") and `:380` (SDR row) need
the K-node evidence too. The plan's list covers the five Limits pages, `longitudinal-tmle.md`,
`evidence.md` 362-383, `index.md`, `method-benchmarking.md`, `references.md`, the user guide and
the roadmap.

Remediation. Add these lines to section 6.

### 18. Minor: the order puts the law search before the IC witness

Step 3 depends on step 1 only. See finding 10. Make it depend on step 2.

## Open questions

| # | answer |
| --- | --- |
| Q1 | Agree, and widen it. I also could not read any paper (403 on every open host listed above). Besides the DOI read, fix the two locators of finding 9 now. They are wrong against `references.md` itself, not only against the papers |
| Q2 | Not as written. 9996b04 breaks both `lmtp_tmle` adapters (finding 3). Pin it only with a 9996b04 adapter path decided before step 4. Otherwise pin f04a2b4 with the training-fold label. The audit verdict (validation-row per-fold fluctuation, mean-zero curve, not the pooled update) is right |
| Q3 | Agree: no re-point |
| Q4 | Agree: no survival curves. The row names end-of-study studies (`roadmap.md:654`), and the beta bullets (279-284) name categorical and stochastic configurations with censoring, not curves. X14 and X32 own curves |
| Q5 | Keep the static K = 5 plans gated. Set their n by an exact-law criterion, not by the SE-ratio pilot (finding 2). The moderate criterion already requires a milder law than the pilot's (finding 7). Resolve the two statements into one declared rule |
| Q6 | Agree: three studies |
| Q7 | Agree. Also see finding 16 |
| Q8 | $k_{\mathrm{eff}} = 8$ is not justified, because the arms share replicates within a law. The fresh pilot with independent replicates per arm settles it. Pool only like cells (finding 8) |
| Q9 | Agree. X32a's contract keeps end-of-study fits bit-identical (`X32-plan.md:131`, W8), so a byte-identity smoke at the merged head is enough. RM39b2 is the harder dependency (finding 6) |

## Row checks

- **K-node exact oracle.** One row per support point with weight equal to its mass gives exact
  truths: my enumeration reproduces `truth_5_2.json` to 1e-15. The size is feasible: 49,764 rows
  at K = 5 with m = 3. The bridge witness against the two-node N-row realization is the right
  first step.
- **X32a dependency.** It is real (TRACKER row 12b: implementing, fourth declaration, not merged),
  and it is conservative, because X32a promises end-of-study identity.

## Commands and outputs cited

```
$ python review/sizecheck.py
arms 24 mean 1.0009 s 0.0354 tau_hat 0.0 tau80 0.0
k_eff=8 predSD=0.0125 R=6000 cell=0.9974 fam16=0.959 fam17=0.957
k_eff=4 predSD=0.0177 R=6000 cell=0.9800 fam16=0.724 fam17=0.709
k_eff=2 predSD=0.0250 R=6000 cell=0.9189 fam16=0.258 fam17=0.238
P(one arm in [0.98,1.03] | true ratio 1, 400 reps) = 0.516 ; 5 independent arms: 0.036
['3', '2', 'ltmle1', 'respond-low'] 0.977 OUT of window
$ python review/bias.py
5 3 ltmle1 400 low +0.039 high -0.242 respond -0.141 mix -0.060
5 3 ltmle5 400 low +0.099 high -0.224 respond -0.101 mix -0.060
true bias 0.095 SD: P(pass at R=1000) = 0.990
true bias 0.150 SD: P(pass at R=1000) = 0.721
$ OMP_NUM_THREADS=2 python review/sigma_inf.py 5 2 1000000 21,22,23
5 2 1000000 21 sqrt(n)*SE {'low': 4.172, 'high': 3.755, 'respond': 2.179, 'mix': 0.896}
5 2 1000000 22 sqrt(n)*SE {'low': 3.89, 'high': 3.498, 'respond': 2.131, 'mix': 0.906}
5 2 1000000 23 sqrt(n)*SE {'low': 3.843, 'high': 3.887, 'respond': 2.158, 'mix': 0.904}
$ python review/tail.py 5 2 1 0.1 3.5
K=5 m=2 arm=1 psi=0.824161182431902 ...   (truth_5_2.json: 0.8241611824319018)
row counts (formula): K=3,4,5 m=2: 424, 1704, 6824; m=3: 1380, 8292, 49764
```
