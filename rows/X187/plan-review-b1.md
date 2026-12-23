**Verdict: amend then implement.**

# X187 part B plan review 1

Plan rev 1, plans commit `24181591`. Code at cleverly-tmle `0ebd1067c`.
Counts: blocker 1, major 4, minor 6, nit 0.

The theory of B1 to B4 is right, and the S-l1 and X54 conclusions stand. The plan misses one reader of
the variance (finding 1), and four of its statements or tests need a change before code is written.

## Verified claims

| claim | verdict |
| --- | --- |
| Every `file:line` of sections 0 and 5 | the code is where the plan says. The reason given at `influence.py:879` is wrong (finding 5) |
| B1: `att[b vs a]` is centred on arm `b` | true: `_conditional_effects` takes `conditioning = arm` for the ATT; `_conditional_centring` gives every non-reference arm |
| B1: the ATC mass is already right for a marginal arm-mean fit | true, at any arm count |
| B2: every stratum estimate is centred on its stratum | true: `embed_stratum_curve` is zero outside it, `centring()` ignores `stratum_of`, `effective()` reads it. Same path in `iptw.py:1820` |
| B3: the known-score curve is centred on `w g0(c given W)` | true: `weight = known_score[conditioning]` in `_conditional_effects` |
| B4: 1.8% short today, 1.7% long with B2 alone, at `m = 30`, `m_s = 15` | true: `sqrt((30/29)(14/15)) = .9826`, `sqrt((29/30)(15/14)) = 1.0177` |
| Delete-one identity | true for the curve's own `c_i` |
| Another mass the plan misses | none found. Working-model coefficients are a stated convention. Matched case-control returns the stamped estimates. Dose-response refuses clusters. The IPTW mean is centred on `w` |
| B4 on the other callers (`nuisance.py:1827`, `ctmle.py:6320`, `effect_curves.py:2219`, `longitudinal/estimator.py:3748`, `cross_validated_variance`) | they move only for a cluster of weight 0; the fold variance passes unit mass and does not move |
| Clustered fold-evaluated fits refuse strata | true: a fit with `cv_evaluation=True`, `strata=` and `id=` raises `CapabilityError` ("Clusters (id=) beside them is not implemented") |
| Section 3 probe table | reproduced (below) |
| Witness numbers .11603, .12006, .11731; three-arm 1.5% to 3.1%, marginal under 0.1% | reproduced |
| Section 4 classification | agrees with an independent scan (below) |
| S-l1: 3,328 positive stratum cells | reproduced: 3,328 positive, 3,328 control, 9,536 diagnostic |
| X54 S-l2 and S-l3 untouched at `d402d96f` | true if finding 4 is settled: no `weights=`, `strata=`, `.contrast(` or `.ratio(` in the study modules of the branch; S-l3 fits through S-l2's `subject`, which sets `simultaneous=False` |

## Findings

### 1. blocker: the sensitivity limits do not read the functions the plan changes

Section 7 says that every sensitivity operation reads the variance through these functions, and section 3
says that the omitted-variable limits move. Both are false. `_bound_std_error`
(`sensitivity/omitted_variable.py:3756`) and `marginal_sensitivity_bounds` (`sensitivity/marginal.py:1780`)
call `variance_operator(data).variance(curve)`, and `VarianceOperator` (`inference/replicate.py:1257`)
always centres on `self.weights`. It knows neither the estimate nor the stratum. Section 5 lists none of
these files.

The two-arm witness of `witnesses.py` (60 unequal clusters, whole-cluster strata), with B2 emulated by
multiplying `ClusterReference.centring` by the stratum's rows, gives the operator's SE on the estimate's
own curve over the estimate's SE before the leverage factor:

| | `ate` | `att` | `ate[Sc=0]` | `ate[Sc=1]` |
| --- | --- | --- | --- | --- |
| today | 1.0 | 1.00248 | 1.0 | 1.0 |
| with B2 | 1.0 | 1.00248 | .97614 | .98015 |

