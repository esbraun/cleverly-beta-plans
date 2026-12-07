# X151-F1 fix plan: clustered inference that sees how the cluster mass is spread

Rev 4.1, 2026-12-07. Finding [X151-F1](../../../../external-review/library-audit-2026-12-06/findings/X151-F1.md)
(blocker, fix table 1b). Evidence: study S1 (`rows/X151/studies/S1-cluster-mass/result.md`).
Sources: [sources-1.md](../../sources-1.md) and the extracted texts in `/tmp/claude-0/papers/`
(line numbers are those files' lines). Pilot: the oracle-curve screens in `screen/` (numpy only,
no library fits): `cand3.py` with `rank3.py` and `show3.py` (the family of section 3), `mut3.py`
(mutation witnesses), `edge.py` (the correlated fewlarge edge), `size3.py` (section 8's sizing),
`v3a.py` (arm leverage); `noise.py` and `noise2.py` (label noise); `cand4.py` with `rank4.py`
(the reference-df modes on D1's own laws, and `rank4.py --pilot` on D1 library pilots). Code at
cleverly-tmle `7fec4e78`; the commits since then (X151-F2) touch no file cited here.

## 0. Sources read

| source | what it gives this plan | where |
| --- | --- | --- |
| Hansen and Lee (2019), J. Econometrics 210(2) | Assumption 1 (max n_g/n -> 0), equivalent to eq. (4) `sum n_g^2/n^2 -> 0`, is necessary for the WLLN under unstructured within-cluster dependence; the CLT and the variance (Theorems 2 to 4) need Assumption 2 (6), `max n_g^2/n -> 0`; (11)-(12) "may be stronger than necessary when within-cluster dependence is weak" | l.177-238, l.201-208, l.367-376, l.398-406, l.448-450 |
| Carter, Schnepel and Steigerwald (2017), REStat 99(4) | the effective number of clusters "governs inference" (l.54); `G* <= G` (l.529-530); heterogeneity at equal sizes from a cluster-level covariate (l.120-123, l.536-541); `gamma_g` = eq. (5) (l.533-535); a residual-built `Omega` makes the critical value depend on the statistic, so `G*_A` sets `Omega_g` to ones and "may be conservative" (l.548-560, l.736-747); size rises "only when the feasible effective number of clusters falls below 10" (l.646-657); "well below 20": up to 30% (l.131-134) | as cited |
| MacKinnon, Nielsen and Webb (2023), J. Econometrics 232(2) | CV2, CV3, eqs. (9)-(10); CV2 unbiased when each cluster's covariance is proportional to an identity (l.308-327); CV3 is a jackknife, eq. (18) (l.338, l.649-652), "typically yields the most reliable tests" (l.348-353, l.1055-1056); at 53% of rows in one cluster CV3 over-rejects "much less severely" (l.1102-1105); few treated clusters: more clusters do not help, CV3 helps but still over-rejects (l.1085-1088, l.1143-1155); recommendation CV3 with t(G-1) (l.1546-1549); Bell-McCaffrey and Imbens-Kolesar Satterthwaite df (l.1555-1566); `G*(rho)`, rho = 1 as CSS's worst case (l.1747-1767) | as cited |
| Imbens and Kolesar (2012), NBER WP 18478 (REStat 2016); `ik-nber-w18478.txt`, read first-hand 2026-12-07 | Bell-McCaffrey's df matches two moments of the robust variance to a scaled chi-square under a working covariance (l.616-650); for clusters `K_IK` takes it from a random-effects model with `sigma_nu^2` "the average of the product of the residuals for units with S_i = S_j" (l.820-835); CGM designs at ICC 0.5 with 5 or 10 clusters, one of them half 10 and half 50 rows (l.844-852): CV2 with t(S-1) covers 0.91 to 0.93, with t(K_IK) 0.96 to 0.97 (Table 4, l.1195-1219). This plan's use at a curve ICC of 0.25 and with V3 rather than CV2 is a convention, (viii) | as cited |
| Djogbenou, MacKinnon and Nielsen (2019), CREATES RP 2019-05 | half the rows in one cluster (Figure 3, rho = 0.10): rejection rises with G; "With extreme heterogeneity, it may be impossible"; effective count "less than 30" a warning | l.2430-2440 |

## 1. Scope

**Ships.** Every clustered estimate (point TMLE, C-TMLE, effect curves, exposure ranking, LTMLE,
structural and blip fits, derived results, bands, the refit jackknife's status) reads, in place of
the raw positive-mass count `J`:

1. a cluster variance that accounts for each cluster's leverage (its share of the centring mass);
2. an effective number of clusters `K` (a float, `K <= J`); the withholding rule (`K < 3`), the
   floors and the normal/t switch read `floor(K + 0.5)`;
3. the reference `t(K - 2)` below 40, with a real-valued df, or, if section 4 selects a
   reference-df mode, `t(min(K - 2, df_IK))` where the curve is correlated within clusters ((E6));
4. if section 4 selects it, a dominance condition on `supported` (section 2, (E5)).

The variance, the definition of `K` and the condition are chosen from the declared family of
section 3 by the rule of section 4, on a development study D1, before any library code changes.
The registered study of section 8 confirms the chosen rule on fresh seeds.

**Unchanged.** Every floor and threshold keeps its value (red-cell rule); structural counts stay
raw (section 5); the replicate path keeps R `survey`'s variance and df (section 6).

**User-visible consequences, stated in the docs.** Unequal-mass fits read `t(K - 2)` more often
and `experimental` sooner; the three support losses are in "Decisions for Eric".

**Out of scope.** The wild cluster bootstrap: not a TMLE-family change, and with one big cluster
DMN's restricted wild cluster bootstraps lose the accurate size they show elsewhere (l.1274-1277,
l.1666-1667; "it may be impossible", l.2434). Multi-way clustering; new floors.

## 2. Theory: what is exact and what is convention

Write an estimate's curve as `D_i = phi_i - c_i psi_hat`, with `c_i` the row's centring mass (its
weight; the treated weight for `att`; inference.md "Unequal cluster sizes"). The cluster sum is
`S_hat_g = A_g - s_g sum_h A_h`, with `A_g` the cluster's centred total at the truth and `s_g` its
share of the centring mass. The code re-centres every curve's cluster sums as
`S_hat_g - s_g sum_h S_hat_h`, so the identities below hold on cross-fitted curves that do not sum
to exactly zero; at equal masses this is today's de-meaning (`np.var(ddof=1)`). With independent
clusters, `v_g = Var(A_g)`, `V = sum v_g` and variance shares `t_g = v_g / V`:

- **(E1) The centring bias, exact.** `E S_hat_g^2 = v_g (1 - 2 s_g) + s_g^2 V`, so
  `E sum S_hat_g^2 = V (1 - 2 sum s_g t_g + sum s_g^2)`. At equal masses this is `V (J - 1)/J`, so
  today's `J/(J-1)` factor is exact there and only there. With independent rows of equal variance
  (`t = s`) today's SE ratio is `sqrt((1 - 1/J*) J/(J-1))`, `J* = 1/sum s_g^2`: 0.95 at giant0.3,
  0.87 at giant0.5, S1's predicted column, measured inside its 99% interval at shares 0.1 to 0.7.
  This identity, not a citation, anchors the fix.
- **(E2) Per-cluster corrections, exact algebra.** For a ratio of cluster totals, with the curve
  held fixed, the delete-one-cluster estimate is exactly
  `psi_(g) - psi_hat = -S_hat_g / (M (1 - s_g))`, so CV3 (MNW eq. 18) is
  `(J-1)/J sum (S_hat_g/(1 - s_g))^2 / M^2`. This is the jackknife of the linearised ratio, not the
  library's refit jackknife. Under independent rows with `t = s` its expectation is
  `V (J-1)/J sum s_g/(1 - s_g) >= V` (conservative), and CV2, `sum S_hat_g^2/(1 - s_g)`, is
  unbiased (MNW l.323-327). Both equal today's at equal masses. For a difference of Hajek arm means
  the same algebra per arm gives the exact jackknife
  `(J-1)/J sum (S_1g/(1 - s_1g) + S_0g/(1 - s_0g))^2`, `s_ag` the cluster's share of arm `a`'s mass
  (V3a). It equals V3 under cluster-level assignment, and at equal sizes with row-level assignment
  it differs from today's through the clusters' arm shares (`v3a.py`). A TMLE curve is also centred
  along the targeting direction, whose leverage is the cluster's share of `sum H^2 Q(1-Q)`; using
  the mass shares there is a convention, and the count carries the designs where they differ.
- **(E3) What no variance can do.** Under unstructured within-cluster dependence a dominant
  cluster's own `v_g` is seen through one draw. Hansen and Lee's Assumption 1, which is
  `J* -> infinity`, is necessary (l.201-208) but not sufficient: the CLT and the variance need
  Assumption 2 (6), and clusters of size `sqrt(n)` give `J* = sqrt(n)` while breaking it. So
  `supported` can be carried only where an effective count is large, which is the role of `K`.
- **(E4) The effective count is a degrees-of-freedom quantity.** CSS's
  `G* = (sum gamma)^2 / sum gamma^2` is the Satterthwaite df of the uncentred `sum S_g^2` with
  independent normal `S_g` of variances `gamma_g`. With the centring of (E1) it becomes the
  Bell-McCaffrey / Imbens-Kolesar form `df = E^2/F`, with `E = sum a_g B_gg`,
  `F = sum_{g,h} a_g a_h B_gh^2`, `B_gh = delta_gh v_g - s_h v_g - s_g v_h + V s_g s_h` and `a_g`
  the variance's per-cluster weight. `F` has an `O(J)` closed form (`screen/cand3.py: satt`,
  equal to the `J x J` computation to 5e-15), and at equal masses and equal `gamma` the df is
  exactly `J - 1` for any rho. These moments are exact; reading them as a t df is the Satterthwaite
  approximation. K0 below is `G*(0)`, the optimistic end: it ignores within-cluster correlation,
  and safety under correlation is carried by V3's conservativeness, not by K0 (pilot: fewlarge at
  a curve ICC of 0.1 to 0.3 covers 0.933 to 0.935 at SE ratio 1.03 to 1.05, R = 16,000).
