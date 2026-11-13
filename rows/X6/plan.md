# X6 plan: continuous-time survival and competing risks, parts (a) to (f)

Rev 1, 2026-11-13. Planner: cloud thread "Add continuous-time survival and competing risks"
(jceyf4). Code cited at cleverly-tmle `d25c4631` (main after X91 part G, #636). The roadmap row is
`docs/roadmap.md:799-819`. This plan stands alone: a reviewer or implementer needs no other file,
but every claim names the file it rests on.

**[derivation]** marks this plan's own reasoning. **[relayed]** marks a source statement that a
first-hand reading recorded in the plans repo and that I did not re-read here. No PDF is in the
cloud container, so no paper was read first-hand in this session (section 0).

## Summary

| part | what ships | study | where it runs | PR |
| --- | --- | --- | --- | --- |
| (a) early-time SE | a predictable-variation (model-based) variance, read on the range-logit scale, as the default interval of `ContinuousSurvivalTMLE`; a declared events-per-cell support rule replaces the 40% event-share floor | new `continuous-survival-variance` (held-out laws), and the registered `continuous-time-survival` regenerates once | new study cloud (about 25 CPU-h); regeneration local (about 100 CPU-h) | A |
| (b) one cause, three causes | studies only, plus the support rule's `causes == 2` condition lifted | new `continuous-survival-causes` | cloud (at most 50 CPU-h) | B |
| (c) result methods | `curve()`, `contrast()`, `ratio()`, `rmst()`, `rmtl()`, `to_dict()` and `evalue`; restricted means enter the targeted vector through `restricted_horizons=` | new `continuous-survival-functionals` (risk ratio, RMTL, RMST, band) | cloud (about 16 CPU-h) | C |
| (d) bootstrap | `n_bootstrap=` full-refit bootstrap (percentile and BCa), copies of a unit in one fold | new `continuous-survival-bootstrap` | local; budget is Eric's call (8.4) | D |
| (e) time-varying treatment and covariates | the continuous-time TMLE of Rytgaard, Gerds and van der Laan (2022), with competing causes | new `continuous-time-longitudinal` | local (about 150 CPU-h) | E, after reading R1 and X70 (b2) |
| (f) `concrete` comparator | three paired cells against `concrete` pinned by commit | comparator phase of `continuous-time-survival` | local R, never blocks | F |

Linear-remainder verdict: **not exposed** in any part (2.7).

## 0. Sources read

### 0.1 Code and artifacts (read first-hand at `d25c4631`)

| source | locator | what it gives |
| --- | --- | --- |
| `src/cleverly/survival/engine.py` | 47-51 `_gap`; 230-355 `ContinuousSurvivalTMLE.__init__`; 359-406 `_arms`, `_causes`; 475-677 `_fit_arrays`; 680-702 `_off_grid_share` | the engine, its refusals, the grid, folds, nuisance loop, weight floor, walk call, band |
| `src/cleverly/survival/_targeting.py` | 38-76 `Problem`; 131-171 `evaluate`; 174-196 `_direction`; 199-228 `tilt_jumps`; 311-435 `walk` (factual mask 375-376, 385-386) | the influence curve on the grid, the reverse-cumsum direction, the walk |
| `src/cleverly/survival/result.py` | 26-58 limits; 65-171 `continuous_survival_support`; 243-329 `build_estimates`; 332-462 `ContinuousSurvivalResult` | levels carry bounds (0, 1), differences (-1, 1), ratios on the log scale; no `curve`, `contrast`, `ratio`, `rmst`, `to_dict` |
| `src/cleverly/survival/data.py` | 14-27, 143-183, 213-302 | the study route, `static_arms`, the method refusal |
| `src/cleverly/survival/cox.py` | 36-43, 115, 429-502, 505-513 | Cox library, Breslow ties, the mixed-library refusal |
| `src/cleverly/sensitivity/evalue.py` | 494-535 `_select_time_to_event`; 538-552 the continuous refusal; 908-916 the `time_to_event_rr` branch | the E-value route to reuse |
| `src/cleverly/study.py` | 1595-1625 the `grid="continuous"` refusal; 4610-4650; 6626-6637 | the study route |
| `src/cleverly/inference/influence.py` | 160 `parameter_bounds`; 691 `kish_count`; 1012-1028 `small_sample_df`; 1045 `interval_scale`; 1084-1106 `_wald_interval`; 1638-1743 `make_estimate` | Fix-3 PR 1 functions on main; the identity Wald interval still the default |
| `src/cleverly/inference/bootstrap.py` | 74-87, 145, 282-371, 398, 529-642, 739-791 | the library bootstrap: percentile, BCa, studentized band, `run_index_bootstrap` |
| `src/cleverly/inference/results.py` | 198 `smooth_contrast`; 797 `ratio_contrast`; 1021-1051 | delta-method contrasts on stored curves |
| `src/cleverly/longitudinal/estimator.py` | 2004 `contrast`; 2122 `ratio`; 2352 `rmst`; 2492 `rmtl`; 2828 `curve` | the API shape to mirror |
| `src/cleverly/_support_rows.py` | 5769 `EXEMPT_STUDIES`; 5871 its `continuous-time-survival` entry | the exemption shape |
| `tests/studies/continuous_survival.py`, `continuous_survival_law.py` | whole files | the registered study, its law, truths, closed-form `efficiency_sd` |
| `tests/canonical/continuous_survival/early-time.csv` | 6 rows, 7,586 fits | the registered early-time reading |
| `tests/studies/continuous_survival_pilot.csv.gz` | 1,000 draws per cell | the pilot |
| `tests/studies/repeated_sizing.py` | 87-126, 281-398 | `calibration_pass`, `calibration_control_probability`, `joint_band_pass_probability` |
| `tests/studies/evidence/registry.py:25` | `Margins` | SE-ratio band (0.93, 1.07), coverage band (0.92, 0.98), confidence 0.99 |
| `tests/studies/evalue_limit_coverage.py` | 1-40 | an E-value limit is a monotone map of the RR limit, so RR coverage is the claim |
| `tests/unit/test_continuous_survival.py` | 43-146 exact `PointLaw` helpers; 213 factual-tilt mutation; 717 support test | the exact-law machinery to extend |
| `docs/roadmap.md` | 85, 429, 535 (`X20-bootstrap`), 799-819 (X6), 1848 | scope; the cross-fitted bootstrap precedent |
| `docs/technical-reference/continuous-time-survival.md` | whole page | estimand, EIF, walk, refusal table |

### 0.2 Plans-repo readings relied on (first-hand by other threads)

| source | locator | what it gives |
| --- | --- | --- |
| `X91-sources.md` §8 (local research thread, PDFs and clones) | table of items 9-15; 8.2, 8.3, 8.5, 8.8 | item 10 = Rytgaard and van der Laan (2024), *Biometrika* 111(1):129-145, DOI 10.1093/biomet/asad033, read as arXiv:2107.01537v2: EIF Sec 3.1, Def 1, Sec 3.4, Remarks 1-3, Assumption 1, Sec 4.1-4.3, Theorem 1, Lemma 1, Table 4 **[relayed]**. Item 9 = Rytgaard, Eriksson and van der Laan (2023), *Biometrics* 79(4), DOI 10.1111/biom.13856, read as arXiv:2106.11009v1: remainder Sec 4.2, a product of $(S_{c,0}\pi_0 - S_c\pi)/(S_c\pi)$ and $(\lambda_0 - \lambda)$ **[relayed]**. Item 12 = `concrete` 1.0.5 source and arXiv:2310.19197v2 **[relayed]**. 8.8: PyTMLE's study finds rare events at early times fail on one side, and that a second-stage percentile bootstrap is worse than Wald under rare events **[relayed]** |
| `X91-G-design.md` | 1-62 (scope, refusals moved to X6), 210-211 (`concrete` divides the cutoff by a further 3, `getEIC.R:108`), 284-310 (curve, band, off-grid), 529-560 (study as run: 10 h 57 min on 9 jobs) | the engine's design and the cost of the registered study |
| X70 `sources.md` §2 on plans branch `claude/project-thread-tkiwcw` | Rytgaard, Gerds and van der Laan (2022), *Ann Statist* 50(5):2469-2491, DOI 10.1214/21-AOS2114, read first-hand: Theorem 1 and display (19) (canonical gradient as a sum over the non-interventional counting processes $x \in \{\ell, a, d\}$), displays (12)-(13) and Remark 1 (double-robust remainder), (15)-(18) (clever weights), §5 (targets $Z$, not the covariate density), §7.3 (iterate to $s_n$), §9 (simulations). Supplement S3.2 not obtained; arXiv v1 App C.2 read instead **[relayed]** | the base of part (e) |
| X70 `plan.md` rev 3.3, same branch | 22-34, 300-317 | X70 (b) split into (b1) held designs and (b2) treatment at every node, both with competing causes |
| `rows/Fix-3/plan.md` rev 4 | 2.6, 5.6 | E1: range-logit Wald for every bounded unclustered target; PR 2 flips the default and audits every bounded row exactly from committed estimates |
| `rows/Fix-5/plan.md` rev 3.3 | 4.1-4.3, 4.9, Decision | `CovarianceRule "policy_weighted"`, `variance_source`, support kind `wald_policy`; the max-of-two-variances construction |

### 0.3 Reading requests

| id | source | exact question | blocks |
| --- | --- | --- | --- |
| R0 | Rytgaard and van der Laan (2024), *Biometrika* published version | the published section, display and theorem numbers matching arXiv v2's Sec 3.1 (EIF), Sec 4.3 (stopping), Remark 2 (metric) and Table 4; does the published version state the remainder of the absolute risk, and where? | the citations in the docs of every PR (not the code) |
| R1 | Rytgaard, Gerds and van der Laan (2022), Supplement S1, S2.1, S3.2 | (i) S1: is the proof of Theorem 1 generic over the set of non-interventional counting processes, so that $J$ competing death processes $N^{d_1}, \dots, N^{d_J}$ with $Y = N^{d_j}(\tau)$ add a term $\int h^G h^{d_l} (dN^{d_l} - d\Lambda^{d_l})$ each? (ii) S2.1: the Donsker condition with finitely many monitoring times, and whether it needs a bound on their number uniform in the unit. (iii) S3.2: does it match arXiv v1 App C.2's backward recursion over observed event times, and how are ties between monitoring and event times ordered? | part (e) only. X70 already asked the local research thread for this paper; R1 extends that request |
| R2 | Andersen, Borgan, Gill and Keiding (1993), *Statistical Models Based on Counting Processes*, Sections II.4 and IV.1 to IV.4 | the predictable-variation and optional-variation estimators of the variance of the Nelson-Aalen and Aalen-Johansen estimators, the discrete-jump form of the predictable covariation, and any small-sample comparison of the two | the docs' citation for (a)'s variance; the code rests on the derivation in 2.1.3 |
| R3 | van der Vaart and Wellner (1996), Section 3.6 (empirical bootstrap); Cai and van der Laan (2020), *Electron. J. Statist.* 14(1), on bootstrapping TMLE with data-adaptive nuisances | (i) the Hadamard-differentiability conditions for the bootstrap delta method; (ii) what Cai and van der Laan prove and what they warn about for a bootstrap of a cross-fitted or data-adaptive fit | part (d)'s support claim |
| R4 | Giacomini, Politis and White (2013), *Econometric Theory* 29(3), "A warp-speed method for conducting Monte Carlo experiments involving bootstrap estimators" | the conditions under which one bootstrap draw per Monte Carlo replicate estimates a bootstrap interval's coverage, and whether they cover a percentile interval of a non-smooth (selected-library) estimator | part (d)'s study budget (8.4) |
| R5 | the `concrete` repository (`imbroglio-dc/concrete` on GitHub) and the CRAN archive notice | the commit that matches the CRAN 1.0.5 tarball byte for byte, the archive date and reason | part (f) |

## 1. Scope

### 1.1 What ships

**(a) The early-time standard error.** A predictable-variation variance $\hat\sigma^2_{\mathrm{pv}}$
(2.1.3) becomes the default variance of every risk, risk difference, risk ratio and restricted mean
of `ContinuousSurvivalTMLE`, read on the range-logit scale of Fix-3's E1. `variance=` on the engine
takes `"predictable_variation"` (default) or `"influence_curve"` (today's). The band keeps the
influence-curve correlation and takes each half-width from the reported SE (2.1.5). The support
rule's lower event-share bound (`MEASURED_EVENT_SHARE[0] = 0.4`, `result.py:26`) is replaced by an
events-per-cell floor read from the study's ladder (1.1, "declared rule", and 5.1).

**(b) One event type and three causes.** No engine change: `_causes` (`engine.py:389-406`) already
takes one cause and any number. The support rule's `causes != 2` reason (`result.py:65-171`) is
lifted to "one, two or three causes" after the study passes. Four or more causes stay experimental
with the existing reason text.

**(c) Result methods.**

- `curve(scale="risk" | "survival")`: the targeted points only, with pointwise intervals and the
  band columns when the fit has one.
- `contrast(function, names, *, name=None, scale="difference", gradient=None, transform=None)`:
  a smooth function of reported estimates by `smooth_contrast` (`results.py:198`), as on LTMLE
  (`estimator.py:2004`).
- `ratio(numerator, denominator, *, kind="rr" | "or", view="risk" | "survival", name=None)`: two
  risks of the two arms at one cause and time, on the log scale (`ratio_contrast`, `results.py:797`).
- `rmtl(arm, tau, cause=None, *, versus=None)` and `rmst(arm, tau, *, versus=None)`: read targeted
  restricted means. The engine gains `restricted_horizons: Sequence[float] = ()`; each $\tau$ adds
  $J$ targets per arm (2.3).
- `to_dict()`: a JSON-ready mapping of every estimate's `ParameterEstimate.to_dict()` (`influence.py:1371`),
  the record and the settings.
- `evalue(result, (numerator, denominator))` reads `result.ratio(...)` through a new
  `_select_continuous` beside `_select_time_to_event`.

**(d) A full-refit bootstrap.** `n_bootstrap: int = 0`, `bootstrap_interval: "percentile" | "bca"`,
`n_jobs` on the engine and through `TMLEMethod`'s bootstrap settings. Each replicate resamples units
and reruns everything: folds, selectors, the walk.

**(e) Time-varying treatment and covariates.** A new engine `ContinuousLongitudinalTMLE` in
`cleverly.survival` for the risk of each cause by $\tau$ under static treatment regimes at every
treatment monitoring time, with time-varying covariates, right censoring and competing causes, by
the targeting of Rytgaard, Gerds and van der Laan (2022) (2.5). Starts only after R1 and X70 (b2).

**(f) A comparator.** Three paired cells against `concrete` pinned by commit (5.6), in a later PR,
run locally.

### 1.2 What is refused, with the text

All are `CapabilityError` with `RefusalReason` as shown, raised before any learner.

| id | request | reason | text |
| --- | --- | --- | --- |
| C1 | `rmst(tau=...)` or `rmtl(tau=...)` with a $\tau$ not in `restricted_horizons` | `API_REDIRECTION` | "rmtl() reads a restricted mean the fit targeted, and {tau} is not one of restricted_horizons={declared}. The risks at the target times do not solve the score of their integral: between them the score equation held at about 60% of random times in the registered study. Refit with restricted_horizons=({tau},)." |
| C2 | `curve()` or `ratio()` at a time that is not a target time | `API_REDIRECTION` | "{t} is not a target time, and a risk between target times solves no score equation of the fit. Add it to horizons." |
| C3 | `ratio()` of two estimates that are not the two arms' risks at one cause and time | `API_REDIRECTION` | "ratio() compares the two arms' risks at one cause and one time; for any other smooth function of reported estimates use contrast()." |
| C4 | a $\tau$ past an arm's follow-up | `IMPLEMENTATION_GAP` | the existing follow-up text (`engine.py:503-508`), with "restricted horizon" for "target time" |
| C5 | `variance="influence_curve"` together with `n_bootstrap` | none, `ValueError` | "the bootstrap interval does not read variance=" |
| C6 | a bootstrap where more than 1% of replicates raise `DataError` | interval withheld, status `"bootstrap_unstable"`, `ConvergenceWarning` | "{k} of {B} bootstrap refits failed ({reasons}); the percentile interval would condition on the replicates that fit, so it is withheld. The Wald interval stands." |
| C7 | (e): a dynamic or stochastic regime, a continuous treatment, an intervention on the monitoring intensity | `IMPLEMENTATION_GAP` | "the continuous-time longitudinal TMLE estimates static regimes at every treatment time; Rytgaard, Gerds and van der Laan (2022) treat dynamic regimes, but no study here measures one." Roadmap: none (8.6) |
| C8 | (e): competing causes, if R1 (i) answers no | `IMPLEMENTATION_GAP` | "the canonical gradient of Rytgaard, Gerds and van der Laan (2022) is proved for one death process; competing causes have no proof read here." |

Unchanged: every refusal in the technical reference's table (`continuous-time-survival.md`,
"What is refused") and the study-route refusal at `study.py:1595-1625`. Their roadmap ids move
when the row closes (8.6).

### 1.3 Out of scope

HAL (decision). Clusters, observation weights, a dose, more than two arms, rules and stochastic
policies, eliminated causes, known mechanisms, mixed hazard libraries (`cox.py:470-478`), delayed
entry, interval censoring. None is in the X6 table, though several refusals cite X6 (8.6).

## 2. Theory

Notation: unit $O = (L, A, \tilde T, \Delta)$, grid $u_1 < \dots < u_M$ the observed times up to the
last horizon (`engine.py:509-510`), $\Lambda_l$ the cause-$l$ cumulative hazard with jumps
$d\Lambda_l(u_m \mid a, L)$, $S = \prod (1 - \sum_l d\Lambda_l)$, $S_c$ the censoring survival,
$\pi(a \mid L)$, and $w_a(u, L) = 1 / \max\{\pi(a \mid L) S_c(u^- \mid a, L), g_{\min}\}$ with the
floor of `engine.py:576-581`.

### 2.1 Part (a): the early-time standard error

#### 2.1.1 Estimand, identification, influence curve, remainder

Unchanged from the shipped engine: $\psi_{a,j,t} = E\,F_j(t \mid a, L)$, identified under
consistency, no unmeasured confounding, independent censoring given $(A, L)$ and positivity; EIF

$$
D_{a,j,t} = 1\{A = a\}\, w_a \sum_l \int_0^t c_l(u)\, \{N_l(du) - Y(u) \Lambda_l(du \mid a, L)\} + F_j(t \mid a, L) - \psi,
\quad c_l(u) = 1\{l = j\} - \frac{F_j(t) - F_j(u)}{S(u)}
$$

(item 10 Sec 3.1 **[relayed]**; `continuous-time-survival.md`). The remainder is the double-robust
product of item 9 Sec 4.2 **[relayed]**: a factor $(S_{c,0}\pi_0 - S_c\pi)/(S_c\pi)$ times
$(\Lambda_0 - \Lambda)$, so $o_P(n^{-1/2})$ when both are $o_P(n^{-1/4})$ in $L_2$. Part (a)
changes the variance estimator only.

#### 2.1.2 Diagnosis

The exploratory runs are in `rows/X6/exploratory/` (section 4.7 lists the files). They use seed
streams `SeedSequence((20261113, 6, r))`, which no declared study reads.

**The registered reading.** From `early-time.csv` with the closed-form efficient SD
(`continuous_survival_law.efficiency_sd`), at $t = 0.46$, $n = 1{,}000$, 7,586 cross-fitted fits:

| target | expected events by $t$ in that arm and cause, per 1,000 | SD / efficient SD | mean SE / efficient SD | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- |
| treated, cause 1 | 71 | 0.997 | 0.995 | 0.998 | 0.945 |
| treated, cause 2 | 16 | 0.992 | 0.917 | 0.924 | 0.881 |
| control, cause 1 | 41 | 1.024 | 0.984 | 0.962 | 0.919 |
| control, cause 2 | 57 | 0.996 | 1.002 | 1.005 | 0.945 |
| RD, cause 1 | | 1.016 | 0.991 | 0.976 | 0.931 |
| RD, cause 2 | | 0.990 | 0.955 | 0.965 | 0.924 |

The SD ratio's Monte Carlo SE at 7,586 fits is about 0.008. At $t = 1.12$ the treated cause-2 cell
holds about 32 events and passes.

**Two mechanisms.**

- **M1, a sparse cell (dominant).** Treated cause 2 at about 16 events: the estimator is efficient
  (0.992), but the IC variance is driven by a few squared martingale increments. Its SE has a
  coefficient of variation of 0.30 and correlates 0.47 to 0.57 with the estimate, misses are
  one-sided (pilot: 0.096 below, 0.025 above), and the mean SE runs 8% low. The range-logit scale
  repairs part of it (identity 0.878 to logit 0.910 in the pilot).
- **M2, a small excess spread.** Control cause 1 (heavy control weights, median largest factual
  weight 16 and 95% quantile 38 in the fresh run) has an SD 2.4% above the efficient SD (3 Monte
  Carlo SEs), while its IC SE tracks the efficient SD. The pilot showed 7.5%, the registered run
  2.4%.

**What the fresh runs add** (260 draws at $n = 1{,}000$ for the default cross-fitted fit; coverage
Monte Carlo SE about 0.014):

| target at $t = 0.46$ | IC identity | IC range-logit (E1) | PV range-logit | max(IC, PV) range-logit | oracle SE range-logit | cv(SE) IC / PV | corr(estimate, SE) IC / PV |
| --- | --- | --- | --- | --- | --- | --- | --- |
| treated, cause 1 | 0.938 | 0.942 | 0.950 | 0.950 | 0.942 | 0.138 / 0.105 | 0.71 / 0.81 |
| treated, cause 2 | 0.892 | 0.923 | 0.954 | 0.954 | 0.938 | 0.301 / 0.172 | 0.47 / 0.86 |
| control, cause 1 | 0.938 | 0.938 | 0.938 | 0.954 | 0.950 | 0.152 / 0.079 | 0.45 / 0.59 |
| control, cause 2 | 0.946 | 0.946 | 0.950 | 0.950 | 0.935 | 0.158 / 0.116 | 0.62 / 0.81 |
| RD, cause 1 | 0.927 | 0.927 | 0.931 | 0.942 | 0.935 | 0.119 / 0.065 | |
| RD, cause 2 | 0.935 | 0.935 | 0.935 | 0.938 | 0.938 | 0.211 / 0.111 | |

- Repeated cross-fitting cannot fix M2: the variance across three splits is 0.3% to 1.9% of the
  efficient variance, against M2's excess of about 5% (registered) and the median-of-three
  interval covers like the single split.
- The PV variance repairs M1: its mean is close to the IC's (ratio 0.99 to 1.04), so the gain is
  its lower dispersion and its coupling to the estimate, which the logit scale then uses.
- `max(IC, PV)` is the only candidate that lifts control cause 1, but it widens every interval:
  its mean SE is 2% to 9% above the IC's at every target, including the gated times (1.12). By
  `calibration_pass` an SE ratio of 1.05 passes the (0.93, 1.07) band with probability 0.41 at
  7,600 replicates and 0.15 at 3,200, so the max would turn calibrated gated rows red
  (`max_ratio.out`).

**Variant runs** (160 of the same draws refitted three more ways; coverage Monte Carlo SE about
0.018, SD-ratio Monte Carlo SE about 0.056; `variant_read.out`). Mean SE over the efficient SD,
IC / PV, and range-logit coverage, IC / PV:

| fit | treated cause 2: mean SE | coverage | control cause 1: mean SE | coverage | RD cause 1: mean SE | coverage |
| --- | --- | --- | --- | --- | --- | --- |
| default (10 folds, selected library) | 0.935 / 0.929 | 0.919 / 0.956 | 0.981 / 0.958 | 0.925 / 0.931 | 0.990 / 0.976 | 0.919 / 0.931 |
| 10 folds, the true Cox model only (no selection) | 0.946 / 0.925 | 0.912 / 0.944 | 0.973 / 0.965 | 0.931 / 0.938 | 0.985 / 0.981 | 0.912 / 0.919 |
| 5 folds | 0.935 / 0.926 | 0.931 / 0.950 | 0.983 / 0.958 | 0.944 / 0.925 | 0.991 / 0.975 | 0.925 / 0.919 |
| in sample | 0.890 / 0.928 | 0.919 / 0.944 | 0.925 / 0.957 | 0.919 / 0.944 | 0.942 / 0.975 | 0.894 / 0.912 |

Neither selection nor the fold count moves the SE readings or the coverage. In sample the IC SE runs
5% lower still while the PV SE does not move, so the PV variance is the more stable of the two across
nuisance modes. 160 draws cannot resolve a 2% excess in the SD, so the cause of M2 stays open; the
study's in-sample cell (V4) and the regenerated 4,000-unit cells read it.

#### 2.1.3 The predictable-variation variance **[derivation]**

Write $D = M_a + (F_j(t \mid a, L) - \psi)$ with $M_a = 1\{A = a\} \sum_l \int_0^t w_a c_l\, dM_l$
and $M_l$ the cause-$l$ martingale with discrete compensator. Given $(A, L)$, $E[M_a \mid A, L] = 0$,
so the cross term vanishes and $E D^2 = \operatorname{Var} F_j(t \mid a, L) + E M_a^2$. On jump times
with a multinomial law of the cause given survival to $u$,

$$
\operatorname{Var}\Bigl(\sum_l c_l\, dN_l(u) \Bigm| \mathcal F_{u^-}\Bigr)
= Y(u)\, v(u), \qquad v(u) = \sum_l c_l(u)^2\, d\Lambda_l(u) - \Bigl(\sum_l c_l(u)\, d\Lambda_l(u)\Bigr)^2,
$$

and increments at different times are uncorrelated. With $E[Y(u) \mid A = a, L] = S(u^- \mid a, L)
S_c(u^- \mid a, L)$ and $P(A = a \mid L) = \pi(a \mid L)$,

$$
E[M_a^2 \mid L] = \sum_{u_m \le t} \frac{S(u_m^- \mid a, L)}{\pi(a \mid L)\, S_c(u_m^- \mid a, L)}\, v(u_m \mid a, L).
$$

The estimator replaces every nuisance by the fit's final (targeted) one, with the shipped floor:

$$
\hat\sigma^2_{\mathrm{pv}} = \operatorname{Var}_n \hat F_j(t \mid a, L)
+ P_n \sum_{u_m \le t} \hat S(u_m^- \mid a, L)\, \hat S_c(u_m^- \mid a, L)\, \hat\pi(a \mid L)\,
\hat w_a(u_m, L)^2\, \hat v(u_m \mid a, L),
$$

with $\hat w_a = 1/\max(\hat\pi \hat S_c, g_{\min})$, the IC's own weight. Where the floor does not
bind, $\hat S_c \hat\pi \hat w_a^2 = \hat w_a$ and the term is $\hat S\, \hat w_a\, \hat v$; where it
binds, the floored weight enters squared, as it does in $P_n \hat D^2$ (test T-a4).

- **Linear functionals.** For $\lambda^\top \psi$ over targets of one arm, replace $c_l$ by
  $\sum_p \lambda_p c_{l,p} 1\{u \le t_p\}$ inside $v$ and $\hat F$ by $\lambda^\top \hat F$; the
  two arms' martingale terms add, because $1\{A = 1\} 1\{A = 0\} = 0$. So the RD is
  $\operatorname{Var}_n(\hat F_1 - \hat F_0) + $ the two arms' terms; the log-RR uses
  $\lambda = (1/\hat\psi_1, -1/\hat\psi_0)$; an RMTL uses the grid weights of 2.3.
- **Exact identity.** At the true nuisances, $E\hat\sigma^2_{\mathrm{pv}} \to E D^2$; on an exact
  finite law (the `PointLaw` of `test_continuous_survival.py:43-146`, whose sample is the law),
  $\hat\sigma^2_{\mathrm{pv}}$ at the true nuisances equals $P\,D^2$ to rounding (test T-a1).
- **Consistency.** If $\hat\Lambda_l$, $\hat\pi$, $\hat S_c$ converge uniformly on $[0, t]$ and
  positivity holds, $\hat\sigma^2_{\mathrm{pv}} \to \sigma^2$ by the continuous mapping theorem, the
  same limit as $P_n \hat D^2$. Asymptotically the interval is the shipped one; the change is
  finite-sample.
- **Classical analogue.** $P_n \hat D^2$ squares realized martingale increments (an optional
  variation); $\hat\sigma^2_{\mathrm{pv}}$ integrates their conditional variance (a predictable
  variation), the covariate-adjusted analogue of the Greenwood-type estimator. R2 asks for the
  published comparison.
- **Its weakness.** Under a wrong hazard model with a right propensity, the TMLE stays consistent,
  $P_n \hat D^2$ estimates $\operatorname{Var} D(\Lambda_1, g_0)$ including the drift
  $\int w c\, Y (d\Lambda_0 - d\Lambda_1)$, and $\hat\sigma^2_{\mathrm{pv}}$ omits that drift. Neither
  is claimed calibrated there today (a non-default library reads experimental, `result.py:65-171`).
  The study reports a wrong-hazard cell (5.1, V5) so the docs can state the size of the difference.

#### 2.1.4 Why this candidate, and not the others

| candidate | M1 | M2 | gated times | verdict |
| --- | --- | --- | --- | --- |
| E1 alone (IC, range-logit) | partly (0.923) | no | unchanged | lands anyway through Fix-3 PR 2; insufficient |
| PV, range-logit | yes (0.954) | no | mean SE within 1% to 4% of the IC's | **recommended default** |
| max(IC, PV), range-logit (Fix-5's construction) | yes | yes at this law | mean SE 2% to 9% above the IC's; the calibration band's upper limit turns red | rejected: conservative by construction, and the library's calibration rule counts over-width as failure |
| repeated cross-fitting, median | no | no (split variance 0.3% to 1.9%) | | rejected |
| full-refit bootstrap (d) | unknown | could, if the bootstrap reproduces the cross-fitted spread | 200 refits per fit | stays an option in (d), not the default |
| a relabel only (declared rule without a correction) | no | no | | kept as the fallback if the PV study fails (5.1, red-cell reading) |

M2 remains after the recommendation: about 2.4% in SD for control cause 1 at $n = 1{,}000$ in the
registered run (3.1% at 4,000 in the pilot). It is a finite-sample excess of the estimator's spread,
not a variance-estimator defect: the oracle SE (the true EIF SD) covers 0.950 on the logit scale. The
declared events-per-cell rule (5.1) labels the cells where it is large.

#### 2.1.5 The band under the PV variance **[derivation]**

The multiplier band (`multiplier.py`, default `logit`, Mammen, 10,000 draws) standardizes each
influence curve; its critical value depends only on their correlation. The band keeps that
correlation from the influence curves and takes each half-width as the critical value times the
reported (PV) SE on the range-logit scale. Both SEs converge to the same limit, so the band's
asymptotic validity is unchanged. The band thread's PR 2 may change the default band; the (c) study
measures whichever default is on main when it runs (7.2).

### 2.2 Part (b): one cause and three causes

The EIF and the walk are stated for any $J$ (item 10 Sec 3.1 **[relayed]**; `evaluate`,
`_targeting.py:131-171`, loops over causes). With $J = 1$, $c_1(u) = S(t)/S(u)$ and $v(u) =
c_1^2\, d\Lambda (1 - d\Lambda)$. With $J = 3$ the multinomial tilt carries three jumps per cell and
the negative cross terms of $v$ involve three causes. No new theory. What can go wrong in code is
indexing over $J$ in `Problem.weight`, the target order $p = (aJ + j)K + k$ (`evaluate`), and the
support function; the study and tests T-b1, T-b2 target that.

### 2.3 Part (c): ratios, restricted means, curve and E-value

**Risk ratio.** $\log(\psi_{1,j,t}/\psi_{0,j,t})$ with IC $D_1/\psi_1 - D_0/\psi_0$ (delta method),
already built in `build_estimates` (`result.py:243-329`); `ratio()` exposes it with
`ratio_contrast` and its odds-ratio and survival views.

**Restricted mean time lost.** $\mathrm{RMTL}_{a,j}(\tau) = E \int_0^\tau F_j(u \mid a, L)\, du$.
With $\hat F_j$ a step function on the grid, $\int_0^\tau \hat F_j = \sum_{u_m \le \tau}
\hat F_j(u_m) \Delta_m(\tau)$, $\Delta_m(\tau) = \min(u_{m+1}, \tau) - u_m$, exactly. Its EIF is
$\int_0^\tau D_{a,j,u}\, du$. On the sample $D_{a,j,u}$ is constant between grid points (every
observed time up to the last horizon is a grid point), so the EIF is $\sum_m \Delta_m(\tau)
D_{a,j,u_m}$ exactly **[derivation]**. $\mathrm{RMST}_a(\tau) = \tau - \sum_j \mathrm{RMTL}_{a,j}(\tau)$.

**It must enter the targeted vector.** The walk solves $P_n D_{a,j,t_k} \approx 0$ at the $K$
target times only. The registered study's targeting readings show the score also held at about 40%
of 100 random times on average (`targeting-readings.csv`, `mean_off_grid_share`), so
$P_n \int D_u du$ is not $o_P(n^{-1/2})$ in general, and a plug-in RMTL from a $K$-time fit has no
first-order guarantee. Item 10 Theorem 1 **[relayed]** covers the whole curve only on a grid of mesh
$O_P(n^{-1/3-\eta})$, which no user grid of a few times meets. So each declared $\tau$ adds the
targets $\mathrm{RMTL}_{a,j}(\tau)$, $a \in \{0, 1\}$, $j \le J$, to the walk; the score of RMST is
then solved by linearity.

**The direction carries grid weights in $O(nM)$ [derivation].** A target with grid weights
$\omega_m$ has clever covariate
$\sum_m \omega_m 1\{u \le u_m\} c^{(m)}_l(u) = 1\{l = j\} W(u) - \{\sum_{m: u_m \ge u} \omega_m F_j(u_m) - W(u) F_j(u)\}/S(u)$,
$W(u) = \sum_{m: u_m \ge u} \omega_m$: two reverse cumulative sums, the operation `_direction`
already performs for a single time (`_targeting.py:174-196`). A point target is the special case
$\omega = e_{m_k}$. So `Problem.target_index` (`_targeting.py:38-76`) generalizes to a weight matrix
`target_weights` of shape (targets, M), and `evaluate` reads it.

**Bounds.** RMTL and RMST lie in $[0, \tau]$; their differences in $[-\tau, \tau]$. They take the
range-logit interval with those bounds.

**Curve.** Only targeted points are reported (refusal C2). Interpolation between targets would be a
plug-in with no solved score.

**E-value.** An E-value limit is a monotone map of the RR limit (`evalue_limit_coverage.py:1-16`),
so the RR rows of the (c) study are the evidence; `_select_continuous` mirrors
`_select_time_to_event` (two arms' risks at one cause and time; every arm is static by construction).

**Refusing what the fit did not solve.** Every method reads targeted estimates or linear and smooth
functions of them. A smooth function of solved scores is solved to first order by the delta method,
so `contrast()` is allowed. Anything evaluated off the targeted set is refused (C1, C2).

### 2.4 Part (d): the full-refit bootstrap

**What is resampled.** Units with replacement, $n$ per replicate; every nuisance selected and fitted
again, folds redrawn on unique units so copies of a unit share a fold (`run_index_bootstrap`,
`bootstrap.py:791`), the walk rerun. Ties among copies are exact; the Breslow partial likelihood
handles them (`cox.py:129`), and an event and a censoring at one time keep the event-first order
(`engine.py:516-518`).

**Theory [derivation, pending R3].** In sample with the default finite Cox library and logistic
propensity, the estimator is a composition of M-estimators (Cox partial likelihood, logistic
likelihood, Breslow), an argmin over a finite library, and the walk, which stops at a data-driven
step. With a unique population minimizer of the selection loss, the selected member is fixed with
probability tending to one, and the rest is Hadamard differentiable as a map of the empirical
measure, so the bootstrap delta method applies (van der Vaart and Wellner 3.6, R3). With ties in the
selection loss (two members equally good, for example a correct model and a larger one), the
selector is not differentiable and the bootstrap may be inconsistent. Cross-fitted, no result read
covers it, and the library's own cross-fitted bootstrap over-covers on the LTMLE cell recorded under
`X20-bootstrap` (`docs/roadmap.md:535`). So the support claim waits on the study: in sample and
cross-fitted are separate cells, and each is labeled by its own reading.

**Interval.** Percentile on the range-logit scale and BCa (`bootstrap.py:282-371, 398`), and the
studentized band (`bootstrap_band`, `bootstrap.py:594-642`) when `simultaneous=True`.

### 2.5 Part (e): time-varying treatment and covariates

**Estimand.** $\Psi^G = E_{P^G}[N^{d_j}(\tau)]$, the risk of cause $j$ by $\tau$ under the static
regime $G$ that sets treatment to $a^*$ at every treatment monitoring time and removes censoring
(Rytgaard et al. 2022, display (8), §2.2 **[relayed]**). Identification: positivity
$P_{Q,G} \ll P_{Q,G_0}$ and no unmeasured confounding at each treatment time (Assumptions 1 and 2
**[relayed]**).

**Targeting.** The covariate density is not modelled. The iterated expectations $Z_t$ and
$Z_{t,L(t)}$ are fitted as pooled regressions, $Z_{t,L(t)}$ is fluctuated by a logistic submodel
with clever weight $h^G_t = \prod_{s<t} dG^*_s / dG_s$, and each non-interventional intensity
$\lambda^x$, $x \in \{\ell, a, d_1, \dots, d_J\}$, by $d\Lambda^x(\varepsilon) = d\Lambda^x
\exp(\varepsilon h^G_t h^x_t)$, iterated to $|P_n D^*| \le \hat\sigma/(\sqrt n \log n)$ (§5, §7.3
**[relayed]**). The clever covariates are computed by backward recursion over the observed event
times (arXiv v1 App C.2 **[relayed]**).

**Competing risks: a natural extension, conditional on R1 (i) [derivation].** Display (19)
**[relayed]** sums $\int h^G h^x (dN^x - d\Lambda^x)$ over the non-interventional counting processes;
the gradient's form does not single out death beyond $Y = N^d(\tau)$ and $h^d = 1 - E[Y \mid N^d(t) =
0, \mathcal F_{t^-}]$. With $J$ death processes, $Y = N^{d_j}(\tau)$, $h^{d_l}_t = 1\{l = j\} -
E[Y \mid N^{d_l}(t) = 0, \mathcal F_{t^-}]$ for $l \ne j$ reduces to the baseline special case of
item 10 Sec 3.1 when no $N^\ell$, $N^a$ jumps after baseline (then $h^{d_l}$ is $c_l$). X70 (b)
makes the same extension in discrete time. If S1's proof is generic, competing causes ship;
otherwise refusal C8.

**Relation to X70 (b).** X70 (b1) and (b2) implement Rytgaard's $Z$-form on the discrete node grid
of `LTMLE(survival_model="hazard")`. Part (e) is its continuous-time form. On a law whose
monitoring, covariate and event times all fall on an integer grid, the two EIFs coincide
**[derivation]**; test T-e3 checks that. (e) reuses X70 (b2)'s exact laws, mutation controls and
derivation notes, so it starts after (b2) merges.

**Supplement S3.2 first.** Yes: the algorithm's published description is S3.2, which nobody here
has read. App C.2 of arXiv v1 is the stand-in. R1 (iii) must confirm it before code.

### 2.6 Part (f): what a paired cell can show

`concrete` 1.0.5 tilts only units whose received arm is the target's arm (`engine.py:11-13`;
`tilt="factual"`, `_targeting.py:375-376, 385-386`), uses the Euclidean norm, fits in sample, and
stops at a cutoff divided by a further 3 (`X91-G-design.md:210-211`). So:

- **Parity (P1).** cleverly with `tilt="factual"`, `cross_fit=False`, `norm="euclidean"`,
  `tol` matched to `concrete`'s rule, and the same two Cox models and logistic propensity, against
  `concrete` on the same draws: estimates should agree to the grid and tolerance difference PyTMLE
  measured (about 1e-3, `X91-sources.md` 8.8 **[relayed]**). This shows cleverly's path and
  stopping code reproduce an independent implementation of the factual form.
- **Correct law (P2).** Default cleverly against `concrete`: both unbiased; a paired-difference
  reading of RMSE and coverage.
- **Double robustness (P3).** Wrong hazard (treatment-only Cox), right propensity: `concrete` keeps
  a bias, cleverly does not. This is the factual-tilt mutation control seen from outside.
- **What no paired cell shows.** The all-unit tilt's correctness (only P3's contrast speaks to it),
  cross-fitting, the covariance norm, part (a)'s variance, restricted means, the bootstrap, part (e).