So today the clustered ATT already breaks the documented rule that at zero strength the limits are the
estimate's own interval: `omitted_variable_bounds(r, "att", cf_y=0, cf_d=0, level=.975)` gives
(.139690, .366832) against a CI of (.139970, .366552). Part B as planned adds a new mismatch, with short
limits, to every stratum bound of `marginal_sensitivity_bounds`, which accepts `ate[Sc=0]`.

**Fix.** Add `replicate.py`, `omitted_variable.py` and `marginal.py` to section 5. Give
`VarianceOperator.variance` and `covariance` a `centring` argument. Pass the bounded estimate's own mass.
For a marginal bound of an estimate the fit did not report, build the mass from the target's stratum and
arm. Add two tests that can fail: the zero-strength limits equal `estimate.ci` for a clustered ATT; and the
operator on a stratum's curve equals the stratum's SE. No study needs a new class for
this: no `omitted_variable_bound*`, `ovb_limit_coverage` or marginal-bound study module passes `id=`.
Record that in section 4.

### 2. major: B5 moves weighted longitudinal contrasts, which section 3 says do not move

In a weighted clustered `LTMLE` fit an estimate with a node record keeps `centring=None` (row shares, a
stated convention; `_restamped_variance`, `influence.py:865`), and the others carry the weights. Their
masses differ, so B5's new path runs with no cluster of weight 0. On
`_frame(n=400, quiet={1: (2,)}, cluster_size=10, weighted=True)` of `test_boundary_node_variance.py`,
`contrast(risk[treated @ t=2] - risk[control @ t=2])` has an influence part of SE .0381920 today and
.0381772 on each input's own mass.

The plan also does not say what the new terms do on a derived estimate that carries a record.
`make_estimate` calls `influence_variance(ic, cluster, centring)` for the jackknife, node and both
replicate records (`influence.py:4019`, `4059`, `4096`, `4111`), not only for the plain variance (`4073`).

**Fix.** Correct the section 3 sentence. State the rule per record: the terms replace the curve variance in
`influence_variance` of the jackknife, node and replicate records, and the policy and switched rules refuse
clusters. Define "the masses differ" by value with `None` read as ones, because B2 builds a new array per
estimate and an identity test would always say "different". Test the node pair above.

### 3. major: "no convention is left" and test 6 are false under the arm leverage correction

`covariance()` scales each row and column by the square root of that input's multiplier
(`leverage_scaled`). A contrast takes one multiplier of its own from the merged arms (`shared_leverage`).
The two agree only when the multipliers agree. In-sample witness, ATT minus ATE:

| quantity | value |
| --- | --- |
| multipliers: ATE, ATT, contrast | 1.0620, 1.0819, 1.0663 |
| contrast SE today | .016868 |
| `sqrt(g' covariance() g)` | .016958 |
| contrast SE after B5 (own masses times 1.0663) | .016784 |

After B5 the contrast is still 1.0% from `g' Cov g`, so test 6 as written fails on right code, and an
implementer could "fix" it by breaking the leverage rule.

**Fix.** State the identity before the multiplier: `contrast.variance / multiplier` equals
`g' influence_covariance(own masses) g`, with `g` on the inputs' inference scales. Write test 6 that way,
and with exact equality only where no input carries a correction. Say in `smooth_contrast`'s docstring and
in `inference.md` that the leverage factor of a contrast is its own.

### 4. major: the shared helper, the band terms and bit identity contradict each other

- `band_scores` returns `(J-1)/J T_g`, so its sum of squares over `n^2` is `(J-1)/J` times the variance
  (.98333 at `J = 60`). Test 7 asks for the variance itself. Section 5 asks for today's arithmetic to the
  last bit. Both cannot hold.
