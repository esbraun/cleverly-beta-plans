**Verdict: amend then implement.**

# X187 part B plan review 2

Plan rev 2, plans commit `b9f2ab98`. Code at cleverly-tmle `0ebd1067c`.
Counts: blocker 0, major 3, minor 3, nit 0. Only the sections the rev 2 diff touched were reviewed.

The theory (B1 to B6) and the B5 identity are right. Two readers of a clustered variance are still
missing from section 5, and one new test cannot pass on right code.

## The 11 findings of review 1

| finding | resolved by rev 2 |
| --- | --- |
| 1 sensitivity limits | the code change is right; its marginal-bound test is not (new finding 1), and two more readers exist (new findings 2 and 3) |
| 2 weighted longitudinal contrasts, records | yes. The four `influence_variance(ic, cluster, centring)` calls are the ones cited |
| 3 leverage in the quadratic form | yes |
| 4 helper, band term, bit identity | yes. The storage needs one more sentence (new finding 5) |
| 5 component test | yes |
| 6 withheld estimates | yes, named as unchanged |
| 7 repeats drop the mass | the change is right; the numbers it moves are not declared (new finding 4) |
| 8 direction of S-l1 moves | yes |
| 9 pinned jackknife expectation | yes |
| 10 one cached array | yes |
| 11 probe command | yes |

## New findings

### 1. major: test 11 fails on right code for the marginal bound

Test 11 asks that the zero-strength limits equal the estimate's interval "for a stratum ATE, reported and
not reported (marginal bound)", and section 2 (B6) says the limits are the estimate's own interval there.
That holds for the omitted-variable bound only. At `gamma = 1` the marginal bound is the AIPW estimate, not
the TMLE (`marginal_sensitivity_bounds` docstring), so its point and curve differ from the estimate's. Its
df also comes from `VarianceOperator.reference_df(rows)`, which reads no curve. An unreported target has
no interval to compare with.

