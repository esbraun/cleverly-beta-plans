# X54 plan review (rev 1)

**Verdict: amend then implement.** Counts: 4 blockers, 6 majors, 10 minors, 2 nits.

Reviewed 2026-11-14 against cleverly-tmle `709e2207` (`git log -1` = `709e220784a0…`), with the
plan's `diag/` probes, `sources.md`, `guide/studies.md`, `guide/science.md` and
`guide/linear-remainder-audit.md`. Scratch checks are in `/tmp/claude-0/x54-review/`
(`si_control.py`, `si_control2.py`). Every number below has its command and output in the finding.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `cross_fit_companion` constant-target rule, `one_value`/`fit` at `_nuisance.py:1133-1150`, `ConstantFit` at `:1274-1282`, guard at `:1128-1129` | correct |
| point outcome call `:2655-2669`, DR-TMLE leave-two-out outcome call `:2922-2936`, by-arm call `:1769-1784` | correct |
| DR-TMLE mechanism regression at `:2881` "takes the same" rule | **wrong**: it passes `classes=arms`, which the `:1128` guard refuses, and the rule would be statistically wrong there (M1) |
| DR-TMLE "at least 2 classes" raise is real, from `fit_inner_designs` | correct: `diag/tb.py` traceback ends at `_nuisance.py:2922 → :1150 → sklearn` |
| study GLM raises at `fractional_glm.py:102` under complete separation; deviance about 1e-7, coefficients 260-550 | correct (`irls.py` output; R's rule `|Δdev|/(|dev|+0.1) ≥ 1e-8` is crossed at Δ≈1.2e-9) |
| probe shares in the 2.2 table (5.25%, 0.75%, 8.3%, 9.4%, 1.75%, 0.25-0.5%) | correct against `probe-outputs.txt` |
| `MINIMUM_INTERVAL_CLUSTERS` 10 at `_inference_status.py:99`, longitudinal 20 at `:109`, `T_REFERENCE_NOTE` `:114-127`, `few_cluster_plugin` record `:522-562` (interval shown), `constant_node_plugin` `:596-634` | correct |
| `constant_nodes`/`constant_target` at `sequential.py:3927-3975`; `trained_on` `:715`; `clever` `:734`; `hazard_clever` `:905` | correct; note `trained_on` = rows that **followed the regimen** (m3, m4) |
| `_parameter_status` `estimator.py:4596-4607`, `bounded_status` at `:4316/:4348/:4449/:4481`, floor at `:4171-4175`, warning `:4611-4636` | correct |
| `ParameterEstimate` fields `influence.py:1111-1130`, `variance_source` `:1139`, `_interval` `:1294`, test `:1359`, spread columns `:1651-1657`; `PolicyVariance` `policy.py:120-146` | correct |
| `ClusterReference` at `influence.py:467-547` | **wrong line**: `influence.py:583` (m8) |
| `cluster_inference_status` `cluster.py:624-692`, doctests `:672-682`, `cluster_reference_df` `:695-746` | correct |
| `interval_floor`/`_dependence` `_support.py:445-471`, docstring `:326-329` | correct |
| `TMLE._inference_status` `tmle.py:1141-1171` | correct |
| `tmle.py:5482-5490` "fold-normalised fluctuation weights" | **wrong**: that range is the fold split call (m8) |
| `refuse_untrainable_leave_two_out` `_strata.py:296-344` | correct |
| `replicate_row` `properties.py:493-531`, `WITHHELD_TRIGGERS` exists; `_few_cluster_rule` `property_verdicts.py:2860`; `coverage_floor` 0.90 (`registry.py:41`) | correct |
| `LogisticRegression(C=1e6)` `clustered_unequal_cvtmle.py:218-220`; propensity logistic in W1, W2 `clustered_unequal_laws.py:87-89`; LTMLE subject `clustered_crossfit_ltmle.py:210-231`; `CONTROL_DESIGN` paired ratios 0.59-0.68 | correct |
| default library `learners/library.py:32-110`: HGB, RF, L1 logistic/lasso; Super Learner inner folds grouped | correct (the lasso's own `LogisticRegressionCV(cv=5)` is row-level; S-h measures that as shipped) |
| committed few-cluster cells: R = 4,000, gate 0.90 lower end, oracle propensity | correct (`tests/canonical/ltmle_few_cluster/properties.csv`; `clustered_unequal_cvtmle.py:227` `OracleTreatment(ExactPropensity())`) |
| Fix-3 lower leg precedent (`git show 6019021:rows/Fix-3/plan.md:613-617`, `small_sample_wald_properties.py:16-21`) | correct, but Fix-3 gated the lower leg at 0.92 and only cells with ≤0.5% predicted withheld share; X54 uses 0.90 (M6) |
| sizing table of 5.1 and the S-e pass probabilities at k = 5, 15, 25 | correct (`sizing-output.txt` reproduces) |
| Jensen factors c_k | correct |
| variance-ratio band [0.93², 1.07²] = [0.8649, 1.1449] | correct |
| S-h budget arithmetic (112 + 23 + 25 + 5 + 22 = 187, declared 200) | correct; the 1,000-replicate primary (about 5 CPU-h) is not in the table (m10) |
| jackknife budget sums (ΣJ = 153 point ladder, 273 LTMLE ladder; 85, 21, 15 CPU-h) | correct |
| Fang et al. locators (Section 3.3 construction, t(M−2), Cox nuisances only, no theory, no t comparison, M = 50 and 26) | match `sources.md` §1 |
| Wang et al. Remark 3 (m = 20, m = 100), m/(m−5) with t_{m−5}, 1-3% at m = 30, ML outlier SEs | match `sources.md` §4 |
| Wang et al. Section 5.1 "Super Learner of GLMs, regression trees and neural networks" | **not in `sources.md`** (m9) |
| Nugent t(N−2) below 40; Benitez t(J−2), Simulation I J = 20 | match `sources.md` §§2-3 |
| `hard-stop-review.md:127` "a recommendation with no derivation" | correct |
| linear-remainder table (2.1): TMLE/LTMLE no; DR-TMLE yes, lowered floor only under H2 known mechanism | correct against the audit rows "TMLE", "LTMLE", "DR-TMLE with a known complete-data treatment mechanism" |

## Findings

### B1 (blocker). S-i's `plugin_control` can fail for a reason that is not the omitted node

The control must show that the law can see the omitted node: plug-in coverage on firing draws with
a 99% upper end below 0.90 at n = 200. At n = 200 the risk at horizon 4 is about 0.06 among
about 50 regimen followers, where the Wald interval of a rare risk under-covers on **every** draw.
An IPW product-limit stand-in for the plan's law (hazards 0.04, 0.01, 0.005, 0.005; known g =
expit(0.3W); its Greenwood-type plug-in variance drops a zero-event node, as the LTMLE curve does):

```console
$ python /tmp/claude-0/x54-review/si_control.py 200 4000
n=200 R=4000 truth=0.0589 firing share=0.945 plug-in coverage on firing draws=0.890 (99% CP upper 0.903) all draws=0.895
bias/SD on firing draws -0.09672011246901115
$ python /tmp/claude-0/x54-review/si_control.py 500 4000
n=500 R=4000 truth=0.0589 firing share=0.758 plug-in coverage on firing draws=0.907 (99% CP upper 0.920) all draws=0.923
```

Coverage on firing draws (0.890) equals coverage on all draws (0.895). The control reads the
small-sample Wald failure, not the node. At this law the node carries a small share of the
variance and a bias of 0.1 SD. The stand-in is not the LTMLE, but it shows that the declared
control cannot attribute its failure. The plan's own fallback (re-choose α_t until the clause has
power) would then tune the law until the clause passes for the same wrong reason.