- With `u_g = sqrt((m-1)/m) T_g`, `sum u_g^2 / n^2` differs in the last bits from `influence_variance` on
  133 of 200 random curves over the witness's unequal clusters. A helper that returns only `u` therefore
  breaks the bit identity that section 3's X54 claim and test 8 rest on.
- For a derived member whose inputs have different `m_k`, the remaining band factor `sqrt((m-1)/m)` is
  undefined. The plan does not say which one applies. At `m = 10` it is .949, so members on different
  conventions weigh differently in one max-t draw.

**Fix.** Let the helper return the shares, the read mask, `m` and `T_g`, and let each caller keep its own
arithmetic. Define the band term of a mixed member; the simplest rule scales each input's `u_k` by
`sqrt((m_k-1)/m_k)`, which reduces to today's term when the masses agree. State test 7 as: the sum of
squares gives the variance times that factor.

### 5. major: test 5 passes on today's defect

A stratum component is named `ate[arm 1][Sc=0]`, which is never a reported name. The lookup therefore
always falls back to the whole fit, not only "when `ey1` was not requested". Component variances of
`ate[Sc=0]`, with and without `ey1` and `ey0` requested: .0019562558641647155 and .0019726991970160945 in
both fits, today and with B2 alone. Test 5 compares those two fits, so it passes with the row of section 5
left out.

**Fix.** Assert that each component's `centring` is the stratum's mass and that its variance equals
`influence_variance` at that mass. Add the mutation that looks the part up by its own name. Correct the reason.

### 6. minor: a withheld estimate keeps the whole-fit mass

`stamp_inference` and `restamp_cluster_reference` skip the variance when the status supplies no inference.
A fit with one stratum of 2 clusters is `no_cluster_variance_plugin` throughout, with `centring=None` on
every estimate, `ate[Sc=0]` with 58 clusters included, so its diagnostic SE and any contrast of it read row
mass. Section 1 lists this path neither as fixed nor as unchanged. **Fix.** Restamp the variance there too,
or name it under "Unchanged".

### 7. minor: a repeated fit drops the mass before the band reads it

`median_estimates` builds each `ParameterEstimate` without `centring`: with `repeats=3`, `att` has one on
each draw and none on the reported estimate. `_t_bands` (`multiplier.py:1293`) reads the reported ones, so
the band's `nu_j` uses row mass. The new field would be lost the same way. **Fix.** Carry the mass and the
terms through `median_estimates`, or read `nu_j` from the draws, and test it with strata.

### 8. minor: "SEs move up where they move" is not true of every S-l1 cell

The plan's own table has row-stratum ATT ratios down to .954. Upward moves also raise the positive's SE
ratio, which already sits past the 1.20 ceiling of the second control clause in many cells, so more IID
controls can turn uninformative. The class (rerun pending) stands. **Fix.** Say that mean ratios are 1.000
in the row-stratum cells and above 1 in the whole-cluster cells, that single fits move both ways, and that
the control clause can read worse.

### 9. minor: an existing pin contradicts B4

With B2 and B4 emulated, ten modules gave 541 passes and 3 failures, all
`test_effective_clusters.py::...::test_it_is_the_brute_force_jackknife[True-{0,1,5}]`. Those draws hold
clusters with no treated row and a zero curve, and `_brute_jackknife` counts them in `J`. **Fix.** Name this
change of expectation in section 6: the reference must count read clusters, and the old factor becomes the
mutation.

### 10. minor: one new row vector per stratum estimate

`centring(name)` would allocate an `n`-vector on each call, and each stratum estimate stores its own. Today
the weights are one shared array. With 8 targets in 10 strata at `n = 10^6` that is 640 MB, and as much in a
saved result. **Fix.** Cache one array per (mass, stratum), as `FoldPartition` is shared.

### 11. minor: the probe does not record how it was run

`strata_probe.py` takes a fit name, and `tmle_in_sample` fails with a `KeyError` on every draw. The table
is `tmle_in_sample_known`. **Fix.** Give the command. Say that the stacked and `DRTMLE` families, which
S-l1 also holds, were not probed.

