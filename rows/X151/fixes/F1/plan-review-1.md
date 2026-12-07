# X151-F1 plan review 1 (Rev 1 of `rows/X151/fixes/F1/plan.md`)

Reviewer: Opus, 2026-12-06, at cleverly-tmle `7fec4e78`. Probes (numpy only, no library fits) are
in `/tmp/claude-0/x151-f1-review/` (`ratios.py`, `icc.py`, `mc.py`, `ik.py`).

## Verdict: revise

The direction is right: the gate reads the raw cluster count, and the count must take how the mass
is spread into account. The citations check out against the extracted texts, apart from one
conflation (B4). But the plan's single quantity `J* = (sum m_g)^2 / sum m_g^2` has three
problems. It is the most lenient member of the CSS `G*` family. Its weighted form is not `G*(0)`.
And the study it is checked against cannot see the case where it fails. Two probes would ship a
wrong label under the plan as written: a design with correlated scores and a weighted design. The
study gate also contradicts the plan's own predictions. Four blockers and six majors follow.

## Blockers

**B1. `J*(0)` is the optimistic end of `G*(rho)`, and S1's evidence against `G*_A` does not test
within-cluster correlation of the curve.** The plan rejects CSS's feasible `G*_A` because "S1
measured fewlarge as calibrated". But in S1's `re` law the random effect is on the outcome logit
and treatment is drawn per row. The ATE curve's residual term `H(A,W)(Y - Q)` has
`E[H | W] = 0`, so the random effect induces almost no correlation of the curve within a cluster.
`icc.py` (oracle nuisances, 4,000 clusters of 25) measures:

| treatment | ATE curve: design effect, implied ICC | `EY1` curve: design effect, implied ICC |
| --- | --- | --- |
| per row (S1's law) | 1.01, 0.000 | 1.96, 0.040 |
| per cluster (cluster-randomised) | 3.54, 0.106 | 3.33, 0.097 |

So S1's `re` cells are effectively `rho = 0` cells for the ATE. They say nothing about which
member of the `G*(rho)` family governs. When the curve is correlated within clusters,
`J*(0)` overstates the effective count. `mc.py` (mean of a one-way random-effects normal
variable, n = 2,000, R = 4,000, the cluster variance with its `J/(J-1)` factor):

| design | rho | J | `J*` | `G*(rho)` | SE ratio | coverage, normal | coverage, plan rule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fewlarge | 0 | 100 | 10.9 | 10.9 | 0.956 | 0.922 | 0.951 |
| fewlarge | 0.05 | 100 | 10.9 | 4.5 | 0.843 | 0.854 | **0.899, supported** |
| fewlarge | 0.20 | 100 | 10.9 | 4.2 | 0.841 | 0.855 | **0.904, supported** |
| lognormal sizes, J = 50 | 0.05 | 50 | 10.2 | 1.9 | 0.777 | 0.886 | 0.933, supported |
| equal100 | 0.2 | 100 | 100 | 100 | 1.00 | 0.950 | 0.950 |

Under the plan, a design with four large clusters and an ICC of 0.05 or more reads `supported`
on t(8.9) and covers 0.90: the defect this row exists to fix, in a design S1 did not draw. This
is CSS's own warning: "severe heterogeneity and substantial cluster correlation" give rejection
rates up to 30% (css.txt l.131-134). The same text (l.120-125) says heterogeneity also arises at
equal sizes from a cluster-level covariate. Treatment assigned per cluster is exactly that case,
and `J* == J` there by construction.

Required: replace the rationale of 2.1. Do not choose the quantity by convention. Put candidates
in the registered study and choose by a declared rule:

- `J*(0)`;
- `G*(rho_hat)`, with `rho_hat` the one-way ANOVA ICC of the curve, truncated at 0. MNW Section 7
  cites MacKinnon et al. (2022b) for computing `G*(rho)` for any rho. CSS (l.548-555) warn
  against `Omega_hat` built from residuals, because it makes the critical value depend on the
  statistic. A single scalar `rho_hat` softens that, and the study should measure it;
- CSS's `G*_A`;
- the per-arm mass versions of B2.

The study needs laws with a correlated curve: treatment per cluster, arm means under S1's `re`
law, and a cluster-level confounder.

**B2. The weighted `J*` is not `G*(0)`.** Sources-1 says "with weight mass in place of n_g", and
plan 2.1 says the same. Under `rho = 0`, CSS's `gamma_g = a'(X'WX)^-1 X_g' W_g Omega_g W_g X_g (X'WX)^-1 a`
is proportional to `sum_{i in g} w_i^2`, not to `(sum_{i in g} w_i)`. `sum m_g^2` with
`m_g = sum w` is the numerator of `G*_A` (rho = 1), so the plan's weighted formula belongs to
neither end of the family. Example (`ratios.py`): 100 clusters of 100 rows, one cluster with
weight 10, the rest with weight 1. Plan `J*` = 59.7, so the fit reads supported. `G*(0)` with
`sum w^2` = 3.9, so the fit should read experimental with t(2).
`docs/technical-reference/inference.md:494` documents `weights = 1/N_j` for the cluster-average
mean. That makes every mass 1, so `J* = J`, while the variance shares are proportional to
`1/N_j`, and the singleton clusters dominate. Required: either derive the weighted quantity from
the variance shares, or state why mass is the right object. Add a weighted cell and a mutation
witness (`sum w` in place of `sum w^2`). The replicate PSU path (major M4) inherits the same
choice.

**B3. The registered study's gate contradicts the plan's predictions, unless the variance's
known bias is corrected.** Write the curve's cluster sum as `S_g = A_g - s_g * sum_h A_h`, with
`s_g` the denominator-mass share. A one-line computation then gives
`E sum S_g^2 = sum v_g (1 - 2 s_g) + V sum s_g^2`. With independent, homoskedastic rows
(`v_g = s_g V`) this is `V (1 - 1/J*)`. So the SE ratio is `sqrt(1 - 1/J*)`: 0.954 at `J*` 11.1
and 0.866 at 4.0. That reproduces S1's "predicted ratio" column (0.953, 0.862, 0.698).

This is the theorem-grade reason `J*` matters. It is stronger than the citation of Hansen and Lee
(B4), and it should replace that citation. It also means that every cell 2.3 predicts as
`supported` near the floor (`giant0.3`, `fewlarge`, `J*` about 11) has a true SE ratio of about
0.95. At the R that `guide/studies.md` prescribes (pass probability 0.90 or more at ratio 1, about
R = 2,000 to 2,400), the 99% interval of the SE ratio will lie mostly below 0.93. The declared
gate "every cell that reads supported passes the SE-ratio band" then fails by design, or invites
a relabel that games it. S1 already shows `re_giant0.3` at (0.889, 0.998), wholly below 1, a
defect suspect under the anti-conservative clause.

Required: either replace the `J/(J-1)` factor in `influence_variance` with `J*/(J*-1)`, or more
generally divide by `1 - 2 sum s_g t_g + sum s_g^2`. That is exact under independent rows and
unchanged at equal masses, since the current factor is exactly `J/(J-1)` there. Or declare, before
the run, how the near-floor cells will be read. Section 2.4's argument against a correction
("se_lev fails at 0.9") does not apply: the gate withholds those cells anyway. The correction is
needed for the cells the gate passes.

**B4. Which parts are theorem and which are convention is not stated honestly enough.**

- Section 2.1 calls `G*(0)` "the Hansen and Lee quantity". `sum n_g^2 / n^2 -> 0` is their
  Assumption 1, eq. (4) (l.177-238). It is necessary for the WLLN under unstructured
  within-cluster dependence. Theorems 3 and 4 need Assumption 2 (6), `max n_g^2 / n -> 0`, a
  different and much stronger rate (l.367-376). `J* -> inf` does not imply it: clusters of size
  `sqrt(n)` give `J* = sqrt(n)` with `max n_g^2/n = 1`.
- The plan should say explicitly that the following are conventions:
  - comparing `J*` with floors measured at equal sizes (no source gives a finite `G*` threshold;
    sources-1 says so, the plan does not);
  - `t(J* - 2)` (CSS use `G*` as a diagnostic, not as a df; the moment-matched Bell-McCaffrey or
    Imbens-Kolesar df of the same variance under `rho = 0` is 8.9 for `giant0.5`, 18.6 for
    `giant0.3` and 10.9 for `fewlarge` (`ik.py`), so `J* - 2` is not that df);
  - `min(total, denominator)` for `att`/`atc`.

  The identity in B3 is the one exact result available, and it should anchor the text.

## Majors

**M1. Section 2.1 (att/atc): the denominator mass is right for the bias, not for the df, and
the question is wider than att/atc.** In the B3 identity, `s_g` is the share of the denominator
mass: treated mass for `att`, because the `-psi` term sits on treated rows only. The variance
shares `t_g` read every row the curve weights. So for `att` the bias uses treated-mass shares and
the df uses the curve's variance shares. `min(total, treated)` is a defensible conservative
convention, but it should be labelled one.

The same logic applies to ATE and to arm means. Take a cluster-randomised design with 4 treated
clusters out of 40 equal ones: `J* = 40` reads supported on the normal reference, yet the
treated-arm term lives in 4 clusters (CSS's equal-size heterogeneity). Recommend: for every
estimand, the minimum over the masses of the arms its curve reads, with a study cell of few
treated clusters at equal sizes. Longitudinal fits have the same issue with follower mass, and
`follow_share` already exists.

**M2. The callers are incomplete, and "switch the central functions" would break the structural
counts.** `fewest_clusters` is not only a gate:

- Structural counts that must stay raw:
  - `tmle.py:6671` (two clusters per validation fold, a refusal and its message);
  - `smallest_training_clusters` against `MINIMUM_FOLD_TRAINING_CLUSTERS`;
  - `positive_mass_clause` (`cluster.py:623`), which compares `fewest` with the raw count and
    would print a float on every unequal fit;
  - `learners/crossfit.py:1199`.
- Gate sites that read a count outside the two central functions and are missing from the
  table:
  - `results.py:250-266` (derived estimates compare `floor_count` with
    `FEW_CLUSTER_THRESHOLD`; `floor_count` is set from `fewest_clusters` at `tmle.py:9319` and
    `longitudinal/estimator.py:5393`, and is typed `int`, `influence.py:1351`);
  - `exposure_ranking.py:1016-1029` (the `max_t` refusal reads `candidate_data.n_clusters`, the
    raw count, not even positive-mass);
  - `effect_curves.py:1270`, `:1383` and `:2046` (the `clusters` configuration);
  - `_point_summary.py:386`, `:1039`, `:1118`;
  - `longitudinal/_summary.py:1179`, `_structural_summary.py:279`, `_blip_summary.py:217`.
- Text that would become false at `J >= 40 > J*`: `T_REFERENCE_BAND_REFUSAL`
  (`multiplier.py:218`), `FEW_CLUSTER_REFUSAL`, `effect_curves.py:1153` and `:215`
  ("`{reference_df + 2} clusters`"), the `t_reference` note, `sensitivity/_summaries.py:1162`
  (prints a float df).

Required: keep `fewest_clusters` as the structural count, add `effective_clusters`, list every
gate site by name, and make `floor_count` a float or add a field. Also note the user-visible
consequence: `simultaneous_bands()` will refuse every fit with `J* < 40`, for example 200
lognormal-size hospitals with `J*` about 39.

**M3. The study design is not ready to start.**

- It lacks laws with a correlated curve (B1).
- It lacks weighted cells (B2).
- It lacks few treated clusters at equal sizes, and att with treated mass concentrated (M1).
- It lacks a replicate JK1 cell with a dominant PSU, since that path changes too (M4).
- It lacks a longitudinal cell, since the floor there is 20.
- The only "realistic" design is Poisson, the most benign: `J*/J` is 0.84 at mean 5 and 0.98 at
  mean 50. Add geometric and lognormal sizes at J = 20 to 50, where labels actually move.
  `ratios.py` gives the `J*/J` medians at `rho = 0`: geometric 0.51-0.58; lognormal sigma 1,
  0.39-0.46; sigma 1.5, 0.14-0.26; Pareto 1.5, 0.09-0.25.
- No R is stated, and no pilot or pass-probability computation either (`guide/studies.md`
  sizing).
- Random sizes make `J*` vary by replicate, so the label varies too. The gate must say whether it
  is read per replicate or per cell.
- It needs a specificity gate (G-spec). Benign unequal designs and equal controls must keep
  `supported` and their calibration. Otherwise a fix that withholds everything passes, because
  cells that newly withhold are only "reported" (point 5 below).
- Mutation controls should cover the raw count (planned), `sum w` against `sum w^2` (B2), the
  total mass against the arm mass (M1), and the `J/(J-1)` factor against the `J*/(J*-1)` factor
  (B3).

**M4. The replicate path is changed without a theory or a study.** `replicate_df` is the
`survey` package's structural design df, a rank or `groups - strata`. Capping it at
"`J*` of the PSU groups minus 1":

1. ignores the design strata (BRR's df is the number of strata);
2. inherits B2 (PSU mass against `sum w^2`);
3. moves almost every real JK1 design: 80 PSUs whose mass has a CV of 0.7 give df 53, not 79;
4. breaks parity with R `survey` in the replicate comparator studies, a divergence the plan must
   declare (CLAUDE.md, theory and comparators).

Either keep the replicate df and add a separate concentration status for a dominant PSU, or
measure it in the study.

**M5. Step 1's inventory is too narrow.** `grep -l cluster tests/studies/*.py` misses:

- the support keys of the implementation-validation grid (`_support.py` `_dependence`; the fast
  suite recomputes verdicts from committed artifacts, so a key that moves tier can drop to
  unclassified);
- unit tests and doctests that assert statuses or dfs on unequal designs;
- the replicate comparator studies;
- the weighted and longitudinal studies;
- per-replicate random sizes (the inventory must give the distribution of `J*` per cell, not one
  value).

It should also list which unequal-mass fits lose `simultaneous_bands`.

**M6. The fold-evaluated df rule cannot be left as `J* - V`.** `fold_evaluated_reference_df`
raises when `df < 1`. With `3 <= J* <= V` (for example `J*` = 4 and V = 5) a fit would crash
instead of withholding. The rule's exactness claim (t_{J-V} under the normal one-way model with
equal folds) also holds only at `J`. `cv_evaluation=True` is already refused at unequal
denominator mass (inference.md l.512), so this matters only for the learned-rule exemption.
State the rule (keep `J - V` with the `J*` status, or define a floor) and test that case.

## Minor

- The summary rule `J* < 0.95 J` prints the note on nearly every real clustered fit (Poisson(5)
  sizes give 0.84). Consider printing `J*` always for unequal fits, or a lower trigger. Print
  the df with a fixed format (`:.1f`), not `str(float)`.
- `t(J* - 2)` with `J*` in [3, 4) gives df in [1, 2), so Cauchy-like intervals. They are
  experimental anyway, but say so.
- Cache `J*` per fit and per rows mask: `np.unique` at n = 1e5 to 1e6 is milliseconds, but it is
  called per estimate, per stratum and per derived result.
- The `IW_MIN_CLUSTERS = 40` count rules in the balance and weight-calibration diagnostics
  (`sensitivity/balance.py:996`, `validation/_weight_calibration.py:1059`) read the raw count.
  State whether they are in scope.
- The plan's list in 2.2 names `exposure_ranking.py`, `results.py` and `multiplier.py` as going
  "through the two central functions"; they do not (M2).

## Nit

- Section 1: "consistent only when no cluster holds a non-vanishing share" needs the qualifier
  "under unstructured within-cluster dependence". That is the condition under which Hansen and
  Lee's necessity argument holds (l.201-208).
- The other quotations check out against the extracted texts: CSS l.54, l.131-134, l.556-560,
  l.745; DMN l.2434 and l.2440, and Figure 3 uses rho = 0.10, so DMN's one-big-cluster failure
  is in a correlated law; MNW eq. (26) and l.946-947 and Section 7, where `G*(0)` is defined
  through partial leverages of the regressor of interest, not raw sizes.

## Answers to the five questions

1. **Soundness.** `J*` equals CSS's `G*(0)` for an unweighted mean with homoskedastic,
   independent rows. It is exactly the quantity in the centring bias (B3), and Hansen and Lee's
   Assumption 1, eq. (4), is `J* -> inf` (necessary, not sufficient). It is not `G*(0)` for
   weighted fits (B2). It is optimistic when the curve is correlated within clusters (B1).

   Using it as a floor quantity and in `t(J* - 2)` is convention, and the plan must say so.

   Ordinary unequal designs: at `rho = 0` it does not mislabel them harmfully. Poisson sizes
   barely move. For geometric and lognormal sizes at J = 50, `J*` falls to 10-29, giving a t
   reference. The probe for J = 50 with lognormal sizes covers 0.958 under the plan, against
   0.919 for the current normal reference, so the move is justified. At J of 20 to 30 with
   heavy-tailed sizes, fits newly read experimental: conservative, and worth reporting. The real
   mislabel risk runs the other way, under ICC (B1).
2. **att/atc.** See M1. The denominator mass governs the bias term. The min rule is a
   conservative convention. Extend it to the per-arm mass for every estimand.
3. **Completeness.** See M2, M4, M5 and M6.
4. **Step 1 and step 3.** Not ready (M3, M5). The mutation witness on `giant0.5` is good. Add
   the three others listed in M3.
5. **Gaming.** The floors do not move, which is good. Two gaps remain. Without a specificity gate,
   a fix that withholds more passes trivially. Without B3's correction, the near-floor cells fail
   the band by design, which invites a relabel. Declare both before the run.

## Remediation (plan rev 2, 2026-12-06; carried in the body of rev 3)

| id | adopted or rejected | section changed | reason |
| --- | --- | --- | --- |
| B1 | adopted | 3, 4 | `K` is chosen from K0, Krho, KA, KP and Karm (rev 3 adds Kcarry, Kclus, Ktest) by section 4's rule, on correlated-curve laws (`ct`, `ctk`, `cv`, `re` arm means; rev 3 adds `re+` and `ct+` at ICC 0.2 to 0.3) |
| B2 | adopted | 3, 7, 8 | every proxy uses `sum w^2` (CSS eq. 5); the B2 design is a cell and the `sum w` mutation a unit witness |
| B3 | adopted | 2, 3 | (E1) anchors section 2; the variance is chosen from V1 to V3 (rev 3 adds V3a), each a plug-in of (E1), unbiased or conservative, and equal to today's at equal masses |
| B4 | adopted | 0, 2 | section 2 separates the exact results from labelled conventions; Hansen and Lee are cited for necessity only |
| M1 | adopted | 2, 3, 4 | `s_g` is the centring mass (bias) and the proxies read variance shares (df); arm-aware proxies; `ctk` and `att`-concentration cells |
| M2 | adopted | 5 | every gate and structural site is listed; `floor_count` becomes a float; texts rewritten; the band consequence is stated |
| M3 | adopted | 4, 8 | D1 and the registered study add the laws, weighted, few-treated, JK1, LTMLE and random-size cells, R with pass probabilities, per-replicate reading, specificity gates and the mutation controls |
| M4 | adopted, as decided | 6 | survey's structural df and variance are kept for parity; `concentrated_psu_plugin` labels a concentrated PSU design, measured on the JK1 cells |
| M5 | adopted | 9 | inventory of grid keys, tests, replicate studies, `K` distributions and band losses |
| M6 | adopted | 6 | `min(J - V, K - 2)`, withholding below 3, the `3 <= K <= V` test |
| minors | adopted | 5 | `K` printed whenever masses differ (`:.1f`); df in [1, 2) stated; `K` cached per fit and rows mask; `IW_MIN_CLUSTERS` in scope; non-central sites listed |
| nits | adopted | 0, 2 | "unstructured dependence" in (E3) and section 0; DMN Figure 3 is rho = 0.10 |