### 2.7 Linear-remainder verdict

**Not exposed** (`guide/linear-remainder-audit.md`, "The pattern"). (a)-(d) fit no regression or
mechanism on an estimated index: the hazards and propensity are fitted on $(A, L)$ and the remainder
is the plain product of 2.1.1. (a) changes a variance, not the estimator. (c) adds linear targets to
the same walk. (d) resamples the same estimator. (e): the $Z$ regressions are on observed history,
not on an estimated index, and the remainder is display (13), a product of $(\bar g_0 - \bar g)/\bar g$
and $(q_0 - q)$ with Remark 1's double robustness **[relayed]**.

## 3. Code (anchors at `d25c4631`)

### 3.1 PR A, part (a)

- `src/cleverly/survival/_targeting.py`: new `predictable_variance(problem, result, weights) ->
  FloatArray` beside `evaluate` (`:131-171`), returning per-target and per-linear-functional
  variances from the final hazards, survival, censoring weights and the clever covariates already
  computed by `evaluate`. One pass over the grid with the same reverse cumulative sums, $O(nMJ)$.
- `src/cleverly/survival/engine.py`: `__init__` (`:288-355`) gains `variance:
  Literal["predictable_variation", "influence_curve"] = "predictable_variation"`, documented in the
  class docstring (`:230-287`, numpydoc). `_fit_arrays` (`:651-653`) passes the PV variances to
  `build_estimates`; the band block (`:654-667`) passes the reported SEs as half-width scales.
