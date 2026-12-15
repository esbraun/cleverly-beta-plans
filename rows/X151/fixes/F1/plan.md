# X151-F1 fix plan: clustered inference that sees how the cluster mass is spread

Rev 6.1, 2026-12-09 (the registered study's design review 1,
[study-review-1.md](study-review-1.md): section 8's family sizing and cost, and section 4a's pool,
at-risk route, JK1 cell and raised cells; rev 6 recorded D2's outcome in section 4a and fixed what
rev 5.1 left to it; the rest is rev 5.1, 2026-12-07). Finding [X151-F1](../../../../external-review/library-audit-2026-12-06/findings/X151-F1.md)
(blocker, fix table 1b). Evidence: study S1 (`rows/X151/studies/S1-cluster-mass/result.md`).
D1, rev 4.1's development study, ran and selected nothing
([d1/result/result.md](d1/result/result.md)). The Fable proposal that followed
([plan-fable.md](plan-fable.md)) and its Opus review ([plan-fable-review.md](plan-fable-review.md),
adopt with fixes) are folded in here, as is the narrow review of rev 5
([plan-review-3.md](plan-review-3.md), adopt with fixes); "plan-fable finding n" and "review
finding n" refer to the first two files. Sources: [sources-1.md](../../sources-1.md) and the extracted texts in
`/tmp/claude-0/papers/` (line numbers are those files' lines). Screens in `screen/`:

- oracle curve, numpy only: `cand3.py` with `rank3.py` and `show3.py` (rev 3's family), `mut3.py`,
  `edge.py`, `size3.py`, `v3a.py`, `noise.py`, `noise2.py`; `cand4.py` with `rank4.py` (rev 4's
  reference-df modes);
- library fits at cleverly `7fec4e78`: `cand5.py` stores per-cluster sums of the curve's parts
  (seeds `fable:`, 27 D1 cells, 800 to 2,400 replicates each), read by `rank5.py` (plan-fable's
  rules) and `rank6.py` (this plan's); `pre2.py`, the pre-D2 check (seeds `pre2:`, read by
  `rank6.py`); `d1lead.py`, the lead rule re-read on D1's own unit files;
- the review's oracle simulation of `Tw` and its extension to the lead (`tw/tw.py`, `tw6.py`,
  session scratch, not committed; 20,000 replicates per design).

Code at cleverly-tmle `7fec4e78`, the commit D1, the screens and D2 run at, so that they read one
library. Main has since moved (`b8768726`: X151-F2, X147-F3, X163-F1 and others); of the files
section 5 cites only `longitudinal/_summary.py` changed, so its line numbers there are
`7fec4e78`'s and are re-read when the code step starts.

## 0. Sources read

| source | what it gives this plan | where |
| --- | --- | --- |
| Hansen and Lee (2019), J. Econometrics 210(2) | Assumption 1 (max n_g/n -> 0), equivalent to eq. (4) `sum n_g^2/n^2 -> 0`, is necessary for the WLLN under unstructured within-cluster dependence; the CLT and the variance (Theorems 2 to 4) need Assumption 2 (6), `max n_g^2/n -> 0`; (11)-(12) "may be stronger than necessary when within-cluster dependence is weak" | l.177-238, l.201-208, l.367-376, l.398-406, l.448-450 |
| Carter, Schnepel and Steigerwald (2017), REStat 99(4) | the effective number of clusters "governs inference" (l.54); `G* <= G` (l.529-530); heterogeneity at equal sizes from a cluster-level covariate (l.120-123, l.536-541); `gamma_g` = eq. (5) (l.533-535); a residual-built `Omega` makes the critical value depend on the statistic, so `G*_A` sets `Omega_g` to ones and "may be conservative" (l.548-560, l.736-747); size rises "only when the feasible effective number of clusters falls below 10" (l.646-657); "well below 20": up to 30% (l.131-134) | as cited |
| MacKinnon, Nielsen and Webb (2023), J. Econometrics 232(2); arXiv 2205.03285 | CV2, CV3, eqs. (9)-(10); CV2 unbiased when each cluster's covariance is proportional to an identity (l.308-327); CV3 is a jackknife, eq. (18) (l.338, l.649-652), "typically yields the most reliable tests" (l.348-353, l.1055-1056); at 53% of rows in one cluster CV3 over-rejects "much less severely" (l.1102-1105); few treated clusters: "increasing G when G1 is small and fixed does not help", and CV3 "still tends to over-reject when G1 is very small" (l.1143-1155); the restricted wild cluster bootstrap "usually under-rejects" with few treated clusters, to "essentially zero" with one (l.1473-1481); randomisation inference is not exact when the treated clusters differ systematically from the controls, and Conley and Taber's test "is very similar to an RI test" (l.1658-1672); recommendation CV3 with t(G-1) (l.1546-1549); Bell-McCaffrey and Imbens-Kolesar Satterthwaite df (l.1555-1566); `G*(rho)`, rho = 1 as CSS's worst case (l.1747-1767) | as cited; l.1143-1155, l.1473-1481 and l.1658-1672 re-read first-hand 2026-12-07 |
| Imbens and Kolesar (2012), NBER WP 18478 (REStat 2016); `ik-nber-w18478.txt`, read first-hand 2026-12-07 | Welch's df for a difference of two means (eq. 2.5) and Bell-McCaffrey's (eq. 2.6), which "does not depend on the conditional variances" and "varies less across repeated samples" (l.329-420); Bell-McCaffrey's df matches two moments of the robust variance to a scaled chi-square under a working covariance (l.616-650); for clusters `K_IK` takes it from a random-effects model with `sigma_nu^2` "the average of the product of the residuals for units with S_i = S_j" (l.820-835); CGM designs at ICC 0.5 with 5 or 10 clusters, one of them half 10 and half 50 rows (l.844-852): CV2 with t(S-1) covers 0.91 to 0.93, with t(K_IK) 0.96 to 0.97 (Table 4, l.1195-1219). This plan's use at a curve ICC of 0.25 and with V3 rather than CV2 is a convention, (vii) | as cited |
| Djogbenou, MacKinnon and Nielsen (2019), CREATES RP 2019-05 | half the rows in one cluster (Figure 3, rho = 0.10): rejection rises with G; "With extreme heterogeneity, it may be impossible"; effective count "less than 30" a warning | l.2430-2440 |

**Not read first-hand:** MacKinnon and Webb (2017, 2018) and Conley and Taber (2011); what this
plan says of them is MNW's account and is marked so, and neither is cited for a number.
Pustejovsky and Tipton (2018), which plan-fable cites from a fetched copy, is not used here.

## 1. Scope

**Ships.** Every clustered estimate (point TMLE, C-TMLE, effect curves, exposure ranking, LTMLE,
structural and blip fits, derived results, bands, the refit jackknife's status) reads, in place of
the raw positive-mass count `J`:

1. **V3**, the delete-one-cluster jackknife of the linearised estimate with each cluster's share of
   the centring mass as its leverage ((E2)); at equal masses it is today's variance to rounding;
2. a **design-only effective number of clusters** `K` (a float, `K <= J`): `K0`, CSS's `G*(0)` on
   `sum w^2`, or the arm count `Karm` where the arm gate finds that treatment assignment varies
   by cluster (Ktest); `K < 3` withholds, and the floors and the normal/t switch read
   `floor(K + 0.5)`;
3. the **dominance condition**: `supported` also needs `I <= 1.07` ((E5));
4. the **reference** `t(max(Kdf - 2, 1))`, with `Kdf = min(K, Krho_ik)` where the within-cluster
   test `Tw` rejects at 0.001 and `Kdf = K` otherwise ((E6)); normal when `K` and `Kdf` both round
   to 40 or more.

The label never reads `Tw` or `Krho_ik` ((E8)). This rule is "the lead". The development study
D2 (section 4) tests it against declared alternatives before any library code changes, and the
registered study of section 8 confirms it on fresh seeds.

**Unchanged.** Every floor and threshold keeps its value (red-cell rule); structural counts stay
raw (section 5); the replicate path keeps R `survey`'s variance and df (section 6).

**User-visible consequences, stated in the docs.** Unequal-mass fits read `t(K - 2)` more often
and `experimental` sooner; fits on unequal masses whose influence curve is correlated within
clusters get a smaller reference df and a wider interval at the same label; the support losses are
in "Decisions for Eric".

**Out of scope.** The wild cluster bootstrap: not a TMLE-family change, and with one big cluster
DMN's restricted wild cluster bootstraps lose the accurate size they show elsewhere (l.1274-1277,
l.1666-1667; "it may be impossible", l.2434). Multi-way clustering; new floors. Three defects D1
exposed that are not cluster-mass defects are filed as their own findings, each the owner row of
its D2 readings: the clustered ATT
([X151-F4](../../../../external-review/library-audit-2026-12-06/findings/X151-F4.md)), the
influence-curve variance when an arm's weight sits on few rows
([X151-F5](../../../../external-review/library-audit-2026-12-06/findings/X151-F5.md)), and today's
conservative variance under cluster-level treatment at 40 clusters
([X151-F6](../../../../external-review/library-audit-2026-12-06/findings/X151-F6.md)).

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
  `(J-1)/J sum (S_hat_g/(1 - s_g))^2 / M^2`: V3. This is the jackknife of the linearised ratio,
  not the library's refit jackknife. Under independent rows with `t = s` its expectation is
  `V (J-1)/J sum s_g/(1 - s_g) >= V` (conservative), and CV2, `sum S_hat_g^2/(1 - s_g)`, is
  unbiased (MNW l.323-327). Both equal today's at equal masses. A TMLE curve is also centred
  along the targeting direction, whose leverage is the cluster's share of `sum H^2 Q(1-Q)`; using
  the mass shares there is a convention, and the count carries the designs where they differ. The
  exact jackknife of a difference of Hajek arm means (V3a, each arm's terms by `1/(1 - s_ag)`) and
  its inverse-propensity form (V3h) were D1 and pilot candidates. Neither helps: they add to
  today's conservatism under cluster-level treatment (1.11 to 1.14 at `ct_equal40`; V3h 1.32), and
  V3h lifts `mix6` ATE only from 0.916 to 0.943 (plan-fable findings 7 and 8). V3 is the only
  variance.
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
  and safety under correlation is carried by V3's conservativeness and (E6)'s df, not by K0
  (oracle: fewlarge with an exchangeable cluster effect at a curve ICC of 0.1 to 0.3 covers 0.933
  to 0.935 on K0's df at SE ratio 1.03 to 1.05, R = 16,000; D1's `re+` law needs the df).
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
- **(E6) The reference df under within-cluster correlation.** The t reference needs the df of V3
  itself, which (E4)'s moments give under any working covariance. K0 takes independent rows, the
  optimistic end. Under IK's random-effects working model (equi-correlated rows, ik l.820-835) a
  cluster's share is `gamma_g = q_g + rho (m_g^2 - q_g)`, and the same closed form gives
  `Krho_ik = E^2/F + 1` on V3's weights with the curve's truncated one-way ANOVA ICC. At equal
  masses it is `J` for any rho ((E4)), so the reference there is today's `t(J - 2)`; it moves only
  where unequal masses meet a correlated curve. When a few large clusters hold the mass, their
  terms dominate V3 and `Krho_ik` falls toward their number: fewlarge at a curve ICC of 0.25 has
  K0 = 10.9 and `Krho_ik` = 4.5, and there the SE is not short (ratio 1.05), the df is. IK
  measured the same thing: CV2 with t(S-1) covers 0.91 to 0.93 at ICC 0.5 with 5 or 10 clusters,
  with t(K_IK) 0.96 to 0.97 (ik Table 4, l.1195-1219; MNW describe the procedure, l.1555-1566).
  The moments are exact under the working model; reading them as a t df is the Satterthwaite
  approximation, and the feasible df plugs in the curve's `rho_hat`, so the critical value depends
  on the data, as CSS warn (l.548-555).

  *One convention.* The reference is `t(Kdf - 2)` whatever sets `Kdf`: convention (ii) reads a
  count as a Satterthwaite df plus one and the reference as that df minus one, and it applies to
  `Krho_ik` as to `K`. Rev 4 read `t(K - 2)` on the design count but `t(Krho_ik - 1)` under its
  mode. Read consistently, `ltmle_re+_ltmle5` covers 0.948 (99% lower end 0.939) on D1's draws,
  where rev 4's reading covered 0.923 and failed the coverage floor (plan-fable finding 6).

  *The gate.* Under independent rows `rho_hat` is noise, but where a few clusters hold the mass
  that noise still moves `Krho_ik` (`iid` giant0.3: 3.4 against K0 10.6), so `Krho_ik` enters
  only where a test finds within-cluster correlation. Rev 4's one-way ANOVA F test lets the
  heteroskedastic curve values of singletons fill the between-cluster mean square; on library
  fits it rejected 1.7% to 4.9% at `iid_giant0.1` and 5% to 10% at `iid_giant0.3` (plan-fable
  table C). Singletons carry no information on within-cluster correlation, and `Tw` reads only
  the clusters of two or more rows: `T = sum_g S_hat_g^2` over them, against `sum_g e_g chi2_1`
  with `e_g = Q_g (1 - 2 s_g) + s_g^2 sum_h Q_h`, (E1)'s expectation under independent rows (`Q_g`
  the cluster's sum of squared curve values), referred by Satterthwaite to `c chi2_nu`. Its null
  distribution (review finding 3): `T - sum e_g` is about twice the sum of the within-cluster
  cross-products, whose variance `2 sum_g (Q_g^2 - R4_g)` (`R4_g` the cluster's sum of fourth
  powers) is at most the reference's `2 sum_g e_g^2`, and the cross-product sum is less skewed
  than `c chi2_nu`. So the test is conservative where clusters are small (with pairs the reference
  variance is about twice the true one), and approximately exact at one giant cluster, where
  `T/e` is about `chi2_1` for a normal cluster total; the oracle reads 0.0015 to 0.0018 there at a
  nominal 0.001. On library fits under the `iid` laws it rejects 0.000 to 0.005 at 0.001.

  *Why a gate on the df alone cannot lower coverage.* The lead's interval contains the one
  without the gate (`Kdf = K`) in every replicate, since `Kdf <= K`, and the two share the label.
  So in every cell the lead covers at least as often as the gate-free rule, whatever the test's
  level: a miss leaves the df uncorrected, a false rejection widens an interval. On the pre-D2
  check at `re_lnorm1_J30` the lead covers 0.969 and 0.956 (EY1, EY0) against 0.949 and 0.937
  without the gate (section 3). The draws where `Tw` does not reject are still selected: there
  the lead's interval is the gate-free one on draws whose V3 is small, and it covers 0.814 and
  0.802 on 102 and 91 of about 1,960 supported draws. That is coverage conditional on a statistic
  of the data, which no Wald interval promises; the label's promise is over the design's draws,
  and D2 prints the split.

  *One dominant correlated cluster.* The statistic is self-normalised (the giant's own term is in
  both the error and V3), and `Krho_ik` has a structural floor near 2 (library draws at `re+`
  giant0.3: 2.01 to 2.56), so `Kdf - 2` falls to between 0 and about 0.6. The reference is
  floored at `t(1)` (convention (x)). The interval is then very wide: `re+` giant0.3 covers 0.993
  on D1's draws at a half-width of 10.7 Monte Carlo SDs, where the design df's interval already
  covers 0.988 to 0.993 at 2.0 (rev 4's pilots; `rank6.py`). It is not withheld, because
  withholding on `Kdf` would make the label read the test ((E8)); decision (b) is the place for
  that choice.
- **(E7) Arms: the Welch bound.** When assignment varies by cluster, the estimate is a difference
  of arm means carried by different clusters, IK's Behrens-Fisher case. Welch's df (ik eq. 2.5,
  l.329-420), taken here with cluster totals as the units, is
  `(a + b)^2 / (a^2/(J_1 - 1) + b^2/(J_0 - 1))`, with `a` and `b` the arms' variance
  contributions. Since `a^2 + b^2 <= (a + b)^2`, it is at least `min(J_1, J_0) - 1` whatever the
  arms' variances, with near-equality when the smaller arm carries the variance, which
  inverse-propensity weights make it do when few clusters are treated. The arm count (rev 3's
  debiased arm Kish count on row masses) is this bound as a count: design-only, with no variance
  ratio to estimate, and conservative for balanced arms (`ctk20`: 20 of 40). Ktest applies it
  only where a chi-square test of equal arm shares over the clusters of two or more rows rejects
  at 0.001, or fewer than two such clusters exist, so row-level designs at equal masses keep K0.
  `ctk4_equal40` shows the case: with 4 treated clusters of 40 today's `t(38)` covers 0.895 at a
  root-mean-square SE ratio of 1.66 (a heavy-tailed SE whose median is 1.16 Monte Carlo SDs, about
  3 df), and the arm count's `t(2)` plug-in covers 0.988 (D1's draws).
- **(E8) No interval for few treated clusters, and no label from the curve.** With few treated
  (or control) clusters, more clusters do not help and CV3 still over-rejects when the treated
  count is very small (MNW l.1143-1155); the restricted wild cluster bootstrap under-rejects, to
  essentially zero with one treated cluster (MNW l.1473-1481); randomisation inference, and Conley
  and Taber's test, which is very similar to it, are not exact when the treated clusters differ
  systematically from the controls (MNW l.1658-1672). By MNW 2023's account of MacKinnon and Webb
  and of Conley and Taber (neither read first-hand), there is no interval whose conditions this
  setting meets: a TMLE with estimated propensities on clusters of unequal size. The honest output
  there is a label, `few_cluster_plugin` on the arm count, with its `t(Karm - 2)` interval as a
  documented experimental reading.

  The label must not read the curve's own correlation test. `T` and V3 are nearly the same
  quadratic form in the cluster totals, so a rule that lowers the label count where `Tw` rejects
  keeps `supported` on the draws whose V3 is small. The review's oracle (lnorm1, J = 30, ICC 0.04,
  floor 15) shows it by construction: the supported draws that `Tw` does not reject carry 0.29 of
  the mean V3 and cover 0.83, and at the level 0.01 the remainder is more extreme (0.81; review
  finding 1). On the pre-D2 library check, that rule's supported draws read SE ratios of 0.746
  and 0.692 and cover 0.853 and 0.833 (section 3). So the label reads design-only counts (K0, the
  arm count) and `I`; `Tw` and `Krho_ik` set only the df.
- **Conventions, labelled as such in code and docs.** (i) Comparing `floor(K + 0.5)` with floors
  measured on counts at equal sizes: no source gives a finite `G*` threshold with a theorem (CSS's
  10 for `G*_A` and DMN's 30 are simulation readings). (ii) `t(K - 2)`: Nugent et al.'s `J - 2`
  carried to `K`, and to `Kdf`; at equal masses the IK df is `J - 1`, so `K = df + 1 = J` and
  `K - 2 = J - 2`. (iii) Rounding: `floor(K + 0.5) >= f` is `K >= f - 0.5`, a half-cluster slack on
  every floor, measured by D1's `slack10` cell (`K` = 8.67; D1 coverage 0.955, SE ratio 1.012);
  Python's `round` is banker's, so the code uses `floor(K + 0.5)`. (iv) `rho_hat` truncated at 0,
  the per-arm minimum, and the mass-share leverage of working-model coefficients (MSM, structural,
  blip), whose exact leverage is a matrix. (v) The 1.07 of (E5), the band's upper edge. (vi)
  Ktest's level 0.001. (vii) `Krho_ik` on V3's per-cluster weights, at curve ICCs (0.25) and a
  variance (V3) other than those IK measured (ICC 0.5, CV2). (viii) `Tw`'s Satterthwaite
  chi-square reference and its level 0.001: conservative at small clusters, up to about twice
  nominal at one giant cluster, and weak with pairs, which costs nothing at equal masses (there
  `Krho_ik = J`) and some power at unequal pairs. (ix) The arm count as the Welch bound, on row
  masses. (x) The floor `t(1)` on the reference. (xi) Only if decision (a) takes option (ii): the
  arm-mean floor for a contrast under cluster-varying assignment (L3, section 3).

No new limit theorem is needed and no remainder changes (the linear-remainder check does not apply).

## 3. What D1 showed, and the rule

**D1.** Rev 4.1 declared 165 candidates (5 variances, with and without the dominance condition,
crossed with 11 counts, plus 54 reference-df modes and today's rule; `d1/family.py`,
`d1/declaration.md`) and read them on 57 cells, 168,000 library fits, by a rule committed before
the run. None passed rules 1 and 2. Read again from the stored fields (plan-fable section 1; the
review reproduced the pilot side), the failures have seven causes, none of which a cleverer
cluster count fixes:

| # | finding | evidence |
| --- | --- | --- |
| 1 | **A masking bug in the reading.** `d1_select.ratio_interval` multiplies the supported mask by the statistic, and `0 * NaN` is NaN, so one unsupported or withheld replicate turns a cell's whole bootstrap into NaN, which rule 2(b) read as a failure. | `d1/d1_select.py:115-134`. Zero-filling outside the mask removes 11 of the D1 leader's 16 failures and changes no finite reading. |
| 2 | **D1 scored a label the library never gives.** A clustered fit that requests `att` reads `experimental` on every estimand ("No registered study covers this configuration", `_support.py:2798-2805`); D1 rebuilt the label from the count. The clustered ATT also covers 0.748 at `mix6` (SE ratio 0.653) and 0.69 at `attc` today. | D1's stored `lib_label`: `experimental` in every replicate of the 14 cells with `att`, on every estimand. Filed as X151-F4. |
| 3 | **Rev 4.1's skip hid today's red at `mix6`.** For candidates whose label and interval equal today's, `mix6` ATE, EY1 and EY0 were skipped although today covers 0.914, 0.919 and 0.930 there at SE ratios 0.918 to 0.932; and at floor9 and floor10 a single Ktest rejection voids the skip, so today's small-n conservatism (X151-F3) fails the candidate. | D1 table under V0/raw. |
| 4 | **`ctk4` is an arm-count case.** Every mass-only count reads 40 clusters; every arm-aware count reads 4 treated clusters and labels it `few_cluster_plugin`, whose `t(2)` interval covers 0.988 ((E7)). | D1. |
| 5 | **`ltmle_re+_ltmle5` is a df convention** ((E6)): 0.923 under rev 4's `t(Krho_ik - 1)`, 0.948 under `t(Krho_ik - 2)`. 0.9% of its replicates are boundary estimates and count as misses. | D1, R = 4,000. |
| 6 | **The conservative reds at `ct_equal40` and `ctk20` are today's variance**, not the candidates': V3 equals V0 there to 1e-15 (equal masses), and today's SE ratio is 1.069 to 1.115, 1.036 to 1.050 at `ct_equal100`. V3a adds to it. Filed as X151-F6. | D1; pilot 1.09 to 1.14 at 40 clusters. |
| 7 | **`mix6` is row sparsity, not cluster mass.** 94% of the treated arm's inverse-propensity mass sits on about 38 rows at propensity 0.02, spread over about 29 clusters. On the same 1,600 draws the SE ratio (ATE, EY1, EY0) is 0.933, 0.940, 0.917 with the cluster id and 0.942, 0.945, 0.913 without it. `mix30` (30 of 100 clusters at 0.9; probe, R = 1,000) is `supported` today and under every arm-aware rule, and covers 0.920, 0.904, 0.941 at SE ratios 0.92, 0.91, 0.95. Filed as X151-F5. | plan-fable finding 9 and section 6; probes are plan-fable's session scratch. |

**The rule (the lead).**

| part | rule |
| --- | --- |
| variance | V3: CV3 on the centring-mass shares, after the re-centring of section 2 |
| label count | `K = K0` (CSS form), or the arm count where Ktest's gate fires: a chi-square test of equal arm shares over the clusters of two or more rows rejects at 0.001, or fewer than two such clusters exist. Design-only. |
| withheld | `K < 3` |
| `supported` | `floor(K + 0.5)` reaches the estimand's floor and `I <= 1.07` ((E5)) |
| otherwise | `few_cluster_plugin` (experimental; the interval below as a plug-in) |
| df count | `Kdf = min(K, Krho_ik)` where `Tw` rejects at 0.001, else `K`; `Krho_ik` in the IK form on V3's weights with the curve's truncated ANOVA ICC |
| reference | `t(max(Kdf - 2, 1))` when `floor(K + 0.5) < 40` or `floor(Kdf + 0.5) < 40`, else normal |
| `att`, `atc` | the library grid's label (`experimental` for clustered fits) and the lead's interval |

**L3, only under option (ii) of decision (a).** Where Ktest's chi-square itself rejects (not its
fewer-than-two-clusters fallback), `supported` also needs the arm count to reach the arm-mean
floor of the fit's family (15 for the stacked point family; the regimen-mean floor 9 for LTMLE),
for every estimand that reads that arm (plan-fable section 3). Its one effect on a D1 reading that
fails is `mix6` ATE, which it labels `few_cluster_plugin`. On D1's draws it costs the lead's
`supported` share (lead, then lead with L3) at `cvp_equal12x15` ATE (0.993 to 0.479),
`cv_fewlarge` ATE (0.812 to 0), `ct_geom_J50` ATE (0.929 to 0.066), `ct_equal40` ATE (1.000 to
0.913), `ct_lnorm1_J30` ATE (0.125 to 0) and `ct+_lnorm1_J30` ATE (0.101 to 0) (`d1lead.py`'s
label with L3 applied to D1's stored arm count and Ktest outcome). At 10 and 12 treated clusters
of 40 plan-fable's probes measure the interval L3 labels out as conservative (0.988 and 0.971 at
SE ratios 1.29 and 1.12). It does not reach `mix30` (arm count 33).

**Estimand families.** The arm-aware part is defined per family; where a family has no arms it
falls back to K0 and `I` on the estimate's centring mass. Fallbacks are conventions, labelled in
the docs.

| family | arms for Ktest and the arm count | `I` uses |
| --- | --- | --- |
| binary point (ATE, arm means, `ey_obs`) | the two treatment arms | the total weight share |
| `att`, `atc` | the two treatment arms | the centring mass: treated weights for `att`, the reference arm's for `atc` |
| multi-arm (`arms3_*`) | each treatment level; Ktest's chi-square on the J x L table of level shares | the total weight share |
| continuous exposure (effect curves, shift, IPSI) | none: K0 | the total weight share |
| LTMLE | the regime's follow indicator at each node; Ktest and the arm count take the smallest count over nodes | subject weights |
| MSM, structural, blip | none: K0, with total-weight leverage (convention (iv)) | the total weight share |

Continuous exposures concentrated in a few clusters are therefore not seen by the count; the docs
say so. `Tw` and `Krho_ik` read the estimate's own curve in every family.

**Re-screen of the lead.** Four readings, each on draws the lead was not built on.

*A. D1's own draws* (`d1lead.py` on D1's unit files; R as D1). D1 stored no `Tw`, so it is stood
in for by "never rejects" on the laws with independent rows given the covariates (`iid`, `cv`,
`cvp`, LTMLE `iid`, JK1), where the library level is at most 0.005, and by the ANOVA pretest
elsewhere; the NaN fix, the ATT under the grid label and section 4's conservative-side reading
apply. Coverage over all replicates with its exact 99% lower end; SE ratio with its 99% bootstrap
interval; half-width in Monte Carlo SDs.

