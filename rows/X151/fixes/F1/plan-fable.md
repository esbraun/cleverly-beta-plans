# X151-F1 fix plan proposal (Fable): one count read three ways, and a study that reads the label users get

2026-12-07. Proposal for Opus review, after D1 ("none passes", `d1/result/result.md`). It replaces
sections 3, 4 and 8 of [plan.md](plan.md) rev 4.1 and keeps its sections 1, 2 (E1 to E5), 5 to 7 and
9 to 11 unless stated. Nothing is implemented or committed. Evidence produced for this proposal:

- **D1 re-read.** The 168,000 D1 replicates (`/tmp/claude-0/x151-d1-all/.../d1/results/`), every
  rule recomputed from the stored fields (`psi`, `truth`, `var`, `K`, `I`, `fp`, `rej`, `floor`).
- **Library pilot on fresh seeds** (`screen/cand5.py`, read by `screen/rank5.py`; seed prefix
  `fable:`, cleverly `7fec4e78`, more than 28,000 fits on 27 D1 cells). D1 stored no curve, so `cand5.py`
  stores per-cluster sums of the curve's parts and of each arm's Hajek weights.
- **Probes** (scratch scripts, not committed): the library's own label; `mix6` without a cluster
  id (1,600 fits); `mix30`, 30 of 100 clusters treated at 0.9 (1,000); 10 and 12 treated
  clusters of 40 (800 each).

Sources, read first-hand: plan.md section 0's five (Hansen and Lee; CSS; MNW 2023; Imbens and
Kolesar; DMN), re-read for this proposal in `/tmp/claude-0/papers/`: MNW section 4.3.2 (few
treated clusters, l.1117-1155), 5 (wild cluster bootstrap, l.1466-1486), 6.1 and 6.2 (l.1553-1606,
l.1660-1712); IK section 2.5 (Welch and Bell-McCaffrey df, l.329-420). Fetched in the cloud:
Pustejovsky and Tipton (2018), arXiv 1601.01981 (sections 3.1, 3.2, 4.2, 6), and the abstract of
Conley and Taber (NBER TWP 312). **Not read:** MacKinnon and Webb (2017, 2018) and Conley and
Taber's text; what this proposal says of them is MNW 2023's account, and is marked so.

## 1. What D1 shows when it is read again