- `src/cleverly/survival/result.py`: `build_estimates` (`:243-329`) takes the variances and builds
  each estimate with `make_estimate` (`influence.py:1638-1743`) under a new `CovarianceRule`
  `"predictable_variation"`. The estimate keeps its influence curve (diagnostics and the band read
  it) and sets Fix-5's `variance_source`. `continuous_survival_support` (`:65-171`) replaces the
  event-share floor by the events-per-cell rule: the smallest count, over the arms and causes an
  estimate reads, of observed events by $t$, against `MEASURED_EVENTS_PER_CELL` read from the study.
  `summary()` and `to_frame()` print `variance_source`.
- `src/cleverly/inference/influence.py:138`: `CovarianceRule` gains `"predictable_variation"`.
- `src/cleverly/_support.py`: the kind `"wald_predictable"`, label "Wald interval, predictable-variation
  variance".
- `src/cleverly/survival/data.py:213-302` (`continuous_kwargs`): reads `variance` from the
  `TMLEMethod` inference settings if Fix-5 adds one there; otherwise the study route takes the
  default only, and `_READ` (`:186-206`) is unchanged.

### 3.2 PR B, part (b)

- `src/cleverly/survival/result.py:65-171`: the `causes != 2` reason becomes `causes > 3`.
- `tests/studies/continuous_survival_causes.py`, `continuous_survival_causes_law.py` (new).