| cell (estimand) | R | lead: coverage, SE ratio, half-width | G1 reading | for comparison |
| --- | --- | --- | --- | --- |
| `re+_fewlarge` (ATE) | 12,000 | 0.987 (0.984), 1.052 (1.033, 1.072), 3.6 | conservative | without the gate 0.911; today 0.837 |
| `re+_giant0.3` (ATE) | 4,000 | 0.993 (0.989), 1.014 (1.006, 1.021), 10.7 | calibrated | today 0.941 at SE ratio 0.716 |
| `ltmle_re+_ltmle5` (contrast) | 4,000 | 0.948 (0.939), 0.985 (0.952, 1.018), 4.5 | calibrated | rev 4's df: 0.923 |
| `iid_giant0.3` (ATE) | 4,000 | 0.972 (0.965), 1.074 (1.041, 1.109), 2.2 | conservative | today 0.931 |
| `iid_giant0.1` (ATE, EY1, EY0) | 4,000 | 0.946 to 0.954, 1.000 to 1.016, 1.9 | calibrated | the ANOVA gate would widen 1.7% to 4.9% of these |
| `iid_fewlarge`, `re_fewlarge`, `re_giant0.3` (ATE) | 4,000 | 0.963 to 0.972, 1.055 to 1.069, 2.2 | conservative | today 0.916, 0.919 |
| `re_tenlarge`, `iid_tenlarge`, equal100 and equal201 (`iid`, `re`, `cv`) | 4,000 | 0.948 to 0.955, 0.998 to 1.042 | calibrated or conservative | |
| `ct_equal40` (ATE); `ctk20_equal40` (ATE, EY1, EY0) | 4,000 | 0.956; 0.965 to 0.968, 1.081 to 1.091 | conservative | V3 is today's variance (X151-F6) |
| `iid_floor9`, `iid_floor10` (ATE) | 4,000 | 0.961, 0.966, 1.120 (1.087, 1.155), 1.128 (1.090, 1.161) | today's reading (X151-F3) | V3 is today's variance |
| `iid_mix6` (ATE) | 4,000 | 0.951 (0.942), 0.918 (0.892, 0.947), 2.1 | red | X151-F5; decision (a) |
| `iid_mix6` (EY1, EY0; ATT) | 4,000 | `few_cluster_plugin` (arm count 10.8): 0.950, 0.967; ATT (grid) 0.844 | | X151-F4, X151-F5 |
| `re_lnorm1_J30` (EY1, EY0) | 2,000 | supported 0.48: 0.970, 0.971 | 2(b) pass | today 0.911, 0.921 |
| `ct_lnorm1_J30`, `ct+_lnorm1_J30` (ATE) | 2,000 | supported 0.13, 0.10 (250, 202): 0.972, 0.955 | 2(b) pass, under 400 supported | section 4 raises R |
| `ct_geom_J50` (EY1) | 2,000 | supported 0.066 (131): 0.954, SE ratio 1.017 | 2(b) pass, under 400 supported | section 4 raises R |
| `ct_geom_J50` (EY0) | 2,000 | supported 0.066 (131): **0.893** (99% upper end 0.951), SE ratio 0.946 | 2(b) pass at n = 131 only because the clause has no power there | the lead's likeliest D2 failure (section 4, "Expected outcome") |
| `ctk4`, `ctk6`, `ct_fewlarge`, `ct+_fewlarge`, `ct+_giant0.3`, giant0.5 to 0.9, `attc`, weighted-10, LTMLE giant0.5, JK1 giant0.5 | | never `supported`; plug-in 0.975 to 1.000 where shown | | G2's list |

