# X151-F1 fix plan: clustered inference that sees how the cluster mass is spread

Rev 2, 2026-12-06. Finding [X151-F1](../../../../external-review/library-audit-2026-12-06/findings/X151-F1.md)
(blocker, fix table 1b). Evidence: study S1 (`rows/X151/studies/S1-cluster-mass/result.md`).
Sources: [sources-1.md](../../sources-1.md) and the extracted texts in `/tmp/claude-0/papers/`
(line numbers are those files' lines). Pilot: the oracle-curve screen in `screen/` (`cand.py`,
`rank.py`, `noise.py`, `noise2.py`; numpy only, no library fits). Code at cleverly-tmle `7fec4e78`.

## 0. Sources read

| source | what it gives this plan | where |
| --- | --- | --- |
| Hansen and Lee (2019), J. Econometrics 210(2) | Assumption 1 (max n_g/n -> 0), equivalent to eq. (4) `sum n_g^2/n^2 -> 0`, is necessary for the WLLN under unstructured within-cluster dependence; the CLT and the variance (Theorems 2 to 4) need Assumption 2 (6), `max n_g^2/n -> 0`; (11)-(12) "may be stronger than necessary when within-cluster dependence is weak" | l.177-238, l.201-208, l.367-376, l.398-406, l.448-450 |
| Carter, Schnepel and Steigerwald (2017), REStat 99(4) | the effective number of clusters "governs inference" (l.54); `G* <= G` (l.529-530); heterogeneity at equal sizes from a cluster-level covariate (l.120-123, l.536-541); `gamma_g` = eq. (5) (l.533-535); a residual-built `Omega` makes the critical value depend on the statistic, so `G*_A` sets `Omega_g` to ones and "may be conservative" (l.548-560, l.736-747); size rises "only when the feasible effective number of clusters falls below 10" (l.646-657); "well below 20": up to 30% (l.131-134) | as cited |
| MacKinnon, Nielsen and Webb (2023), J. Econometrics 232(2) | CV2, CV3, eqs. (9)-(10); CV2 unbiased when each cluster's covariance is proportional to an identity (l.308-327); CV3 is a jackknife, eq. (18) (l.338, l.649-652), "typically yields the most reliable tests" (l.348-353, l.1055-1056); at 53% of rows in one cluster CV3 over-rejects "much less severely" (l.1102-1105); few treated clusters: more clusters do not help, CV3 helps but still over-rejects (l.1085-1088, l.1143-1155); recommendation CV3 with t(G-1) (l.1546-1549); Bell-McCaffrey and Imbens-Kolesar Satterthwaite df (l.1555-1566); `G*(rho)`, rho = 1 as CSS's worst case (l.1747-1767) | as cited |
| Djogbenou, MacKinnon and Nielsen (2019), CREATES RP 2019-05 | half the rows in one cluster (Figure 3, rho = 0.10): rejection rises with G; "With extreme heterogeneity, it may be impossible"; effective count "less than 30" a warning | l.2430-2440 |

## 1. Scope

**Ships.** Every clustered estimate (point TMLE, C-TMLE, effect curves, exposure ranking, LTMLE,
structural and blip fits, derived results, bands, the refit jackknife's status) reads three things
that today read the raw positive-mass count `J`:

1. a cluster variance that accounts for each cluster's leverage (its share of the estimate's
   centring mass), identical to today's at equal masses;
2. an effective number of clusters `K` (a float, `K <= J`, and `K = J` at equal masses for the
   design proxies of section 3); the withholding rule (`K < 3`), the floors and the normal/t
   switch read `round(K)`;
3. the reference `t(K - 2)` below 40, with a real-valued df.

The variance form and the definition of `K` are chosen from the declared family of section 3 by the
rule of section 4, on a development study D1, before any library code changes. The registered study
of section 8 confirms the chosen rule on fresh seeds.

**Unchanged.** Every floor and threshold keeps its value (red-cell rule); structural counts stay
raw (section 5); the replicate path keeps R `survey`'s variance and df (section 6).