- **(E5) Dominance, exact under the working model.** From (E1), V3's expectation relative to `V`
  is `I^2 = (J-1)/J sum_g (t_g (1 - 2 s_g) + s_g^2)/(1 - s_g)^2`. Under the working model of K0
  (independent rows, `Var(D_i)` proportional to `w_i^2`, so `t_g` is the cluster's share of
  `sum w^2`) `I` is a function of the design alone; it is 1 at equal masses. One cluster of share
  `s` among singletons gives `I^2 = s/(1-s) + 1 - s`, so `I <= 1.07` exactly when `s <= 0.315`.
  The floors alone do not bound the share: `K0 >= f` gives only `s_max <= f^(-1/2)`, 0.5 at the
  cross-fitted LTMLE floor of 4. The condition is not a coverage fix for the fits it withholds at
  low floors: giant0.5 at the floor 4 over-covers (0.999 at SE ratio 1.22), its interval is
  unchanged, and only its label moves. The argument is (E3): under within-cluster correlation a
  dominant cluster's own variance is seen through one draw, which the oracle's normal law cannot
  show; and a `supported` label on an interval about 22% wider than the truth misstates it.
- **(E6) The reference df under within-cluster correlation.** The t reference needs the df of
  the variance itself, which (E4)'s moments give under any working covariance. K0 takes
  independent rows, the optimistic end. Under IK's random-effects working model (equi-correlated
  rows, ik l.820-835) a cluster's share is `gamma_g = q_g + rho (m_g^2 - q_g)`, and the same closed
  form gives `df_IK = E^2/F` (stored as `Krho_ik - 1`). At equal masses it is `J - 1` for any rho
  ((E4)), so `min(K - 2, df_IK)` is today's `t(J - 2)` there; it moves only where unequal masses
  meet a correlated curve. When a few large clusters hold most of the mass their terms dominate V3
  and `df_IK` falls toward their number: fewlarge at a curve ICC of 0.25 has K0 = 10.9 and
  `df_IK` = 3.5. This is the failure D1's pilot found (`d1/smoke.md` section 6): the SE is not
  short (ratio 1.057), the df is. IK measured the same thing: CV2 with t(S-1) covers 0.91 to 0.93
  at ICC 0.5 with 5 or 10 clusters, CV2 with t(K_IK) 0.96 to 0.97 (ik Table 4, l.1195-1219; MNW
  describe the procedure, l.1555-1566). The moments are exact under the working model; the
  feasible df plugs in the curve's `rho_hat`, so the critical value depends on the data, as CSS
  warn (l.548-555). The labels stay on the design count, and D1 reads the dependence per
  replicate. The approximation is poor at one dominant cluster: there the statistic is
  self-normalised (the giant's own term is in both the error and V3), `df_IK` falls to about 1,
  and the design df already over-covers (oracle screen: `re+` giant0.3, 0.989). `Krho_ik` has a
  structural floor near 2 there (as `rho_hat -> 1` the giant's term dominates; the pilot's `re+`
  giant0.3 draws read 2.01 to 2.56), so `df_IK` stays at or above about 1 and the cost shows as
  width (`t(1.01)`'s critical value is about 12.6), not as withholding.

  `rT` is a two-stage procedure: the F pretest decides whether `df_IK` applies. Its interval
  contains the mode-free one in every replicate (its df is a minimum), so its coverage is bounded
  below by the mode-free candidate's and above by `r`'s in every cell; the pretest's data
  dependence cannot lower coverage, only leave it uncorrected where the test does not reject.
  Its level is not 0.001 where the design is one giant plus singletons: the within-cluster mean
  square then comes from the giant alone, while the heteroskedastic curve values of the singletons
  fill the between-cluster mean square. The pilots (oracle and library) read 1% to 3% false
  rejections for the ATE at `iid` giant0.3, 2% to 6% for the arm means at giant0.1 and 4% to 9% at
  giant0.3, each one turning a calibrated interval into one with `df_IK` near 1 to 6. D1 prints
  the rejection share and the coverage split by the pretest's outcome (section 4).
- **Conventions, labelled as such in code and docs.** (i) Comparing `floor(K + 0.5)` with floors
  measured on counts at equal sizes: no source gives a finite `G*` threshold with a theorem (CSS's
  10 for `G*_A` and DMN's 30 are simulation readings). (ii) `t(K - 2)`: Nugent et al.'s `J - 2`
  carried to `K`; at equal masses the IK df is `J - 1`, so `K = df + 1 = J` and `K - 2 = J - 2`.
  (iii) Rounding: `floor(K + 0.5) >= f` is `K >= f - 0.5`, a half-cluster slack on every floor,
  measured by D1's `slack10` cell (`K` = 8.67, pilot coverage 0.958, SE ratio 1.016); Python's
  `round` is banker's, so the code uses `floor(K + 0.5)`. (iv) `rho_hat` truncated at 0, the
  per-arm minimum, and the mass-share leverage of working-model coefficients (MSM, structural,
  blip), whose exact leverage is a matrix. (v) V3a's arm leverage on a TMLE curve. (vi) The 1.07
  of (E5), the band's upper edge. (vii) Ktest's level 0.001. (viii) The reference-df modes of
  (E6): the cap at `K - 2`; `df_IK` on V3's per-cluster weights for every variance form, and at
  curve ICCs (0.25) and a variance (V3) other than those IK measured (ICC 0.5, CV2); the ANOVA
  pretest's level 0.001, whose real level at giant designs is higher ((E6)); and withholding when
  a mode's df falls below 1, which the structural floor of `Krho_ik` near 2 keeps from firing.


No new limit theorem is needed and no remainder changes (the linear-remainder check does not apply).

## 3. The candidate family (declared before any run)

**Variances**, each with `s_g` the estimate's centring-mass share:

| id | form | property |
| --- | --- | --- |
| V0 | `J/(J-1) sum S_hat^2` (today) | control and mutation only |
| V1 | `sum S_hat^2 / (1 - 2 sum s_g t_hat_g + sum s_g^2)`, `t_hat` the curve-square shares | a plug-in of (E1); under within-cluster correlation `t_hat` is not `t` |
| V2 | CV2: `sum S_hat_g^2 / (1 - s_g)` | unbiased under independent rows with `t = s` |
| V3 | CV3: `(J-1)/J sum (S_hat_g / (1 - s_g))^2` | jackknife of the linearised ratio; conservative under independence; MNW's recommendation |
| V3a | (E2)'s arm form: each arm's residual terms by `1/(1 - s_ag)`, the plug-in term by `1/(1 - s_g)` | exact for Hajek arm means; V3 under cluster-level assignment |
| V3t | V3a where Ktest's test rejects (assignment varies by cluster), else V3 | V3, so today's, at equal sizes with row-level assignment; V3a where the arm leverage matters (`mix6`, `ctk`) |

V3a moves the variance at row-level equal-size designs: V3a/V0 is 1.001 at equal100 and equal40,
and at floor10 (10 rows) a median of 1.017 with a 5-95% range of 0.988 to 1.069 per replicate.
If plain V3a were chosen, every clustered study with row-level treatment would move, the
few-cluster floor studies included; section 9's inventory would size that regeneration and it
would go to Eric as a cost. V3t avoids it and is declared ahead of V3a.

Each variance is a candidate with and without the **dominance condition** (suffix `c`):
`supported` also requires `I <= 1.07` ((E5)); a fit that fails it reads `few_cluster_plugin`.
V3a and V3t are computed only after the arm counts: when one cluster carries a whole arm
(`s_ag = 1`), the arm count is 1, the estimate is withheld (`K < 3`), and V3a is never evaluated.

**Variance-share proxies `gamma_g`** for the count (`m_g` the cluster's weight mass,
`q_g = sum w_i^2` over the cluster):

| id | `gamma_g` or rule | basis |
| --- | --- | --- |
| K0 | `q_g` | CSS eq. (5) with `Omega_g = sigma^2 I` and weights: `sum w^2`, not `sum w` (review 1 B2) |
| Krho | `q_g + rho_hat (m_g^2 - q_g)`, `rho_hat` the one-way ANOVA ICC of the curve, truncated at 0 | IK's random-effects working model (MNW l.1564-1566) |
| KA | `m_g^2` | CSS's `G*_A` (rho = 1) |
| KP | `Q_g = sum_i curve_i^2`, `sum gamma^2` debiased with the fourth-power sums and the curve's kurtosis, capped at `J` | the fit's own variance shares |
| Karm | min of K0 and K0 on each arm's mass, debiased for within-cluster Bernoulli assignment | arm masses (review 1 M1); LTMLE: the follower mass |
| Kcarry | min of K0 and the fewest clusters carrying positive mass of an arm the curve reads | the few-treated fallback, deterministic |
| Kclus | Karm without the debiasing where assignment is constant within every cluster, else K0 | arm count only where it is exact |
| Ktest | Karm where a chi-square test of equal arm shares across the clusters of two or more rows rejects at 0.001 (or fewer than two such clusters exist), else K0 | arm count only where assignment varies by cluster |

**Count forms:** CSS (`(sum gamma)^2 / sum gamma^2`) for every proxy; IK (`df_S + 1` from (E4), with
the variance's `a_g`) for K0, Krho and KA. 5 variances (V1 to V3t) x 2 conditions x 11 counts =
110 candidates, plus V0 with the raw `J`, plus the 54 reference-df candidates below: 165. `att`
concentration (propensity 0.8 in one giant, 0.1 elsewhere) is seen by Karm, KP and Ktest; every
cluster carries treated mass, so Kcarry and Kclus do not see it, and D1's `att` cell decides.

**Estimand families.** The arm-aware parts are defined per family; where a family has no arms
they fall back to K0, V3 and `I` on the estimate's centring mass. Fallbacks are conventions,
labelled in the docs.

| family | arms for Ktest, Karm, V3a | `I` uses |
| --- | --- | --- |
| binary point (ATE, arm means, `ey_obs`) | the two treatment arms | the total weight share |
| `att`, `atc` | the two treatment arms | the centring mass: treated weights for `att`, the reference arm's for `atc` |
| multi-arm (`arms3_*`) | each treatment level; Ktest's chi-square on the J x L table of level shares | the total weight share |
| continuous exposure (effect curves, shift, IPSI) | none: K0 and V3 | the total weight share |
| LTMLE | the regime's follow indicator at each node; Ktest and Karm take the smallest count over nodes; V3a falls back to V3 | subject weights |
| MSM, structural, blip | none: K0 and V3 with total-weight leverage (convention (iv)) | the total weight share |

Continuous exposures concentrated in a few clusters are therefore not seen by the count; the docs
say so.

**Pilot** (`cand3.py`, R = 4,000 per cell, 46 cells over section 4's designs at curve ICC 0 to 0.25,
with `ltmle5` and giant0.5 at the floor 4). By `rank3.py`, a cell is unsafe when at least 100
replicates read `supported` and their coverage has a 99% Clopper-Pearson upper bound below 0.935, or
their SE ratio a 99% upper bound below 0.93, or (fixed size, supported in at least 95%) a point SE
ratio outside [0.96, 1.09]. "Label" is the smallest share of replicates whose label equals today's
at floor9, floor10, equal40 and equal100.

| candidate | unsafe | supported and calibrated | label | what fails |
| --- | --- | --- | --- | --- |
| today (V0, raw `J`) | 26 | 17 | 1.000 | giant0.5 0.892; fewlarge 0.916; slack10 at ICC 0.1, SE ratio 0.948 |
| V1, K0 | 15 | 21 | 1.000 | giant0.3 at ICC 0.05, SE ratio 0.77; fewlarge at ICC 0.2: 0.909 |
| V2, K0 | 12 | 23 | 1.000 | fewlarge at ICC 0.2: 0.917; cluster-level treatment at ICC 0.25 |
| V3, K0 | 9 | 25 | 1.000 | fewlarge, cluster-level treatment at ICC 0.25: 0.905; few treated 0.85 to 0.88 |
| V3, Krho IK / KA | 6 | 15 / 14 | 1.000 | few treated; mix6 0.908 |
| V3ac, K0 | 5 | 26 | 1.000 | few treated 0.90 to 0.92 |
| V3c, Ktest | 1 | 24 | 0.999 | mix6 SE ratio 0.950 (V3a reads 1.052) |
| V3a, Ktest | 1 | 26 | 0.999 | giant0.5 at the floor 4 supported, SE ratio 1.222 |
| V3ac, KP / Karm | 0 | 25 / 22 | 0.850 / 0.882 | label noise at the floor cells |
| V3ac, Kcarry | 0 | 26 | 0.986 | a 10-row cluster with no treated row takes J = 9 below the floor |
| V3ac, Kclus | 0 | 24 | 1.000 | none flagged; mix6 reads `K` = 100 at 0.929 |
| V3ac, Ktest | 0 | 25 | 0.999 | none |
| V3tc, Ktest | 0 | 25 | 0.999 | none |

The variance carries the safety under correlation, V3a the mixed-treatment design, an arm count
the few-treated designs, and the condition the dominant cluster at low floors. Under V3ac/Ktest
(V3tc/Ktest reads the same outside row-level designs):
floor9 covers 0.954 (SE ratio 0.995), floor10 0.953 (1.011), slack10 0.958 (1.016) and 0.947 at
ICC 0.1 (0.988), mix6 reads `K` 10.8 at 0.957 (1.052), `ltmle5` at the floor 4 0.974 (1.013) and
0.973 at ICC 0.2 (1.002); giant0.5 is withheld at every floor; giant0.3 reads 1.057 and fewlarge
1.038 (conservative); lognormal sigma 1 at J = 30 is supported in 94% of draws, sigma 1.5 at J = 50
in 77%, uniform 2-18 at J = 10 in 31% (coverage 0.962 there). The thinnest margin is fewlarge at a
curve ICC of 0.1 to 0.3 (0.933 to 0.935, `edge.py`, a normal curve with an exchangeable cluster
effect); under D1's implemented `re+` law (a correlated treatment slope) the oracle reads 0.917
and the library 0.914, which the reference-df modes address (below). Noise bounds on the other
arm-aware options: KP rounds below `J` in 10% to 21% of draws at 10 rows per cluster and J = 9 to
20 (`noise2.py`), an un-debiased arm count in 32% to 100% at 4 to 20 rows (`noise.py`). V3tc with
Ktest differs from V3ac only at row-level designs, where it is today's variance: floor9 0.952
(0.983), floor10 0.950 (1.000), elsewhere as above. D1 decides on library fits.

**Reference df ((E6)).** The count sets the label and its floor; today it also sets the df,
`K - 2`. A reference-df mode, written after the count (`Ktest_css@rT`), keeps the label on the
design count and reads the t reference on `min(K - 2, df_IK)`, with `df_IK = Krho_ik - 1` from
(E4) on V3's per-cluster weights and the curve's truncated `rho_hat`:

| mode | reference df | label count |
| --- | --- | --- |
| `r` | `min(K - 2, df_IK)` on every fit | `K` |
| `rT` | `min(K - 2, df_IK)` where the one-way ANOVA F test of the curve's cluster means rejects `rho = 0` at 0.001, else `K - 2` | `K` |
| `rL` | as `rT` | `min(K, Krho_ik)` where the test rejects, else `K` |

At equal masses `df_IK = J - 1` for any `rho_hat` ((E4)), so every mode reads today's `t(J - 2)`
there and rule 1 holds by construction. Where a mode applies, the normal reference at
`floor(K + 0.5) >= 40` also needs `floor(Krho_ik + 0.5) >= 40`, and a df below 1 withholds
(convention (viii); it never fires, (E6)). The modes are crossed with the three variances that the
pilot above finds safe (V3tc, V3ac, V3c) and the six design-only counts (K0 by CSS and IK, Karm,
Kcarry, Kclus and Ktest by CSS): 3 x 3 x 6 = 54. The choices, on theory:

- **The IK form, not CSS's `G*(rho_hat)`.** A t reference needs the df of the variance estimator
  itself, which the IK form gives (two moments matched to a scaled chi-square, ik l.616-650, with
  V3's leverage in `a_g`); CSS's count omits the leverage (`Krho_css` 4.2 against `Krho_ik` 4.5 at
  fewlarge `re+`, `d1/smoke.md` section 6). IK's Table 4 measures the IK form (l.1195-1219).
  Bell-McCaffrey's own df, the working model with `rho = 0`, is `K0_ik - 1`, already a count in
  the family; it does not see the correlation (library pilot 0.919).
- **No bias-corrected or shrunk `rho_hat`.** The ANOVA estimator's small-J bias runs either way by
  design (`d1/smoke.md` section 1: high at giant0.3, low at lognormal J = 30), and no source read
  for this plan gives a correction at unequal sizes. Shrinking toward 0 raises `df_IK`, the wrong
  direction at the failing cell.
- **The pretest of `rT`.** Under independence `rho_hat` is noise, but where a few clusters hold the
  mass that noise still moves `df_IK` (`iid` giant0.3: `Krho_ik` 3.4 against K0 10.6), so `r`
  widens intervals that are already calibrated. The F test is exact for homoskedastic normal rows;
  the curve is heteroskedastic, so its rejection rate under independence runs from 0.1% to 7% on
  the `iid` cells (highest for the arm means at the giant designs). Its data dependence is CSS's
  (l.548-555), and D1 reads it per replicate.
- **`rL`** is the label reading of the same moments (the correlated design has fewer effective
  clusters); it is declared so that D1 measures what it costs in specificity.

**Pilot of the modes** (`cand4.py`, R = 6,000 per cell on D1's own laws through `d1.point_draw`,
the influence curve at the true marginal nuisances; `rank4.py`). V3tc with Ktest under each mode:
coverage over all replicates (a withheld replicate counts as not covering) and, in brackets, the
median supported half-width over the cell's Monte Carlo SD. Every design-only count reads the same
here.

| cell (estimand) | curve ICC | K0 / `Krho_ik` | pretest rejects | no mode | `rT` | `r` | `rL` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `re+` fewlarge (ATE) | 0.26 | 10.9 / 4.5 | 1.000 | 0.917 (2.33) | 0.963 (3.03) | 0.963 (3.03) | 0.986, never supported |
| `re+` giant0.3 (ATE) | 0.22 | 10.6 / 2.0 | 0.606 | 0.989 (1.96) | 0.989 (9.81) | 0.998 (9.97) | 0.383, supported 0.39 |
| `re` tenlarge (EY1) | 0.04 | 36.4 / 16.2 | 0.835 | 0.948 (2.01) | 0.956 (2.10) | 0.957 (2.11) | 0.956, label 0.991 |
| `re` lognormal J = 30 (EY1) | 0.04 | 14.4 / 6.5 | 0.956 | 0.944, supported 0.49 | 0.957 | 0.958 | 0.831, supported 0.02 |
| `re` giant0.3 (ATE) | 0.01 | 10.6 / 3.2 | 0.011 | 0.971 (2.18) | 0.971 (2.19) | 0.987 (4.24) | 0.960, label 0.989 |
| `iid` giant0.3 (ATE) | 0.01 | 10.6 / 3.4 | 0.011 | 0.969 (2.13) | 0.969 (2.14) | 0.987 (4.07) | 0.958, label 0.988 |
| `iid` giant0.1 (EY0) | 0.03 | 84.9 / 6.2 | 0.062 | 0.950 (1.94) | 0.953 (1.95) | 0.975 (2.57) | 0.891, label 0.938 |
| `iid` fewlarge (ATE) | 0.00 | 10.9 / 9.9 | 0.001 | 0.965 (2.25) | 0.965 (2.26) | 0.970 (2.37) | 0.965 |
| `iid` lognormal sigma 1.5, J = 50 (ATE) | 0.00 | 12.2 / 9.2 | 0.003 | 0.958, supported 0.76 | 0.958 | 0.964 | 0.958 |
| floor9, floor10, equal100 `iid`, equal100 `re`, `cvp` (all estimands) | 0 to 0.04 | `J` / `J` | up to 0.92 | 0.948 to 0.968 | equal | equal | equal |

At the equal-size cells every mode's label and interval equal the mode-free candidate's (label
agreement with today's 0.999 to 1.000). The random-size rows give coverage over the supported
replicates. A library pilot on disjoint seeds (`d1.py run --smoke --seed-prefix pilot2:`, 2,000
replicates on 13 cells, read by `rank4.py --pilot` with the pretest recomputed from the stored
`rho_hat`) agrees: fewlarge `re+` covers 0.913 without a mode and 0.963 under `rT` (half-width
2.91 Monte Carlo SDs against 2.24), `re+` giant0.3 0.992 at a half-width of 10.2, the `iid` cells
within 0.01 of the oracle, and the equal-size cells read the same under every mode. The `rL`
column, like every column, counts a withheld replicate as not covering: at `re+` giant0.3 `rL`
withholds the 61% of draws whose `Krho_ik` rounds to 2, so its 0.383 is the supported 39%
(covering 0.973) plus the withheld draws; at fewlarge `re+` it labels every draw
`few_cluster_plugin` (`Krho_ik` 4.5 below the floor 9), and 0.986 is that plug-in interval's
coverage.

`rT` is the leading mode: it lifts fewlarge `re+` from 0.917 to 0.963 at the same label, changes
nothing at equal masses, and costs at most about 0.5% of width where the pretest rejects by chance.
Its price is the single dominant correlated cluster: at `re+` giant0.3 the interval is five times
wider (half-width 9.8 Monte Carlo SDs against 2.0) where the design df already over-covers ((E6));
no rule fails there, and section 12 keeps it open. `r` pays up to twice the width at unequal `iid`
designs (giant0.3: 4.07 against 2.13). `rL` moves labels that are calibrated today (lognormal J = 30
EY1 from 0.49 to 0.02 supported, `iid` giant0.1 EY0 to 0.938 agreement) and withholds the estimate
at `re+` giant0.3 (`Krho_ik` 2.0 < 3).

**A reported variant, not a candidate.** (E5) withholds `supported` from giant0.5 because a
`supported` label on an interval about 22% too wide misstates it; `rT` keeps `supported` at
`re+` giant0.3 on an interval five times wider than the design df's, and G1 cannot see that (the
SE ratio, which the df does not touch, reads 1.007, and over-coverage alone is no defect). So D1
also reports, beside the leader V3tc/Ktest_css@rT and beside the winner when its mode is `rT`, a
variant with the same interval labelled `few_cluster_plugin` where the pretest rejects and the
applied `Krho_ik` rounds below 3 (`floor(Krho_ik + 0.5) < 3`, the existing withholding count
applied as a label; `family.variant_label`). It competes in no rule; it is a readout of the
stored components, declared now, so that Eric's decision 4 is taken on D1 data. On the pilots:

| cell (estimand), source | `rT` supported | `rT` coverage | `rT` half-width | variant supported | variant coverage (supported) | variant half-width | relabelled: coverage, half-width |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `re+` giant0.3 (ATE), oracle | 1.00 | 0.989 | 9.81 | 0.39 | 0.973 | 0.80 | 0.61: 1.000, 14.4 |
| `re+` giant0.3 (ATE), library | 1.00 | 0.992 | 10.22 | 0.26 | 0.969 | 0.79 | 0.74: 1.000, 13.1 |
| `re` giant0.3 (ATE), oracle | 1.00 | 0.971 | 2.19 | 0.99 | 0.971 | 2.18 | 0.011: 1.000, 10.9 |
| `iid` giant0.3 (ATE), oracle / library | 1.00 | 0.969 / 0.977 | 2.14 / 2.20 | 0.99 / 0.97 | 0.969 / 0.976 | 2.13 / 2.18 | 0.011 / 0.033: 1.000, 10.9 / 11.8 |
| `iid` giant0.1 (EY0), oracle / library | 1.00 | 0.953 / 0.946 | 1.95 / 1.92 | 0.94 / 0.95 | 0.950 / 0.943 | 1.94 / 1.91 | 0.062 / 0.049: 1.000, 7.6 |
| fewlarge `re+`, `re`, `iid` (ATE) | 1.00 | as section 3's table | | 1.00 | the same | the same | none (`Krho_ik` 4.5 to 9.9) |

The variant moves the label only where one cluster dominates: there it reads `few_cluster_plugin`
on most correlated draws, whose `rT` interval covers 1.000 at a half-width of 13 to 14 Monte
Carlo SDs (the design df's interval covers the same draws 0.995 to 1.000 at 2.5 to 2.7), and its
supported draws are those whose pretest does not reject, at the design df's width. At the `iid`
giant designs it relabels the pretest's false rejections (1% to 6% of draws), which `rT` widens
four- to fivefold.

## 4. Selection: development study D1

D1 runs on main with no library change. The study script fits the library estimator, takes each
estimate's influence curve and computes every candidate per replicate, storing the estimate,
variance, `K`, `I`, label and interval per candidate, not the curves. Default cross-fitted TMLE
(the `tmle_stacked` family) with the S1 covariate law and its correctly specified logistic
learners (S1 design, "Learners"), binary outcome, n = 2,000 unless noted. Each estimand reads its
own floor: the ATE 9, `ey_obs` 9, arm means and ATT 15 (`POINT_ESTIMAND_FLOORS`).

**Laws.** `iid` and `re` (S1; the ATE curve's ICC is about 0 and EY1's about 0.04); `re+`, `re`
with an outcome random intercept `b0` of SD 1.8 and a cluster treatment slope
`b1 = -2 b0 + N(0, 3^2)` (`cells.RE_PLUS`, set in the smoke run: ATE curve ICC 0.26 on equal100
and 0.25 at fewlarge, EY1's 0.22 and 0.21, `d1/smoke.md` section 1); `ct`, treatment per
cluster with a cluster-level confounder `V_g` in W and the outcome random intercept (ATE curve
ICC about 0.1); `ct+`, `ct` with the `re+` intercept (ICC 0.2 to 0.3); `ctk`, exactly `k` treated
clusters by complete cluster randomisation; `cv`, row-level treatment with a cluster-level
confounder (CSS l.120-123); `mix6`, propensity 0.9 in 6 of 100 clusters and 0.02 elsewhere; `cvp`,
row-level treatment whose propensity has a cluster logit offset of SD 1, where Ktest rejects and
Karm's noise reaches the label (its label share against today's is reported; it is not a rule 1
cell, since today's label there may itself be optimistic); weighted variants: one cluster weighted
10 among 100 equal ones, and weights `1/N_j` (the cluster-average mean, inference.md l.494).

**Designs.** S1's fixed vectors (giant 0.1 to 0.9, fewlarge, tenlarge, equal100, equal201);
`slack10` (one cluster of 250 rows and nine of 100); random per replicate and renormalised to n:
geometric at J = 20 and 50, lognormal sigma 1 at J = 20, 30 and 50, sigma 1.5 at J = 50,
Poisson(20) at J = 100, uniform 2 to 18 rows at J = 10 (`few-cluster-point-estimands`' size
law); the floor cells, 10 rows at J = 9 and 10; few treated, J = 40 x 50 rows with k = 4, 6, 20
and J = 100 x 20 with k = 6; `att` concentration, giant0.3 with propensity 0.8 in the giant and 0.1
elsewhere. LTMLE cross-fitted on two nodes (the `few-cluster-floor-cross-fitted-ltmle` law, floor
4) at giant0.5, lognormal J = 30 and `ltmle5`. JK1 replicate weights with PSU = cluster at giant0.5
(one PSU of 1,000 and 40 of 25) and lognormal J = 60.

**Cells (57).** `iid` on the 12 fixed point designs, the 8 random ones and `mix6` (21); `re` on
giant0.3, giant0.5, fewlarge, tenlarge, equal100, lognormal J = 30, geometric J = 50 (7); `re+` on
fewlarge and giant0.3 (2); `ct` on equal100, equal40, fewlarge, lognormal J = 30, geometric J = 50
(5); `ct+` on fewlarge, giant0.3, lognormal J = 30 (3); `cv` on equal100 and fewlarge, and `cvp`
on 12 clusters of 15 rows (3); `ctk`
(4); weighted `iid` (2) and `re` (1); `att` concentration (1); LTMLE `iid` and `re` at giant0.5 and
lognormal J = 30, `ltmle5` `iid` and `re+` (6); JK1 `iid` (2). Estimands per fit: ATE, EY1, EY0,
and ATT on the `ct`, `ctk`, `mix6` and `att` cells, each read as its own cell.

**R.** 4,000 on the 22 calibration cells, the fixed-size cells a leading candidate supports by
design (`iid`: giant0.1, giant0.3, fewlarge, tenlarge, equal100, equal201, floor9, floor10,
slack10, mix6; `re`: giant0.3, fewlarge, tenlarge, equal100; `re+` giant0.3; `ct`: equal100,
equal40; `cv`: equal100, fewlarge; `ctk` k = 20; `ltmle5` `iid` and `re+`); 12,000 on fewlarge
`re+`, the cell that decides the family (below); 2,000 elsewhere. Seeds:
`SeedSequence([crc32(cell), rep])`.

**Labels are read per replicate.** Random sizes, treatment and (Krho, KP) the curve move `K` and so
the label. Coverage and the SE ratio of `supported` are computed over the replicates labelled
`supported`, so any dependence between label and statistic (CSS l.548-555) is inside the
measurement. The supported share is reported per cell.

**The rule, applied by code (`d1_select.py`).** `d1_select.py`, the cell list and the candidate
list are committed to the plans repo before the first D1 replicate, and the D1 result records that
commit.

1. **Equal-mass specificity (hard).** In every equal-size cell with row-level treatment (equal100
   `iid`, `re` and `cv`; equal201; the floor cells) the label equals today's in at least 99% of
   replicates, the threshold of G0 and G3. V0 to V3 equal today's variance to 1e-12 in every
   replicate, and V3t in every replicate where Ktest's test does not reject (V3a does under
   cluster-level assignment; at row-level assignment it differs through the arm shares, and
   rule 2 reads it).
2. **Calibration and safety (hard), the registered tests.** (a) Every cell run at R = 4,000 or more
   that the candidate supports in at least 95% of replicates passes G1 (section 8): either reading,
   the anti-conservative side on the full band (lower end at least 0.93), and the coverage floor. A
   (cell, estimand) is skipped for a candidate when that candidate's label equals today's and its
   half-width equals today's to 1e-12 relative (both withheld counts as equal) in every replicate:
   its G1 reading is then today's reading, which cannot tell the candidates apart. The skipped
   cells' G1 readings are still computed and reported in the D1 table, and a red one gets an owner
   row; the floor cells' small-n SE inflation is finding X151-F3 (below). The skip is per candidate
   and mechanical, declared before the run, and never covers a cell where the candidate's interval
   differs from today's. (b) Every other cell with at least 100 supported replicates, including
   fixed-size cells run at R = 2,000 (where G1 would fail a calibrated cell about 10% of the time
   and so favour the pilot's leader), has a coverage upper bound (exact 99% Clopper-Pearson) of at
   least 0.935 and an SE-ratio interval (section 8's `z` reading for random sizes) reaching 0.93. At
   R = 2,000, (b) flags a true coverage of 0.91 with probability 0.95, 0.92 with 0.51 and 0.935 with
   0.005.
3. **Specificity score (maximise).** The number of estimand cells the candidate supports in at
   least 95% of replicates that pass G1 (at R = 4,000) or rule 2(b) with a point SE ratio in
   [0.96, 1.09] (at R = 2,000). Differences of 2 or fewer are ties: at these R a calibrated
   cell's reading is noisy at that scale. A cell skipped under rule 2(a) adds nothing to the
   score (it would add the same to every candidate that skips it).
4. **Ties.** The smaller median supported interval width, in units of each cell's Monte Carlo SD,
   where widths within 2% of the narrowest tied candidate's count as tied (so the declared order
   below decides among them, rather than the least conservative candidate winning by default);
   then the reference-df mode, `rT` before `r` before `rL` before none ((E6) gives the df under
   correlation; `rT` pays it only where the curve shows correlation, `rL` also moves labels);
   then design-only counts (K0, KA, Kcarry, Kclus, Ktest, Karm) before `rho_hat` before plug-in
   (CSS l.548-555); the IK form before CSS; V3t before V3a before V3 before V2 before V1 (MNW
   l.1546-1549);
   without the condition before with it.

**The deciding cell.** fewlarge `re+` decides the family. At R = 12,000 its coverage floor needs
an observed 0.9264, and D1's disjoint-seed library pilot puts every candidate without a
reference-df mode that supports the cell at 0.914 to 0.919 (`d1/smoke.md` section 6), where the
floor passes with probability 0.001 or less. With `rT` the oracle reads 0.963 and a second
library pilot 0.963 (99% interval 0.950 to 0.973; section 3), where it passes with probability
1.000; the SE ratio, which the df does not touch, is 1.04 to 1.06 on the two library pilots,
inside the band.

**Expected outcome.** The candidates without a mode fail rule 2(a) at fewlarge `re+`. `r` and `rT`
keep the labels, so each one's rule 1 agreement and score equal those of the same variance and
count without the mode; `rL`'s labels move (section 3) and its score falls. V3tc/Ktest_css@rT, the
pilot's leader with the mode, is expected to win, with `r` and the other design-only counts behind
it on width or the declared order. Coverage can only rise under `r` and `rT` (the same interval
with a smaller df), so no rule 2 reading that passes without the mode fails with it.

**The remaining "none passes" risk, on the library's own SE ratios.** G1 reads the SE ratio, and
the library pilot puts the leader's (V3's designed conservativeness plus the library's) at 1.074
for the `iid` giant0.3 ATE and 1.070 for the `iid` fewlarge ATE, both R = 4,000 rule 2(a) cells;
the other 13 piloted readings run 0.99 to 1.035. At R = 4,000 the conservative reading fails
(lower end above 1.07) with probability about 0.02 at a true 1.075 and 0.18 at 1.09. At the
pilot's point ratios the 15 piloted readings fail together with probability 0.02 (0.013 from
giant0.3, 0.005 from fewlarge). The pilot's own sampling error in each ratio (SD about 0.017 at
R = 2,000) allows either end: carried through, the probability that at least one of them reads
red is about 0.28 (0.10 from giant0.3, 0.07 from fewlarge, 0.06 from `re` tenlarge on the
anti-conservative side). The other R = 4,000 cells (`mix6`, `ct`, `ctk` k = 20, `ltmle5`, `re`
giant0.3) are not piloted on library fits. A red there is read as designed, not as a surprise: the
D1 table goes to plan review as below, and no bound moves. The floor cells, whose library SE ratio
is 1.115 at floor9 and 1.101 at floor10 (the oracle reads 0.99), are skipped under rule 2(a) for
every candidate whose interval equals today's there; that inflation belongs to today's estimator
at about 100 rows (finding
[X151-F3](../../../../external-review/library-audit-2026-12-06/findings/X151-F3.md): ratio 1.09
to 1.18 at about 100 rows, 0.99 to 1.03 at 10 clusters of 200, conservative;
`few-cluster-floor-stacked` carries the same signature), not to this fix.

**Reported with the table (declared now).** For the leader and for an `rT` winner, per (cell,
estimand): the pretest's rejection share and the coverage of `rT` and of its mode-free counterpart
split by the pretest's outcome ((E6)); and section 3's variant beside `rT` wherever it relabels a
replicate. Every 2a coverage in the table counts a withheld replicate as not covering (so `rL`'s
coverage includes its withheld draws); 2b coverage is over the supported replicates.

If no candidate passes rules 1 and 2, nothing is implemented, the D1 table goes back to plan
review with section 12's fallback, and no cell is rerun to change the outcome. The chosen
candidate, its D1 table and section 8's derived R go into plan rev 5, which a narrow repeat review
reads before implementation.

**Cost.** 148,000 point fits at S1's rate (0.22 core-seconds each, 9.0 core-hours) and 20,000
LTMLE and JK1 fits at an assumed three times that (3.7): about 13 core-hours, on a runner. The
three times is unmeasured; the smoke run measures the LTMLE and JK1 throughput (studies.md,
"Measure throughput") and the brief restates the cost.

## 5. Code

**New in `inference/cluster.py`.** `effective_clusters(cluster, *, weights, rows, strata, centring,
curve, arms) -> EffectiveClusters(count: int, effective: float, largest_share: float,
inflation: float)`: the chosen `K` and (E5)'s `I` over the positive-mass clusters of the rows an
estimate reads, the minimum over baseline strata as `fewest_clusters` takes it, computed once per
fit and rows mask in `ClusterReference` (`influence.py:660-731`), in `O(n + J)` with one
`bincount` pass. Target: under 50 ms at n = 1e6, J = 1e5, recorded in the PR as a benchmark.
`influence_variance(ic, cluster, centring=None, arms=None)` (`cluster.py:136-166`) and
`influence_covariance` (`:361`) apply the chosen variance after the re-centring of section 2;
`centring` is the per-row centring mass: the weights; the treated weights for `att` and the
reference arm's for `atc`, as `tmle.py:930-948` builds them; subject weights for LTMLE; the total
weight for MSM, structural and blip coefficients. `cluster_inference_status(effective, *, minimum)`
(`:676-750`), `cluster_reference_df(effective) -> float | None` (`:875-930`) and
`unmeasured_estimand_status` (`:752-820`) read `floor(K + 0.5)` and, if chosen, `I`. If a
reference-df mode is chosen, `EffectiveClusters` also carries `df_ik` ((E6), the same `O(J)`
closed form on `q_g + rho_hat (m_g^2 - q_g)` with the curve's ANOVA ICC) and the pretest's
p-value, and `cluster_reference_df` returns `min(K - 2, df_ik)` when the mode applies; the label
reads `K` alone (or `min(K, df_ik + 1)` under `rL`).

**Gate sites, switched to `K`:**

| sites | today | after |
| --- | --- | --- |
| `estimators/tmle.py:1429`, `:7766`; `longitudinal/estimator.py:5079`, `:5216`, `:5227`, `:5938`; `longitudinal/structural.py:1920`; `effect_curves.py:1896` | status from the raw count | from `K` (and `I`) |
| `influence.py:725-731`, `effect_curves.py:1899`, `longitudinal/estimator.py:5141`, `replicate.py:1197` (cluster branch) | `t(J - 2)` | `t(K - 2)`, float df |
| `estimators/tmle.py:9319-9328`, `longitudinal/estimator.py:5393-5400`, `influence.py:1351` | `floor_count: int` | renamed `effective_clusters: float` |
| `inference/results.py:250-266` | derived estimates compare `floor_count` with 40 | `floor(K + 0.5)` |
| `_support.py:577-585`, `:715-721` | `_dependence` tier from the raw count | from `floor(K + 0.5)` |
| `exposure_ranking.py:1016-1029` | `max_t` refusal reads `candidate_data.n_clusters` (not even positive-mass) | `K` of the candidate data; the text names both counts |
| `effect_curves.py:1270`, `:1383`, `:2046`; `estimators/base.py:2153` | few/clustered switch from `fewest_clusters` | `K`; `J` kept for display |
| `sensitivity/balance.py:996`, `balance_time.py:1452`, `validation/_weight_calibration.py:1059`, `validation/_weight_longitudinal.py:434` | `IW_MIN_CLUSTERS` (40) on `np.unique(cluster).size` | `floor(K + 0.5)`: a cluster-robust statistic on the normal reference, the same defect |
| `ctmle.py:6016`; `longitudinal/estimator.py:3458`, `:5459`; `structural.py:898`, `:2456`; `validation/nuisance.py:1824`, `:1873`; `influence.py:2839-3108`; `results.py:665` | `influence_variance(ic, cluster)` | pass `centring` (and `arms`) |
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
t({df:.1f})"; with an arm count, "the treated rows sit in {K_arm:.1f} effective clusters"; under
the condition, "one cluster holds {share:.0%} of the mass, more than a floor study measured".
Rewritten to name `K`: `T_REFERENCE_BAND_REFUSAL` (`multiplier.py:218`), `FEW_CLUSTER_REFUSAL`,
`effect_curves.py:215` (`{reference_df + 2} clusters`) and `:1153`, the t-reference note, and
`sensitivity/_summaries.py:1162` (df as `:.1f`). A df in [1, 2) gives a heavy-tailed t; such fits
are experimental, and the text says so.

**Summaries** (`_point_summary.py:380-386`, `:1039-1045`, `:1096`, `:1118`;
`longitudinal/_summary.py:650`, `:1179`; `_structural_summary.py:279`; `_blip_summary.py:217`) print
"J clusters, effective K" whenever the masses differ, `K` and the df as `:.1f`, and one note
sentence when `K` or the condition moved the label or the reference.

## 6. Replicate path and fold-evaluated df

**Replicate weights: keep the structural df, add a concentration status.** The replicate variance
and `replicate_df` stay R `survey`'s (`replicate.py:1-45`, `estimate_df`), so every replicate
comparator keeps parity and no replicate study's variance moves. A new status
`concentrated_psu_plugin` (experimental, interval on the design df) applies when the PSU masses
differ and `floor(K + 0.5)` over the PSU groups holding the estimate's non-zero curve rows is below
the default floor of the fit's kind (`DEFAULT_POINT_INTERVAL_CLUSTERS` 10,
`DEFAULT_LONGITUDINAL_INTERVAL_CLUSTERS` 20; `_inference_status.py:141`, `:165`). A replicate fit
belongs to no floor family (`replicate.py:782` sets `floor_family=None`, since the replicate
interval never reads the cluster floors), and a fit without a family takes the default floor of its
kind (`_inference_status.py:693`), so the fit-family floors 4, 6, 8 and 9 do not apply. The status
only labels; no replicate study measured a floor. Equal-mass designs never take it, whatever their
PSU count. It joins `_own_status` (`replicate.py:724-727`) and the support rules. X151-F2 (JK1
columns declared BRR) is a separate fix.

**Fold-evaluated estimates.** `fold_evaluated_reference_df` keeps its structural `J - V` and takes
`min(J - V, K - 2)` when `floor(K + 0.5) < 40`. The status withholds below `K = 3`, so a shown df is
at least 1 and the function cannot raise on a fit that shows an interval: `3 <= K <= V` (for
example `K` = 4, V = 5) gives `t(K - 2)` or withholds, tested. At equal masses it is `J - V` as
today. Only the learned-rule exemption reaches it: `cv_evaluation=True` is refused at unequal
denominator mass (`tmle.py:880-1000`).

## 7. Tests (cleverly-tmle, fast suite)

Each witness has a term that is nonzero at unequal masses (CLAUDE.md "Scientific changes"):

- (E1) as an exact trace: at sizes 1 to 6, weighted and not, `tr(Q Sigma)` for a diagonal `Sigma`
  equals `V (1 - 2 sum s t + sum s^2)`; today's factor misses it. (E5)'s `I^2` equals the same
  trace for V3 under `t` = the `sum w^2` shares.
- V3 equals the brute-force delete-one-cluster jackknife of `sum w D / sum c` (eq. 18) to 1e-12 at
  sizes 1 to 6, weighted, with `att` centring; V3a equals the brute-force jackknife of a difference
  of weighted Hajek arm means; V1 and V2 by formula; V0 to V3, and V3t where the test does not
  reject, equal today's at equal masses with unequal weights inside clusters, also on a curve that
  does not sum to zero (the re-centring). A design where one cluster carries a whole arm withholds
  without evaluating V3a (no division by zero); each estimand family of section 3 takes its
  declared arms or fallback.
- The Satterthwaite closed form equals the `J x J` matrix computation on random small designs.
- `K == J` at equal masses (K0, Krho, KA); S1's designs by hand (giant0.5 4.0, fewlarge 10.9,
  tenlarge 36.4); the B2 design (100 clusters of 100, one weighted 10) at 3.9 for K0; the strata
  minimum; zero-mass clusters; a float df through `scipy.stats.t`; `floor(K + 0.5)` at `K` = 8.5 (9)
  and 9.5 (10); Ktest's chi-square on a hand case, and its fallback below two multi-row clusters.
- Mutation witnesses, each failing under its mutation: raw `J` for `K` (4 treated clusters of 40
  read 40, `supported`); `sum w` for `sum w^2` (the B2 design reads 59.7, `supported`, at the
  normal reference); total for arm mass (the same `ctk` design reads 40 through K0); V0 for the
  chosen variance (its identity fails); without the condition, giant0.5 reads `supported` at the
  floor 4.
- Reference df (if a mode is chosen): `df_ik` equals the `J x J` Satterthwaite computation on
  the random-effects covariance; at equal masses `min(K - 2, df_ik)` is `J - 2` for any `rho_hat`
  (the interval equals today's to 1e-12); the pretest's F statistic on a hand case; a mode's df
  below 1 withholds; fewlarge with a cluster random intercept reads `df_ik` near 3.5.
- Labels: `3 <= K < floor` reads `few_cluster_plugin`, `K < 3` withholds, `I > 1.07` reads
  `few_cluster_plugin`, a near-equal design keeps today's label, fold-evaluated `3 <= K <= V` does
  not raise, `concentrated_psu_plugin` fires on a JK1 design with a dominant PSU and not at equal
  PSU mass.

## 8. Registered study `cluster-mass-concentration`

Declared in `tests/studies/` after rev 5, with D1's laws, designs and cells on fresh seed streams
(`SeedSequence([crc32("cmc:" + cell), rep])`), the chosen rule only, and its own Opus design
review. Mutation controls are alternative readings of the same fits. The cell lists below are those
the pilot gives the leading candidate; the declaration fixes them from D1.

- **G0 controls.** In the equal-size cells with row-level treatment the label equals the pre-fix
  label in at least 99% of replicates and every reading passes G1; V0 to V3 equal the pre-fix
  variance to 1e-12 in every replicate (V3t where Ktest's test does not reject; V3a under
  cluster-level assignment). Read by code. Declared now, as in D1's rule 2(a): a G0 or G1 reading
  whose label equals the pre-fix label and whose half-width equals the pre-fix one to 1e-12
  relative in every replicate is today's reading. It is reported with its G1 verdict, a red one
  with an owner row under X151-F3, and it is not a gate of this study, which tests the change and
  not today's estimator at about 100 rows.
- **G1 calibration.** A calibration reading is an estimand of a fixed-size cell supported by design,
  read over all replicates, or of a random-size cell supported in at least half its replicates, read
  over its supported replicates. Its SE ratio is `sqrt(mean se^2) / sd(estimate)` at a fixed size.
  At random sizes it is `1/sd(z)`, with `z_r` the normal quantile of the replicate's studentised
  error under its own reference `t(df_r)`, because pooling `se` over designs biases the ratio below
  1. A reading passes when it is
  - calibrated: the 99% bootstrap interval of the SE ratio lies in [0.93, 1.07] and the exact 99%
    coverage interval's lower end is at least 0.92; or
  - conservative (studies.md "Red cells", declared for every calibration reading alike, because V3
    is conservative under independence by (E2)): the SE-ratio interval lies wholly above 1 with its
    lower end at most 1.07, and the coverage lower end is at least 0.92. It publishes as
    "conservative, by up to about 10%" with a Red-cell owner row; or
  - a finite-sample red as studies.md defines it (reported with an owner row; no defect).

  Anything else is red. The anti-conservative side keeps the full band (lower end at least 0.93).

  fewlarge `re+` is read by the same test. Without a reference-df mode it fails: the SE is not
  short (ratio 1.06), the df is (K0 = 10.9 gives `t(8.9)`, while the correlated design carries
  `df_IK` of about 3.5, (E6)), and the library pilot covers 0.914. Under `rT` the reference is
  `t(min(8.9, df_IK))`, the oracle covers 0.963 and the library pilot 0.963 (99% interval 0.950
  to 0.973), and the cell is an ordinary calibrated or conservative reading. It publishes as one,
  with a line that the interval is wide because few large clusters carry a correlated curve. A red
  reading there goes to diagnosis, never to a rerun.
- **G2 concentration, per floor family.** At the point floors (8 and 9; arm means and ATT 15),
  giant0.5, giant0.7, giant0.9, `att` concentration, `ctk` with k = 4 and 6, `ct+` on fewlarge and
  giant0.3, and the weighted-10 design are not `supported` in at least 99% of replicates. At the
  LTMLE floors (4 cross-fitted, 6 in-sample), giant0.5 is not `supported` in at least 99%: the
  condition withholds it ((E5): `I` = 1.22), not a floor, and no floor value moves. `ltmle5`
  (`K` 4.5, `I` 1.016) is `supported` at the floor 4 and is a calibration cell. A candidate without
  the condition reads giant0.5 at the floor 4 at SE ratio 1.22, wholly above the band, so it fails
  rule 2 of D1. The JK1 giant reads `concentrated_psu_plugin` in at least 99%.
- **G3 specificity.** giant0.1, giant0.3, fewlarge, tenlarge, `slack10`, `mix6`, `ctk` k = 20, the
  floor cells and `ltmle5` read `supported` (ATE) in at least 99%; Poisson J = 100 and geometric
  J = 50 in at least D1's share minus 0.05.
- **G4 mutation controls, each must fire.** Each mutation swaps one component and keeps the rest.
  It fires when, on its witness, the mutated rule reads `supported` and the reading fails G1, or
  its coverage upper bound is below 0.935. Powers are exact binomial on the pilot (`mut3.py`) at
  the witness's R; the declaration recomputes them from D1 and requires at least 0.90.

  | mutation | witness | mutated reading (pilot) | R | power |
  | --- | --- | --- | --- | --- |
  | raw `J` for `K` | `ctk` k = 4 of 40, ATE | `supported` (`J` = 40 at equal masses, where no mode moves the df), coverage 0.903 | 2,000 | 1.00 (0.87 at 1,000) |
  | total for arm mass | `ctk` k = 4 of 40, ATE | `supported` (K0 = 40), coverage 0.903 | 2,000 | 1.00 (0.87 at 1,000) |
  | V0 for the chosen variance | fewlarge `re+`, ATE | SE ratio 0.918 (library 0.911); coverage 0.940 under `rT` | 12,000 | 1.00 |
  | reference-df mode removed | fewlarge `re+`, ATE | `supported`, `t(8.9)`, coverage 0.917 (library 0.914) | 12,000 | 1.00 (1.00 at 2,000) |
  | no condition | giant0.5 LTMLE, floor 4 | `supported`, SE ratio 1.22 | 1,000 | 1.00 |
  | `sum w` for `sum w^2` | none | weighted-10 at ICC 0.05: coverage 0.947, SE ratio 0.989 | | unit witness only |

  With the condition kept, raw `J` no longer fires at giant0.5 (0.928 there, `I` withholds it
  anyway), and with `rT` kept it no longer fires at the correlated fewlarge either (0.963: the
  mode's df sets the reference there, not `K`), so its witness is `ctk` k = 4. V0 fires at the
  correlated fewlarge through its SE ratio, not its coverage, which `rT`'s df lifts to 0.940. The
  V0 and mode rows are read for the leader with `rT` (oracle, `cand4.py`). The `sum w` mutation is
  calibration-neutral: V3's leverage already corrects the weighted cluster, so `sum w^2` governs
  the df and the label (3.9 effective clusters, not 59.7), not the coverage; the section 7 unit
  witness carries it, and the declaration says so.
- **Sizing.** The SE ratio's SD is about `sqrt(0.55/R)` (0.0117 at R = 4,000; 99% half-width 0.030).
  - Fixed-size calibration cells: R = 4,000. At a true ratio of 1 a reading passes with
    probability 0.9997 (calibrated 0.999). Up to 1.07 one of the two readings passes with
    probability at least 0.995: at 1.03 calibrated 0.77, conservative 0.46; at 1.035 0.62 each; at
    1.05 0.17 and 0.93; at 1.06 0.04 and 0.99. V3's pilot ratios run 1.0 to 1.06, so which reading
    a cell publishes near 1.035 is close to a coin flip; both are passes, and the docs word a
    mixed table as "calibrated, or conservative by up to 7%". R = 4,000 reads a true 1.10 as
    conservative with probability 0.60.
  - Coverage: at 0.95 the floor clause passes with probability 1.0000 at R = 4,000, and so at
    fewlarge `re+` under `rT` (oracle 0.963). R stays at 12,000 there: it powers the mutation
    controls witnessed there, and D1 reads the candidates without a mode at the precision declared
    before the run.
  - Random-size calibration cells: the smallest multiple of 400 giving 4,000 expected supported
    replicates (lognormal sigma 1 at J = 30: 4,400; sigma 1.5 at J = 50: 5,600; geometric: 4,000).
    Random-size cells supported in under half their replicates (uniform 2-18 at J = 10, 0.31;
    lognormal J = 30 under `ct+`, 0.16) are safety cells at R = 4,000: their supported coverage's
    upper bound is at least 0.935, and the share is reported.
  - Family: about 70 calibration readings (46 fixed-size: 23 fits, each estimand at its own floor;
    about 25 random-size). At 0.9997 each the family passes with 0.98 if independent, and the
    estimands of one fit are positively correlated. The declaration recomputes the family
    probability from D1's point ratios and dispersion by studies.md's arm-pooled rule and raises R
    in steps of 400 until it is at least 0.95.
  - Withheld and relabelled cells: R = 1,000; `ctk` k = 4 of 40: 2,000.
- **Red cells** as studies.md declares them; no gate moves after the run. **Cost:** about 168,000
  point fits (10.3 core-hours) and 24,000 LTMLE and JK1 fits (4.4): about 15 core-hours, on a
  runner.

## 9. Inventory and regeneration

After D1 selects the rule, before implementation review, a script
(`rows/X151/fixes/F1/inventory.py`) writes a committed table of:

- every `StudyRecord` with clustered cells (140 modules match `grep -l cluster
  tests/studies/*.py`): each cell's `J`, the distribution of `K` and `I` over 200 draws of its law
  (sizes, weights, treatment), the cells whose `floor(K + 0.5)` crosses a floor or 40 or whose `I`
  exceeds 1.07, the df change, and the expected variance ratio of the chosen form to V0 under
  independence;
- the implementation-validation grid keys whose `_dependence` tier moves (each is reclassified or
  its study regenerated, never left unclassified);
- the replicate comparator studies' PSU-mass spread and whether `concentrated_psu_plugin` fires;
- the tests and doctests that fail under the switch (one fast-suite run on the branch);
- the fits that lose `simultaneous_bands()`.

A study whose `K`, df, label or variance moves is regenerated once, after the code lands
(`few-cluster-point-estimands` and `clustered_unequal_*` are expected to); equal-mass studies with
cluster-level treatment do not move.

## 10. Docs; plots and assessment

`inference.md` "Clusters", "Unequal cluster sizes" (rewritten on (E1) to (E5), the conventions of
section 2 and the consequences of section 1) and "Few clusters"; `natural-extension-verdicts.md`
row (g) (Hansen and Lee Assumptions 1 and 2, CSS, MNW; the bounded-size condition is checked through
`K` and `I`); `replicate-weights.md` "Conditions"; `cv-tmle.md` (fold df); `longitudinal-tmle.md`
"Clusters"; `data-design.md` (one sentence); `scope-and-refusals.md` (section 5's texts); whatever
`python -m tests.docs_impact` lists. "Unequal cluster sizes" states that few-large-cluster designs
with a correlated influence curve get a smaller reference df than `K - 2` (`df_IK`, (E6)), so
their intervals are wider while the label stays on `K`; that one dominant cluster with a correlated
curve gives a very wide interval (the IK df falls toward 1); and that a continuous exposure
concentrated in a few clusters is not seen by `K`. No plot,
refutation, validation or sensitivity operation changes its code path: each reads the estimate's
interval, label and reference, which change, and bands refuse at `floor(K + 0.5) < 40`. No new
kind for the capability sweep or the plot result matrix.

## 11. Steps

| # | step | delivers | where |
| --- | --- | --- | --- |
| 1 | oracle screens (done; `cand4.py` for the modes) | section 3's pilot, section 8's powers | cloud, 10 minutes |
| 2 | D1 script, smoke (sets `re+` and `ct+`), commit `d1_select.py` and the lists, run, select | the chosen rule and its table | runner, about 13 core-hours |
| 3 | plan rev 5, narrow repeat review | the decision fixed in the plan | cloud |
| 4 | inventory (section 9) | the move list | cloud, under an hour (design-level; fits only if KP is chosen) |
| 5 | code and tests (sections 5 to 7) | the implementation branch | cloud |
| 6 | implementation review | | cloud |
| 7 | registered study: declaration, design review, run | the registered artifact | runner, about 15 core-hours |
| 8 | regenerate the studies step 4 lists, once | updated artifacts | runner |
| 9 | docs, docs-impact, PR, CI, admin merge | | cloud |

## 12. Open questions, with recommendations

1. `att` concentration: if D1 selects Kclus or Kcarry, which do not see it, G2's `att` clause fails
   in D1's table already, and rule 2 drops that candidate unless its supported coverage passes.
   No extra rule is needed; the D1 table shows which.
2. With V3, V3a or V3t, unequal-mass rows may publish as "conservative by up to about 7%", each with
   a Red-cell owner row: inside studies.md's conservative reading (Eric, 2026-11-29), and a
   dominant cluster's own variance is unobservable (E3). No new decision.
3. One dominant cluster with a correlated curve under `rT`: `re+` giant0.3 stays `supported` and
   covers 0.989, as without the mode, but its interval is five times wider (half-width 9.8 Monte
   Carlo SDs against 2.0), because `df_IK` falls to about 1 where the giant's term dominates V3 and
   the statistic is self-normalised ((E6)). No rule fails, G1 cannot see the over-width, and no
   source read for this plan gives a df for that case; the docs say so (section 10). D1 reports
   section 3's variant beside it; the label is decision 4.
4. If D1 still finds no candidate passing (the library falls below the oracle under every mode),
   the fallback for few large clusters with a correlated curve is a label, not a df: where the
   pretest rejects and `Krho_ik` rounds below the floor, the fit reads `few_cluster_plugin` (a
   documented experimental reading, the interval `rT`'s `t` plug-in). That is `rL`'s label; it
   moves labels that are calibrated today (section 3), would need its own D1 reading after a
   failed D1, and is a decision for Eric, not for this plan.
5. The floor cells' SE ratio on library fits (1.10 to 1.12 at 90 and 100 rows). Settled in rev
   4.1: rule 2(a) and the registered study's G0/G1 skip a reading for a candidate whose label and
   interval equal today's to 1e-12 in every replicate, report it, and give a red one an owner row;
   the inflation is finding X151-F3. No bound moves.

## Decisions for Eric

Three support changes and one interval change are user-visible. Each follows from the rule rather
than from a new floor.

1. **Few treated clusters and one dominant cluster lose `supported`.** Fits whose treated (or
   control) rows sit in fewer effective clusters than the floor, and fits with one cluster above
   about 31% of the mass at any floor, read `few_cluster_plugin` (the existing status: the interval
   is a `t(K - 2)` plug-in), with a text that names the arm count or the share. The two parts
   have different grounds. Few treated clusters read `supported` today and under-cover (pilot:
   0.85 to 0.90 at 4 to 6 treated clusters), so that part is a safety fix. The dominance part is
   not: at the floor 4 the fits it withholds over-cover (giant0.5: 0.999 at SE ratio 1.22) and
   keep their interval; only the label moves. Its grounds are (E3), a dominant cluster's own
   variance seen through one draw under correlation, which an oracle with a normal law cannot
   show, and honest labelling of an interval about 22% too wide. Recommendation: adopt both.
2. **Uniform 2-to-18 sizes at J = 9 to 11 lose `supported`** (`K/J` about 0.81; 11 under the default
   floor), which `few-cluster-point-estimands` measured as passing on the raw count; this plan does
   not re-credit that evidence to `K`, which would be a new floor study. Recommendation: accept the
   uniform rule. The pilot supports them in 31% of draws at J = 10, with coverage 0.962 there; D1
   and the registered study report the cell. A special case that keeps the measured designs' label
   would be a second rule for one study's size law.
3. **`simultaneous_bands()` refuses at `floor(K + 0.5) < 40`**: 200 hospitals with lognormal
   sizes keep bands at sigma 1 (`K` about 80) and lose them at sigma 1.5 (`K` 18 to 53), as do 50
   clusters of geometric size (`K` about 26). The 40 was measured at equal sizes, and the same
   defect applies above the floor. Recommendation: accept, with a line in the PR body for the merge
   review.
4. **Wider intervals for unequal-mass fits with a correlated curve, and the label at one dominant
   correlated cluster** (if D1 selects `rT`, as the pilots expect). Where the pretest finds
   within-cluster correlation in the influence curve, the interval reads `t(min(K - 2, df_IK))`,
   the df of the variance under IK's random-effects model; equal-mass fits are unchanged. fewlarge
   at a curve ICC of 0.25 moves from 0.917 to 0.963 (library 0.913 to 0.963) at about 30% more
   width, with the label unchanged. The open part is one dominant correlated cluster, where the
   two readings D1 will report differ only in the label (section 3; pilot numbers, half-widths in
   Monte Carlo SDs):

   | cell (ATE) | `rT`: supported, coverage, half-width | variant: supported, coverage of supported, half-width | relabelled draws: share, coverage, half-width |
   | --- | --- | --- | --- |
   | `re+` giant0.3, oracle | 1.00, 0.989, 9.8 | 0.39, 0.973, 0.80 | 0.61, 1.000, 14.4 |
   | `re+` giant0.3, library | 1.00, 0.992, 10.2 | 0.26, 0.969, 0.79 | 0.74, 1.000, 13.1 |
   | `iid` giant0.3, library | 1.00, 0.977, 2.20 | 0.97, 0.976, 2.18 | 0.033, 1.000, 11.8 |
   | mode-free design df, `re+` giant0.3 | 1.00, 0.988 to 0.989, 2.0 | | |

   (a) `rT` as selected: `supported` on an interval five times wider than the design df's, which
   already over-covers. That sits badly with (E5), which withholds `supported` from giant0.5
   because a `supported` label on an interval about 22% too wide misstates it; G1 cannot see a
   width that comes from the df, so D1's rules prefer (a). (b) The variant: the same interval,
   `few_cluster_plugin` where the pretest rejects and the applied `Krho_ik` rounds below 3, the
   existing withholding count applied as a label. It also relabels the pretest's false rejections
   at `iid` giant designs (1% to 6% of draws, each an interval four to five times wider). The
   df-below-1 withholding of convention (viii) never fires (`Krho_ik` stays near 2 or above), so
   without (b) nothing marks these fits. Recommendation: adopt the mode, and (b) for the label,
   which applies (E5)'s argument consistently and changes no interval; decide on D1's variant
   table. If D1 still finds no candidate passing, the alternative is that such designs read
   `experimental` (section 12, item 4); that would also be your decision.