Of the 86 readings rules 2(a) and 2(b) make (41 and 45), one fails (`mix6` ATE, on the SE ratio)
and two are today's readings under section 4's clause (floor9 and floor10); every 2(b) reading
passes. The stand-in for `Tw` is the one gap: on the `re` and `re+` laws the ANOVA test rejects
mostly less often than `Tw` (plan-fable table C), so the lead's df is if anything wider in D2.

*B. Library pilot* (`rank6.py` on `cand5.py`'s pickles, seeds `fable:`, R = 800 to 2,400; the real
`Tw`). Coverage and SE ratio over the supported replicates.

| cell (estimand) | `Tw` rejects | lead: supported, coverage, SE ratio, half-width | plan-fable's F3 (label reads `Tw`) |
| --- | --- | --- | --- |
| `re+_fewlarge` (ATE) | 0.997 | 1.00, 0.987, 1.073, 3.7 | supported 0.003; plug-in 0.989 |
| `re+_giant0.3` (ATE) | 0.84 | 1.00, 0.993, 1.020, 11.1 | supported 0.16, withheld 0.82: 0.953 at SE ratio 0.895 |
| `re_lnorm1_J30` (EY1) | 0.94 | 0.48, 0.964, 1.034, 2.1 | 0.025: 0.900 at SE ratio 0.790 |
| `iid_giant0.1` (ATE, EY1, EY0) | 0.000 to 0.001 | 1.00, 0.952 to 0.963, 1.04 to 1.07 | the same |
| `iid_giant0.3` (ATE) | 0.000 | 1.00, 0.985, 1.102, 2.3 | the same |
| `iid_mix6` (ATE) | 0.000 | 1.00, 0.950, 0.917 | the same |
| `iid_floor9`, `iid_floor10` (ATE) | 0.000 | 1.00, 0.969, 0.965, 1.147, 1.140 | the same |
| `ct_equal40` (ATE); `ctk20_equal40` | 0.75; 0.97 | 1.00, 0.956, 1.115; 0.964 to 0.970, 1.09 to 1.12 | the same (equal masses: `Krho_ik = J`) |