### 3.3 PR C, part (c)

- `_targeting.py:38-76`: `Problem.target_index` becomes `target_weights` (targets × M);
  `evaluate` and `_direction` (`:131-196`) read it. Point targets are unit vectors.
- `engine.py`: `restricted_horizons=` in `__init__`, validated (positive, at most the last arm's
  follow-up, C4); the grid extends to `max(horizons[-1], max(restricted_horizons))` (`:509-510`);
  the RMTL targets join the walk.
- `result.py`: names `rmtl_regimen[arm, cause @ tau=...]` (and `rmst_regimen[arm @ tau=...]`,
  `rmtl_difference`, `rmst_difference`) beside `level_name` and `contrast_name` (`:196-240`);
  methods `curve`, `contrast`, `ratio`, `rmtl`, `rmst`, `to_dict` on `ContinuousSurvivalResult`
  (`:332-462`) with refusals C1-C3. `continuous_survival_support` reads the new kinds.
- `src/cleverly/sensitivity/evalue.py:538-552`: the refusal is replaced by `_select_continuous`.
- `src/cleverly/study.py:6626-6637` (`_estimate_continuous`): passes `restricted_horizons` from the
  estimand if `TimeToEvent` declares a `tau` (it does for the binned route's `rmst`); otherwise
  unchanged.

### 3.4 PR D, part (d)

- `engine.py`: `n_bootstrap`, `bootstrap_interval`, `n_jobs`; a `_refit(indices)` that reruns
  `_fit_arrays` on resampled rows; `run_index_bootstrap` (`bootstrap.py:791`) drives it with fold
  labels drawn on unique units. Failed replicates are counted (C6).
- `result.py`: estimates carry the `BootstrapResult` (`bootstrap.py:145`) through
  `with_bootstrap`; support kinds `bootstrap`, `bootstrap_bca`, `bootstrap_band` read by
  `continuous_survival_support` per mode (in sample, cross-fitted).
- `data.py:186-206`: `_READ` gains the bootstrap settings.

### 3.5 PR E, part (e)

New module `src/cleverly/survival/longitudinal.py` (`ContinuousLongitudinalTMLE`) and
`_longitudinal_targeting.py`; a long-format data class beside `ContinuousSurvivalData` with one row
per monitoring event. The detailed code plan is written after R1 and X70 (b2), as rev 2 of this
section.

### 3.6 PR F, part (f)

`tests/comparators/concrete/` (R runner script, pinned commit, container hash), and a comparator
phase in `tests/studies/continuous_survival.py`. No library code.

## 4. Tests (fast tier)

Each witness is exact (closed form or the `PointLaw` of `test_continuous_survival.py:43-146`) and
each mutation drops one term from both the score and the computation it feeds, so it fails where the
term is nonzero.

### 4.1 Part (a)

| id | test | vanishes at the truth? | nonzero witness or mutation |
| --- | --- | --- | --- |
| T-a1 | PV variance at true nuisances equals $P D^2$ on the exact law, for every level, RD and log-RR, two causes | no | |
| T-a2 | the cross-cause term $-(\sum_l c_l d\Lambda_l)^2$ | no on two causes; zero with one cause and continuous hazards | mutation: drop it; T-a1 fails on the two-cause law by more than 1e-6 relative |
| T-a3 | the $S(u^-)$ factor (survival to $u$) | no | mutation: use $S(u)$; fails |
| T-a4 | the floor in $\hat w_a$ | yes, when the floor does not bind | witness: an exact law with $\pi = 0.01$ at one stratum and a floor that binds; PV variance equals the closed form with the floored weight |
| T-a5 | the RD adds both arms' martingale terms | no | mutation: one arm only; fails |
| T-a6 | the cross term $E[(F - \psi) M_a]$ is omitted because it is zero | yes, at the truth | witness: the empirical cross term on a large realized sample is within 3 Monte Carlo SEs of 0, and on the exact law is 0 to rounding |
| T-a7 | the band uses IC correlation and PV widths | | witness: a two-target fit where PV and IC SEs differ by 20%; the band half-width ratio equals the SE ratio |
| T-a8 | `variance="influence_curve"` reproduces today's intervals byte for byte on the range-logit scale | | |
| T-a9 | the events-per-cell support rule | | three fits around the floor: below reads experimental with the reason text, at and above supported |

### 4.2 Part (b)

T-b1: on a one-cause exact law, the EIF equals the Gateaux derivative (the existing helper with
$J = 1$). T-b2: on a three-cause exact law, the same, and the three causes' incidences and the
survival add to one after the walk; mutation: drop cause 3 from the tilt, the sum fails.

### 4.3 Part (c)

| id | test | witness or mutation |
| --- | --- | --- |
| T-c1 | the RMTL EIF equals the Gateaux derivative of $\sum_m \Delta_m F(u_m)$ on the exact law | |
| T-c2 | the weighted direction equals the brute-force sum over grid points | mutation: drop $W(u)F_j(u)$ from the reverse sum; fails |
| T-c3 | after the walk, $|P_n D_{\mathrm{RMTL}}|/\hat\sigma \le$ cutoff | mutation: leave RMTL out of the direction but keep it in the score; the walk stops on the cap with the score unsolved, and the test catches it |
| T-c4 | a fit without `restricted_horizons` refuses `rmtl()` (C1) with the text | |
| T-c5 | `ratio()` equals `exp` of the stored log-RR and its interval; C3 refusal | |
| T-c6 | `contrast()` with a nonlinear function matches the delta-method interval by finite differences | |
| T-c7 | `to_dict()` round-trips through `json.dumps` | |
| T-c8 | `evalue` on a continuous fit matches `evalue_from_rr` on `ratio()` and its limit nearer 1 | |
| T-c9 | RMST equals $\tau - \sum_j$ RMTL, with IC by linearity | |

Docstring examples for `rmst`, `ratio`, `curve` run in the fast tier with an explicit one-member
Cox library and `cross_fit=False` on 300 rows.

### 4.4 Part (d)

T-d1: with `n_bootstrap=20` on 200 rows, copies of a unit share a fold (read the fold labels).
T-d2: a replicate's fit equals a direct fit on the resampled frame. T-d3: C6 fires on a frame built
so that 2 of 20 replicates have no early event of one cause (nonzero witness for the guard).
T-d4: `bootstrap_interval="bca"` matches `bootstrap.interval` on the stored draws.

### 4.5 Part (e)

Written with rev 2. At least: T-e1, EIF against the Gateaux derivative on an exact discrete-time
law with a time-varying binary covariate; T-e2, a mutation per intensity term ($\ell$, $a$, each
$d_l$) and the $Z_{t,L(t)}$ term, each with a law where the term is nonzero; T-e3, agreement with
X70 (b2)'s EIF on an integer-grid law.

### 4.6 Part (f)

None in the fast tier; the comparator artifacts carry their own replay test.

### 4.7 Committed exploratory files

`rows/X6/exploratory/`: `pilot_read.py`, `pilot_read.out`, `x6_early_diag.py`, `x6_early_read.py`,
`early_read.out`, `max_ratio.py`, `max_ratio.out`, `x6_variant_diag.py`, `x6_variant_read.py`,
`variant_read.out`, `events.out`. The raw CSVs are not kept.

## 5. Studies

Common to all: the registered study's law (`continuous_survival_law.py`) unless stated, `Margins`
defaults (`registry.py:25`: standardized bias 0.2, SE ratio (0.93, 1.07), coverage (0.92, 0.98),
99% confidence), sizes from the shared rule on a pilot (`repeated_sizing.py`), seeds from
`tests.studies.evidence.seeds` streams named per study. Pass probabilities below are per row from
`calibration_pass` and `joint_band_pass_probability`; the shared rule raises $R$ until the family
passes with `SIZED_SHARE`. Studies run on runner threads after an Opus-medium design review; Python
studies gate merges.

Pass probability of one calibration row, SE-ratio band (0.93, 1.07), coverage at the Wald value:

| R | ratio 0.97 | 0.98 | 1.00 | 1.03 | 1.05 |
| --- | --- | --- | --- | --- | --- |
| 2,000 | 0.473 | 0.721 | 0.934 | 0.452 | 0.085 |
| 2,400 | 0.589 | 0.824 | 0.977 | 0.545 | 0.104 |
| 3,200 | 0.760 | 0.933 | 0.997 | 0.702 | 0.146 |
| 4,000 | 0.866 | 0.976 | 1.000 | 0.815 | 0.192 |
| 7,600 | 0.994 | 1.000 | 1.000 | 0.987 | 0.410 |

The shrunk-SE control (SE times 0.70 or 0.85) is detected with probability 1.000 at every $R$ above.
A joint band at coverage 0.95 passes with probability 0.998 at 2,000.

### 5.1 `continuous-survival-variance` (new; PR A)

**Laws, declared before any run on them** (held out: none was used to choose the PV variance):

| cell | law | why | sparsest cell, expected events by the first quartile |
| --- | --- | --- | --- |
| V1 | base law, cause-2 intercept -2.6 in place of -2.0; times re-read as that law's event-time quartiles (0.52, 1.30, 2.69) | a rarer cause | 9.5 per 1,000 (treated, cause 2) |
| V2 | base law, propensity $\omega = (2, -1, 1.5)$ | heavier control weights, between the base and the positivity cell | 15.6 (treated, cause 2); control cause 1 falls from 40 to 30 |
| V3 | base law at $n = 500$ | the same cells at half the events | about 8 |
| V4 | base law, `cross_fit=False` | in sample, where the IC SE runs lowest | 16 |
| V5 | base law, hazard library `("treatment",)` only (wrong), right propensity | PV's weakness (2.1.3) | 16; **reported, not gated** |

Each gated cell reads every risk and RD at all three quartiles, with the PV range-logit interval
(the shipped default) as the gated implementation. On the same fits it reports the IC identity, IC
range-logit and max(IC, PV) intervals and the oracle SE (the closed-form EIF SD).

**Controls and the failure each targets.**

- Shrunk-SE control (SE times 0.85) on the gated fits: an interval 15% too narrow must read red.
  Power 1.000.
- The IC range-logit interval on the same fits: the failure the fix targets. Declared reading: at
  the sparsest early rows its coverage falls below the band, as in the registered study; if it does
  not, the cell does not exercise M1 and the reading says so.
- A drop-cross-term PV variant (T-a2's mutation) on the same fits: reported, so the study shows the
  term matters at early times.

**Ladder and cell sizes.** $n$ = 500 (V3) and 1,000 (V1, V2, V4); expected events in the sparsest
cell run about 8 (V3), 9.5 (V1) and 16 (V2, V4), plus 16 and 32 from the regenerated base study's
first and second quartiles (5.2; `events.out`). The declared
events-per-cell floor is the smallest rung whose rows all pass, rounded down to a multiple of 4.

**Replications.** Pilot 500 per cell; design value $R = 3{,}200$ per gated cell (row pass 0.997 at
SE ratio 1.00, 0.933 at 0.98), raised by the shared rule if the pilot asks. V5: 1,600.

**Comparator.** None (part (f) is the comparator and never gates).

**Declared red-cell reading.** A red row of the PV interval at a rung lifts the floor above that rung;
that is the declared finite-sample rule. If V1 and V3 are both red at the first quartile and V2 or
V4 red at the median, the PV default is not shipped; the floor stays the event share with the IC
range-logit interval, and the docs state the reading. A red V5 is a documented limit, not a gate.

**Budget.** 5.5 s per fit at 1,000 (measured, `early_read.out`), 2.5 s at 500 (estimate), 3.5 s in
sample. Pilot $4 \times 500$ ≈ 2.6 CPU-h; V1, V2 $2 \times 3{,}200 \times 5.5$ s ≈ 9.8; V3 ≈ 2.2;
V4 ≈ 3.1; V5 ≈ 2.4. Total ≈ 20 CPU-h, 30 with margin: about 7.5 h on a 4-core runner. **Cloud.**

### 5.2 `continuous-time-survival` regenerates (PR A)

The registered study's rows describe the default interval, which (a) changes, and the PV variance
cannot be recomputed from committed rows (`REPLAYED` holds estimate and SE only). It regenerates
once, after Fix-3 PR 2 and Fix-5 merge, with $t = 0.46$ moved from `early-time.csv` into the gated
rows if 5.1 sets the floor at or below 16. Same law, cells, seeds and sizes. Measured 10 h 57 min on
9 jobs (`X91-G-design.md` 16), about 100 CPU-h: over 24 h on a 4-core runner, so **local queue**.
Fix-3 PR 2's audit (Fix-3 plan 5.6) recomputes its bounded rows exactly first; ask Fix-3 to add
the study to its inventory, which predates #636 (7.2).

### 5.3 `continuous-survival-causes` (new; PR B)

**Laws.** L1: one cause, $h_1$ of the base law, $h_2 \equiv 0$. L3: three causes, the base $h_1, h_2$
and $h_3 = \exp(-2.5 + 0.5X_1 + 0.5X_3 + 0.5Z)$. Truth in closed form for constant hazards
($F_j = h_j/h \cdot (1 - e^{-ht})$, integrated over $X$ as `risk()` does). Target times: each law's
event-time quartiles from a fixed-seed draw of 2,000,000, as `event_time_quartiles` reads them.

**Cell.** The default cross-fitted fit at $n = 1{,}000$ per law. Gated rows: every risk and RD at the
times part (a) licensed (all three quartiles if the floor allows them, otherwise the median and upper
quartile); 9 rows for L1, 27 for L3.

**Controls.** Shrunk-SE (0.85): power 1.000. Wrong hazard (treatment-only library) on 1,000 fits per
law: the bias must exceed the standardized-bias margin at the middle time (power from the pilot's
bias; declared reading: if the wrong model is not wrong enough to be detected, the control is
reported as uninformative, as the registered study's design note on the `main` model does).

**Replications.** Pilot 800 per law, then the shared rule. Design value $R = 3{,}200$; the cap is the
registered study's 7,600.

**Red-cell reading.** A red L3 row keeps three causes experimental; a red L1 row keeps one cause
experimental. Either reading is a result; no rerun with a new law.

**Budget.** One cause about 4 s, three causes about 8 s per fit (estimate; the pilot measures).
At the cap: $7{,}600 \times 12$ s ≈ 25 CPU-h, pilots 2.7, controls 3.3; about 31, at most 50 with
margin: 12.5 h on 4 cores. **Cloud.**

### 5.4 `continuous-survival-functionals` (new; PR C)

**Law and cell.** The base law, default cross-fitted fit, $n = 1{,}000$, `restricted_horizons=(2.32,)`.

**Rows.** Gated: the RR (log scale) of each cause at each time the (a) floor licenses; RMTL of each
arm and cause, RMST of each arm, and their differences at $\tau = 2.32$; the joint sup-t band over
every risk and RD (joint coverage). Truth: $\int_0^\tau F_j = h_j/h\,\{\tau - (1 - e^{-h\tau})/h\}$
integrated over $X$.

**Controls.** Shrunk-SE (0.85); the band's pointwise-only control (critical value 1.96) must read
below the joint band's floor (power from the pilot's band correlation); **targeting necessity**: a
second fit without `restricted_horizons` on 1,000 of the same draws gives the plug-in RMTL. Declared
reading: its $|P_n D_{\mathrm{RMTL}}|/\hat\sigma$ exceeds the cutoff in most fits, and its bias and
coverage are reported. If the plug-in's bias is below the margin at this law, the reading says the
law does not separate them, and the claim rests on the score (T-c3), not on this cell.

**Replications.** Pilot 800; design value $R = 3{,}200$ (row pass 0.997 at ratio 1.00); band rows
read by `joint_band_pass_probability` (0.998 at 2,000).

**Comparator.** None.

**Order.** After the band thread's PR 2, so the band measured is the default one (7.2).

**Budget.** About 8 s per fit with the extra targets (estimate): $3{,}200 \times 8$ ≈ 7.1 CPU-h,
pilot 1.8, untargeted control 1.6. About 11, 16 with margin: 4 h on 4 cores. **Cloud.**

### 5.5 `continuous-survival-bootstrap` (new; PR D)

**Cells.** B1 in sample and B2 cross-fitted, base law, $n = 1{,}000$, $B = 200$ (the library's
`full-refit-bootstrap` study size). Rows: percentile and BCa intervals of every risk and RD at the
median and the first quartile (where M1 and M2 live).

**Controls.** Shrunk-SE on the bootstrap SE (0.85); the Wald PV interval on the same fits as the
reference.

**Replications.** Calibration rows need $R \ge 2{,}000$ for a row pass of 0.934 at ratio 1.

**Budget.** $2{,}000 \times 201$ fits $\times$ (3.5 s + 5.5 s) ≈ 1,000 CPU-h: **local only**, about
63 h on 16 cores. If R4 shows the warp-speed method applies, coverage reads from $R$ replicates with
one bootstrap draw each (about 4,000 fits per cell, 10 CPU-h), confirmed by a full-$B$ run at
$R = 400$ (about 200 CPU-h). Which one is Eric's call (8.4).

**Red-cell reading.** A red cell keeps its mode's bootstrap experimental with the reading in the
docs, as `X20-bootstrap` does for LTMLE.

### 5.6 Part (f): the `concrete` phase (PR F, local R, never blocks)

**Cells.** P1, P2, P3 of 2.6 at $n = 1{,}000$; 500 replicates each (enough to read a parity
tolerance and a bias of P3's size; no calibration claim). **Pinned version:** the GitHub commit that
matches CRAN 1.0.5 (R5), with the R runner's container hash gated as every R runner's is.
**Reading:** P1 agreement within 2e-3 on every estimate; P3 `concrete` bias above the margin,
cleverly's below. **Budget:** `concrete` time per fit unknown (estimate 30-60 s), about 25 CPU-h
local.

### 5.7 Part (e): `continuous-time-longitudinal` (PR E)

Designed with rev 2. Law: a continuous-time version of Rytgaard et al. §9 **[relayed]** (binary
$A(t)$ and $L(t)$, time-dependent confounding of treatment and censoring), truth by a large
Monte Carlo under the intervention, plus the integer-grid cell shared with X70 (b2). Estimated 100 to
150 CPU-h, **local**.

### 5.8 What each study extends

`continuous-time-survival` regenerates (5.2) and gains the comparator phase (5.6). The four new
studies are new slugs; none extends another registered study, because each has its own law or its
own fitted configuration.

## 6. Docs and the roadmap

Per PR, following `docs/development/writing-for-readers.md` and the documentation procedure
(`python -m tests.prose`, judge, `--update`, `accepted:` reasons), `nox -s docs` before handoff.

- `docs/technical-reference/continuous-time-survival.md`: "Inference" gains the PV variance with its
  formula and the max rejected with its reason (A); the refusal table gains C1-C8 (C, D, E); the
  "Evidence" section states each new study's reading (A-D).
- `docs/technical-reference/method-evidence/`: a page per new study; `continuous-time-survival.md`
  updated after regeneration.
- `docs/technical-reference/index.md:52` and `evidence.md:525`: rows updated.
- `docs/user-guide/survival.md:170-207`: the restricted mean and the ratio, main path first (C); the
  bootstrap in a Details dropdown (D).
- `docs/references.md`: R0's published locators; Andersen et al. (1993) after R2; van der Vaart and
  Wellner after R3.
- Roadmap: each delivered part leaves the X6 table in its PR. The row leaves `docs/roadmap.md`
  (lines 85 and 799-819 and the reference at 1848-1853) in the PR that delivers the last part, with
  the refusal retargeting of 8.6.

## 7. Order of work, PR split, dependencies

### 7.1 PRs

| PR | content | depends on | conflicts |
| --- | --- | --- | --- |
| A | (a): PV variance, support rule, `continuous-survival-variance`, regeneration of `continuous-time-survival` | Fix-3 PR 2 (E1 flip) and Fix-5 (`variance_source`, `CovarianceRule` plumbing) merged | none with B-F if it lands first |
| B | (b): support rule, `continuous-survival-causes` | A (its gate reads the new default and floor) | touches `result.py` support only |
| C | (c): weighted targets, methods, E-value, `continuous-survival-functionals` | A; the band thread's PR 2 for the band row | `_targeting.py` |
| D | (d): bootstrap, `continuous-survival-bootstrap` | C (it resamples the whole fit, restricted means included) | `engine.py` |
| E | (e): new engine and study | R1, X70 (b2) merged | new modules |
| F | (f): comparator phase | A (the regenerated study); R5 | tests only |

B and C can be written in parallel with A's study run; their studies run after A merges.

### 7.2 Coordination

- **Fix-3:** add `continuous-time-survival` to the PR 2 audit inventory (it predates #636). The
  study is "moved" by X6 (a) and regenerated there, so Fix-3 commits its `interval-audit.csv` only.
- **Fix-5:** reuse `variance_source` and the support-kind pattern; no `policy_weighted` refusal is
  needed here because the continuous engine is not on the LTMLE path.
- **Band thread:** C's band row waits for its PR 2.
- **X70:** E waits for (b2); share R1 with X70's existing request.

### 7.3 Shared-test and allow-list edits (pre-approved under Eric's 2026-11-13 20:46Z rule; each needs the implementation review's confirmation that it is needed and does not game a test)

| PR | file | edit | why it is needed |
| --- | --- | --- | --- |
| A, B, C, D, E | `src/cleverly/_support_rows.py:5769` `EXEMPT_STUDIES` | one entry per new slug, with the reason text of the `continuous-time-survival` entry (`:5871`) | the continuous engine has no node structure for a support key; `continuous_survival_support` reads these studies directly |
| A, B, C, D, E | `tests/studies/evidence/registry.py:~740` | import each new `STUDY` | registration |
| A, B, C, D, E | `tests/studies/evidence/descriptions.py:9727-9730` | one description block per study | the grid's description of each row |
| A, B, C, D, E | `tests/unit/test_method_evidence.py:4113` `UNCOMMITTED_MODULES` | each new study module while its artifacts are not committed, removed in the same PR once they are | the fast tier otherwise fails on a declared study before its run |
| A | `tests/unit/test_continuous_survival.py:717` | the support test reads the events-per-cell floor | the rule it checks changes |
| C | `tests/unit/test_documentation_api.py` `EXAMPLE_TARGETS` | add `ContinuousSurvivalResult.rmst`, `.ratio`, `.curve` if the task spine lists them | the Examples requirement |
| F | the R-runner container hash list | the `concrete` runner's hash | R-runner hashes are gated |

### 7.4 Order inside each PR

Theory notes and tests first (exact witnesses fail before the code), then code, then the study module
and declaration, design review, pilot, run, artifacts, docs, roadmap edit.

## 8. Open questions

| # | question | recommendation | whose call |
| --- | --- | --- | --- |
| 8.1 | Make the PV variance the default (not an option)? | Yes, if 5.1 passes: same limit as the IC variance, lower dispersion, and it repairs M1 without widening the gated rows. Keep `variance="influence_curve"` | Eric (a default interval change) |
| 8.2 | max(IC, PV), Fix-5's construction, as the default instead? | No: it widens every interval 2% to 9% and turns calibrated rows red under the SE-ratio band. Report it in the study only | Eric |
| 8.3 | Replace the 40% event-share floor by an events-per-cell floor? | Yes: the shortfall follows the event count (16 fails, 32 passes), not the share | planner, confirmed by the study |
| 8.4 | (d) budget: about 1,000 CPU-h local, or warp-speed (R4) plus a 200 CPU-h confirmation? | Read R4 first; if it applies, warp-speed plus confirmation; otherwise the full run | Eric |
| 8.5 | (e) competing risks: ship or refuse? | Ship if R1 (i) confirms the proof is generic over counting processes (consistent with X70 (b)); otherwise refuse with C8 | planner after R1 |
| 8.6 | When X6 closes, where do the refusals that cite roadmap X6 point (`engine.py:47-51`, `cox.py:36-43, 470-478`, `data.py:16-27, 170-184, 230-265`, `study.py:1605-1623`, `evalue.py:552`)? None of clusters, weights, doses, rules, more arms, eliminated causes or mixed libraries is in the X6 table. `cox.py:477` says mixed libraries are "planned (roadmap X6)", which the table does not hold | Retarget each to `roadmap=None` in the PR that closes X6, and drop "is planned" from `cox.py:477`. Adding them as X6 parts would keep the row open on work no one has scoped | Eric |
| 8.7 | Should the restricted mean be allowed without `restricted_horizons=` as an untargeted plug-in labeled experimental? | No: it is a different estimator with no solved score; refuse (C1) | planner |
| 8.8 | Should `TimeToEvent(grid="continuous")` pass `restricted_horizons` from a declared `tau`? | Yes, where the estimand declares one; otherwise the study route offers only the risks | planner |