**Remedy.** Make the control paired and attributable: on the same firing draws, (i) plug-in
coverage below supplemented coverage, with the 99% interval of the paired difference above 0, and
(ii) plug-in firing-draw coverage below plug-in non-firing-draw coverage on the same cell, with
the 99% interval of that difference excluding 0. Choose α_t so that the flagged node carries a
declared share of the curve variance (at least 0.4) when it is not flagged, computed in the
design test from the law. Report the non-firing plug-in coverage of every cell.

### B2 (blocker). S-i's "one" structural cell cannot read the flagged node

With h₄ ≡ 1 the risk at horizon 4 is exactly 1, so it takes `out_of_range_plugin` (R3). The plan
therefore targets "the risk at horizon 3 and the probability of reaching node 4 event-free". Both
equal functions of nodes 1 to 3 only. Neither reads node 4, so the supplement never applies, and
the gated "conservative at exactly 1" cell, with its 5.8 consequence "structural cell red: defect
suspect", has nothing to measure. With a single cause the all-ones case can be inside its bounds
only through a contrast, or through a cause-specific incidence when the all-cause hazard is 1 and
the causes vary.

**Remedy.** Either build the "one" cell on a two-cause hazard law whose all-cause hazard at node 4
is 1 among those at risk, with cause-1 incidence at horizon 4 as the target (interior, and it
reads the flagged all-cause node), or drop the cell. If you drop it, state in 2.5 and the docs
that for a single-cause risk the all-ones case always lies on its bound (R3). The derivation of
2.5(5) and the unit witness (4.2 mirror) then carry the claim, and the witness must use a fixture
whose estimate is inside its bounds.