*C. The pre-D2 check* (`pre2.py`, seeds `pre2:`, disjoint from `d1:`, `fable:` and D2's `d2:`;
`re_lnorm1_J30`, R = 4,000; review finding 2's recommendation). The cell where a pretest can
decide `supported`: `Tw` rejects 0.93 for the arm means (curve ICC 0.04).

| rule | EY1: supported, coverage, SE ratio | EY0: supported, coverage, SE ratio |
| --- | --- | --- |
| today (V0, raw `J`) | 1.00, 0.908, 0.905 | 1.00, 0.909, 0.908 |
| no gate (V3, Ktest) | 0.49, 0.949, 1.012 | 0.49, 0.937, 1.005 |
| rev 4's `rT` (ANOVA gate, `t(Krho_ik - 1)`) | 0.49, 0.966, 1.012 | 0.49, 0.955, 1.005 |
| **lead** | **0.49, 0.969, 1.012** | **0.49, 0.956, 1.005** |
| lead, draws `Tw` does not reject | 102 draws: 0.814 | 91 draws: 0.802 |
| F3 (label reads `Tw` at 0.001) | 0.032 (128 draws), 0.853, 0.746 | 0.030 (120), 0.833, 0.692 |
| F3 at 0.01 | 0.017 (68), 0.866, 0.844 | 0.017 (68), 0.838, 0.720 |

The ATE (curve ICC 0) reads 0.963 under every gated rule, `Tw` rejecting 0.4%. This settles the
leader before D2: a label that reads `Tw` keeps `supported` on short intervals, as (E8) says.

*D. Oracle* (normal curve, 20,000 replicates per design; the lead against the same rule without
the gate; coverage over the supported replicates).

| design, curve ICC, floor | `Tw` rejects | supported | lead | without the gate | lead where `Tw` does not reject |
| --- | --- | --- | --- | --- | --- |
| lnorm1 J = 30, 0.04, 15 | 0.923 | 0.49 | 0.967 | 0.951 | 0.844 (495) |
| lnorm1 J = 30, 0.02, 9 | 0.666 | 0.93 | 0.959 | 0.950 | 0.897 (6,058) |
| lnorm1 J = 30, 0, 9 | 0.003 | 0.93 | 0.957 | 0.957 | |
| fewlarge, 0.25, 9 | 1.000 | 1.00 | 0.961 | 0.958 | |
| giant0.3, 0.25, 9 | 0.768 | 1.00 | 0.987 (half-width 8.6) | 0.987 | |
| giant0.3, 0, 9 | 0.002 | 1.00 | 0.970 | 0.970 | |
| equal 10 x 10, 0.25, 9 | 0.508 | 1.00 | 0.953 | 0.953 | |

This oracle's curve has an exchangeable cluster effect, and at fewlarge it does not reproduce the
library's failure without the gate (0.958 against 0.911). Under D1's `re+` law (a correlated
treatment slope) rev 4's oracle read 0.917 without a gate (`cand4.py`), close to the library; D2
decides on library fits.

## 4. Selection: development study D2

D2 is D1 again on fresh seeds, with the reading defects fixed and declared, a candidate set built
around the lead, and the fields D1 lacked. It runs on main with no library change. The study
script fits the library estimator, takes each estimate's influence curve and computes every
candidate per replicate. Default cross-fitted TMLE (the `tmle_stacked` family) with the S1
covariate law and its correctly specified logistic learners (S1 design, "Learners"), binary
outcome, n = 2,000 unless noted. Each estimand reads its own floor: the ATE 9, `ey_obs` 9, arm
means and ATT 15 (`POINT_ESTIMAND_FLOORS`).

**Laws.** `iid` and `re` (S1; the ATE curve's ICC is about 0 and EY1's about 0.04); `re+`, `re`
with an outcome random intercept `b0` of SD 1.8 and a cluster treatment slope
`b1 = -2 b0 + N(0, 3^2)` (`cells.RE_PLUS`: ATE curve ICC 0.26 on equal100 and 0.25 at fewlarge,
EY1's 0.22 and 0.21, `d1/smoke.md` section 1); `ct`, treatment per cluster with a cluster-level
confounder `V_g` in W and the outcome random intercept (ATE curve ICC about 0.1); `ct+`, `ct` with
the `re+` intercept (ICC 0.2 to 0.3); `ctk`, exactly `k` treated clusters by complete cluster
randomisation; `cv`, row-level treatment with a cluster-level confounder (CSS l.120-123); `mix6`
and `mix30`, propensity 0.9 in 6 (30) of 100 clusters and 0.02 elsewhere; `cvp`, row-level
treatment whose propensity has a cluster logit offset of SD 1; weighted variants: one cluster
weighted 10 among 100 equal ones, and weights `1/N_j` (the cluster-average mean, inference.md
l.494).

**Designs.** S1's fixed vectors (giant 0.1 to 0.9, fewlarge, tenlarge, equal100, equal201);
`slack10` (one cluster of 250 rows and nine of 100); random per replicate and renormalised to n:
geometric at J = 20 and 50, lognormal sigma 1 at J = 20, 30 and 50, sigma 1.5 at J = 50,
Poisson(20) at J = 100, uniform 2 to 18 rows at J = 10 (`few-cluster-point-estimands`' size
law); the floor cells, 10 rows at J = 9 and 10; few treated, J = 40 x 50 rows with k = 4, 6, 12,
20 and 36, and J = 100 x 20 with k = 6; `att` concentration, giant0.3 with propensity 0.8 in the
giant and 0.1 elsewhere. LTMLE cross-fitted on two nodes (the
`few-cluster-floor-cross-fitted-ltmle` law, floor 4) at giant0.5, lognormal J = 30 and `ltmle5`.
JK1 replicate weights with PSU = cluster at giant0.5 (one PSU of 1,000 and 40 of 25) and
lognormal J = 60.

**Cells (61).** D1's 57 (`d1/cells.py`), none dropped, and four added, each for a stated gap
(plan-fable section 7): `re+_equal100` (rule 1's identity under a rejecting `Tw`), `ctk36_equal40`
(4 control clusters, the mirror of `ctk4`), `ctk12_equal40` (12 treated clusters: a plain
coverage reading under option (i) of decision (a), the cost of L3 under option (ii)) and
`iid_mix30` (the row-sparse arm over 30 treated clusters, X151-F5). Estimands per fit: ATE, EY1,
EY0, and ATT on the `ct`, `ctk`, `mix` and `att` cells, each read as its own cell.

**R.** D1's (4,000 on the 22 calibration cells, 12,000 on `re+_fewlarge`, 2,000 elsewhere), with
these changes, each sized so that a reading reaches (D-d)'s 400 supported replicates at the lower
end of its supported share, not at its point estimate: the probability of fewer than 400 is
computed under a Jeffreys posterior on D1's supported count (or the pre-D2 check's) and a binomial
draw at the new R.

| cell | R | why | expected supported (P(n < 400)) |
| --- | --- | --- | --- |
| `ct_lnorm1_J30` | 4,000 | the lead's ATE, 250 of 2,000 in D1 | 500 (0.002) |
| `ct+_lnorm1_J30` | 5,600 | the lead's ATE, 202 of 2,000 | 566 (under 0.001; 4,800 gave 0.010) |
| `ct_geom_J50` | 8,000 | the lead's EY1 and EY0, 131 of 2,000 each | 524 (0.003; 7,200 gave 0.046) |
| `re_lnorm1_J30` | 16,000 | F3's EY1 and EY0, 128 and 120 of 4,000 on the pre-D2 check: so that D2 measures F3's failure rather than reading it "unmeasured" | 512 and 481 (0.008 and 0.04); the lead's split where `Tw` does not reject reads about 400 draws |
| `re+_equal100`, `ctk12_equal40`, `iid_mix30` | 4,000 | new calibration cells | |
| `ctk36_equal40` | 2,000 | new, never `supported` under the lead | |

D2 is 61 cells and 207,600 fits (point fits only beyond D1's 16,000 LTMLE and 4,000 JK1). F3 at
0.01 (68 of 4,000) stays below 400 at any affordable R and reads "unmeasured". Seeds
`SeedSequence([crc32("d2:" + cell), rep])`, disjoint from D1's (`crc32(cell)`), `fable:`,
`pilot2:` and `pre2:`; learners take `random_state=rep`. Library: cleverly-tmle `7fec4e78`, D1's
commit.

**Stored per replicate and estimand:** D1's fields (`d1.py: SCALARS`, the variances, counts, `I`,
`rho_hat`, the ANOVA p-value, Ktest's outcome), and what D1 lacked: `Tw`'s statistic, its
Satterthwaite reference and p-value, the number of clusters of two or more rows, and which Ktest
branch fired (none, the chi-square, or the fallback). Every candidate and every G4 mutation of
section 8 is a function of these scalars, so a reading of any declared rule needs no refit.
`cand5.py`'s per-cluster sums are not stored: the giant designs carry up to 1,801 clusters, and at
207,600 fits the sums would reach one to two gigabytes in the plans repo; a rule outside the
declared family would need a refit, which a development study does not owe.

**Candidates (7, declared; the list order is the tie order).** Each is a full rule. Candidates 4
to 7 are controls and are never selected. Candidates 1 to 3 are the three answers of decision (b),
and Eric's answer fixes which of them may be selected:

- **The lead (recommended).** Only candidate 1 may be selected; candidates 2 and 3 are printed
  comparators. D2 is then a pass/fail test of the lead, and rules 3 and 4 only rank it against
  nothing.
- **lead/W or F3.** The candidate he takes may be selected, and he states before the run whether
  the lead follows it as a second selectable candidate (in that order) or not at all; the third is
  a printed comparator. Without his statement the lead is not selectable.

`d2_select.py` applies each answer of (a) and (b) as declared here, so the code is committed
before the first replicate; `decisions.json`, committed before anyone reads a D2 unit file,
records Eric's answers, and the script refuses a full (non-smoke) selection while it is unset.

| # | candidate | what it answers |
| --- | --- | --- |
| 1 | **the lead** (section 3) | |
| 2 | lead/W: the lead, withheld where `floor(Kdf + 0.5) < 3` | decision (b)'s second option: withholding on the df count, which reads the test (at `re+_giant0.3` about 0.8 of the draws) |
| 3 | F3: plan-fable's rule, label count `min(K, Krho_ik)` where `Tw` rejects at 0.001, reference `t(K - 2)` on that count, withheld below 3 | decision (b)'s alternative: correlation-driven labels |
| 4 | F3 with `Tw` at 0.01 (control) | a higher level cannot fix selection (review finding 3) |
| 5 | rev 4's `V3c/Ktest_css@rT` with the ANOVA gate and `t(min(K - 2, Krho_ik - 1))` (control) | the old df convention and gate; expected to fail at `ltmle_re+_ltmle5` |
| 6 | V3c/Ktest_css without a gate (control) | expected to fail at `re+_fewlarge` (D1 0.911) |
| 7 | today, V0 with the raw `J` (control) | |

If Eric takes option (ii) of decision (a), candidates 1 to 3 carry L3 and the list is otherwise
unchanged.

**A control that does not fail** is printed, and named in rev 6 with its reading; it changes no
selection, because controls are never selected and no selectable candidate's verdict reads a
control's. Candidate 5 is the likeliest: at `ltmle_re+_ltmle5` (R = 4,000) it passes G1's coverage
clause with probability 0.03 at a true coverage of 0.923, 0.12 at 0.926 and 0.42 at 0.93.

**Labels are read per replicate.** Random sizes and treatment move `K` and so the label; under
F3 the curve moves it too. Coverage and the SE ratio of `supported` are computed over the
replicates labelled `supported`, so any dependence between label and statistic (CSS l.548-555) is
inside the measurement, and the supported share is reported per cell.

**The rule, applied by code (`d2_select.py`).** `d2_select.py`, the cell list and the candidate
list are committed to the plans repo before the first D2 replicate, and the D2 result records that
commit. D1's rules, with these declared changes, each stated before any D2 replicate and none
moving a threshold, floor or coverage floor. Two of them take readings out of the gates: (D-b)
takes the 17 clustered `att` readings (one per cell that requests `att`; on D1's draws the lead's
own label would have read four of them, `ct_equal100`, `ct_equal40`, `ct_geom_J50` and
`ctk20_equal40`), and (D-f) takes six (cell, estimand) pairs under option (i) of decision (a), of
which the lead reads four (`mix6` ATE, its one D1 red, and `iid_mix30` ATE, EY1 and EY0; `mix6`'s
arm means are `few_cluster_plugin` under the lead), and three under option (ii) (`iid_mix30`'s).

- **(D-a) The NaN fix.** Bootstrap sums zero-fill the statistic outside the mask (finding 1); a
  reading is NaN only when it has fewer than two supported replicates. The corrected function and
  its test (one NaN outside the mask leaves the interval unchanged) are committed with
  `d2_select.py`.
- **(D-b) The clustered ATT is reported, not gated.** Every clustered `att` reading is "reported,
  not supported", and its coverage and half-width are printed under X151-F4. The label this reads
  is the stored `lib_label` of the `att` estimand in the cell's own request, which is
  `experimental` in every D1 replicate ("No registered study covers this configuration",
  `_support.py:2798-2805`). (D-b) applies to `att` only. The library also stores `experimental`
  for the other estimands of a request that includes `att`, for both JK1 cells, and for the arm
  means at the floor, `slack10`, `unif2_18`, `cvp` and `ltmle5` cells; those readings keep the
  candidate's label and gate, because D2 tests the cluster rule and the grid's label there is not
  a cluster-rule verdict. The smoke run asserts on 50 replicates per `att` cell that the stored
  `lib_label` of `att` is `experimental`, and that the ATE and arm-mean estimates and curves are
  identical with and without `att` in the request; either assertion failing stops the run.
- **(D-c) The conservative side.** Where a candidate's variance equals today's to 1e-12 relative
  in every replicate of a (cell, estimand), and G1 fails only because the SE-ratio interval lies
  above the band (its lower end above 1.07) while the coverage clause holds, the reading is
  today's. It is printed as "today's reading, owned by X151-F3" (the floor cells) or "owned by
  X151-F6" (every other cell: cluster-level treatment, and any other equal-mass cell such as
  `re+_equal100`), never as a pass; it neither fails the candidate nor adds to
  its score. The coverage clause, the label and the anti-conservative side (lower end at least
  0.93) gate in full, and where the variance differs from today's in any replicate both clauses
  gate. It replaces rev 4.1's skip, which also waived coverage and so hid today's red at `mix6`
  (finding 3). It was written after D1's readings, for D2's fresh seeds, and its owner rows are
  filed before D2 starts. Its scope beyond D2 is decision (c).
- **(D-d) A minimum of supported replicates.** A (cell, estimand) is read for a candidate when it
  has at least 400 supported replicates. With 100 to 399, or with 1 to 399 at a supported share of
  at least 5%, the reading is "unmeasured" and fails the candidate. Below that (fewer than 100
  supported and a share under 5%), the candidate's supported replicates from all such readings are
  pooled into one reading under 2(b)'s coverage clause, which gates when the pool holds at least
  400 and is reported otherwise. No candidate passes a cell by not being measured there. At
  `re_lnorm1_J30` (R = 16,000) F3's supported set (3%, about 500) is read, and F3 at 0.01's (1.7%,
  about 270) reads "unmeasured". On D1's shares the lead's pool is about 160 replicates
  (`iid_geom_J20` and `iid_lnorm1_J20` arm means), reported; a reading that (D-b) or (D-f) takes
  out of the gates does not enter the pool.
- **(D-e) Rule 1's identity is checked for V3 only**, the one variance left.
- **(D-f) The row-sparse cells.** Under option (i) of decision (a), `mix6` (ATE, EY1, EY0) and
  `iid_mix30` are read, printed as red cells with X151-F5 as their owner row, and do not gate.
  Under option (ii) candidates 1 to 3 carry L3, `mix6` is read under the gates as any cell is
  (under the lead L3 labels its ATE `few_cluster_plugin`, so no `supported` reading of it is left
  to gate), and `iid_mix30` is printed under X151-F5. Under option (iii) every `mix6` and
  `iid_mix30` reading gates, as D1 gated `mix6`. `d2_select.py` prints the selection under each
  option; Eric's answer says which one selects.

1. **Equal-mass specificity (hard).** In every equal-size cell with row-level treatment (equal100
   `iid`, `re`, `re+` and `cv`; equal201; the floor cells) the label equals today's in at least
   99% of replicates, the threshold of G0 and G3, and V3 equals today's variance to 1e-12 in every
   replicate.
2. **Calibration and safety (hard), the registered tests.** (a) Every cell run at R = 4,000 or
   more that the candidate supports in at least 95% of replicates passes G1 (section 8) over all
   its replicates, a withheld replicate counting as not covering, subject to (D-c). (b) Every other
   (cell, estimand) read under (D-d) has a coverage upper end (exact 99% Clopper-Pearson, over the
   supported replicates) of at least 0.935 and an SE-ratio interval (section 8's `z` reading for
   random sizes) reaching 0.93. The coverage clause's power depends on the supported count `n`
   (exact binomial): at `n` = 2,000 it flags a true coverage of 0.91, 0.92 and 0.935 with
   probability 0.95, 0.51 and 0.005; at `n` = 400, 0.27, 0.09 and 0.005 (0.88: 0.91; 0.90: 0.52);
   at `n` = 200, 0.09, 0.03 and 0.003 (0.88: 0.53). So at a few hundred replicates (b) catches
   gross failures only; a supported set selected on the curve can pass its coverage clause while
   short, which (D-d) and the SE-ratio clause carry.
3. **Specificity score (maximise).** The number of estimand cells the candidate supports in at
   least 95% of replicates that pass G1 (at R = 4,000) or rule 2(b) with a point SE ratio in
   [0.96, 1.09] (below 4,000). Differences of 2 or fewer are ties. A reading under (D-c) adds
   nothing.
4. **Ties.** Among the selectable candidates that pass rules 1 and 2 with a score within 2 of the
   best: the smaller median, over the (cell, estimand) pairs that every tied candidate supports in
   at least 95% of replicates, of the median supported interval width in units of the cell's Monte
   Carlo SD (D1's aggregation); widths within 2% of the narrowest tied candidate's count as tied;
   then the order decision (b) fixes. Candidates 4 to 7 are controls and are never selected. Under
   the recommended answer to (b) only the lead is selectable, and this rule has nothing to break.

**Printed with the table, not gating:** for every reading that is not `supported`, the coverage
and median half-width of the plug-in interval (section 6 of plan-fable: the experimental readings
are measured); for the lead and every gated candidate, `Tw`'s rejection share and the coverage of
the lead and of candidate 6 split by `Tw`'s outcome; lead/W's relabelled replicates (share,
coverage, half-width), as rev 4.1's variant was; the ATT readings under X151-F4; `mix6` and
`mix30` under X151-F5 when option (i) holds; and each G4 mutation of section 8 as a reading at its
witness. A mutation is the lead with one component swapped, computed from the stored scalars: raw
`J` for `K` and the total mass for the arm mass (K0 for Ktest) at `ctk4_equal40` ATE, V0 for V3
and the df gate removed at `re+_fewlarge` ATE, `Krho_ik - 1` for `Krho_ik - 2` at
`ltmle_re+_ltmle5` contrast, the label reading `Tw` (F3's label) at `re_lnorm1_J30` EY1 and EY0, no
condition at `ltmle_iid_giant0.5` contrast (floor 4), and `sum w` for `sum w^2` at
`iid_w10_equal100` ATE. Each prints its supported share, coverage and SE ratio over the supported
replicates, G1's reading, whether it fires as section 8 defines it, and which clause fired (both
sides of G1's band are read; design review 1 of `d2/`, findings 2 and 3). Section 8's powers are
recomputed from these readings.

**Expected outcome** (section 3's readings; probabilities are exact binomial, with D1's
uncertainty carried by a Jeffreys posterior where stated).

- **`ct_geom_J50` EY0 is the reading most likely to send D2 back to plan review.** On D1's draws
  the lead supports `ct_geom_J50` EY1 and EY0 in 131 of 2,000 replicates (the draws whose arm
  counts reach 15) and covers 0.954 and **0.893** there (EY0's 99% upper end 0.951, SE ratio
  0.946). Both pass 2(b) at n = 131 because its coverage clause has no power there. At R = 8,000
  (about 524 supported) the clause fails with probability 0.80 at a true coverage of 0.893, 0.62
  at 0.90 and 0.32 at 0.91; under a Jeffreys posterior on the 117 covered of 131 the predictive
  probability that EY0 fails is about **0.65**, and EY1's about 0.03. This is coverage of a
  `supported` label conditional on the design, with no test involved: if it fails, it is a real
  failure of the lead, and the cell fails. No clause is written for it. If it fails, rev 6 starts
  from an owner diagnosis of the cluster-level arm means at random sizes (in the manner of X151-F4
  and X151-F6: the curve's variance against the Monte Carlo SD on those draws), not from a rule
  written around the cell.
- Elsewhere the lead passes rules 1 and 2 on D1's own draws re-read with the fixes, except `mix6`
  ATE (SE ratio 0.918), which (D-f) takes out of the gates under options (i) and (ii) of decision
  (a) and which fails the lead under option (iii). The stand-in for `Tw` is the one difference
  from D2's reading (section 3, A).
- The thinnest 2(a) margin is `iid_giant0.3` ATE: 1.074 (1.041, 1.109) in D1, 1.102 at R = 1,000 in
  the pilot. The SE ratio's SD there is about 0.013 at R = 4,000, so it reads red (lower end above
  1.07) with probability about 0.03 at a true ratio of 1.08, 0.14 at 1.09 and 0.38 at 1.10. V3
  differs from today's there, so (D-c) does not apply. If it reads red, the lead fails there and
  D2 says so; no rule is written around it. `re+_fewlarge` ATE reads 1.052 (1.033, 1.072) at
  R = 12,000 (SD about 0.008), red with probability about 0.01 at the pilot's 1.073.
- The raised R adds power on the raised cells' other readings too. At `ct_geom_J50` ATE about
  7,400 of 8,000 replicates are supported (a share near 0.93, so 2(b)); at `re_lnorm1_J30` ATE
  about 14,800 of 16,000, at a share of 0.93 to 0.94, close to the 0.95 switch to 2(a) and G1
  (which reading applies is fixed by the share D2 measures, and either is declared). At those
  counts 2(b)'s coverage clause (upper end below 0.935) fails a true coverage of 0.92, 0.925 and
  0.93 with probability 0.99, 0.79 and 0.20 at 7,400 supported, and 1.00, 0.99 and 0.44 at
  14,800, where at D1's R it had little power. The D2 smoke reads 0.959 and 0.962 there, so the
  risk is low; no threshold changes.
- **The lead's overall pass probability is about 0.2 to 0.35.** `ct_geom_J50` EY0 alone caps it
  near 0.35 (1 - 0.65); EY1 (about 0.03 to fail) and the `iid_giant0.3` 2(a) margin (0.03 to
  0.38 to read red) bring it to about 0.2 to 0.35. The D2 smoke reads EY0 and EY1 at 0.925 on 67
  supported draws. "None passes" is the likelier outcome, and the plan's response to it is
  declared above and below: the table returns to plan review.
- `re+_equal100` has no pilot reading. V3 is today's variance there, and at equal masses
  `Krho_ik = J` = 100, so every candidate's interval is today's normal interval: candidates 1 to 7
  read the same. A conservative red goes to (D-c) as today's reading, owned by X151-F6; an
  anti-conservative one fails every candidate alike, so D2 selects nothing, and its owner row is
  a new X151 finding filed on the reading (today's equal-mass variance under a correlated
  treatment slope). Expected: calibrated, as `re_equal100` reads in D1.
- The controls fail: today (88 readings in D1), candidate 6 at `re+_fewlarge` (0.911),
  candidate 5 at `ltmle_re+_ltmle5` (0.923; the coverage floor needs an observed 0.931; it fails to
  fail with probability up to about 0.4, above). F3 fails at `re_lnorm1_J30` under 2(b): on the
  pre-D2 check its supported draws cover 0.853 and 0.833 at SE ratios 0.746 and 0.692, and at
  about 500 supported draws the SE ratio's 99% upper end is about 0.84, below 0.93, with
  certainty. F3 at 0.01 reads "unmeasured" there.
- `iid_mix30` reads about 0.92, 0.90, 0.94 for every candidate. `ctk12_equal40` and
  `ctk36_equal40` read `supported` ATE at 12 treated clusters and `few_cluster_plugin` at 4
  controls.

If no candidate passes, nothing is implemented, the D2 table goes back to plan review, and no
cell is rerun or rule reread to change the outcome. The chosen candidate, its D2 table and section
8's derived R go into plan rev 6, which a narrow repeat review reads before implementation.

**Cost.** 207,600 fits. D1 measured 0.142 CPU-seconds a point replicate, 0.101 an LTMLE and 0.160
a JK1 one, and 1.11 wall over CPU on four jobs (`d1/declaration.md`, "Cost, restated"); D2 adds
`Tw` and drops the 165 per-candidate readouts. At D1's rates: 187,600 point fits (7.4 CPU
core-hours), 16,000 LTMLE (0.45) and 4,000 JK1 (0.18), about 8.0 CPU core-hours and 9 core-hours
of wall, on two runner threads (`d2/declaration.md` records the smoke's rate).

## 4a. D2 outcome (rev 6)

**Decisions.** Eric answered on 2026-12-09: (a) option (i), (b) `lead`, (c) both
(`d2/decisions.json`). `d2_select.py`, run once from plans `60911f8c` on the merged shards (every
unit from RUN `f66e5f82` at cleverly `7fec4e78`, seed prefix `d2:`), wrote
[d2/result/d2_select-output.txt](d2/result/d2_select-output.txt) and `d2_select.json`.

**Selected: the lead.** It passes rule 1 (label agreement 0.9998 at the minimum; V3 equals the
library's variance to 1e-15 wherever rule 1 reads it) and fails no rule-2 reading (score 56, four
(D-c) readings). lead/W also passes (score 55) but is not selectable under (b). F3 fails four:
`re_lnorm1_J30` EY1 and EY0 under 2(b) (coverage 0.850 and 0.840 at SE ratios 0.759 and 0.751),
`ct_lnorm1_J30` ATE unmeasured, and `ltmle_re_lnorm1_J30` EY(always). Today's rule fails 74. Under
(a)(iii) nothing passes, as declared. No rule is changed from rev 5.1's statement of the lead.

**The readings rev 5.1 named as risks.**

- `ct_geom_J50` EY0, the likeliest failure (section 4, "Expected outcome"), passes 2(b): the
  lead supports it in 0.063 of 8,000 replicates (about 500) and it covers 0.946 (0.915, 0.969) there,
  EY1 0.932 (0.898, 0.958); the plug-in on the rest covers 0.952 (EY0) and 0.949 (EY1). No owner diagnosis
  follows; the registered study reads it again at its own R.
- `iid_giant0.3` ATE reads conservative, 1.063 (1.033, 1.096), coverage 0.968; `re+_fewlarge` ATE
  reads calibrated, SE ratio 1.046 (1.028, 1.065), coverage 0.986 (rev 5.1 expected the
  conservative reading; both pass).
- `re+_equal100` reads calibrated (ATE 0.949), as `re_equal100` did in D1; no new finding.
- The (D-c) readings, today's variance to 1e-15: `iid_floor9` and `iid_floor10` ATE (SE ratio 1.126
  and 1.128, owned by X151-F3) and `ct_equal40` ATE (1.109) and `ctk12_equal40` ATE (1.172 (1.138, 1.206), coverage 0.980), both
  X151-F6. Under decision (c) they ship `supported` with the docs line of section 10, whose X151-F6
  range is therefore 7% to 17%, not 7% to 14%.
- X151-F6's blocker reading, `ct_equal40` EY0, passes under the lead: 0.954 (0.944, 0.962) over its
  supported replicates (share 0.914), EY1 0.945. The arm-count df lifts it, as rev 5.1 expected.
  Under today's rule D2 moves the shortfall to EY1, 0.925 (0.914, 0.936), so
  the undiagnosed part of X151-F6 (coverage not rising with the SE under today's reference) stays
  open as a finding. After the registered study reads the arm means on the lead, this thread
  proposes, through a findings edit, that X151-F6 drop to minor (conservative side only, documented);
  until then it stays a blocker.
- (D-f): `iid_mix6` ATE covers 0.946 at SE ratio 0.902 (0.874, 0.931); `iid_mix30` ATE 0.918, EY1
  0.910 at SE ratios 0.884 and 0.877, EY0 0.950. These are X151-F5's red cells. They are `supported`
  intervals below X151-F5's bar under the lead too, so X151-F5 keeps blocking the release after this
  fix merges. It gets its own fix plan, `fixes/F5/` (to be opened by this thread; the fix table's
  row 1b to be split so X151-F5 has its own line), not part of this change. The F1 PR body states
  that F1 leaves `supported` intervals below X151-F5's bar (`iid_mix30` ATE 0.918, EY1 0.910).
- (D-b): the clustered ATT stays `experimental` (X151-F4). Under the lead its supported readings
  cover 0.937 to 0.972 (`ct_equal100`, `ct_equal40`, `ctk20_equal40`, `iid_mix30`,
  `ct_geom_J50` 0.952 on 6% supported); `mix6` ATT,
  read on the plug-in, covers 0.837. X151-F4 is handled with X151-F5 (`fixes/F5/`), since `mix6` is
  the witness of both.

**Controls.** Every declared control failed as it should: today, F3/0.01 (unmeasured at
`re_lnorm1_J30`), rT (rev 4) at `ltmle_re+_ltmle5` (0.924, lower end 0.913), no gate at
`re+_fewlarge` (0.912). "Controls that did not fail: none."

**G4 mutations at their witnesses (D2).** All fire except `sum w` for `sum w^2`, which was declared
a unit witness only (coverage 0.940, SE ratio 0.972 at `iid_w10_equal100`, as section 8 expects).

| mutation | witness | D2 reading | registered R | predictive power |
| --- | --- | --- | --- | --- |
| raw `J` for `K` | `ctk4_equal40` ATE | coverage 0.890 (0.871, 0.908), SE ratio 1.669 | 2,000 | 1.00 (coverage clause alone) |
| total for arm mass | same | same | 2,000 | 1.00 |
| V0 for V3 | `re+_fewlarge` ATE | SE ratio 0.902 (0.887, 0.918) | 12,000 | 1.00 |
| df gate removed | `re+_fewlarge` ATE | coverage 0.912 (0.905, 0.918) | 12,000 | 1.00 |
| `Krho_ik - 1` | `ltmle_re+_ltmle5` contrast | coverage 0.924 (0.913, 0.934) | **24,000** | 0.94 |
| label reads `Tw` | `re_lnorm1_J30` EY1, EY0 | 3.2% and 3.0% supported, coverage 0.850 and 0.840 | 8,000 (the cell's R below) | at least 0.96 |
| no condition | `ltmle_iid_giant0.5` contrast | 0.939 supported, SE ratio 1.205 (1.149, 1.267) | 2,000 (rev 6.1) | 0.99 (0.90 at 1,000) |

The `Krho_ik - 1` witness is the one section 8 left to D2. Its true coverage sits just above
0.92, so its fire probability does not rise steadily with R. Under a Jeffreys posterior on D2's
3,696 covered of 4,000, the probability that the coverage lower end falls below 0.92 or the upper
end below 0.935 is 0.88 at R = 4,000, 0.77 at 8,000, 0.90 at 16,000, 0.925 at 20,000 and 0.94 at 24,000
(plan-review-4 confirmed at 400,000 draws). The registered witness runs at R = 24,000, fixed here
before any registered replicate, 20,000 LTMLE fits more than section 8's cost line, which adds about 0.6
core-hours (0.109 CPU-seconds a fit, measured) and is included in its total of about 9.2 (rev 6.1). Its boundary replicates (36 of 4,000 in D2, where the library withholds its variance)
count as not covering, as section 8's G4 reading over all replicates already reads a withheld
replicate. Moving it to a unit
witness alone would lose the only check that the `- 2` convention matters on a library fit.

**Section 8 inputs fixed by D2** (these replace the corresponding text of section 8 where they differ).

- G2 is D2's list, unchanged: no G2 design is `supported` in any D2 replicate under the lead. G3 adds
  `iid_mix6` ATE (supported 0.998) under option (i).
- **Reading type is fixed by D2's supported share, never by the registered run's.** Fixed-size
  cells: at a share of at least 0.95 a reading is read over all replicates, a replicate that is not
  supported counting as not covering and left out of the SE ratio; from 0.5 to 0.95 over its
  supported replicates with the SE ratio as `1/sd(z)` (section 8's random-size form). Random-size
  cells supported in at least half their D2 replicates are read over their supported replicates
  with `1/sd(z)`, whatever the share, as section 8 says. Any reading below 0.5 is a safety cell
  (supported coverage's upper end at least 0.935, share reported). This reads the partly supported
  fixed-size cells: `ct_equal40` EY1 and EY0 (0.914) and `cv_fewlarge` ATE (0.817) on supported
  replicates, `cvp_equal12x15` ATE (0.990) over all.
- **Random-size R** (smallest multiple of 400 giving 4,000 expected supported replicates, from D2's
  shares): `iid_geom_J20` ATE (0.912) 4,400; `iid_lnorm1_J20` ATE (0.731) 5,600; `iid_lnorm1_J30` ATE
  (0.931) 4,400 and EY (0.501) 8,000; `iid_lnorm1_J50` EY (0.918) 4,400; `iid_invN_lnorm1.5_J50` EY
  (0.805) 5,200; `re_lnorm1_J30` EY (0.500) 8,000, which also carries the `Tw`-label witness;
  `iid_lnorm1.5_J50` ATE (0.764) 5,600; `ct_geom_J50` ATE (0.933) 4,400; `ltmle_iid_lnorm1_J30`,
  `ltmle_re_lnorm1_J30` and `jk1_iid_lnorm1_J60` 4,400. A cell takes the largest R any of its
  readings needs.
- **Safety cells** (D2 share below 0.5), R = 4,000 unless another reading of the cell needs more: `iid_lnorm1.5_J50` EY (0.331), `iid_unif2_18_J10`
  ATE (0.295), `ct_lnorm1_J30` and `ct+_lnorm1_J30` ATE (0.10, 0.11), `ct_geom_J50` arm means and ATT
  (0.063; the cell runs at 4,400 for its ATE, about 280 supported), and the pooled `iid_geom_J20` and `iid_lnorm1_J20` arm means.
- **The pooled safety reading (rev 6.1).** The four `iid_geom_J20` and `iid_lnorm1_J20` arm-mean
  readings are not read one by one: their supported replicates are pooled into one safety reading
  (supported coverage's upper end at least 0.935), about 452 supported replicates at the
  registered R. It gates. D2's pool reads 162 of 174 = 0.931, below the 0.935 bar, so the
  declaration's forecast carries it explicitly: 0.99 at D2's point, 0.88 posterior predictive. The
  bar does not move. If it reads red, G1 fails and the red is diagnosed under X151-F1: the
  `supported` label of those replicates is this fix's rule, so a pooled coverage below 0.935 is
  F1's to explain (a label too generous at J = 20, or a coverage the variance does not reach),
  never a rerun.
- **The JK1 cell (rev 6.1).** `jk1_iid_lnorm1_J60` gates on its label and its G3 supported share
  only. Its calibration readings are printed under X151-F2 (the replicate-weight variance), which
  owns them: D2's EY1 sits where no R gives a stable verdict (0.73 at 4,400 and 0.99 only at 8,800
  at D2's point), and a JK1 coverage is X151-F2's subject, not this fix's.
- **The at-risk route (rev 6.1, decision (c)).** Nine readings read above 1 in D2 on a variance
  that is not today's, so (D-c) does not cover them, and their pass probability falls as R
  rises (a large run reads a true ratio above 1.07 as red): `iid_lnorm1_J30` ATE, EY1 and EY0,
  `cv_fewlarge` ATE, `ltmle_re_lnorm1_J30` contrast and `never` arm mean, and the ATE of
  `iid_fewlarge`, `re_fewlarge` and `iid_giant0.3`. A red reached only through the SE ratio's lower
  end above 1.07, with the coverage lower end at least 0.92, is published as "conservative by up
  to X%" and reported under X151-F6 (the conservative-variance row); it does not fail G1. Their
  coverage and anti-conservative clauses gate in full. R is not raised for them and no band moves.
- `iid_pois20_J100` runs at R = 8,000 (rev 6.1): its EY1 reaches 0.99 at D2's point from 5,200.
- `re+_fewlarge` ATE reads calibrated in D2 (1.046); section 8's "publishes as conservative" is
  replaced by "publishes as calibrated or conservative, whichever the run reads".
- `cv_fewlarge` ATE reads 1.083 (1.046, 1.123): V3 differs from today's there, so (D-c) does not
  apply, and it reads red on the conservative side with probability about 0.1 at the registered R.
  It is one of the nine at-risk readings: a conservative red is reported under X151-F6 and does
  not fail G1 (rev 6.1). Any other red goes to diagnosis, never to a rerun.
- The declaration prints, not gates, `iid_mix6` and `iid_mix30` as calibration readings with X151-F5
  as their red-cell owner, and the ATT readings with X151-F4.

## 5. Code

**New in `inference/cluster.py`.** `effective_clusters(cluster, *, weights, rows, strata, centring,
curve, arms) -> EffectiveClusters(count: int, effective: float, df_count: float,
largest_share: float, inflation: float, within_p: float)`: the label count `K` (K0, or the arm
count where Ktest's gate fires; `arms` the per-row arm codes of section 3's family table), (E5)'s
`I`, `Tw`'s p-value and `Kdf`, over the positive-mass clusters of the rows an estimate reads, the
minimum over baseline strata as `fewest_clusters` takes it, computed once per fit, estimate and
rows mask in `ClusterReference` (`influence.py:660-731`), in `O(n + J)` with `bincount` passes.
`Krho_ik` is (E4)'s `O(J)` closed form on `q_g + rho_hat (m_g^2 - q_g)` with the curve's ANOVA
ICC. For a vector estimate each coordinate's curve gives its own `Tw` and `Kdf`, and a joint
reading (a band, a Wald test) takes the smallest `Kdf` (convention). Target: under 50 ms at
n = 1e6, J = 1e5, recorded in the PR as a benchmark. `influence_variance(ic, cluster,
centring=None)` (`cluster.py:136-166`) and `influence_covariance` (`:361`) apply V3 after the
re-centring of section 2; `centring` is the per-row centring mass: the weights; the treated
weights for `att` and the reference arm's for `atc`, as `tmle.py:930-948` builds them; subject
weights for LTMLE; the total weight for MSM, structural and blip coefficients.
`cluster_inference_status(effective, *, minimum)` (`:676-750`) and `unmeasured_estimand_status`
(`:752-820`) read `floor(K + 0.5)` and `I`, never `df_count` or `within_p`;
`cluster_reference_df(effective) -> float | None` (`:875-930`) returns `max(Kdf - 2, 1)` when
`floor(K + 0.5) < 40` or `floor(Kdf + 0.5) < 40`, else `None` (the normal reference).

**Gate sites, switched to `K`:**

| sites | today | after |
| --- | --- | --- |
| `estimators/tmle.py:1429`, `:7766`; `longitudinal/estimator.py:5079`, `:5216`, `:5227`, `:5938`; `longitudinal/structural.py:1920`; `effect_curves.py:1896` | status from the raw count | from `K` (and `I`) |
| `influence.py:725-731`, `effect_curves.py:1899`, `longitudinal/estimator.py:5141`, `replicate.py:1197` (cluster branch) | `t(J - 2)` | `t(max(Kdf - 2, 1))`, float df |
| `estimators/tmle.py:9319-9328`, `longitudinal/estimator.py:5393-5400`, `influence.py:1351` | `floor_count: int` | renamed `effective_clusters: float` |
| `inference/results.py:250-266` | derived estimates compare `floor_count` with 40 | `floor(K + 0.5)` |
| `_support.py:577-585`, `:715-721` | `_dependence` tier from the raw count | from `floor(K + 0.5)` |
| `exposure_ranking.py:1016-1029` | `max_t` refusal reads `candidate_data.n_clusters` (not even positive-mass) | `K` of the candidate data; the text names both counts |
| `effect_curves.py:1270`, `:1383`, `:2046`; `estimators/base.py:2153` | few/clustered switch from `fewest_clusters` | `K`; `J` kept for display |
| `sensitivity/balance.py:996`, `balance_time.py:1452`, `validation/_weight_calibration.py:1059`, `validation/_weight_longitudinal.py:434` | `IW_MIN_CLUSTERS` (40) on `np.unique(cluster).size` | `floor(K + 0.5)`: a cluster-robust statistic on the normal reference, the same defect |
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
t({df:.1f})"; with an arm count, "the treated rows sit in {K_arm:.1f} effective clusters"; under
the condition, "one cluster holds {share:.0%} of the mass, more than a floor study measured".
Where `Kdf < K` sets the reference, on any label: "the influence curve is correlated within
clusters, and {Kdf:.1f} effective clusters carry its variance: the interval uses t({df:.1f})".
Rewritten to name `K`: `T_REFERENCE_BAND_REFUSAL` (`multiplier.py:218`), `FEW_CLUSTER_REFUSAL`,
`effect_curves.py:215` (`{reference_df + 2} clusters`) and `:1153`, the t-reference note, and
`sensitivity/_summaries.py:1162` (df as `:.1f`). A df in [1, 2) gives a heavy-tailed t; under the
lead it arises at one dominant cluster with a correlated curve, on a fit that can read
`supported`, and the text says the interval is wide for that reason.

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
`min(J - V, max(Kdf - 2, 1))` when `floor(K + 0.5) < 40` or `floor(Kdf + 0.5) < 40`. The status
withholds below `K = 3` and the reference is floored at 1, so a shown df is at least 1 and the
function cannot raise on a fit that shows an interval: `3 <= K <= V` (for example `K` = 4, V = 5)
gives `t(K - 2)` or withholds, tested. At equal masses it is `J - V` as
today. Only the learned-rule exemption reaches it: `cv_evaluation=True` is refused at unequal
denominator mass (`tmle.py:880-1000`).

## 7. Tests (cleverly-tmle, fast suite)

Each witness has a term that is nonzero at unequal masses (CLAUDE.md "Scientific changes"):

- (E1) as an exact trace: at sizes 1 to 6, weighted and not, `tr(Q Sigma)` for a diagonal `Sigma`
  equals `V (1 - 2 sum s t + sum s^2)`; today's factor misses it. (E5)'s `I^2` equals the same
  trace for V3 under `t` = the `sum w^2` shares.
- V3 equals the brute-force delete-one-cluster jackknife of `sum w D / sum c` (eq. 18) to 1e-12 at
  sizes 1 to 6, weighted, with `att` centring, and equals today's at equal masses with unequal
  weights inside clusters, also on a curve that does not sum to zero (the re-centring). Each
  estimand family of section 3 takes its declared arms or fallback.
- The Satterthwaite closed form equals the `J x J` matrix computation on random small designs,
  for `q_g` (K0) and for the random-effects shares (`Krho_ik`); at equal masses `Krho_ik = J` for
  any `rho_hat`.
- `K == J` at equal masses; S1's designs by hand (giant0.5 4.0, fewlarge 10.9, tenlarge 36.4); the
  B2 design (100 clusters of 100, one weighted 10) at 3.9; the strata minimum; zero-mass clusters;
  a float df through `scipy.stats.t`; `floor(K + 0.5)` at `K` = 8.5 (9) and 9.5 (10); Ktest's
  chi-square on a hand case, and its fallback below two multi-row clusters; the arm count on a
  two-arm design with 4 treated clusters of 40 reads 4 and is at most `min(J_1, J_0)` ((E7)).
- `Tw`: its statistic and reference on a hand case; singletons do not enter it (adding singletons
  with any curve values leaves `T` and the reference unchanged); one large cluster with a normal
  total gives `T/e` distributed about as `chi2_1` (a seeded check of the 0.999 quantile, with
  tolerance).
- The reference: `t(max(Kdf - 2, 1))`, so `Kdf` = 4.5 gives `t(2.5)` and `Kdf` = 2.2 gives `t(1)`;
  at equal masses the interval equals today's to 1e-12 whether `Tw` rejects or not; the normal
  reference needs both counts at 40 or more.
- Mutation witnesses, each failing under its mutation: raw `J` for `K` (4 treated clusters of 40
  read 40, `supported`); `sum w` for `sum w^2` (the B2 design reads 59.7, `supported`, at the
  normal reference); total for arm mass (the same `ctk` design reads 40 through K0); V0 for V3
  (its identity fails); without the condition, giant0.5 reads `supported` at the floor 4;
  `Krho_ik - 1` for `Krho_ik - 2` (a five-cluster design with a correlated curve reads a df one
  larger); the label reading `Kdf` (a fewlarge design with a cluster random intercept, where `Tw`
  rejects, reads `few_cluster_plugin` instead of `supported`).
- Labels: `3 <= K < floor` reads `few_cluster_plugin`, `K < 3` withholds, `I > 1.07` reads
  `few_cluster_plugin`, a near-equal design keeps today's label, the label is identical with `Tw`
  forced to reject and forced not to, fold-evaluated `3 <= K <= V` does not raise,
  `concentrated_psu_plugin` fires on a JK1 design with a dominant PSU and not at equal PSU mass.

## 8. Registered study `cluster-mass-concentration`

Declared in `tests/studies/` after rev 6, with D2's laws, designs and cells on fresh seed streams
(`SeedSequence([crc32("cmc:" + cell), rep])`), the chosen rule only, and its own Opus design
review. Mutation controls are alternative readings of the same fits. The cell lists below are those
section 3's readings give the lead; the declaration fixes them from D2.

- **G0 controls.** In the equal-size cells with row-level treatment the label equals the pre-fix
  label in at least 99% of replicates and every reading passes G1; V3 equals the pre-fix variance
  to 1e-12 in every replicate. Read by code. If Eric adopts decision (c) for this study, D2's
  reading (D-c) applies here as declared: a G0 or G1 reading on the pre-fix variance (to 1e-12 in
  every replicate) that fails only on the conservative side of the SE-ratio clause is today's
  reading, printed as "today's reading, owned by X151-F3" or "X151-F6", and it is not a gate of
  this study, which tests the change and not today's estimator; the coverage clause and the
  anti-conservative side gate in full. If he does not, those readings gate as G1 reads them.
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

  fewlarge `re+` is read by the same test. Without the df gate it fails: the SE is not short
  (ratio 1.05), the df is (K0 = 10.9 gives `t(8.9)`, while the correlated design carries
  `Krho_ik` of about 4.5, (E6)), and D1 covers 0.911. Under the lead the reference is
  `t(max(min(10.9, Krho_ik) - 2, 1))`, and D1's draws re-read cover 0.987 (99% lower end 0.984) at
  SE ratio 1.052 (1.033, 1.072), a conservative reading. It publishes as one, with a line that the
  interval is wide because few large clusters carry a correlated curve. A red reading there goes to
  diagnosis, never to a rerun.
- **G2 concentration, per floor family.** At the point floors (8 and 9; arm means and ATT 15),
  giant0.5, giant0.7, giant0.9, `att` concentration, `ctk` with k = 4 and 6 (of 40 and of 100),
  `ctk36` (4 control clusters), `ct` and `ct+` on fewlarge, `ct+` on giant0.3, and the weighted-10
  designs are not `supported` in at least 99% of replicates (D1's draws under the lead: none
  supported in any). At the LTMLE floors (4 cross-fitted, 6 in-sample), giant0.5 is not
  `supported` in at least 99%: the condition withholds it ((E5): `I` = 1.22), not a floor, and no
  floor value moves. `ltmle5` (`K` 4.5, `I` 1.016) is `supported` at the floor 4 and is a
  calibration cell. A rule without the condition reads giant0.5 at the floor 4 at SE ratio 1.22,
  wholly above the band. The JK1 giant reads `concentrated_psu_plugin` in at least 99%.
- **G3 specificity.** giant0.1, giant0.3, fewlarge, tenlarge, `slack10`, `ctk` k = 20, the floor
  cells and `ltmle5` read `supported` (ATE) in at least 99%; Poisson J = 100 and geometric J = 50
  in at least D2's share minus 0.05. `mix6` joins G3 under option (i) of decision (a) (its label
  is `supported`) and G2 under option (ii). Under option (i) the study also reads `mix6` and
  `mix30` as calibration cells and publishes their red readings as red cells with X151-F5 as the
  owner row (studies.md "Red cells"), not as G3 label readings only: the shipped library keeps
  `supported` there (`mix6` ATE at SE ratio 0.918, `mix30` EY1 covering 0.904 on a probe of
  R = 1,000) while X151-F5, a blocker, is open.
- **G4 mutation controls, each must fire.** Each mutation swaps one component and keeps the rest.
  It fires when, on its witness, the mutated rule reads `supported` and the reading fails G1, or
  its coverage upper bound is below 0.935. G1 is read as for a calibration reading: over all
  replicates (a withheld replicate does not cover) when the witness is `supported` in at least 95%
  of them, and over its supported replicates when it is `supported` in at least half; either way
  both sides of the band count, so a mutated reading that is too wide fires as one that is too
  narrow does. Below half, the supported replicates are read on the anti-conservative clauses only
  (coverage upper end below 0.935, SE-ratio lower end below 0.93, coverage lower end below 0.92).
  `d2_select.py` prints which clause fired. This reading of the mutations is declared before D2's
  first replicate (D2 design review 1, findings 2 and 3); it moves no threshold. The declaration
  recomputes each power from D2's readings at the witness's R and requires at least 0.90.

  | mutation | witness | mutated reading | R | power |
  | --- | --- | --- | --- | --- |
  | raw `J` for `K` | `ctk` k = 4 of 40, ATE | `supported` (`J` = 40). `Tw` rejects in about 37.5% of ATE draws, so the gate does move the df there. D2 smokes at R = 400 read coverage 0.925 (0.885, 0.955) and 0.900 (0.855, 0.935), SE ratio 1.62 (1.42, 1.84) and 1.56 (1.38, 1.78): the mutation fires on the too-wide side of the band (SE-ratio lower end above 1.07) as well as on coverage. D1's 0.895 had no gate and is not this mutation's reading | 2,000 | set from the coverage clause (its target failure, coverage lower end below 0.92 or upper end below 0.935) at D2's coverage, by the declaration; the too-wide clause is printed, not counted |
  | total for arm mass | `ctk` k = 4 of 40, ATE | `supported` (K0 = 40); reads as raw `J` | 2,000 | as above |
  | V0 for V3 | fewlarge `re+`, ATE | SE ratio 0.907 (0.891, 0.924) (D1) | 12,000 | 1.00 |
  | the df gate removed | fewlarge `re+`, ATE | `supported`, `t(8.9)`, coverage 0.911 (D1) | 12,000 | 1.00 |
  | `Krho_ik - 1` for `Krho_ik - 2` (rev 4's convention) | `ltmle_re+_ltmle5`, contrast | coverage 0.923, 99% lower end below 0.92 (D1) | 4,000 | from D2 |
  | the label reads `Tw` (F3's) | `re_lnorm1_J30`, EY1 and EY0 | supported share 3%, coverage 0.853 and 0.833, SE ratio 0.746 and 0.692 (pre-D2) | from D2 | coverage clause alone, true 0.85: 0.75 at 4,400, 0.96 at 8,000 |
  | no condition | giant0.5 LTMLE, floor 4 | `supported` in about 93% (Ktest's fallback arm count rounds below 4 in some draws), so G1 is read over the supported replicates: SE ratio 1.22 (G2 above), 1.23 (1.11, 1.38) and 1.30 (1.16, 1.45) on D2 smokes at R = 400, too wide | 2,000 (rev 6.1) | 0.99 from D2 (0.90 at 1,000) |
  | `sum w` for `sum w^2` | none | weighted-10 at ICC 0.05: coverage 0.947, SE ratio 0.989 | | unit witness only |

  With the condition kept, raw `J` no longer fires at giant0.5 (`I` withholds it), and with the gate
  kept it no longer fires at the correlated fewlarge (the gate's df sets the reference there, not
  `K`), so its witness is `ctk` k = 4. V0 fires at the correlated fewlarge through its SE ratio.
  The `Krho_ik - 1` mutation's power is set from D2's reading, because its D1 margin is small: it
  fires only when the coverage's lower end falls below 0.92, and at R = 4,000 its point reading
  0.923 sits close to that. If D2 puts its power below 0.90, the declaration raises the witness's
  R or moves the mutation to the unit witness of section 7, and says so. The ANOVA-for-`Tw`
  mutation of plan-fable is not declared: under the lead a gate's false rejection only widens a
  df, which G1 cannot see, so the unit test of `Tw` carries it. The `sum w` mutation is
  calibration-neutral: V3's leverage already corrects the weighted cluster, so `sum w^2` governs
  the label (3.9 effective clusters, not 59.7), not the coverage; the section 7 unit witness
  carries it, and the declaration says so.
- **Sizing.** The SE ratio's SD is about `sqrt(0.55/R)` (0.0117 at R = 4,000; 99% half-width 0.030).
  - Fixed-size calibration cells: R = 4,000. At a true ratio of 1 a reading passes with
    probability 0.9997 (calibrated 0.999). Up to 1.07 one of the two readings passes with
    probability at least 0.995: at 1.03 calibrated 0.77, conservative 0.46; at 1.035 0.62 each; at
    1.05 0.17 and 0.93; at 1.06 0.04 and 0.99. V3's pilot ratios run 1.0 to 1.06, so which reading
    a cell publishes near 1.035 is close to a coin flip; both are passes, and the docs word a
    mixed table as "calibrated, or conservative by up to 7%". R = 4,000 reads a true 1.10 as
    conservative with probability 0.60.
  - Coverage: at 0.95 the floor clause passes with probability 1.0000 at R = 4,000, and so at
    fewlarge `re+` under the lead (D1's draws: 0.987). R stays at 12,000 there: it powers the
    mutation controls witnessed there.
  - Random-size calibration cells: the smallest multiple of 400 giving 4,000 expected supported
    replicates (lognormal sigma 1 at J = 30: 4,400; sigma 1.5 at J = 50: 5,600; geometric: 4,000).
    Random-size cells supported in under half their replicates (uniform 2-18 at J = 10, 0.31;
    lognormal J = 30 under `ct+`, 0.10) are safety cells at R = 4,000: their supported coverage's
    upper bound is at least 0.935, and the share is reported.
  - Family: about 70 calibration readings (46 fixed-size: 23 fits, each estimand at its own floor;
    about 25 random-size). At 0.9997 each the family passes with 0.98 if independent, and the
    estimands of one fit are positively correlated. Rev 6.1 (study review 1, finding 1): R is
    sized per reading on the **point** probability, the probability of not reading red with the
    truth at D2's point, which only this run's noise moves and which R therefore controls. Every
    gating reading outside section 4a's at-risk route reaches at least 0.99 at D2's point, and the
    product of those point probabilities, the pool included, is at least 0.95 (the point family:
    0.973 at the registered R; its lowest terms `ct_equal100` EY0 0.994, `ct_geom_J50` EY1 0.992,
    the pool 0.991). The posterior predictive family, which also draws the truth from D2's
    posterior, is 0.39 over the 85 gating readings and the pool. It is published as the
    declaration's expected-red forecast, not used to size R: D2's own posterior width at R = 2,000
    is what no registered R removes (the predictive at 20 times R, printed beside each reading,
    shows that part), and an at-risk reading's pass probability falls as R rises. Its lowest
    terms: `iid_lnorm1_J30` EY1 0.86, the pool 0.88, `cv_fewlarge` ATE 0.89, `iid_pois20_J100`
    EY1 0.93. A red reading goes to diagnosis under its owner, never to a rerun.
  - Withheld and relabelled cells: R = 1,000; `ctk` k = 4 of 40 and the "no condition" witness
    `ltmle_iid_giant0.5`: 2,000 (rev 6.1).
- **Red cells** as studies.md declares them; no gate moves after the run. **Cost** (measured on
  the declaration at cleverly-tmle `a45a98ec`, 3 replicates a cell, one thread, 4-core cloud
  container; rev 6.1's R at `a8e33bfe`): 241,800 replicates, 196,600 point fits at 0.141
  CPU-seconds, 39,800 LTMLE fits at 0.109 and 5,400 JK1 fits at 0.170, about 9.2 core-hours in
  all. Four shards of 302, 303, 302 and 302 units (60,400, 60,600, 60,400 and 60,400
  replicates), 2.29 core-hours each, about 35 to 45 minutes on 4 cores (`runner-brief.md`).
  **Seeds** (rev 6.1): each replicate's `SeedSequence` spawns three children, for the draw's
  generator, the LTMLE law's seed and the point fit's fold seed.

## 9. Inventory and regeneration

After D2 selects the rule, before implementation review, a script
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

`inference.md` "Clusters", "Unequal cluster sizes" (rewritten on (E1) to (E8), the conventions of
section 2 and the consequences of section 1) and "Few clusters"; `natural-extension-verdicts.md`
row (g) (Hansen and Lee Assumptions 1 and 2, CSS, MNW; the bounded-size condition is checked through
`K` and `I`); `replicate-weights.md` "Conditions"; `cv-tmle.md` (fold df); `longitudinal-tmle.md`
"Clusters"; `data-design.md` (one sentence); `scope-and-refusals.md` (section 5's texts); whatever
`python -m tests.docs_impact` lists. "Unequal cluster sizes" states that few-large-cluster designs
with a correlated influence curve get a smaller reference df than `K - 2` (`Kdf`, (E6)), so their
intervals are wider while the label stays on `K`; that one dominant cluster with a correlated
curve gives a very wide interval (the reference falls to `t(1)`); that the label never reads the
correlation test, and why ((E8)); that a continuous exposure concentrated in a few clusters is not
seen by `K`; and, with their findings, three limits that are not this fix's: the clustered ATT is
`experimental` and can cover far below nominal (X151-F4), an arm whose inverse-propensity mass
sits on a few dozen rows gives a short SE with or without clusters (X151-F5), and under
cluster-level treatment at about 40 clusters today's SE is 7% to 17% too large (X151-F6; 1.17 at 12 treated clusters of 40, `ctk12_equal40`, in D2), while
its coverage does not rise with it (under the pre-fix reference `ct_equal40` EY0 covered 0.925 in D1 and EY1 0.925 in D2); and, under decision (c),
X151-F3's SE at about 100 rows, 10% to 18% too large. No plot, refutation,
validation or sensitivity operation changes its code path: each reads the estimate's interval,
label and reference, which change, and bands refuse at `floor(K + 0.5) < 40`. No new kind for the
capability sweep or the plot result matrix.

## 11. Steps

| # | step | delivers | where |
| --- | --- | --- | --- |
| 1 | oracle and library screens (done: `cand3.py` to `rank6.py`, the pre-D2 check, `d1lead.py`) | section 3's readings | cloud |
| 2 | D1 (done): no candidate passed | the D1 table | runner, 13 core-hours |
| 3 | plan rev 5 and its narrow review (done), rev 5.1 (this); Eric's decisions (a) to (c); X151-F4 to F6 filed | the D2 declaration's inputs and owner rows | cloud |
| 4 | `d2/` (D1's driver with the stored fields of section 4, four cells and the raised R; `family.py` with `Tw`; `rules.py` with the seven candidates and the G4 mutations; `d2_select.py` with (D-a) to (D-f)); smoke with (D-b)'s assertions; commit before the first replicate; `decisions.json` committed before any D2 unit file is read | the D2 declaration | cloud |
| 5 | D2 run and selection | the chosen rule and its table | runner, about 9 core-hours |
| 6 | plan rev 6 from D2's table, narrow repeat review | the decision fixed in the plan | cloud |
| 7 | inventory (section 9) | the move list | cloud, under an hour |
| 8 | code and tests (sections 5 to 7) | the implementation branch | cloud |
| 9 | implementation review | | cloud |
| 10 | registered study: declaration, design review, run | the registered artifact | runner, about 9.2 core-hours (4 shards of 2.29) |
| 11 | regenerate the studies step 7 lists, once | updated artifacts | runner |
| 12 | docs, docs-impact, PR (body states the X151-F5 cells left below the bar), CI, admin merge | | cloud |

## 12. Open questions, with recommendations

1. **One dominant cluster with a correlated curve.** Under the lead `re+` giant0.3 stays
   `supported` and covers 0.993 at a half-width of 10.7 Monte Carlo SDs (the design df's covers
   0.988 to 0.993 at 2.0), because `Kdf` falls to about 2 and the reference to `t(1)` ((E6)). No
   rule fails and G1 cannot see the width. The alternatives read the test in the label (lead/W,
   F3) and so select short intervals on the draws they keep ((E8)). It is part of decision (b);
   D2 prints lead/W's relabelled draws; the docs say so (section 10).
2. **Coverage given the gate's outcome.** Where `Tw` does not reject at a correlated cell, the
   lead's interval is the gate-free one on draws whose V3 is small (0.81 at `re_lnorm1_J30` arm
   means, about 5% of their supported draws). This is not a label's promise ((E6)); D2 prints it,
   decision (b) shows it, and no rule reads it.
3. **The floor cells' SE ratio** (1.12 to 1.15 on library fits at 90 and 100 rows) is X151-F3, and
   cluster-level treatment's (1.07 to 1.14 at 40 clusters) is X151-F6. D2 reads both under (D-c);
   the registered study does if Eric adopts decision (c).
4. **If D2 finds no candidate passing**, the D2 table goes back to plan review. Three families have
   now been tried (design counts and leverage-weighted variances; the IK df with an ANOVA pretest;
   correlation-driven labels), and the remaining failures that the readings show are not
   cluster-mass defects (X151-F4 to F6). No fallback is written in advance; section 4's
   "Expected outcome" names the likeliest failing reading (`ct_geom_J50` EY0) and where rev 6
   would start from it.

## Decisions for Eric

Three new decisions and rev 4.1's three, which stand. (a) and (b) fix what gates D2 and which
candidates it may select; `d2_select.py` applies every option as declared, so the D2 code is
committed before the first replicate, and Eric's answers are committed in `d2/decisions.json`
before anyone reads a D2 unit file (the script refuses a full selection until then). (c) fixes
how the registered study reads the conservative side; D2 applies (D-c) under either answer. Each has a recommendation and the line of evidence
behind it.

**(a) The row-sparse arm: how `mix6` and `mix30` are read.** `mix6` (propensity 0.9 in 6 of 100
clusters) and `mix30` (in 30) share one mechanism: an arm's inverse-propensity mass sits on a few
dozen rows, and the influence-curve variance is short (X151-F5, a blocker). On the same draws
`mix6`'s SE ratio is 0.933, 0.940, 0.917 (ATE, EY1, EY0) with the cluster id and 0.942, 0.945,
0.913 without it. Under the lead, `mix6` ATE is `supported` and covers 0.951 on its `t(8.8)`
reference, so its red is on the SE ratio: 0.918 (0.892, 0.947). It is the lead's one D1 red.
`mix30` is `supported` today and under every arm-aware rule, and covers 0.920, 0.904, 0.941 at SE
ratios 0.92, 0.91, 0.95 (probe, R = 1,000). Three options:

- (i) Neither gates D2. Both are read and published as red cells with X151-F5 as their owner row;
  no new label rule. The shipped library keeps `supported` at `mix6` ATE and at `mix30` while
  X151-F5 is open.
- (ii) L3, an arm-mean floor for contrasts under cluster-varying assignment, an interim rule fitted
  to `mix6` and stated as such in the docs. It labels `mix6` ATE `few_cluster_plugin`, so no
  `supported` `mix6` reading is left to gate. It costs the lead's `supported` share (D1's draws)
  at `cvp_equal12x15` ATE (0.993 to 0.479), `cv_fewlarge` ATE (0.812 to 0), `ct_geom_J50` ATE
  (0.929 to 0.066), `ct_equal40` ATE (1.000 to 0.913), `ct_lnorm1_J30` ATE (0.125 to 0) and
  `ct+_lnorm1_J30` ATE (0.101 to 0); at 10 and 12 treated clusters of 40 the probes measure the
  interval it labels out as conservative (0.988 and 0.971). `mix30` (arm count 33) is not reached
  and is printed under X151-F5.
- (iii) Gate both as D1 did. Every candidate carries V3, and `mix6`'s SE is short with or without
  the cluster id, so no candidate passes and D2 ends with no selection. This is the reference
  point for (i) and (ii).

Both (i) and (ii) remove the lead's one D1 red from D2's gates: (i) by not gating it, (ii) by
relabelling it. **Recommendation: (i).** Evidence: no cluster label reaches the mechanism (the SE
ratios above with and without the cluster id), while L3's losses fall where the probes measure
conservative intervals. Its cost is the one stated in (i): `supported` labels on two short
intervals stay in the release while their blocker is open.

**(b) Few large clusters with a correlated curve: where the correlation goes.** All three options
carry V3 and the design count `K`; they differ in what `Tw`'s rejection does. Each is a candidate
of D2 (1 to 3), and the answer fixes which may be selected (section 4, "Candidates").

- (i) **The lead**: the label reads `K` only; where `Tw` rejects, `Krho_ik` lowers the df alone.
  `re+_fewlarge` is `supported` and covers 0.987 on D1's draws at a half-width of 3.6 Monte Carlo
  SDs, `re+_giant0.3` 0.993 at 10.7. At `re_lnorm1_J30` (pre-D2 check) its supported draws (49%)
  cover 0.969 and 0.956 at SE ratios 1.012 and 1.005. On the about 5% of them where `Tw` does not
  reject (102 and 91 draws) they cover 0.814 and 0.802. That is coverage conditional on a
  statistic of the data, which no Wald interval promises; it is not a label failure, because the
  label reads only the design, and in every replicate the lead's interval contains the one
  without the gate ((E6), "Why a gate on the df alone cannot lower coverage").
- (ii) **lead/W**: the lead, withheld where `floor(Kdf + 0.5) < 3`. At `re+_giant0.3` it withholds
  about 0.8 of the draws. Withholding is a status, so its label reads the test and keeps the draws
  on which `Tw` does not reject, which (E8) argues against.
- (iii) **F3** (plan-fable's rule): the label count falls to `Krho_ik` where `Tw` rejects, so
  `re+_fewlarge` reads `few_cluster_plugin` and `re+_giant0.3` is withheld on 82% of draws. At
  `re_lnorm1_J30` the draws it keeps `supported` (3%) cover 0.853 and 0.833 at SE ratios 0.746 and
  0.692.

Rev 4.1's decision 4 (the label at one dominant correlated cluster) is the same question and folds
in here. **Recommendation: (i), the lead alone selectable.** Evidence: the `re_lnorm1_J30`
readings above, where a label that reads `Tw` keeps `supported` on short intervals ((E8)); D2
measures F3's failure there at R = 16,000. Its cost: a `supported` interval that is wide where
few large clusters carry a correlated curve (3.6 and 10.7 Monte Carlo SDs), which the docs state,
and the 0.81 conditional coverage above, which D2 prints.

**(c) The conservative-side reading.** Where a candidate's variance is today's to 1e-12 in every
replicate, a conservative SE-ratio failure is read as today's, printed with its owner row (X151-F3
at the floor cells, X151-F6 elsewhere) and not gated; coverage and the anti-conservative side
always gate (section 4, (D-c)). It was written after D1's readings. The choice is whether it
applies to D2 only or also to the registered study, which would then ship `supported` intervals
at those designs with a documented conservatism: today's SE is 7% to 17% (1.17 at 12 treated clusters of 40, `ctk12_equal40`, D2) too large under
cluster-level treatment at 40 clusters (X151-F6) and 10% to 18% too large at about 100 rows
(X151-F3; 1.12 to 1.15 at floor9 and floor10 in D1 and the pilot). The coverage does not always
rise with the SE: at `ct_equal40` today's EY0 covers 0.925, whose 99% lower end is below 0.92, and
that coverage reading gates under (D-c); under the lead the arm-count df lifts the cell to 0.948
to 0.956. **Recommendation: both, with the docs line.** Evidence: V3 equals today's variance
there to 1e-15 (D1's rule 1 identity), so the reading cannot tell any fix from today's estimator;
floor9 and floor10 read 1.120 and 1.128 under V3 and under today's rule alike in D1.

1. **Few treated clusters and one dominant cluster lose `supported`** (rev 4.1). Fits whose
   treated (or control) rows sit in fewer effective clusters than the floor, and fits with one
   cluster above about 31% of the mass at any floor, read `few_cluster_plugin`, with a text that
   names the arm count or the share. Few treated clusters read `supported` today and under-cover
   (D1: `ctk4` 0.895 and 0.890), so that part is a safety fix; the arm count's plug-in covers 0.97
   to 1.00 there. The dominance part labels out fits that over-cover (giant0.5 at the floor 4:
   0.999 at SE ratio 1.22) on (E3)'s grounds and keeps their interval. **Recommendation: adopt
   both.** Evidence: D1's draws, re-read under the lead, read none of G2's designs `supported`.
2. **Uniform 2-to-18 sizes at J = 9 to 11 lose most `supported`** (`K/J` about 0.81; 11 under the
   default floor), which `few-cluster-point-estimands` measured as passing on the raw count; this
   plan does not re-credit that evidence to `K`, which would be a new floor study.
   **Recommendation: accept the uniform rule.** Evidence: D1 supports the ATE in 31% of draws at
   J = 10, covering 0.964 there, and its plug-in covers 0.965.
3. **`simultaneous_bands()` refuses at `floor(K + 0.5) < 40`**: 200 hospitals with lognormal
   sizes keep bands at sigma 1 (`K` about 80) and lose them at sigma 1.5 (`K` 18 to 53), as do 50
   clusters of geometric size (`K` about 26). **Recommendation: accept, with a line in the PR body
   for the merge review.** Evidence: the 40 was measured at equal sizes, and the same mass defect
   applies above the floor.