| # | finding | evidence |
| --- | --- | --- |
| 1 | **The NaN reading is a masking bug.** `d1_select.ratio_interval` multiplies the mask by the statistic, and `0 * NaN` is NaN, so any cell with one unsupported or withheld replicate gets an all-NaN bootstrap. | `d1_select.py:122-136`. Zero-filling outside the mask removes 11 of the leader's 16 failures and changes no finite reading. |
| 2 | **D1 judged the clustered ATT as `supported`. The library never labels it so.** A clustered fit that requests `att` reads `experimental` on every estimand ("No registered study covers this configuration ... differing on dependence"); the same data with `ate`, `ey1`, `ey0` read `supported` (row T10). D1 rebuilt the label from the count alone. | stored `lib_label` is `experimental` in all 13 cells with `att`, every replicate; probe on `mix6`, `ctk20`, `ct_equal100`, `attc`. |
| 3 | **The rule 2(a) skip hid today's red at `mix6`** and is fragile at the floor cells. For candidates whose label and interval equal today's, `mix6` ATE, EY1, EY0 were skipped although today covers 0.914, 0.919, 0.930 there at SE ratio 0.92 to 0.93. At floor9 and floor10 one Ktest rejection in 2,000 replicates voids the skip, and today's small-n inflation (X151-F3) fails the candidate. | D1 files; `mix6` under V0/raw. |
| 4 | **With finding 1 fixed and `att` read under the library's label, D1's own candidate `V3c/Ktest_css@rL` fails on three things only:** the ANOVA pretest's false rejections at `iid_giant0.1` (1.7% to 4.9%; each withholds an estimate), the floor cells' SE ratio (today's variance), and `mix6` ATE (SE ratio 0.918). | section 4, table A. |
| 5 | **`ctk4_equal40` (0.89 at SE ratio 1.66) is a failure of mass-only counts.** Every arm-aware count reads 4 treated clusters and labels it `few_cluster_plugin`; its `t(2)` interval covers 0.98 to 0.99. The ratio 1.66 is the root mean square of a heavy-tailed SE (median SE over the Monte Carlo SD is 1.16): the variance has about 3 df, and a normal reference under-covers. | D1 files; pilot. |
| 6 | **`ltmle_re+_ltmle5` (0.923) fails by an inconsistent df convention.** Rev 4 read `t(K - 2)` (Satterthwaite df minus one, convention (ii)) on the design count but `t(df_IK)` (no minus one) under the mode. Read consistently, `t(Krho_ik - 2)` = `t(1.9)` covers 0.948 (99% lower end 0.939). 0.9% of its replicates are boundary estimates that count as misses. | D1 files, R = 4,000. |
| 7 | **The conservative reds at `ct_equal40` and `ctk20` are today's variance.** V3 equals V0 there to 1e-15 (equal masses), and today's ratio is 1.07 to 1.13 (ATE and arm means). V3a and V3t add to it (1.11 to 1.14). | D1 files; pilot (1.10 to 1.13). |
| 8 | **Arm-wise Hajek leverage does not help.** `V3h` (V3a with each arm's inverse-propensity mass, the exact jackknife of the Hajek arm means) lifts `mix6` ATE only from 0.916 to 0.943 and reads 1.32 at `ct_equal40`, 2.42 at `ctk4`. A count built on the same leverage with pooled scales is noisy (5% `supported` at `ctk4`, covering 0.55). | pilot, `rank5.py` columns `V3h`, `KH`. |
| 9 | **`mix6` is not a cluster-mass problem.** Its treated arm's inverse-propensity mass is spread over about 29 clusters (median Hajek Kish count 29.4); 94% of it sits on about 38 treated rows at propensity 0.02. On the same 1,600 draws the SE ratio is 0.933, 0.940, 0.917 (ATE, EY1, EY0) with the cluster id and 0.942, 0.945, 0.913 without it (row-level variance, label `supported`, coverage 0.940, 0.940, 0.921). | pilot; probe of `mix6` fitted with no `id`. |

Findings 2 and 3 change what D1's verdict means: of the three "real undercoverage" items, the ATT
readings are on an estimate that is `experimental` today and stays so, `ctk4` is already
labelled out by rev 3's arm count, and `ltmle5` is a convention. What is left is `mix6` ATE
(section 6) and the conservative side (section 5).

## 2. Theory: few effective clusters, read three ways

Rev 4.1's (E1) to (E5) stand. The frame that ties the failures together:

- **(F1) One quantity.** The interval is `psi_hat +/- t * sqrt(V3)`. A t reference needs the df of
  `V3` itself. By (E4) that is the Satterthwaite df `E^2/F` of a quadratic form in the cluster
  totals, a function of the totals' variances `gamma_g` and the centring shares. Bell-McCaffrey fix
  `gamma_g` by a working covariance so the df "does not depend on the conditional variances, it
  varies less across repeated samples" (IK l.413-417); Pustejovsky and Tipton do the same and note
  the df "can be much lower than m - 1", "particularly when the covariates being tested exhibit
  high leverage or are unbalanced across clusters" (sections 3.1, 3.2). CSS's `G*` is the same
  quantity as a count. The count is `K = df + 1`, the reference `t(K - 2)` (convention (ii), which
  is today's `t(J - 2)` at equal masses), and the label compares `floor(K + 0.5)` with the floors.
  **One convention, applied to every exposure below**, is the correction to rev 4.
- **(F2) Three exposures of the same count**, each a working model for `gamma_g`:
  1. *Mass*: independent rows, `gamma_g = sum w^2` (K0; CSS `G*(0)`).
  2. *Arms*: when assignment varies by cluster, the estimate is a difference of arm means carried
     by different clusters, IK's Behrens-Fisher case. Welch's df (IK eq. 2.5), taken here with cluster totals as the units, is
     `(a + b)^2 / (a^2/(J_1 - 1) + b^2/(J_0 - 1))` with `a`, `b` the arms' variance contributions.
     For any `a, b >= 0`, `a^2/(J_1 - 1) + b^2/(J_0 - 1) <= (a + b)^2 / min(J_1 - 1, J_0 - 1)`, so
     **Welch's df is at least `min(J_1, J_0) - 1` whatever the arms' variances**, with equality
     when the smaller arm carries the variance. Inverse-propensity weights put the variance on
     the rare arm, so with few treated clusters the bound is nearly attained: `ctk4` reads SE
     medians consistent with about 3 df (finding 5). The arm count (rev 3's debiased arm Kish) is
     this bound as a count: design-only, no variance ratio to estimate. It is conservative for
     balanced arms (`ctk20`: 20, where Bell-McCaffrey's eq. 2.6 gives 38).
  3. *Correlation*: IK's random-effects working model, `gamma_g = q_g + rho (m_g^2 - q_g)`
     (`Krho_ik`, rev 4's (E6)). At equal masses it is `J` for any rho.
- **(F3) What the literature says cannot be done.** With few treated clusters "increasing G when
  G1 is small and fixed does not help"; CV3 "still tends to over-reject when G1 is very small"
  (MNW l.1143-1155). The restricted wild cluster bootstrap "usually under-rejects in this case",
  to "essentially zero" with one treated cluster (MNW l.1473-1481, reporting MacKinnon and Webb).
  Conley and Taber's alternative holds the treated groups fixed, in which case "we cannot obtain
  a consistent point estimator" and inference needs the control groups' errors to stand in for
  the treated ones' (abstract); MNW add that randomisation inference fails "when the treated
  clusters are systematically larger or smaller than average" (l.1668-1672). A TMLE with
  estimated propensities and unequal clusters meets none of these conditions. So for few treated
  (or control) clusters there is no interval with a theorem behind it here: **the honest output
  is a label, not a cleverer variance**, and the plug-in interval's width comes from (F2.2).
- **(F4) The pretest must have its level.** Rev 4's one-way ANOVA F test lets heteroskedastic
  singletons fill the between-cluster mean square (rev 4.1 (E6): 1% to 9% false rejections at
  giant designs). Singletons carry no information on within-cluster correlation. The test this
  proposal uses reads only what does: over clusters of two or more rows,
  `T = sum_g S_hat_g^2` against `sum_g e_g chi2_1`, with `e_g = Q_g (1 - 2 s_g) + s_g^2 sum_h Q_h`
  the expectation of `S_hat_g^2` under independent rows by (E1) (`Q_g` the cluster's sum of
  squared curve values), referred by Satterthwaite to `c chi2_nu`. It is exact for one large
  cluster under a normal cluster total and is robust to heteroskedastic rows by construction. Its
  small-cluster level rests on the pilot (section 4, table C), not on a theorem.
- **Conventions (labelled in code and docs):** rev 4.1's (i) to (vii); (ix) the arm count as the
  Welch lower bound, taken on row masses; (x) the arm-mean floor for a contrast under
  cluster-varying assignment (L3 below); (xi) `Tw`'s chi-square reference and its level 0.001.
- **Theory that is missing** (each has a label in section 6): an interval for few treated or
  control clusters; a variance for one dominant cluster with a correlated curve ((E3)); a t
  reference at 4 to 5 clusters with non-normal cluster effects; the influence-curve variance when
  an arm's weight sits on a few dozen rows (`mix6`); and the clustered ATT.

## 3. The proposal (F3)

| part | rule | status |
| --- | --- | --- |
| variance | **V3** (CV3 on the centring-mass shares, after the re-centring of plan.md section 2). No arm variance: V3a, V3t and V3h are withdrawn (findings 7, 8). | rev 3, unchanged |
| count | `K = min(K0, K_arm where the arm gate fires, Krho_ik where Tw rejects)`. `K0` and `K_arm` in the CSS form, `Krho_ik` in the IK form on V3's weights with the curve's truncated ANOVA ICC, as stored in D1. | rev 4's `Ktest_css@rL` with a new test |
| arm gate | rev 3's Ktest: the chi-square test of equal arm shares over the clusters of two or more rows rejects at 0.001, or fewer than two such clusters exist. | unchanged |
| correlation gate | **Tw** of (F4), at 0.001, in place of the ANOVA F test. | new |
| reference | `t(K - 2)` when `floor(K + 0.5) < 40`, else normal. One convention for all three exposures (finding 6). | corrected |
| label L1 | `K < 3` (a reference df below 1): withheld. | rev 4's two withholding rules as one |
| label L2 | `supported` needs `floor(K + 0.5) >= floor` of the estimand and `I <= 1.07` ((E5)). | rev 3, unchanged |
| label L3 | **where Ktest's chi-square itself rejects** (assignment varies by cluster; not its fewer-than-two-clusters fallback), `supported` also needs `floor(K_arm + 0.5)` to reach the arm-mean floor of the fit's family (15 for the stacked point family; the regimen-mean floor 9 for LTMLE), for every estimand that reads that arm. | new, convention (x) |
| otherwise | `few_cluster_plugin` (experimental; the interval is the `t(K - 2)` plug-in). | unchanged |

**L3 is a provisional convention, and the evidence for it is thin.** The argument for it: the ATE
floor of 9 was measured on laws with both arms in every cluster (`_inference_status.py:188-200`,
"A floor certifies the contrast alone"); under cluster-varying assignment the contrast is a
difference of arm means carried by different clusters, and the only measured floor for an arm
mean is 15. The evidence against needing it: with 10 and 12 treated clusters of 40 (probes,
R = 800 each) the `t(K_arm - 2)` interval on today's variance covers 0.988 and 0.971 at SE ratios
1.29 and 1.12, so cluster-randomised designs at 9 to 14 arm clusters are conservative without
L3. L3's one effect on a D1 reading is `mix6` ATE, whose short SE is row sparsity, not cluster
count (finding 9). It adds no number, it loses support (section 7), and it is decision 2.

**What the estimate families do.** As plan.md section 3 "Estimand families", with V3 everywhere.
`att` and `atc` keep the library's grid label (`experimental`) and take F3's interval.

**Replicate path, fold-evaluated df, code sites, texts, unit tests:** plan.md sections 5 to 7 with
`K` as above. Added tests: `Tw` on a hand case, its exactness for one cluster (`S^2/e ~ chi2_1`),
singletons ignored; the Welch bound `min(J_1, J_0) - 1` on a two-arm design; `K - 2` under every
exposure (a mutation to `Krho_ik - 1` fails at a 5-cluster design); L3 fires on a
cluster-randomised design with 12 treated clusters and not on its fallback branch. Section 8's
mutation list gains "ANOVA F for Tw" (witness `iid_giant0.1`: 1.7% to 4.9% of estimates withheld)
and "`df_IK` for `K - 2`" (witness `ltmle_re+_ltmle5`: 0.923).

## 4. Screen evidence

**Table A: D1's unit files, every cell, D1's rules 1 and 2** (R as D1: 4,000, 12,000 or 2,000;
script logic in `screen/rank5.py: rules`). Computable from stored fields: V3, K0, the arm count,
`Krho_ik`, `I`, Ktest's outcome, the ANOVA p-value. **Not stored:** `Tw` and which Ktest branch
fired. They are stood in for by "never rejects" on the laws with independent rows given the
covariates (`iid`, `mix6`, `attc`, `cvp`, `cv`, JK1, LTMLE `iid`; pilot level at most 0.003, table
C), by the ANOVA p-value on the other laws, and by the design name for the fallback branch (giant
designs). Table B checks the stand-in on library fits with the real test.

| reading | today (V0, raw J) | F3 |
| --- | --- | --- |
| rule 1: label agreement with today at the six equal-mass cells; variance identity | | at least 0.9995; 1e-15 |
| rule 2 failures, NaN fixed, `att` under the grid label | 88 | **2: floor9 and floor10 ATE, SE ratio 1.120 and 1.128 on today's variance (coverage 0.961, 0.966)** |
| 2(a) readings (35): calibrated / conservative / red | | 23 / 10 / 2 (the floor cells) |
| `iid_giant0.3` ATE | 0.931, ratio 0.963 | supported 1.00, 0.972, ratio 1.074 (1.041, 1.109) |
| `iid_fewlarge` ATE; `re_fewlarge` ATE | 0.916; 0.919 | 0.965, ratio 1.059; 0.963, ratio 1.055 |
| `re+_fewlarge` ATE (R = 12,000) | 0.837, ratio 0.907 | never supported (`K` = 4.5); plug-in `t(2.5)` covers 0.987 |
| `re+_giant0.3` ATE | 0.941, ratio 0.716 | withheld 0.73; supported 0.27, covering 0.975 |
| `ctk4_equal40` ATE, EY1 | 0.895, 0.890 | never supported; plug-in covers 0.988, 0.977 |
| `ctk20_equal40` ATE | 0.957, ratio 1.091 | supported 1.00, 0.968, ratio 1.091 (1.060, 1.125) |
| `ct_equal40` ATE, EY1, EY0 | 0.942, 0.932, 0.925 | supported 0.91; 0.959, 0.950, 0.948 |
| `mix6` ATE, EY1, EY0 | 0.914, 0.919, 0.930 | never supported (L3: arm count 10.8); plug-in covers 0.951, 0.950, 0.968 |
| `mix6` ATT (grid: experimental) | 0.748 | plug-in covers 0.844 |
| `ltmle_re+_ltmle5` contrast | 0.913 | supported 1.00, 0.948 (0.939), ratio 0.985 |
| `iid_giant0.5`, `0.7`, `0.9`; `attc` | 0.88, 0.80, 0.50; EY0 0.871 | plug-in (0.999 to 1.000); withheld; withheld; withheld |
| lognormal 1.5 J = 50 ATE; `re` lognormal J = 30 EY1 | 0.911; 0.911 | supported 0.76, 0.954; supported 0.03 |
| JK1 giant0.5 | 0.898 (survey's df) | `concentrated_psu_plugin` 1.00 |

Without L3 the only added failure is `mix6` ATE (supported at arm count 10.8 against the floor 9;
coverage 0.951 on `t(8.8)`, SE ratio 0.918 (0.892, 0.947)). L3 costs `supported` at
`cv_fewlarge` ATE (0.81 to 0), `cvp_equal12x15` ATE (0.99 to 0.48), `ct_geom_J50` ATE (0.86 to
0.07), `ct_equal40` ATE (1.00 to 0.91); the rule 3 score falls from 47 to 45.

**Table B: library pilot, fresh seeds, the real `Tw`** (`rank5.py`, rows "F3 arm15 (Tw)"; coverage
of the supported replicates; R = 800 to 2,400).

| cell (estimand) | supported | coverage | SE ratio | note |
| --- | --- | --- | --- | --- |
| `iid_giant0.1` ATE, EY1, EY0 | 1.00 | 0.959, 0.963, 0.952 | 1.06, 1.07, 1.04 | the ANOVA pretest withholds 1.7%, 4.9%, 4.3% here; `Tw` none |
| `iid_giant0.3` ATE | 1.00 | 0.985 | 1.102 | conservative; the thinnest 2(a) margin (section 5) |
| `re+_fewlarge` ATE | 0.003 | | | plug-in covers 0.987 at a half-width of 3.7 Monte Carlo SDs |
| `re+_giant0.3` ATE | 0.16, withheld 0.81 | 0.953 | 0.895 (129 replicates) | |
| `re_tenlarge` EY1, EY0 | 0.99 | 0.955, 0.953 | 0.99, 1.02 | today 0.929, 0.934 |
| `ct_equal40` ATE | 0.91 | 0.956 | 1.11 | today's variance |
| `ctk20_equal40` ATE, EY1 | 1.00 | 0.969, 0.964 | 1.12, 1.10 | today's variance (section 5) |
| `ctk4`, `ctk6` of 40, ATE | 0 | | | plug-in covers 0.980, 0.980 |
| `mix6` ATE | 0 | | | plug-in `t(8.8)` covers 0.950; SE ratio 0.916 |
| floor9, floor10, equal100 | as today (0.999 to 1.000) | 0.969, 0.965, 0.940 | 1.15, 1.14, 1.01 | identical variance |
| `cvp_equal12x15` ATE | 0.45 | 0.965 | 1.07 | L3; 0.99 without it |

**Table C: the pretests' rejection rates at 0.001, library pilot.**

| law and design | ANOVA F (rev 4) | Tw |
| --- | --- | --- |
| `iid`: equal100, floor9, floor10, slack10, fewlarge, tenlarge, lognormal J = 30, `mix6`, `cvp` (ATE, EY1, EY0) | 0.000 to 0.013 | 0.000 to 0.005 |
| `iid` giant0.1; giant0.3 | 0.017 to 0.049; 0.050 to 0.102 | 0.000 to 0.001; 0.000 to 0.002 |
| `re+` fewlarge; `re+` giant0.3 | 1.000; 0.51 to 0.75 | 0.995 to 0.999; 0.75 to 0.85 |
| `re` tenlarge EY1, EY0 (curve ICC 0.04); ATE (ICC 0) | 0.81; 0.001 | 0.89; 0.003 |
| `ct`, `ctk20` (equal masses, where it moves nothing) | 0.88 to 1.00 | 0.71 to 0.98 |

`Tw` holds its level where the F test does not and has at least its power where the count moves.
At nominal 0.01 and 0.05 it rejects 0.0% to 2.5% and 0.0% to 6.8% of the `iid`-law fits.

**Table D: the pretest's level, same pilot** (`re_lnorm1_J30` arm means are the one cell where a
miss leaves `supported`; `cov` counts a withheld estimate as a miss, as rule 2(a) does).

| `Tw` level | `re_lnorm1_J30` EY1, EY0: supported; coverage of those | `iid_giant0.1` ATE, EY1, EY0: withheld; `cov` | `re+_giant0.3` ATE: supported; coverage |
| --- | --- | --- | --- |
| 0.001 | 2.5%, 2.9%; 18/20, 20/23 | 0; 0.959, 0.963, 0.952 | 0.16; 0.953 (129) |
| 0.01 | 1.4%, 1.8%; 11/11, 13/14 | 0.4%, 0.1%, 0.2%; 0.955, 0.962, 0.950 | 0.13; 0.940 (100) |
| 0.05 | 0.9%, 1.0%; 7/7, 8/8 | 1.7%, 1.1%, 1.2%; 0.942, 0.951, 0.939 | 0.09; 0.919 (74) |

The 43 misses at 0.001 cover 0.88 (38 of 43; exact 95% interval 0.75 to 0.96). That is too few
to read and too low to ignore, so D2 reads it (section 7).

## 5. The conservative side, without moving a bound

Three things are true together. (a) V3 is conservative by design under independence ((E2)), and
G1's conservative reading (interval above 1, lower end at most 1.07) exists for that. (b) Today's
variance is itself conservative beyond that band in two places that have nothing to do with
cluster mass: about 100 rows (X151-F3: 1.10 to 1.15 at floor9 and floor10), and cluster-level
treatment with an estimated propensity at 40 clusters (`ctk20`, `ct_equal40`: 1.07 to 1.13;
`ct_equal100`: 1.01 to 1.05), where the influence curve ignores the variance the fitted
propensity removes. (c) F3's variance equals today's to 1e-15 in every replicate of every
equal-mass cell. So in those cells the SE-ratio reading is a reading of today's estimator, and it
would veto every possible fix, as review 2 said of the floor cells ("a cell measuring the wrong
thing").

**Proposed reading (declared before D2, replacing rev 4.1's skip R4-1).** G1 has two clauses. The
SE-ratio clause is a statement about the variance. *Where a candidate's variance equals today's
to 1e-12 relative in every replicate of a (cell, estimand), and the SE-ratio clause fails on the
conservative side only (its interval's lower end is above 1.07), that failure is today's reading:
it is computed, printed and given an owner row, and it does not gate. The coverage clause, the
label and the anti-conservative side (lower end at least 0.93) are the candidate's and gate in
full.* Differences from R4-1: it no longer needs the label and half-width to be identical (so one
Ktest rejection cannot void it); it never waives the coverage clause or the anti-conservative
side (so today's 0.914 at SE ratio 0.918 at `mix6` is gated, finding 3). No threshold, floor or
coverage floor moves. Where the variance differs from today's (every unequal-mass cell) both
clauses gate as before, and a ratio above the conservative band is red.

Owner rows: floor cells, X151-F3 (exists). Cluster-level treatment with an estimated propensity:
a **new finding** to file (D1: `ctk20_equal40` 1.088 to 1.091, `ct_equal40` 1.069 to 1.089,
`ct_equal100` 1.036 to 1.050; pilot 1.09 to 1.13 at 40 clusters), conservative, no label change.

The thinnest margin left is real: `iid_giant0.3` ATE, where V3 differs from today's, read 1.074
(1.041, 1.109) in D1 and 1.102 at R = 1,000 in the pilot. At a true ratio of 1.08 it reads red
(lower end above 1.07) with probability about 0.05 at R = 4,000. If it does, D2 says so, and the
proposal fails there; no rule is written around it.

## 6. Where theory is missing, and the label there

| design | what is missing | F3's output | honest? |
| --- | --- | --- | --- |
| few treated or control clusters (arm count below the floor; `ctk4`, `ctk6`) | any interval with a theorem ((F3)) | `few_cluster_plugin`, `t(K_arm - 2)` on V3 | covers 0.97 to 0.99 in D1 and the pilot, at 3 to 5 Monte Carlo SDs of half-width. Documented experimental reading. |
| few large clusters with a correlated curve (`re+_fewlarge`, `ct+_fewlarge`) | none for the df (IK); the label is a floor question | `few_cluster_plugin`, `t(Krho_ik - 2)` | covers 0.975 to 0.991. Rev 4's `rT` kept `supported` on 4.5 effective clusters, which the floors refuse to a real 5-cluster fit. |
| one dominant cluster with a correlated curve (`re+_giant0.3`, `ct+_giant0.3`) | a variance: the giant's own variance is one draw ((E3)) | withheld where `Tw` rejects (`Krho_ik` rounds to 2); else as the design count | No interval is the honest reading. The supported remainder covers 0.95 to 0.98, but it is selected by the test (SE ratio 0.90 on 129 pilot replicates); D2 reads it under rule 2(b). |
| 4 to 5 clusters, strongly non-normal cluster effects (`ltmle_re+_ltmle5`) | a t reference | `supported` at the floor 4, `t(1.9)` | 0.948, at a half-width of 4.5 Monte Carlo SDs. Passes; the margin is the df convention, and 0.9% boundary replicates count as misses. |
| an arm's weight on a few dozen rows (`mix6`) | the influence-curve variance itself (ratio 0.92 to 0.94, the same without a cluster id, finding 9) | L3 labels it `few_cluster_plugin` because the treated rows sit in 10.8 effective clusters | **Partly.** The label is right for this design and the `t(8.8)` plug-in covers 0.95. The mechanism is row sparsity, not cluster count (finding 9), and L3 does not reach the same sparsity over more treated clusters: `mix30` (probe, R = 1,000) has arm count 33, is `supported` under F3 and today, and reads SE ratio 0.92, 0.91, 0.95 with coverage 0.920, 0.904, 0.941 (ATE, EY1, EY0). A separate finding (decision 3). |
| a correlated curve the pretest misses (`re_lnorm1_J30` arm means, 2.5% to 2.9% of fits) | a post-selection guarantee for the two-gate count | `supported` on the design count | **Unknown.** 38 of 43 pilot misses covered (table D). D2 reads it at R = 8,000 and declares a 0.01-level candidate. |
| clustered ATT | a registered study (grid) and a variance (`mix6` 0.75 today, 0.84 under F3; `ct_equal40` 0.93 to 0.94) | `experimental` by the grid, F3's interval | The label is honest; the interval at `mix6` is not close to nominal and the docs must say so. |

## 7. Development study D2

**Law, cells, R.** D1's 57 cells, laws, learners and driver, on fresh seeds
(`SeedSequence([crc32("d2:" + cell), rep])`); no D1 cell is dropped. One R is raised:
`re_lnorm1_J30` to 8,000, so that the 2% to 3% of arm-mean fits the pretest misses reach rule
2(b)'s 100 supported replicates (table D). Four cells are added, each for a stated gap:
`re+_equal100` (R = 4,000; rule 1's identity under a rejecting `Tw`), `ctk36_equal40`
(R = 2,000; few control clusters, the mirror of `ctk4`), `ctk12_equal40` (R = 4,000; what L3
costs), and `iid_mix30` (R = 4,000; the row-sparse arm L3 does not reach). `iid_mix30` is
**reported and does not gate**, declared here with its reason: the probe already shows every
candidate, today's included, failing it, and by a mechanism that is not F1's (decision 3). The
unit files also store what D1 lacked: `Tw`'s p-value, Ktest's branch, and the per-cluster sums
`cand5.py` stores, so a later reading needs no refit.

**Candidates (8, declared; order is the tie order).** (1) F3. (2) F3 with `Tw` at 0.01. (3) F3
without L3. (4) F3 with `K0` in the IK form. (5) rev 4's leader with the new test
(`V3c/Ktest_css@rT`, `Tw`), the df-only reading. (6) D1's `V3c/Ktest_css@rL` with the ANOVA
test, a control expected to fail at `iid_giant0.1`. (7) `V3c/Ktest_css` with no correlation
exposure, a control expected to fail at `re+_fewlarge`. (8) today (V0, raw J), the control.

**Rule, fixed before the first replicate** (`d2_select.py`, committed with the cell and candidate
lists; the D2 result records the commit). D1's rules 1 to 4 with exactly these changes, each
declared here and none moving a number:

1. the NaN reading fixed (finding 1);
2. the label a reading uses is the lower of the candidate's and the library grid's for that
   estimand requested alone; in D1's cells this makes every `att` reading "reported, not
   supported" (finding 2). The smoke run checks on 50 replicates per `att` cell that the ATE and
   arm-mean estimates and curves are identical with and without `att` in the request;
3. section 5's reading in place of R4-1 (variance identity; the coverage clause always gates);
4. rule 1's variance identity is checked for V3 only (no other variance is a candidate).

Also printed, not gating: for every reading that is not `supported`, the coverage and median
half-width of the plug-in interval, so the experimental readings of section 6 are measured.

**Expected outcome**, from tables A to C:

- Candidates 6, 7 and 8 fail (controls). Candidate 5 fails at `ltmle_re+_ltmle5` (0.923; needs
  0.931 observed). Candidate 3 fails at `mix6` ATE (SE ratio 0.918 (0.892, 0.947) against a
  lower end of 0.93, with coverage 0.951).
- **F3 passes rules 1 and 2 on D1's 57 cells at D1's R** if `iid_giant0.3` ATE stays inside the
  conservative band (about 0.95, section 5) and the 35 readings of 2(a) hold their D1 margins
  (the next thinnest: `ltmle_re+_ltmle5` coverage lower end 0.939 against 0.92; `ct_equal100`
  EY0 0.934): about 0.85 by my judgement.
- **The raised R at `re_lnorm1_J30` is where F3 can fail.** If the pretest's misses truly cover
  0.88, 200 of them fail rule 2(b) (upper end below 0.935). I put F3 at 0.001 at about even
  odds overall, candidate 2 (0.01) at about 0.7, and one of the two passing at about 0.75.
  These are judgements from 43 and 25 replicates, not measurements.
- `iid_mix30` reads about 0.92, 0.90, 0.94 for every candidate and is reported as the
  sparse-arm finding. `ctk12_equal40` reads `few_cluster_plugin` under F3 and `supported`,
  conservative (SE ratio about 1.12 on today's variance, section 5) under candidate 3.
- If no candidate passes, the table returns to review; no cell is rerun and no rule is reread.

**Cost.** D1's (168,000 fits, about 13 core-hours) plus about 20,000 point fits; the registered study
of plan.md section 8 follows on fresh seeds with F3 only, its G2 and G3 lists rewritten from D2.

## 8. Decisions for Eric

1. **Clustered ATT stays `experimental`, and D2 reads it that way** (finding 2). The alternative,
   a `supported` clustered ATT, needs its own variance work: nothing in three families brings
   `mix6` ATT above 0.84. Recommendation: confirm; file the ATT readings as a finding.
2. **L3, a provisional label rule.** Three options. (a) Adopt L3: `mix6` ATE reads
   `few_cluster_plugin`; the cost is `supported` for fits whose propensity varies by cluster
   and whose smaller arm sits in 9 to 14 effective clusters (`cvp` 12 x 15: 0.99 to 0.45), where
   the probes measure the interval conservative, not short. (b) No L3: nothing is lost, and D2
   fails at `mix6` ATE on the SE ratio (0.92) with coverage 0.951. (c) A sparse-arm rule in its
   place, which needs a new floor and so a floor study first. Recommendation: (a) as an interim
   that labels less, said to be interim in the docs, replaced by (c) when decision 3's finding
   is closed. I do not claim L3 is the right rule; it is right at `mix6` for the wrong reason.
3. **Row-sparse arms (`mix6`, `mix30`) are a separate finding, and `iid_mix30` does not gate
   D2.** The influence-curve variance is short when an arm's inverse-propensity mass sits on few
   rows: at `mix6` the ATE SE ratio is 0.93 with a cluster id and 0.94 without (same draws); at
   `mix30` a `supported` interval covers 0.90 to 0.94 today and under F3 (the no-id reading was
   not run for `mix30`). A label needs a floor on an arm's effective row count, a new number.
   Recommendation: file it (owner row), report `iid_mix30` in D2, and do not hold F1 for it. The
   alternative, gating on it, makes "none passes" certain before the run.
4. **One dominant cluster with a correlated curve is withheld**, not given a five-times-wider
   `supported` interval (rev 4.1's open decision 4, now by the uniform convention): at
   `re+_giant0.3` 73% to 81% of fits get no interval. Recommendation: adopt.
5. **Few large clusters with a correlated curve read `few_cluster_plugin`** (`re+_fewlarge`:
   always), where rev 4 kept `supported`. Recommendation: adopt; it is the floors applied to the
   effective count.
6. **The pretest level** (0.001 or 0.01) is D2's to choose by the fixed rule, not a decision;
   what is yours is whether `supported` may rest on a pretest at all, given that its misses
   (2% to 3% of fits at one D1 cell) carry no guarantee. Recommendation: yes, if D2 reads them.
7. **The conservative-side reading of section 5**, and the new finding it names (the influence
   curve variance under cluster-level treatment with an estimated propensity, 7% to 13%
   conservative at 40 clusters). It was written after D1's readings, for D2's fresh seeds.
   Recommendation: adopt; the alternative is that today's estimator vetoes every fix at those
   cells.
8. Rev 4.1's decisions 1 to 3 (dominance and few treated clusters lose `supported`; uniform 2-18
   sizes at J = 9 to 11; bands refused below 40 effective clusters) stand unchanged.

## 9. Steps

| # | step | where |
| --- | --- | --- |
| 1 | Opus review of this proposal; Eric's decisions 1 to 7 | cloud |
| 2 | `d2.py` (D1's driver plus the stored fields, four cells and one raised R), `family.py` with `Tw`, L3 and the uniform reference, `d2_select.py`; smoke; commit before the first replicate | cloud |
| 3 | D2 run and selection | runner, about 14 core-hours |
| 4 | plan rev 5 from D2's table; narrow review; then plan.md steps 4 to 9 | cloud, runner |