### B3 (blocker). S-h's pass rule cannot see the failure Remark 3 warns about

The source's warning is "0-5% undercoverage" from underestimated SEs at m = 30, plus outlier SEs
(`sources.md` §4). The S-h pass removes the "parametric only" caveat on G1 (0.90 lower end over
all draws), G2 and the controls. At R = 3,000, G1 passes a true coverage of 0.92 with probability
0.88:

```console
$ python -c "…g1(c,R)…"   # exact binomial, 99% CP lower end ≥ 0.90
G1 pass, all-draw coverage 0.915 R=4000 0.744 R=3000 0.568
G1 pass, all-draw coverage 0.92 R=4000 0.965 R=3000 0.88
```

A 3-point under-coverage, the failure the source names, therefore passes and lifts the caveat.
The tail diagnostics are not gated, and no control can fail on the stacked fit (Remark 3's
cross-fitting concern). The interpolating tree is in sample only.

**Remedy.** The caveat-removal decision for (h) must also require, on each positive cell, a
shown-only SE-ratio 99% interval inside [0.93, 1.07] (or a lower end of at least 0.93) **and** a
paired non-inferiority against `glm_reference` on the same draws on L1, where the GLM is correct
(coverage difference 99% lower end above −0.02). Size R for both in the design test. Add a stacked
control that must fail: for example, the stacked fit with the interpolating tree as the outcome
learner, or a no-fold-refit variant. Keep G1 for the floor reading.

### B4 (blocker). S-a weakens the committed configuration and then extends its floors to stronger ones

The committed few-cluster cells use the exact propensity (`OracleTreatment(ExactPropensity())`,
`clustered_unequal_cvtmle.py:227`). S-a changes `tmle_in_sample`, `tmle_stacked`,
`tmle_fold_evaluated` and `tmle_stacked_d5` to an estimated, correctly specified GLM propensity
(5.1). The plan's own 2.6 remark 1 says the IC variance is then conservative by the projection on
the propensity scores whenever Q̄ is misspecified, and the main-terms outcome is misspecified on
both laws (the cluster latent enters the outcome). The floor `CLUSTER_INTERVAL_FLOORS["tmle_*"]`
would then apply to every fit of the family. That includes fits with a declared known mechanism
(`treatment_probabilities=`, the cluster-randomized case), whose IC variance has no projection
slack. The probes ran the exact propensity, so they do not size the S-a configuration either.

**Remedy.** Run the positive arm with `treatment_probabilities=` set to the exact column (the
harder, unconservative case, which the package can see), and keep the estimated-GLM arm as a
second positive. A count passes only when both pass. Recompute the pilot shares for both.

### M1 (major). The constant-target rule must not reach the DR-TMLE mechanism regression