**User-visible consequences, stated in the docs.** Unequal-mass fits read `t(K - 2)` more often and
`experimental` sooner. `simultaneous_bands()` refuses every estimate with `round(K) < 40`: 200
hospitals with lognormal sizes keep bands at sigma 1 (`K` about 80) and lose them at sigma 1.5
(`K` about 18 to 53); 50 clusters of geometric size (`K` about 26) lose them. At
`few-cluster-point-estimands`' uniform 2-to-18 sizes (`K/J` about 0.81), fits at `J` = 9 and 10
(11 under the default floor) that read `supported` today read `experimental`: that study measured
those designs on the raw count, and this plan does not re-credit that evidence to `K` (a floor
measured on `K` would be a new floor study).

**Out of scope.** The wild cluster bootstrap: not a TMLE-family change, and with one big cluster
DMN's restricted wild cluster bootstraps lose the accurate size they show elsewhere (l.1274-1277,
l.1666-1667; "it may be impossible", l.2434). Multi-way clustering; new floors.

## 2. Theory: what is exact and what is convention

Write an estimate's curve as `D_i = phi_i - c_i psi_hat`, with `c_i` the row's centring mass (its
weight; the treated weight for `att`; inference.md "Unequal cluster sizes"). The cluster sum is
`S_hat_g = A_g - s_g sum_h A_h`, with `A_g` the cluster's centred total at the truth and `s_g` its
share of the centring mass. With independent clusters, `v_g = Var(A_g)`, `V = sum v_g` and variance
shares `t_g = v_g / V`:

- **(E1) The centring bias, exact.** `E S_hat_g^2 = v_g (1 - 2 s_g) + s_g^2 V`, so
  `E sum S_hat_g^2 = V (1 - 2 sum s_g t_g + sum s_g^2)`. At equal masses this is `V (J - 1)/J`, so
  today's `J/(J-1)` factor is exact there and only there. With independent rows of equal variance
  (`t = s`) today's SE ratio is `sqrt((1 - 1/J*) J/(J-1))`, `J* = 1/sum s_g^2`: 0.95 at giant0.3,
  0.87 at giant0.5, S1's predicted column, measured inside its 99% interval at shares 0.1 to 0.7.
  This identity, not a citation, anchors the fix.
- **(E2) Per-cluster corrections, exact algebra.** For a ratio of cluster totals the delete-one-
  cluster estimate is exactly `psi_(g) - psi_hat = -S_hat_g / (M (1 - s_g))`, so CV3 (MNW eq. 18)
  is `(J-1)/J sum (S_hat_g/(1 - s_g))^2 / M^2`, with no linearisation. Under independent rows with
  `t = s` its expectation is `V (J-1)/J sum s_g/(1 - s_g) >= V` (conservative), and CV2,
  `sum S_hat_g^2/(1 - s_g)`, is unbiased (MNW l.323-327). Both equal today's variance at equal
  masses. A TMLE curve is also centred along the targeting direction, whose leverage is the
  cluster's share of `sum H^2 Q(1-Q)`. With row-level treatment it matches the mass share to first
  order; with few treated clusters it does not. Using `s_g` there is a convention, and the count
  carries those designs.
- **(E3) What no variance can do.** Under unstructured within-cluster dependence a dominant
  cluster's own `v_g` is seen through one draw. Hansen and Lee's Assumption 1, which is
  `J* -> infinity`, is necessary (l.201-208) but not sufficient: the CLT and the variance need
  Assumption 2 (6), and clusters of size `sqrt(n)` give `J* = sqrt(n)` while breaking it. So
  `supported` can be carried only where an effective count is large, which is the role of `K`.
- **(E4) The effective count is a degrees-of-freedom quantity.** CSS's
  `G* = (sum gamma)^2 / sum gamma^2` is the Satterthwaite df of the uncentred `sum S_g^2` with
  independent normal `S_g` of variances `gamma_g`. With the centring of (E1) it becomes the
  Bell-McCaffrey / Imbens-Kolesar form `df = E^2/F`, with `E = sum a_g B_gg`,
  `F = sum_{g,h} a_g a_h B_gh^2`, `B_gh = delta_gh v_g - s_h v_g - s_g v_h + V s_g s_h` and `a_g` the
  variance's per-cluster weight. `F` has an `O(J)` closed form (`screen/cand.py: satt`, checked
  against Monte Carlo), and at equal masses and equal `gamma` the df is exactly `J - 1` for any
  rho. These moments are exact; reading them as a t df is the Satterthwaite approximation.