## Checks with no finding

- **Scope and time.** No choice trades statistical quality for study time. Nothing unsupported is let in.
- **Studies.** An AST scan of `tests/studies` for modules with both an `id` and a `strata` role gives
  `canonical_adaptive_iptw.py` (law CL has `id`, law ST has strata, never both),
  `replicate_weight_tmle.py` (the replicate variance is used) and `support_cases.py`. S-l1 builds its
  strata through option roles. `sparse_arm_support`'s `A3_ATT` cell has no `clustered=True`.
  `known_score_att*` has no cluster.
- **Documents.** The passages that state the old rule are `inference.md:1009-1034`, `1103` and `1164`, all
  covered by section 8.
- **Open questions.** Findings 3 and 4 need a decision in the plan. Neither needs Eric.

## Commands

- `witnesses.py`, unchanged: `subgroup contrast: now 0.1173 quadratic own 0.1201 first-input mass 0.1160`;
  `att[2.0 vs 0.0][Sc=0] se now 0.05966 own 0.06056`; `att[1.0 vs 0.0][Sc=0] .05825, .06005`.
- `strata_probe.py 100 tmle_in_sample_known`, with 2 workers in place of 4 (45 s). SE ratio (minimum to
  maximum) and coverage base to head, for the ATE family (`other`):

  | strata, sizes | J = 15 | J = 30 |
  | --- | --- | --- |
  | whole clusters, equal | 1.018; .962 to .963 | 1.009; .957 to .957 |
  | whole clusters, unequal | 1.032 (max 1.068); .933 to .941 | 1.015; .958 to .958 |
  | rows, equal | 1.000; .947 to .947 | 1.000; .955 to .955 |
  | rows, unequal | 1.000 (.995 to 1.006); .959 to .959 | 1.000; .930 to .930 |

  ATT and ATC: whole-cluster 1.022, 1.011, 1.038 or 1.039, 1.018 (max 1.209); rows .999 to 1.001 (.954 to 1.057).
- S-l1 cells: `properties.csv`, cells matching `stratum_row|stratum_cluster`, `role.value_counts()`.
- X54: `git show origin/claude/x54-l23-code:<file> | grep -nE "weights=|strata=|simultaneous|\.contrast\(|\.ratio\("`
  over the branch's changed `tests/studies` files. The only role or option hit is `simultaneous=False` in
  `few_cluster_longitudinal_designs.py:255`; the rest are `np.bincount(..., weights=)` and local names.
- Finding 9: `pytest -p b24plug` (a plugin that patches `centring` and `influence_variance`) over
  `test_effective_clusters`, `test_adaptive_iptw_exact`, `test_adaptive_iptw_regimes`, `test_cluster_status`,
  `test_small_sample_scale`, `test_arm_label_invariance`, `test_cluster_ratio_variance`,
  `test_support_label`, `test_few_cluster_reference`, `test_stratified_targets`.

## Remediation (plan rev 2)

All 11 adopted, none rejected.

| finding | section changed |
| --- | --- |
| 1 | 0 (B6), 1, 2, 4, 5, 6 (test 11), 7. The `nu^2` guard at `omitted_variable.py:2140` keeps the weights, stated in 1 |
| 2 | 2 (B5: records, and "differ" by value), 3, 6 (test 6) |
| 3 | 0, 2 (before the multiplier), 6 (test 6), 8 |
| 4 | 5 (each caller keeps its arithmetic, the band term of a mixed member), 6 (test 7) |
| 5 | 5, 6 (test 5) |
| 6 | 1, "Unchanged" |
| 7 | 5 (`median_estimates`), 6 (test 7) |
| 8 | 4 (S-l1) |
| 9 | 6, "Changed expectation" |
| 10 | 5 (one cached array per mass and stratum) |
| 11 | 3 |