`p1.py` (200 clusters of 3 to 8 rows, whole-cluster strata, in-sample binary TMLE; B2 emulated by
patching `ClusterReference.centring`, B6 by patching `VarianceOperator.variance` to the target's own mass):

| target | estimate, SE | bound at gamma 1, SE | interval | limits |
| --- | --- | --- | --- | --- |
| `ate[Sc=0]` | .196566, .048939 | .196630, .047601 | (.09977, .293362) | (.102479, .290781) |
| `ate` | .183854, .033716 | .183930, .033271 | (.117428, .25028) | (.11838, .249479) |

The marginal `ate` row has no mass change at all and still differs. The omitted-variable limits of `att`
with its own mass are (.107969, .248137), equal to its interval (.107969, .248137).

**Fix.** Keep the interval identity for the omitted-variable bound, and add a `repeats=3` case, because
that route reads the mass `median_estimates` now carries. For the marginal bound, assert that
`lower_std_error**2 / multiplier` equals `influence_variance(curve, cluster, mass)`, with the end's curve
from `_target_ends` and the mass built from the user's columns, for a stratum ATE (reported and not), a
stratum ratio and a two-arm ATT. Dropping `centring=` must fail each. Restrict the B6 sentence of section 2.

### 2. major: the targeted MNAR tilt recomputes the clustered variance with no mass

`sensitivity/_tilt_targeting.py:739` and `:762` call `make_estimate(..., cluster=cluster)` without
`centring=`, and nothing stamps the result: `_targeted_tilt` (`missingness.py:839`) goes to
`median_estimates` and `apply_leverage`. So the tilt reads one per row for every estimate, also for an
ATT, an ATC and any weighted fit. The code comment there says "the tilt at zero reproduces the reported
interval". Rev 2 lists neither file. `p5.py` (60 clusters of 4 to 29 rows, missing outcomes, in-sample TMLE):

| fit | estimand | SE at gamma 0 (the report) | SE at gamma 1e-9 |
| --- | --- | --- | --- |
| unweighted | ate / att / atc | .037260 / .039231 / .038713 | .037260 / .039307 / .038651 |
| weighted | ate / att / atc | .035984 / .037501 / .037801 | .035899 / .037509 / .037683 |

The gap is at most 0.3% here. It exists today, and it is the same defect as B6. Stratum aliases are
refused by the tilt, so B2 does not widen it; B1 changes what a three-arm ATT is compared with.

**Fix.** Add `_tilt_targeting.py` to section 5 and pass `result[target.name].centring` to both calls (the
arms take the parent's mass). A `repeats` fit gets it from the `median_estimates` change. Add a test that
the tilt at 1e-9 gives the reported SE for a clustered ATT and for a weighted clustered ATE, which fails
today. Record in section 4 whether a tilt study passes `id=` or weights with `id=`.

### 3. major: the projection curve's band draws on row mass

`ProjectionCurve.band` (`effect_curves.py:640-692`) calls `multiplier_critical_value(curves, se,
cluster=self.cluster)` with no `centring=`. Its covariance comes from `estimate_covariance`
(`estimators/base.py:1835`, `:1854`), which reads the stored masses. A stratified projection with
clusters fits (`effect_curve(stratum=...)`). There B2 raises the SE and leaves the scores, so the
critical value falls by the same factor and the band does not move. `p6.py` (60 unequal clusters, 30 per
stratum, 9 grid points, 100,000 draws, one seed), critical value for the curve of `Sc=0`:

| covariance | scores on row mass (the code) | scores on the stratum's mass |
| --- | --- | --- |
| today's | 2.3395 | 2.3540 |
| B2 and B4 | 2.3101 | 2.3249 |

After rev 2 the band is 0.6% short of the matched one, and its pointwise multiple disagrees with the SE
it uses. A weighted clustered projection has the mismatch today.

**Fix.** Add `effect_curves.py` and `estimators/base.py:1825-1862` to section 5: store the coefficients'
mass on `ProjectionCurve` and on each `ProjectionDraw`, and pass it to the critical value. The
coefficients of one curve share one mass, so no stored terms are needed. Add to test 7: the band's
critical value equals `multiplier_critical_value` at the stratum's mass, and differs without it.

### 4. minor: carrying the mass through `median_estimates` moves more than section 3 says

A weighted clustered repeated fit stores `centring=None` on its reported estimates today, so `_t_bands`
reads row mass for every one of them, stratified or not. With the mass carried, `nu_j` moves in
unstratified two-arm fits and in weighted longitudinal fits, which sections 1 and 3 call unchanged "to
the last bit". `p2.py` (`repeats=3`, `weights=`, `id=`): `nu` for (`ate`, `ey1`) goes from (44.991, 34.345)
to (44.860, 34.177). The new numbers are the right ones.
**Fix.** Name this third case in sections 1 and 3, and leave repeated weighted `t` bands out of test 8.

### 5. minor: a derived member stores two vectors, and the plan names the scale rule for one

Section 5 defines `cluster_terms` as `u_k`, and the band row stores a second vector "beside the terms". The
second cannot be rebuilt from the first when the `m_k` differ, so both must follow every map of the
curve: the `ratio()` and `transform=` slopes, `transform_estimate`, the median, and the map back to the
reported scale of a chained contrast (`_reported_vector`, `results.py:585` and `:1538`), which section 5
does not cite. Test 6 chains a contrast of contrasts, where that last map is the identity.
**Fix.** Say that the record holds both vectors and that both take the curve's factor at each of these
sites. Add to tests 6 and 7 a chained contrast whose input is a `ratio()` of two strata, and one whose
input carries a transform. Omitting the factor must fail.

### 6. minor: "frozen SEs" cannot be a bit-identity test

Test 8 freezes the SEs of whole fits. `CLAUDE.md` says a test must tolerate rounding changes from library
versions, and a fitted SE moves in its last bits with scikit-learn or the BLAS. A test with a tolerance
no longer proves the claim that X54's numbers are bit-identical.
**Fix.** Keep a copy of today's three formulas in the test. Assert exact equality with the new
functions on the same curves (random curves plus the fits' stored curves), for `None` and weight masses,
equal and unequal clusters, all read.

## Checks with no finding

- **B5 identity.** `p7.py`, three columns with 5, 7 and 12 read clusters: the variance of the combined terms
  and `g' Cov g` are both .017327689744881372. Disjoint strata give covariance 0 exactly, and the smallest
  eigenvalue is positive. The stated entry for different `m` is therefore right.
- **Subset invariance.** Same run: .0015914836243849286 against .0015914836243849293 on the stratum's rows.
- **Per-record rule.** Lines 4019, 4059, 4096 and 4111 are the jackknife, node, linearized and refit
  replicate records. Joint covariance of a jackknife or refit fit reads the refit matrix, not the terms.
- **Repeats of a derived estimate.** `median_derived` computes the contrast in each draw, and the draws keep
  their masses, so the terms exist before the median. The curve and the terms are both linear in the mean of the central draws.
- **B6, omitted variable.** `_clamped_limit` holds the estimate, so its mass is at hand for one draw, several
  draws and `_robustness_values`. A cross-fitted learned rule under the fold-evaluated scheme takes its own branch
  before the operator; the other learned targets are centred on the weights, the operator's default.
- **B6, marginal.** A ratio's curve is a combination of two arm curves on the target's mass, so the mass
  `w 1(S=s)` is right. Known-score ATTs are refused at `marginal.py:1255`.
- **Other readers** (`grep` for `influence_variance(`, `influence_covariance(`, `band_scores(`,
  `multiplier_critical_value(`, `make_estimate(` and `.influence_curve`). `logistic_plugin`
  (`ctmle.py:6320`) refuses weights and reads marginal arm means and the ATE. `incidence_total`
  (`longitudinal/estimator.py:3748`) sums curves on the weights. `exposure_ranking.py` reads
  `estimate_covariance`. `two_phase.py` refuses strata. `validation/nuisance.py` reads no estimate's curve.
- **Tests that can fail.** 1 to 7, 9 and 10 each have a mutation or a value that fails today.

## Commands

`.venv/bin/python <script>` from the repository, one process, each under a minute. The scripts were
scratch and are deleted; each table above states its design. Data law: `witnesses.py`, with the cluster count
and sizes stated, `rng(3)`, logistic nuisances. Weights are uniform on (.3, 2) per cluster. The missingness
is `expit(1.2 + .3 W)`. The projection is `Linear(["W"])` on the domain (-6, 6), with the band grid over (-2, 2).

## Remediation (plan rev 3)

All 6 adopted, none rejected.

| finding | section changed |
| --- | --- |
| 1 | 2 (B6), 6 (test 11) |
| 2 | 0 (B7), 1, 4 (tilt studies), 5, 6 (test 12), 7 |
| 3 | 0 (B7), 5, 6 (test 12), 7 |
| 4 | 1, 3 ("Repeated weighted fits"), 6 (test 8 freezes no fit) |
| 5 | 5 (one record, two vectors, every map), 6 (test 13) |
| 6 | 6 (test 8) |

Findings 2 and 3, and finding 1 of the first review, were all readers the plan had not listed. The remediation swept every
`make_estimate(..., cluster=)` call after the stamp. It found one more, `AdaptiveIPTW`'s table of forms (B7),
and cleared the two-phase and case-control rebuilds (their clustered design keeps the stamped estimates),
mediation (no clusters) and switched survival (no clusters). Test 14 makes the list a gate.