- **Conventions, labelled as such in code and docs.** (i) Comparing `round(K)` with floors measured
  on counts at equal sizes: no source gives a finite `G*` threshold with a theorem (CSS's 10 for
  `G*_A` and DMN's 30 are simulation readings). (ii) `t(K - 2)`: Nugent et al.'s `J - 2` carried to
  `K`; for the IK form `K = df_S + 1`, which is exactly `J - 2` at equal masses. (iii) Rounding:
  a near-equal design (`K` = 9.99) keeps its equal-size neighbour's label. (iv) `rho_hat`
  truncated at 0, the per-arm minimum, and the mass-share leverage of working-model coefficients
  (MSM, structural, blip), whose exact leverage is a matrix.

No new limit theorem is needed and no remainder changes (the linear-remainder check does not apply).

## 3. The candidate family (declared before any run)

**Variances**, each with `s_g` the estimate's centring-mass share, each equal to today's at equal
masses, covariances by the same per-cluster scaling of both curves:

| id | form | property |
| --- | --- | --- |
| V0 | `J/(J-1) sum S_hat^2` (today) | mutation control only |
| V1 | `sum S_hat^2 / (1 - 2 sum s_g t_hat_g + sum s_g^2)`, `t_hat` the curve-square shares | (E1) exact under independent rows |
| V2 | CV2: `sum S_hat_g^2 / (1 - s_g)` | unbiased under independent rows with `t = s` |
| V3 | CV3: `(J-1)/J sum (S_hat_g / (1 - s_g))^2` | exact delete-one-cluster jackknife of the ratio; conservative under independence; MNW's recommendation |

**Variance-share proxies `gamma_g`** for the count (`m_g` the cluster's weight mass,
`q_g = sum w_i^2` over the cluster):

| id | `gamma_g` | basis |
| --- | --- | --- |
| K0 | `q_g` | CSS eq. (5) with `Omega_g = sigma^2 I` and weights: `sum w^2`, not `sum w` (review B2) |
| Krho | `q_g + rho_hat (m_g^2 - q_g)`, `rho_hat` the one-way ANOVA ICC of the curve over the rows the estimate reads, truncated at 0 | IK's random-effects working model (MNW l.1564-1566) |
| KA | `m_g^2` | CSS's `G*_A` (rho = 1) |
| KP | `Q_g = sum_i curve_i^2` over the cluster, with `sum gamma^2` debiased as `sum_g (Q_g^2 - R4_g) + R4/kappa_hat` (`R4` the fourth-power sums, `kappa_hat` the curve's kurtosis), capped at `J` | the fit's own variance shares; sees arms and heteroskedasticity |
| Karm | min of K0 and K0 on each arm's mass, the arm-mass squares debiased for within-cluster Bernoulli assignment (subtract `n_ag (m_g - n_ag)/(m_g - 1)`, zero under cluster-level assignment); LTMLE: the follower mass of `follow_share`; estimands without arms: K0 | review M1 |

**Count forms:** CSS (`(sum gamma)^2 / sum gamma^2`) or IK (`df_S + 1` from (E4), with the
variance's `a_g`). Every pair is a candidate: 3 variances x 5 proxies x 2 forms = 30, plus the
control V0 with the raw `J` and the mutations of section 7.

**Pilot (oracle screen, R = 4,000 per cell, 28 cells: S1 designs, lognormal and geometric sizes,
rho 0 to 0.2, few treated clusters, a weighted design).** A cell is unsafe when at least 5% of
replicates read `supported` and their coverage is below 0.93.

| candidate | unsafe cells | supported and calibrated | what fails |
| --- | --- | --- | --- |
| today (V0, raw `J`) | 13 | 15 | giant0.5 0.889; fewlarge at rho 0.2: 0.854 |
| rev 1 plus the (E1) factor (V1, K0, CSS) | 5 | 18 | fewlarge at rho 0.05 and 0.2: 0.923, 0.912; few treated 0.87 to 0.90 |
| V2, K0, CSS | 5 | 18 | the same cells, 0.921 to 0.926 |
| V1, Krho, IK | 4 | 12 | `rho_hat > 0` in about half of iid replicates: giant0.1 iid supported in 0.55 |
| V1, KA, CSS | 3 | 11 | giant0.1 iid `K` = 1.1; lognormal sigma 1 at J = 30 supported in 0.07 |
| V3, K0, CSS | 3 | 20 | few treated clusters only |
| V3, per-arm K0, CSS | 0 | 20 | none (the screen's arms are per-cluster, where Karm's debiasing is zero) |

The variance carries most of the safety under within-cluster correlation, and an arm-aware proxy
carries the few-treated designs. Two noise readings bound the arm-aware options: at equal sizes
with realistic propensities the debiased plug-in KP rounds below `J` in 10% to 21% of draws at 10
rows per cluster and J = 9 to 20 (`noise2.py`), and an un-debiased arm-mass count in 32% to 100% at
4 to 20 rows (`noise.py`). These are oracle-curve readings; D1 decides on library fits.

## 4. Selection: development study D1

D1 runs on main with no library change. The study script fits the library estimator, takes each
estimate's influence curve and computes every candidate per replicate, storing the estimate,
variance, `K`, label and interval per candidate, not the curves. Default cross-fitted TMLE with the
S1 covariate law and its correctly specified logistic learners (S1 design, "Learners"), binary
outcome, n = 2,000 unless noted.

**Laws.** `iid` and `re` (S1; the ATE curve's ICC is about 0 and EY1's about 0.04, review
`icc.py`); `ct`, treatment per cluster with a cluster-level confounder `V_g` in W and the outcome
random intercept (ATE curve ICC about 0.1); `ctk`, exactly `k` treated clusters by complete cluster
randomisation; `cv`, row-level treatment with a cluster-level confounder (CSS l.120-123); weighted
variants: one cluster weighted 10 among 100 equal ones, and weights `1/N_j` (the cluster-average
mean, inference.md l.494).

**Designs.** S1's fixed vectors (giant 0.1 to 0.9, fewlarge, tenlarge, equal100, equal201); random
per replicate and renormalised to n: geometric at J = 20 and 50, lognormal sigma 1 at J = 20, 30
and 50, sigma 1.5 at J = 50, Poisson(20) at J = 100; the floor cells, equal sizes of 10 rows at
J = 9 and 10 (the floor studies' `equal10` size); few treated, J = 40 x 50 rows with k = 4, 6, 20
and J = 100 x 20 with k = 6; `att` concentration, giant0.3 with propensity 0.8 in the giant and 0.1
elsewhere (treated-mass `J*` about 1.6, total 11). LTMLE cross-fitted on two nodes, the
`few-cluster-floor-cross-fitted-ltmle` law, at giant0.5 and lognormal J = 30. JK1 replicate weights
with PSU = cluster at giant0.5 (one PSU of 1,000 and 40 of 25) and lognormal J = 60.

**Cells (46).** `iid` on every point design (18); `re` on giant0.3, giant0.5, fewlarge, tenlarge,
equal100, lognormal J = 30, geometric J = 50 (7); `ct` on equal100, equal40, fewlarge, lognormal
J = 30, geometric J = 50 (5); `cv` on equal100 and fewlarge (2); `ctk` (4); weighted `iid` (2) and
`re` (1); `att` concentration (1); LTMLE `iid` and `re` (4); JK1 `iid` (2). Estimands per fit:
ATE, EY1, EY0, and ATT on the `ct`, `ctk` and `att` cells, each read as its own cell.

**R = 2,000 per cell**, seeds `crc32(cell) * 10000 + rep`. At that R the safety rule below flags a
true supported coverage of 0.91 with probability about 0.92, 0.92 with about 0.47, and 0.95 with
less than 1e-9.

**Labels are read per replicate.** Random sizes, treatment and (Krho, KP) the curve move `K` and so
the label. Coverage and the SE ratio of `supported` are computed over the replicates labelled
`supported`, so any dependence between label and statistic (CSS l.548-555) is inside the
measurement. The supported share is reported per cell.

**The rule, fixed before D1 runs and applied by code (`d1_select.py`):**

1. **Equal-mass specificity (hard).** In every equal-size cell with row-level treatment (equal100,
   equal201, the floor cells), the variance equals today's to 1e-12, and the label equals today's
   in at least 95% of replicates.
2. **Safety (hard).** No estimand cell where at least 200 replicates read `supported` and their
   coverage has an exact 99% Clopper-Pearson upper bound below 0.935, or their SE ratio a 99%
   bootstrap upper bound below 0.93.
3. **Specificity score (maximise).** The number of estimand cells read `supported` in at least 95%
   of replicates whose supported coverage interval reaches 0.935 and whose SE-ratio interval lies
   in [0.93, 1.07] or meets studies.md's conservative reading.
4. **Ties.** The smaller median supported interval width, in units of each cell's Monte Carlo SD;
   then design-only proxies before `rho_hat` before plug-in (CSS l.548-555), the IK form before the
   CSS form, and V3 before V2 before V1 (MNW l.1546-1549).

If no candidate passes 1 and 2, nothing is implemented, and the D1 table returns to plan review
with a remediation proposal. The chosen candidate, its D1 table and section 8's derived R go into
plan rev 3, which a narrow repeat review reads before implementation.

**Cost.** About 92,000 point fits at S1's rate (0.22 core-seconds each) and 8,000 LTMLE and JK1
fits at three times that: about 7 core-hours, on a runner or three cloud sessions of under an hour.

## 5. Code

**New in `inference/cluster.py`.** `effective_clusters(cluster, *, weights, rows, strata, centring,
curve, arms) -> EffectiveClusters(count: int, effective: float, largest_share: float)`: the chosen
`K` over the positive-mass clusters of the rows an estimate reads, the minimum over baseline strata
as `fewest_clusters` takes it, computed once per fit and rows mask in `ClusterReference`
(`influence.py:660-731`), in `O(n + J)` with one `bincount` pass. Target: under 50 ms at n = 1e6,
J = 1e5, recorded in the PR as a benchmark. `influence_variance(ic, cluster, centring=None)`
(`cluster.py:136-166`) and `influence_covariance` (`:361`) apply the chosen variance; `centring` is
the per-row centring mass: the weights; the treated weights for `att` and the reference arm's for
`atc`, as `tmle.py:930-948` builds them; subject weights for LTMLE; the total weight for MSM,
structural and blip coefficients. `cluster_inference_status(effective, *, minimum)` (`:676-750`),
`cluster_reference_df(effective) -> float | None` (`:875-930`) and `unmeasured_estimand_status`
(`:752-820`) read `K`.

**Gate sites, switched to `K`:**

| sites | today | after |
| --- | --- | --- |
| `estimators/tmle.py:1429`, `:7766`; `longitudinal/estimator.py:5079`, `:5216`, `:5227`, `:5938`; `longitudinal/structural.py:1920`; `effect_curves.py:1896` | status from the raw count | from `K` |
| `influence.py:725-731`, `effect_curves.py:1899`, `longitudinal/estimator.py:5141`, `replicate.py:1197` (cluster branch) | `t(J - 2)` | `t(K - 2)`, float df |
| `estimators/tmle.py:9319-9328`, `longitudinal/estimator.py:5393-5400`, `influence.py:1351` | `floor_count: int` | renamed `effective_clusters: float` |
| `inference/results.py:250-266` | derived estimates compare `floor_count` with 40 | `round(K)` |
| `_support.py:577-585`, `:715-721` | `_dependence` tier from the raw count | from `round(K)` |
| `exposure_ranking.py:1016-1029` | `max_t` refusal reads `candidate_data.n_clusters` (not even positive-mass) | `K` of the candidate data; the text names both counts |
| `effect_curves.py:1270`, `:1383`, `:2046`; `estimators/base.py:2153` | few/clustered switch from `fewest_clusters` | `K`; `J` kept for display |
| `sensitivity/balance.py:996`, `balance_time.py:1452`, `validation/_weight_calibration.py:1059`, `validation/_weight_longitudinal.py:434` | `IW_MIN_CLUSTERS` (40) on `np.unique(cluster).size` | `round(K)`: a cluster-robust statistic on the normal reference, the same defect |
| `ctmle.py:6016`; `longitudinal/estimator.py:3458`, `:5459`; `structural.py:898`, `:2456`; `validation/nuisance.py:1824`, `:1873`; `influence.py:2839-3108`; `results.py:665` | `influence_variance(ic, cluster)` | pass `centring` |
| `inference/multiplier.py:640`, `:1052` | multiplier draws and the band's Kish `nu_j` on raw cluster sums | on the variance's per-cluster scaling, so a band reads the same variance |

**Structural counts, kept raw** (they count what exists): `tmle.py:6671-6675` (two clusters per
validation fold); `smallest_training_clusters` against `MINIMUM_FOLD_TRAINING_CLUSTERS`
(`tmle.py:7704-7712`); `positive_mass_clause` (`cluster.py:591-626`); `learners/crossfit.py:1199`
(group folds); the refit jackknife's admission count (`cluster_jackknife.jackknife_count_refusal`);
and `fewest_clusters` itself, the `J` of every text.

**Texts.** Withheld: "This estimate reads {J} clusters with positive weight mass, but their mass is
concentrated: the effective number of clusters is {K:.1f} (the largest holds {share:.0%} of the
mass). A cluster-robust variance needs at least 3 effective clusters, so no interval is reported."
Experimental: "{K:.1f} effective clusters of {J}, below the floor of {floor}: the interval uses
t({df:.1f})." Rewritten to name `K`: `T_REFERENCE_BAND_REFUSAL` (`multiplier.py:218`),
`FEW_CLUSTER_REFUSAL`, `effect_curves.py:215` (`{reference_df + 2} clusters`) and `:1153`, the
t-reference note, and `sensitivity/_summaries.py:1162` (df as `:.1f`). A df in [1, 2) gives a
heavy-tailed t; such fits are experimental, and the text says so.

**Summaries** (`_point_summary.py:380-386`, `:1039-1045`, `:1096`, `:1118`;
`longitudinal/_summary.py:650`, `:1179`; `_structural_summary.py:279`; `_blip_summary.py:217`) print
"J clusters, effective K" whenever the masses differ, `K` and the df as `:.1f`, and one note
sentence when `round(K)` moved the label or the reference.

## 6. Replicate path and fold-evaluated df

**Replicate weights (M4): keep the structural df, add a concentration status.** The replicate
variance and `replicate_df` stay R `survey`'s (`replicate.py:1-45`, `estimate_df`), so every
replicate comparator keeps parity and no replicate study's variance moves. A new status
`concentrated_psu_plugin` (experimental, interval on the design df) applies when the PSU masses
differ and `round(K)` over the PSU groups holding the estimate's non-zero curve rows is below the
default floor (10 point, 20 longitudinal). That floor is a convention: no replicate study measured
one, and it is the count below which no registered study certifies an equal-size fit. Equal-mass
designs never take it, whatever their PSU count. It joins `_own_status` (`replicate.py:724-727`)
and the support rules. X151-F2 (JK1 columns declared BRR) is a separate fix.

**Fold-evaluated estimates (M6).** `fold_evaluated_reference_df` keeps its structural `J - V` and
takes `min(J - V, K - 2)` when `round(K) < 40`. The status withholds below `K = 3`, so a shown df is
at least 1 and the function cannot raise on a fit that shows an interval: `3 <= K <= V` (for
example `K` = 4, V = 5) gives `t(K - 2)` or withholds, tested. At equal masses it is `J - V` as
today. Only the learned-rule exemption reaches it: `cv_evaluation=True` is refused at unequal
denominator mass (`tmle.py:880-1000`).

## 7. Tests (cleverly-tmle, fast suite)

Each witness has a term that is nonzero at unequal masses (CLAUDE.md "Scientific changes"):

- (E1) as an exact trace: at sizes 1 to 6, weighted and not, `tr(Q Sigma)` for a diagonal `Sigma`
  equals `V (1 - 2 sum s t + sum s^2)`; today's factor misses it.
- V3 equals the brute-force delete-one-cluster jackknife of `sum w D / sum c` (eq. 18) to 1e-12 at
  sizes 1 to 6, weighted, with `att` centring; V1 and V2 by formula; every variance equals today's
  at equal masses with unequal weights inside clusters.
- The Satterthwaite closed form equals the `J x J` matrix computation on random small designs.
- `K == J` at equal masses (K0, Krho, KA); S1's designs by hand (giant0.5 4.0, fewlarge 10.9,
  tenlarge 36.4); the B2 design (100 clusters of 100, one weighted 10) at 3.9 for K0; the strata
  minimum; zero-mass clusters; a float df through `scipy.stats.t`.
- Mutation witnesses, each failing under its mutation: raw `J` for `K` (giant0.5 reads
  `supported`); `sum w` for `sum w^2` (the B2 design reads 59.7, `supported`); total for arm mass
  (4 treated clusters of 40 read 40); V0 for the chosen variance (its identity, (E1) or the
  jackknife, fails).
- Labels: `3 <= K < floor` reads `few_cluster_plugin`, `K < 3` withholds, a near-equal design keeps
  today's label, fold-evaluated `3 <= K <= V` does not raise, `concentrated_psu_plugin` fires on a
  JK1 design with a dominant PSU and not at equal PSU mass.

## 8. Registered study `cluster-mass-concentration`

Declared in `tests/studies/` after rev 3, with D1's laws and designs on fresh seed streams
(`crc32("cmc:" + cell)`), the chosen rule only, and its own Opus design review. Mutation controls
are alternative readings of the same fits.

- **G0 controls.** Equal-size cells read `supported` in every replicate, pass the SE-ratio band, and
  their variance equals the pre-fix value to 1e-12, read by code.
- **G1 calibration.** Every cell whose label is `supported` by design (fixed sizes) passes the band,
  or the conservative reading declared for every calibration cell alike (V3 is conservative under
  independence: the screen reads 1.06 at giant0.3 and fewlarge iid). Random-size cells are read on
  their supported replicates when there are at least 1,000, else reported.
- **G2 concentration.** giant0.5, giant0.7, giant0.9, `att` concentration, `ctk` with k = 4 and 6,
  the weighted-10 design and the JK1 giant are not `supported` in at least 99% of replicates.
- **G3 specificity.** giant0.1, tenlarge, Poisson J = 100, geometric J = 50, `ctk` k = 20 and the
  floor cells read `supported` in at least 99% (fixed sizes) or at least D1's share minus 0.05.
- **G4 mutation controls, each must fire.** Raw `J`; `sum w` for `sum w^2`; total for arm mass; V0
  for the chosen variance. On the cell where D1 measured each mutated rule's lowest supported
  coverage, the mutated rule reads `supported` with a 99% coverage upper bound below 0.935; the
  declaration states each power from D1 (S1's giant0.5 at 0.890 gives power about 0.98 at
  R = 1,000).
- **Sizing.** A calibration cell's SE-ratio SD is about `sqrt(0.55/R)`. At R = 3,600 that is 0.0124
  (99% half-width 0.032), so a cell at true ratio 1 passes the band with probability 0.998, and 12
  cells pass together with 0.97 or more. A true ratio from 1.03 to 1.07 passes the band or the
  conservative reading, whose pass regions overlap from 1.032 to 1.038. The declaration recomputes
  R by studies.md's arm-pooled rule on D1's dispersion (expected 3,200 to 4,000). Withheld,
  relabelled and mutation cells: R = 1,000. Coverage reads exact 99% Clopper-Pearson intervals.
- **Red cells** as studies.md declares them; no gate moves after the run. **Cost:** about 6
  core-hours (12 x 3,600 + 30 x 1,000 point fits, 4,000 LTMLE and JK1 fits), on a runner.

## 9. Inventory and regeneration (M5)

After D1 selects the rule, before implementation review, a script
(`rows/X151/fixes/F1/inventory.py`) writes a committed table of:

- every `StudyRecord` with clustered cells (140 modules match `grep -l cluster
  tests/studies/*.py`): each cell's `J`, the distribution of `K` over 200 draws of its law (sizes,
  weights, treatment), the cells whose `round(K)` crosses a floor or 40, the df change, and the
  expected variance ratio of the chosen form to V0 under independence;
- the implementation-validation grid keys whose `_dependence` tier moves (each is reclassified or
  its study regenerated, never left unclassified);
- the replicate comparator studies' PSU-mass spread and whether `concentrated_psu_plugin` fires;
- the tests and doctests that fail under the switch (one fast-suite run on the branch);
- the fits that lose `simultaneous_bands()`.

A study whose `K`, df or variance moves is regenerated once, after the code lands
(`few-cluster-point-estimands` and `clustered_unequal_*` are expected to); equal-mass studies do
not move.

## 10. Docs; plots and assessment

`inference.md` "Clusters", "Unequal cluster sizes" (rewritten on (E1) to (E4), the conventions of
section 2 and the consequences of section 1) and "Few clusters"; `natural-extension-verdicts.md`
row (g) (Hansen and Lee Assumptions 1 and 2, CSS, MNW; the bounded-size condition is checked through
`K`); `replicate-weights.md` "Conditions"; `cv-tmle.md` (fold df); `longitudinal-tmle.md`
"Clusters"; `data-design.md` (one sentence); `scope-and-refusals.md` (section 5's texts); whatever
`python -m tests.docs_impact` lists. No plot, refutation, validation or sensitivity operation
changes its code path: each reads the estimate's interval, label and reference, which change, and
bands refuse at `round(K) < 40`. No new kind for the capability sweep or the plot result matrix.

## 11. Steps

| # | step | delivers | where |
| --- | --- | --- | --- |
| 1 | oracle screen (done) | section 3's pilot | cloud, 2 minutes |
| 2 | D1 script, smoke, run, `d1_select.py` | the chosen rule and its table | runner, or three cloud sessions under an hour each |
| 3 | plan rev 3, narrow repeat review | the decision fixed in the plan | cloud |
| 4 | inventory (section 9) | the move list | cloud, under an hour (design-level; fits only if KP is chosen) |
| 5 | code and tests (sections 5 to 7) | the implementation branch | cloud |
| 6 | implementation review | | cloud |
| 7 | registered study: declaration, design review, run | the registered artifact | runner, about 6 core-hours |
| 8 | regenerate the studies step 4 lists, once | updated artifacts | runner |
| 9 | docs, docs-impact, PR, CI, admin merge | | cloud |

## 12. Open questions, with recommendations

1. D1 may find no candidate safe in the few-treated cells that also passes the equal-mass rule.
   Recommend a separate status then, declared in rev 3: no `supported` when fewer clusters than
   the floor carry an arm's mass. Do not weaken the rule.
2. If D1 picks V3, unequal-mass calibration rows may publish as "conservative by up to about 10%",
   each with a Red-cell owner row. Recommend accepting that: under declared clusters a dominant
   cluster's own variance is unobservable (E3), and MNW recommend CV3 for that reason.

## Review 1 disposition

- B1: adopted. `K` is chosen from K0, Krho, KA, KP and Karm by section 4's rule, on
  correlated-curve laws (`ct`, `ctk`, `cv`, and `re` arm means).
- B2: adopted. Every proxy uses `sum w^2` (CSS eq. 5); B2 design cell and a `sum w` mutation.
- B3: adopted. (E1) anchors section 2; the variance is chosen from V1 to V3, each exact or
  conservative and equal to today's at equal masses.
- B4: adopted. Section 2 separates the exact results from five labelled conventions; Hansen and
  Lee are cited for necessity only.
- M1: adopted. `s_g` is the centring mass (bias), proxies read variance shares (df); Karm and KP;
  `ctk` and `att`-concentration cells.
- M2: adopted. Section 5 lists every gate and structural site; `floor_count` becomes a float; texts
  rewritten; the band consequence is stated.
- M3: adopted. D1 and section 8 add the laws, weighted, few-treated, JK1, LTMLE and random-size
  cells, R with pass probabilities, per-replicate reading, specificity gates and four mutations.
- M4: decided. Structural df and variance kept for parity; `concentrated_psu_plugin`, measured on
  JK1 cells.
- M5: adopted. Section 9 adds grid keys, tests, replicate studies, `K` distributions, band losses.
- M6: adopted. `min(J - V, K - 2)`, withholding below 3, the `3 <= K <= V` test.
- Minors: `K` printed whenever masses differ (`:.1f`); df in [1, 2) stated; `K` cached per fit
  and rows mask; `IW_MIN_CLUSTERS` in scope; non-central sites listed. Nits: "unstructured
  dependence" in (E3) and section 0; DMN Figure 3 is rho = 0.10.