3.1 extends the rule to "`:2881` (its mechanism regressions)". That call passes `classes=arms`, and
`cross_fit_companion` raises at `:1128-1129` ("constant_folds applies to a binary target with no
classes only"). More importantly, a training complement holding one treatment arm is a positivity
failure, not a degenerate regression: predicting g = 1 for one arm makes 1/g infinite in the held-out
slab, and only `g_bounds` would hide it. S-a's DR-TMLE fits use a known mechanism, so this branch
does not even run there.

**Remedy.** Drop `:2881` from PR A. Add a test that a foldwise DR-TMLE complement lacking an arm
still refuses through the existing path.

### M2 (major). The PR A separation fix makes the study learner run where the package's own GLM refuses

`cleverly.learners.GLM` raises a `DataError` at separation (`learners/glm.py:340-345`, and
`:318-323` when Newton steps do not shrink). After PR A the study's `QuasiBinomialGLM` keeps the
separated last iterate instead. The cross-fitted LTMLE draws that raised (8.3% and 9.4% at 4
clusters, `probe-outputs.txt`) become ordinary fits, so S-b's lost share falls to the constant-node
share. A user who follows the shipped advice ("parametric models", `T_REFERENCE_NOTE`) with the
package GLM keeps those raises. The floor then states runnable-draw coverage for a learner the
package does not ship.

**Remedy.** In S-b (and in S-a's in-sample LTMLE), add a reported arm that fits the same draws
with `cleverly.learners.GLM` and counts its raises as lost. Publish its lost share by count. The
docs for each lowered floor must name the learner behaviour the measurement assumed and quote the
package-GLM lost share. If you want the floor to cover the package GLM, gate that arm instead.

### M3 (major). Part (c) compares candidates on different replicate counts

(A) and (B) are judged at R = 4,000, and (C) on the first 2,000 draws. Rule 2 picks the winner by
the number of counts passing the calibration band, whose pass probability depends on R. A mildly
conservative interval loses at R = 2,000 and wins at 4,000:

```console
$ python -c "…band(c,R)…"   # P(99% CP interval inside [0.92, 0.98])
0.968 R=2000 0.794 R=4000 0.985
0.97 R=2000 0.621 R=4000 0.927
```

G1 admissibility differs by R in the same way. "Same draws" holds only for the length ratio.

**Remedy.** Make every part (c) decision statistic (admissibility, calibration count, length) read
the same 2,000 draws for all three candidates. Keep A's full 4,000 for the floor rule of 5.8. Size
the calibration count's pass probability at R = 2,000 in the design test.

### M4 (major). The cross-fitted jackknife is undefined at the counts that matter

S-a's stacked TMLE uses V = min(5, J), and S-b uses five folds capped at J. LTMLE reduces
`n_folds` to J below 10 clusters (`longitudinal-tmle.md:2194`). At every J from 4 to 9, at least
one fold holds a single cluster, and at J ≤ 5 every fold does. "Hold the split fixed less the
dropped cluster" then empties a fold, so the refit has V − 1 folds. That contradicts the 2.6
argument ("the expansion applies fold by fold with V fixed"), and the plan gives the code no rule
for it.

**Remedy.** Declare the rule: for example, drop the empty fold and refit with V − 1 folds, and
state that the derivation then needs every fold to keep at least 2 clusters. Alternatively,
restrict (C) for cross-fitted families to counts with at least 2 clusters per fold, refuse it
below with an R5-style message, and read those counts as withheld. Add a unit test at J = 5.

### M5 (major). The floor rule's family-wise pass probability is neither computed nor protected

F_f needs **every** count above it to pass, and a finite-sample red "keeps the floor above that
count". In-sample LTMLE has 19 counts × 2 laws = 38 cells, each with G1, G2 and two control
clauses. At a per-cell pass probability of 0.99, all 38 good cells pass with probability about
0.99³⁸ ≈ 0.68. One chance red at, say, J = 15 then sets the floor at 16 even when every count from
4 passes, and no rerun is allowed. The study can be uninformative without any defect. The guide
asks for a family product of at least 0.95 when sizing a family.

**Remedy.** In the design test, compute for each family and each candidate floor the probability
that all cells above it pass at the pilot values. Size R (or the per-cell confidence) so that this
probability is at least 0.95 at the expected floor. Alternatively, declare before the run a
multiplicity-aware reading: for example, a red cell above a run of passing counts is diagnosed
with paired fresh seeds under the guide's rerun rule before it sets the floor.

### M6 (major). The floor gate certifies about 0.91 coverage, and 2.3 says the opposite

G1 (0.90 lower end at R = 4,000) passes a true all-draw coverage of 0.912 with probability 0.49,
and 0.915 with probability 0.74 (M3's command). The plan says of the probe's 0.913 to 0.925
cross-fitted `unequal40` readings that "the decision rule keeps the floor where it fails". It does
not: without withholding, those counts pass. Q2's monotonicity argument is right: the committed
anchors (lower ends 0.913 to 0.92) were set by this rule. So the rule itself is not a lowered
threshold, but the claim the floors make must say what it certifies.

**Remedy.** Answer Q2 explicitly. Either (a) keep G1 at 0.90 and state in 2.2, 5.8 and the
docs that a floor certifies an all-draw coverage lower end of 0.90 at R = 4,000 (point coverage
about 0.91 or more), with the SE ratio published, or (b) add a declared shown-only SE-ratio 99%
interval inside [0.80, 1.20] (the existing screen) to "passes", applied to the anchors too. Delete
the sentence in 2.3 either way.

### m1 (minor). `DEVIANCE_FLOOR = 1e-6` is an absolute deviance and depends on the row count

Separated deviance at 100 iterations grew with rows: 9.4e-8, 2.5e-7 and 3.6e-7 at 29, 34 and 42 rows
(`irls.py`). Nodes at 4 `unequal40` clusters hold up to about 280 rows, and S-b cells at larger J
can exceed 1e-6 and still raise, which G1 counts as a miss for a study-learner artifact.
**Remedy.** Detect separation scale-free: for example, a binary target with deviance below
`1e-8 × null deviance`, or every fitted value within 1e-6 of its 0 or 1 target. Test it on a
separated design with at least 300 rows.

### m2 (minor). The jackknife "nuisance term witness" asserts a property from one draw

On one draw at J = 30, two variance estimators each have a relative SD of about √(2/29) ≈ 0.26,
so "smaller by more than 5%" is seed luck. The projection term is also zero when Q̄ is correct,
and the plan does not say Q̄ is misspecified. **Remedy.** Compare the jackknife on a fixed draw
with the numerically computed stacked-estimating-equation sandwich (nuisance scores included),
with a tolerance of O(1/J), on a law with misspecified Q̄. As the mutation, the efficient-curve-only
variance must differ from it by more than the tolerance.

### m3 (minor). The contrast phantom test cannot fail on static regimens without clusters

`trained_on` holds the regimen's followers (`sequential.py:711-715`), so `always` and `never`
fit disjoint rows after the first treatment node. A "shared phantom" covariance is then zero, and
the mutation in 4.2 passes. 2.5(3) "two regimens' node noises share rows" is also false here.
**Remedy.** Build the fixture on clusters, or on overlapping dynamic regimens, and correct 2.5(3).

### m4 (minor). S-i's firing-share arithmetic is wrong

The plan uses "about n/2 followers" and a single node. Followers of a static regimen after two
treatment nodes with g ≈ 0.5 are about n/4, and either of nodes 3 and 4 can fire. The stand-in
measured firing shares of 0.945 and 0.758 at n = 200 and 500 (B1 output), against the plan's 0.6
and 0.3. At n = 2,000 the firing count is in the hundreds, not about 30, so the "reported at
n = 2,000" decision rests on a wrong number. **Remedy.** Compute firing shares exactly from the law
in the design test and set the gated firing-floor cells from them.

### m5 (minor). The supplement's width is not reported

In the stand-in, the supplemented interval covered 1.000 on firing draws at n = 200 (`ĥ_U ≈ 0.07`
at m ≈ 50, against a true hazard of 0.005):

```console
$ python /tmp/claude-0/x54-review/si_control2.py 200 4000
supplemented coverage firing=1.000 nonfiring plug-in=0.986 all=0.999
```

**Remedy.** Report the median half-width ratio of the supplemented and oracle-node intervals and
the over-coverage reading against 0.99 for every S-i cell, and state the width cost in
`longitudinal-tmle.md`.

### m6 (minor). The clustered loading ignores cross-node correlation within a cluster

σ̂²_node sums ℓ²_{t,u} over nodes. Residuals of different rows of one cluster at different nodes
can be correlated, so the ρ = 1 bound needs (Σ_t ℓ_{t,u})² per unit. **Remedy.** Use the per-unit
sum over flagged nodes, or argue the cross terms away, and add it to the clustered witness.

### m7 (minor). The docs page list is incomplete

`grep -rn "X54\|3 to 9\|4 to 19\|3 to 19" docs` also hits pages the section 6 table omits:
`docs/workflow.md:177` (a data-scientist page: "From 3 to 9 households"),
`docs/examples/cross-fitting.ipynb:733`, `docs/technical-reference/conditional-effects.md:459`,
`structural-dynamic-effects.md:202` (keeps 20; check the wording), `inference.md:220` (status
row) and `:445` (bootstrap row), `cv-tmle.md:569`, `evidence.md:225`, `roadmap.md:206`,
`method-evidence/clustered-few-cluster-tmle.md:257`,
`few-cluster-cross-fitted-longitudinal-tmle.md:6` and `:115`, `docs/architecture-invariants.md:338`
(part (i) keeps `constant_node_plugin` for the R2 kinds, so the status still reads a fitted
quantity), and `docs/user-guide/results-assessment.md:169` (uses `X54` as its example id). Tests:
`tests/unit/test_support_label.py:510` and `test_cluster_status.py:267,478` assert `"X54"` in the
support evidence. **Remedy.** Add them to the table.

### m8 (minor). Line anchors drift

`ClusterReference` is at `influence.py:583`, not `:467-547`. `tmle.py:5482-5490` is a fold-split
call, not fold-normalised weights. `inference.md` cites (`:466-472` fold variance, `:448-452`
bands) are off by about 10 lines; the J−V paragraph is `:453-458`. **Remedy.** Correct them.

### m9 (minor). A Wang et al. claim is not in the sources file

"Section 5.1: the machine-learning arm is a Super Learner of GLMs, regression trees and neural
networks" is absent from `sources.md` §4, and section 6 plans to cite Wang's Section 5.1 in
`references.md`. **Remedy.** Record the reading in `sources.md` through the research thread, or
drop the claim.

### m10 (minor). S-e has no failing control for its instrument, and k = 2 can miss its pass target

Only the IID clause is gated. Nothing shows that the variance-ratio statistic flags a biased
variance. With heavy-tailed totals the plan's sizing function falls below 0.90 at k = 2:

```console
$ python -c "import sizing as s; …variance_ratio_pass(k,ku,4000,sims=1500)"
2 0.0 0.989 | 2 0.5 0.968 | 2 2.0 0.835 | 6 0.5 0.99 | 10 0.5 0.995
```

The function also assumes a normal ψ̂ for the denominator's variance. **Remedy.** Gate one
mis-centred arm as a must-fail control (for example `pooled_centered` at V = 2, if the pilot shows
bias), and include the kurtosis of ψ̂ in the design test. Separately, S-h's 1,000-replicate primary
(about 5 CPU-h) is missing from the budget table.

### n1 (nit). 4.1's "after `q` clipping" does not apply

A binary outcome refuses `q_bounds` (`tmle.py:2734-2735`). The test should assert the bound the
targeting actually applies.

### n2 (nit). The probes ran a different configuration

2.3's readings used the committed exact propensity, while S-a fits an estimated one (B4). Say so
where the probes size the pilot.

## Checks with no finding

- Linear-remainder verdicts (2.1, 2.5, 2.6) pass the audit's test. The DR-TMLE floor is lowered
  only under H2.
- Part (i) fixed-law validity (2.5(4)) and conservativeness at a true hazard of exactly 0
  (2.5(5)) are right. S-i's zero variant reads the node on every draw.
- Counting withheld and lost draws as misses measures the shipped behaviour, with shown-only
  coverage published (subject to M2 for the learner). The floor rule is declared before the run.
- (B)'s inflation and df, and the band arithmetic of part (e), are right. The S-h and jackknife
  budgets are honest within the smoke re-measure.
- Wall-time and order of PRs.

## Open questions

| # | answer |
| --- | --- |
| Q1 | Agree: misses in G1, shown-only coverage published. Add the package-GLM lost share (M2) |
| Q2 | Keep 0.90 for floors (monotone with the anchors), but adopt M6 (a) or (b) and say what it certifies. Not acceptable for (h) caveat removal (B3) |
| Q3 | Agree (0.10). G1 counts lost fits |
| Q4 | Agree: `reporting` |
| Q5 | Agree: per family. Floors must hold for the harder known-mechanism configuration (B4) |
| Q6 | Agree |
| Q7 | Agree conditional on B1 and B2 being fixed, with width reported (m5) |
| Q8 | Agree: refuse with R2 |
| Q9 | Agree: default library, with B3's gates and a stacked control |
| Q10 | In place, with a scale-free separation test (m1) and M2's reported package-GLM arm |
| Q11 | Agree: a standard step for finite-dimensional nuisances (stacked estimating equations plus the classical jackknife expansion), for in-sample fits and for cross-fitted fits only where every fold keeps at least 2 clusters (M4) |
| Q12 | Agree (covariate count floored at 2). The d5 cell is the only place p > 2 is measured; say so in the docs |
| Q13 | Agree |
| Q14 | Let the study decide, but on the same draws as (A) and (B) (M3) and with M4's fold rule |
