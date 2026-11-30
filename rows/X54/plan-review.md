# X54 plan rev 1 (part (l)): review 1

**Verdict: amend then implement.** Plans commit read: `aa45a198` (`rows/X54/plan.md` rev 1, pilots
`rows/X54/diag/l-pilot/`). Code read at cleverly-tmle `69f2ff1e7`.

Counts: **2 blockers, 8 majors, 10 minors, 4 nits.**

Two notes on the environment, which do not affect the findings. (1) During the review another session
committed to the cleverly-tmle branch (HEAD moved to `2fd18c464`, adding `_plan_jackknife` to
`tmle.py`), and the working tree also showed an uncommitted edit to `tests/unit/test_method_evidence.py`.
I re-read every `tmle.py` cite from `git show 69f2ff1e7:src/cleverly/estimators/tmle.py`. Every
other file I cite has no diff against `69f2ff1e7`. (2) My first check script wrote two CSVs into the
cleverly-tmle root because of the shell's working directory. I moved them to scratch at once, and
neither is tracked.

Scratch checks (kept, cited below): `/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review/`
(`ate_check.py`, `ate_check2.py`, `ref_check.py`, `scope_probe.py` and their CSVs).

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| Shipped floors `CLUSTER_INTERVAL_FLOORS` 6/6/8/8/6/4 and `ARM_MEAN_INTERVAL_FLOORS` 8/15/12/9, `MEASURED_LONGITUDINAL_DESIGNS` (1,False)/(2,True) (`_inference_status.py:179-249`) | verified |
| `estimand_interval_floor` (381-414), `floor_table` (417-455), the two status records (940-1030), `FEW_CLUSTER_ESTIMAND_STATUS` (1380-1383) | verified |
| `few_cluster_estimand_plugin` is assigned in one place, `unmeasured_estimand_status` (`cluster.py:751-815`, return at 815), called from `tmle.py:7023-7034`, `estimator.py:5038-5060` and `5703-5708` | verified. The replay path `estimator.py:12449-12479` also calls `_estimates` with `measured_design`, and the plan does not name it (m6) |
| Fold-evaluated refusal of `rr`, `or`, `msm` (X61), `tmle.py:3470-3493` | verified |
| Fold-evaluated clustered ATT/ATC need equal treated (control) mass per cluster, `fold_evaluated_cluster_refusal` 844-972, raised 3553-3560 | verified. The same function also refuses *every* estimand at unequal total mass (n2) |
| `DRTMLE` refuses ATT/ATC (`drtmle.py:1818-1831`, F5) and `msm=` (`1049-1051` via `drtmle_axis_refusal` 478-500, X50) | verified. `DRTMLE` computes `ey_obs`, `par` and `paf` (`MEAN_GROUP_ESTIMANDS`) |
| Bootstrap `estimand_floors` stamp `tmle.py:4019-4027`, read at `results.py:1622-1645` | verified |
| MSM link read at `tmle.py:7985`; `msm=`/`reference=` refusal `estimator.py:5970-5978` | verified |
| `has_censoring` at 2393 | in `longitudinal/data.py:2393`, which the plan does not name (n1) |
| `EXEMPT_STUDIES` at `_support_rows.py:7491`, with the arm-mean reasons at 7533-7548 | verified |
| `arm_mean_floor` rule (`few_cluster_floor.py:1968-2045`): smallest count above every red, a red at 39 gives 40, never chance | verified |
| G1 plug-in probabilities in 5.0 (1.000 ... 0.061/0.096), G2 0.889/0.981 at 0.19 SD | verified (command C1) |
| "ATC near the edge (0.870)", "0.928 at 10 gives about 0.99 at 3,000" | verified (C1: 0.870; 0.998) |
| "Stacked ATC at 6 ... clause 2 passes with plug-in probability 0.40 at 6,000" | **not reproducible** (m1) |
| Pilot summaries (coverage, SE ratios, paired ratios) quoted in 5.1 | match `share-c-4-m8-summary.txt` and `share-c3-m0-summary.txt` |
| Pilot law = declared `unequal_share` | **no**: the pilot omits the outcome term $0.8aV$ (m2) |
| Committed arm-mean medians and minima, control upper ends 0.59/0.68 (5.0) | verified (C6: all-draw medians 0.929-0.940, minima 0.801-0.915, the 0.801 at `tmle_stacked_d5_estimated-ey0__unequal_arms__j4`; controls 0.594, 0.681) |
| Per-fit CPU s in-sample 0.012, stacked 0.025, fold 0.027, `DRTMLE` 0.77 | verified to rounding (C7: 0.011, 0.023, 0.027, 0.769) |
| S-l1 budget 104 CPU-h property; S-l2 380 + 180; S-l3 1,690 + 800 | arithmetic verified (254 node-regimens over the 28 designs, x2 references, x0.012 s = 6.1 s per draw). The MSM in-sample 0.0185 s is extrapolated, not measured (m9) |
| 1.1 statuses of ATT, `rr`, `or` "established by the probes" | **not by `probe.py`**: its loop is `for fit in ():` (m3). Code reading supports the table |
| Theory table (ATT/ATC, `rr`/`or`, MSM, LTMLE curves), linear-remainder verdict | verified against `guide/linear-remainder-audit.md` (TMLE ATT/ATC, RR/OR, MSM and LTMLE rows: product remainders; `DRTMLE` H2 under a declared mechanism) |
| "laws keep every arm mean in [0.2, 0.8]" | **false for the panel law's curves** (M7) |
| §6 "their fixtures are not clustered at few clusters" | **false** (m5) |

## Findings

### B1 (blocker). The S-l1 share law makes the measured ATE fail at 10 clusters, and S-l1 does not read the ATE

The plan reads the in-sample ATT's 0.905 at 10 clusters as a property of the ATT ("its floor is
predicted to rise"). S-l1 fits `estimands=("ey0", "ey1", "ate", ...)` but gates no ATE or arm-mean
cell on the new laws. On the plan's own share law, the measured contrast fails in the same way:

- C2: `ate_check.py` (pilot_m8 law, unequal sizes, $c=-4$, $m=8$, $V$), 2 x 500 draws, $J = 10$:

  ```
  in_sample_known ate 1000 0.909 99% CP lower 0.883 SEratio 0.907
  in_sample_known att 1000 0.895 99% CP lower 0.868 SEratio 0.899
  stacked_estimated ate 1000 0.935 99% CP lower 0.912 SEratio 1.008
  stacked_estimated att 1000 0.922 99% CP lower 0.898 SEratio 1.028
  ```
- C3: `ate_check2.py`, 2 x 400 draws:

  ```
  10 in_sample_estimated ate 800 0.918 99% CP lower 0.889 SEratio 0.912
  10 in_sample_estimated att 800 0.915 99% CP lower 0.886 SEratio 0.905
  15 in_sample_known ate 800 0.93 99% CP lower 0.903 SEratio 0.971
  15 in_sample_known att 800 0.935 99% CP lower 0.909 SEratio 0.97
  ```

The in-sample ATE, whose shipped floor is 6, covers 0.909 (SE ratio 0.907) at 10 clusters. That is
the ATT's shortfall, on the same draws. At 0.909, G1 passes with probability 0.41 at R = 6,000
(C1). So the shortfall belongs to in-sample `TMLE` on this law, not to the ATT. Run as written,
S-l1 would raise the ATT floor above 10 while the ATE on the same draws stays unlabelled from 6.
That claim would be both unsupported and inconsistent.

This is also new evidence against the accepted "shipped contrast floors stand". The accepted
decision was made on laws whose contrast carried latent 0.6, or whose ATE was read only through
stacked transfer checks. On this law the in-sample ATE fails at 10. It is what check 6 asks about:
the predicted fail at the default is not a bug in the ATT's label alone, but a gap in the in-sample
family's labels on this law, for the ATE from 6 and for every estimate from 10. C2 and C3 are 1,000
and 800 draws. `guide/studies.md` (Sizing, "Coverage readings") requires 3,000 disjoint draws
before an under-coverage is narrated, which binds the plan's 0.905 (800 draws) too.

**Remediation.**
1. Gate the ATE and `ey0`/`ey1` of every S-l1 configuration as transfer checks on every new law
   (`equal10_share`, `unequal_share`, `equal10_crd`), as S-l2 does for the LTMLE measured design.
2. Declare the consequence before the run. A transfer red at or above the shipped floor is
   diagnosed. If no defect is found, the family's entry becomes max(shipped, measured), by the
   plan's own Q6 logic.
3. Take this to the coordinator now, because it can move a shipped contrast floor (an accepted
   item).
4. In the pilot, confirm the in-sample shortfall on at least 3,000 disjoint draws, and diagnose
   it: in-sample overfit of the outcome fit at about 100 rows, or the known-g IC variance. Do not
   weaken the law, which `guide/studies.md` calls gaming.
5. Read every kind's floor against the ATE's cell on the same law and count.

### B2 (blocker). The refactor PR lowers the labels of unmeasured `LTMLE` estimates on the cross-fitted measured design

1.2 item 1 moves the shipped `LTMLE` contrast floors (6, 4) and arm-mean floors (12, 9) into
`LONGITUDINAL_ESTIMAND_FLOORS[(family, design, kind)]`. 1.2 item 3 defines `contrast` as *any*
static plan against the reference static plan, and `arm_mean` as *any* static plan's mean. Under
`regimen_kind`, `first` (top level at node 1, then 0) is `"static"`.

Today `_static_arm(first)` is `None` (`estimator.py:5282-5292`), so the mean of `first` reads the
default 20 (`estimator.py:5131-5133`), and `first vs never` is not `measured_contrast`, so it reads
20 (`5175-5187`). After PR 1 they would read entries 9 and 4 on (2, 2, every_node, end). Those are
unmeasured estimates, unlabelled from 9 and 4: an anticonservative label change in a PR declared
"no behaviour change". The converse problem comes with S-l2. A red of `first vs never` raises the
shared `contrast` entry, and so labels the measured always-versus-never contrast, which S-b certified
at 4. A red of `first`'s mean likewise raises part (k)'s 9. Either way one estimate moves another's
shipped claim.

**Remediation.** Give the measured estimates their own kinds: `contrast_always_never` and
`arm_mean_always_never`, or key the entries by the regimen pair. Then "other static pair" and
"other static plan mean" are separate kinds with no entry until S-l2 registers. Add the
old-against-new status equivalence test of M3, with `first` on the cross-fitted measured design as
its witness.

### M1 (major). The estimates kept at the default floor (open question 2): scope and honesty

1.3 keeps multi-arm names, `ey_obs`, `par`, `paf`, policies, IPSI, projections and stratum estimates
at the default. It omits the point regime targets that floor-family `TMLE` fits also compute:
`ey_regime`, `ate_regime`, `ey_known_regime`, the learned and optimal rules, `ey_natural_course`
and `ey_rr_tilt` (`TARGETS` groups `regime`/`mtp`/`ipsi`, C4).

C5 (`scope_probe.py`) gives in-sample `TMLE` at 8 clusters:

```
{'ate': 'influence_curve', 'ey_obs': 'few_cluster_estimand_plugin', 'par': 'few_cluster_estimand_plugin', 'paf': 'few_cluster_estimand_plugin'}
```

From 10 clusters these estimates are unlabelled, a supported claim that no study measured. The
registered evidence says the default is not safe: the `DRTMLE` arm means fail up to 14 (floor 15),
and B1 shows in-sample `TMLE` failing at 10 on the share law. A docs sentence such as "not a measured
regimen kind" beside an unlabelled interval is therefore not honest. The plan's part (m) defers the
gap, which conflicts with Eric's fix-in-row rule. "Each needs its own law" is a cost reason, and
the rules exclude cost.

**Remediation.**
- Bring into S-l1, on its existing laws: `ey_obs`, `par` and `paf` (no new law), and a known
  deterministic point rule ($1\{W_1>0\}$).
- Add a three-arm variant of the share law for the multi-arm names.
- Bring into S-l2: known stochastic regimens.
- For the rest (learned rules, MTP policies, IPSI, projections, stratum estimates,
  `policy_weighted`): measure them in this row, or, if the coordinator rules they need another
  study, label them below `FEW_CLUSTER_THRESHOLD` (40) until measured, with that reason in the docs.
- In either case, complete the 1.3 list.

### M2 (major). Derived estimates go around the per-kind floors

`result.contrast(...)` takes its inputs' status (`inference/results.py:133-157`, `smooth_contrast`
457-545; `estimator.py:2483-2545`). On a fold-evaluated fit at 8 clusters, `ey0` and `ey1` read
`influence_curve` (arm-mean floor 8). So
`result.contrast(lambda x: np.log(x[0] / x[1]), ["ey1", "ey0"])` shows an unlabelled log-ratio
interval at 8 clusters. The fit itself refuses `rr` (X61), and no study measured a ratio there.
The same holds for a cross-fitted `LTMLE` arm-mean ratio from 9. `inference.md` (Clusters, "A
contrast built after the fit ...") documents only the conservative direction. Derived estimates
are "other estimates" of part (l).

**Remediation.** On a clustered floor-family fit, a derived estimate takes
`few_cluster_estimand_plugin` below the default floor of its kind. Exempt it only when it equals a
reported kind, such as the difference of the two arm means. Add a test with the log-ratio witness,
and state the rule in Clusters.

### M3 (major). No test proves that PR 1 changes no shipped floor or label

The plan asserts "no behaviour change" but tests only the new behaviour (tests 1-6). Beyond B2,
the redesign changes other inputs of the status:
- `panel_design` reads censoring per node, where `measured_design` reads `has_censoring`
  (`estimator.py:5271`, `data.py:2393`). A 2-node panel censored at node 2 only is "measured"
  today and `None` after PR 1, and the label of its contrast changes. So does a panel that declares
  censoring columns with no events.
- The `not data.reports_curve` guard goes (5048).
- A constant node whose observed level set is `{0}` passes `measured_design` today and may fail
  the new `{0, ..., L-1}` rule.

**Remediation.** Add a fast test that computes every estimate's status under the old rule
(`_inference_status.py:381-414`, `estimator.py:5038-5060`, `5131-5133`, `5175-5187`, frozen in the
test) and under the new tables. Run it on a grid: each family; point names; `LTMLE` designs at 1-3
nodes, 2-3 levels, every censoring pattern incl. partial and no events, end/survival/competing;
regimens never/always/first/middle/rule; counts on both sides of each floor. Assert equality,
except a declared list of intended changes, each with its reason. Define censoring as the declared
censoring columns, not the realized events, and test both cases.

### M4 (major). The chance of a red raising a floor is not computed for keys with hundreds of cells

`kind_floor` raises a key above any red and never reads chance. S-l2 and S-l3 keys hold many cells.
For example, `arm_mean` on a three-level three-node survival design has 3 static plans x 3 horizons
x 2 size laws, at every count from the floor to 39.

At a true all-draw coverage of 0.92, each cell passes G1 with 0.998 at R = 6,000 (C1). So a key
with about 180 cells above its floor passes them all with about $0.998^{180} \approx 0.70$, before
G2 (0.981 at 0.19 SD). Across about 400 keys, several floors would rise on a calibrated interval.
That error is conservative, but the study then reports a floor its data do not support. The
plan's M5 rule targets 0.95 family-wise yet caps R at 6,000, and it does not say over which cells
it is computed.

**Remediation.**
1. In the design tests, compute from the pilots each key's probability that every cell above the
   predicted floor passes. Report the expected number of keys raised by chance.
2. Where a key falls below 0.95 at R = 6,000, declare more replications for that key's cells, or
   declare before the run that the key's floor is read from the counts and the cell union it was
   sized for.

### M5 (major). S-l2 and S-l3 measure only known mechanisms, but the floors ship for estimated ones

The `LTMLE` cells fit `ParametricKnownMechanism` (`few_cluster_floor_ltmle.py:274-275`), which the
package reads as a parametric learner, so the entry applies to fits that estimate their mechanism.
The point families gate known and estimated configurations together ("a count passes only when
both do", `_support.py:1150-1152`). The new designs are where estimation matters most. A
three-level three-node design gives about 2 always-followers per cluster of 40 (plan 5.2), and at
4 to 6 clusters a fitted multinomial GLM is far noisier than the oracle.

**Remediation.** Add an estimated-mechanism configuration (binomial or multinomial GLM treatment
and censoring learners) to S-l2 and S-l3, at least on the three-level and three-node designs, and
gate it beside the known one. Otherwise restrict the entries to declared mechanisms, by splitting
the family on the axis as `DRTMLE`'s family is split, and state that.

### M6 (major). The known mechanism of the new panel law is not planned, and has no column-order witness

`KnownLongitudinalMechanism` (`tests/studies/canonical_ltmle.py:181-221`) is keyed by design width,
hard-codes binary classes (`classes_ = [0, 1]`), and its docstring warns that "a reordering within
a width would not [raise]". The 28-design law needs three-level multinomial probabilities, one to
three nodes, and survival and competing panels, and some of those designs share a width. Section
3.2 does not list the class. A mechanism read off the wrong columns, beside the study's
misspecified outcome GLM, biases cells, so a floor can rise or a cell pass for the wrong reason.

**Remediation.** Add a known mechanism to `clustered_panel_laws` with the design shape passed
explicitly, not inferred from the width. Add a test against the generating probabilities on every
design and node, as `test_ltmle_crossfit_method_study.py` does, with a column-swap mutation that
fails.

### M7 (major). The panel law's curves sit in the rare-event regime at early horizons

Sections 2 and 4.7 state that every arm mean lies in [0.2, 0.8]. The declared survival and competing
hazards do not keep that. C8:

```
a 0 risk h1 0.129 cause-1 incidence h1 0.074 other cause 0.055
a 1 risk h1 0.091 cause-1 incidence h1 0.046 other cause 0.045
```

At 4 to 10 clusters of 40 rows, with about 5% of rows following `always` on three-level designs,
early-horizon cells will see few events among followers. They will withhold under
`constant_node_plugin`, or sit in F31's rare-event regime, so availability rather than the cluster
interval would set the curve floors. Test 7 as written would also fail on the declared law.

**Remediation.** Raise the hazard intercepts, for example $-1$, so that every reported horizon's
risk and incidence lies in [0.2, 0.8]. Or restrict the gated horizons and declare the rest
reported. Put the range check per outcome type in the design test, and pilot the lost and
withheld shares per design.

### M8 (major). The clause-1 licensing rule has no terminal case

Section 5.0 requires, for every kind, a licensed law of each size type, and otherwise raises the
latent "by the declared step" and repeats the pilot. Two cases cannot terminate:
- (a) Fold-evaluated ATT and ATC run only on `equal10_crd`. The fold-evaluated fit refuses every
  estimand at unequal sizes (`tmle.py:916-920`), so no unequal law can exist.
- (b) S-l2 declares one step ($v \sim U[0.75, 1]$) at $\delta = 0.95$, close to the cap of
  $p + \delta u \min(p, 1-p)$. S-k2's probe read 0.64 to 0.81, and per-node independent latents on
  curves dilute the cluster effect further.

The previous review found that a control on an arm with no cluster latent cannot be licensed. A
kind with no licensed law has no informative control.

**Remediation.** Exempt fold-evaluated ATT/ATC from the unequal requirement, and say so. Declare
the terminal rule before the pilot: after the last step, clause 1 is reported only for that kind,
its reds read `control unpowered by law`, and the docs state that the kind's floor rests on
positives and clause 2. Or declare a stronger latent construction, such as a shared component
across nodes, with exact truths preserved.

### m1 (minor). The "0.40" clause-2 pass probability does not reproduce

C9 runs `control_pass_probability` for stacked ATC at $J = 6$ (SE ratio 1.121 [1.006, 1.249]; paired
0.574, upper end 0.619). Rescaled from 797 to 6,000 draws, the result is 0.978. Not rescaled, it is
0.184. Neither is 0.40. Compute the predicted reds in the design test.

### m2 (minor). The pilot's law is not the declared law

`pilot_m8.py:13,28` has $0.5V$ but no $0.8aV$, which 5.1 adds so that ATT and ATC differ. The
pilot truths differ by $|{-0.0601} + 0.0567| = 0.0034$, below test 7's 0.02. Label the quoted
coverages as from the law without $aV$, and re-pilot on the declared law before the declaration.

### m3 (minor). The pilot scripts do not reproduce what the plan cites

- `probe.py:23` loops `for fit in ():`, so it probes no ATT, `rr` or `or` status.
- `read_pilot.py:4` globs only `pilot_point_[12].csv`, so it cannot regenerate the m8 summary.
- The pilot CSVs lived in a scratch path that no longer exists.

Fix the loop and the glob, and keep the per-draw CSVs in `diag/` (summarized, not printed).

### m4 (minor). Test 2 is wrong at the family floor and too costly as specified

For an entry equal to its family floor (the moved `LTMLE` contrast entries 6 and 4), the estimate at
entry - 1 reads `few_cluster_plugin`, not `few_cluster_estimand_plugin`, so the test as written
fails. One constructed fit per key and count for about 400 `LTMLE` keys is also a CI budget risk
(`tests/ci-budget.json`).

**Remediation.** Fit once per (family, design) at a count c, and patch every kind's entry to c and
c + 1 on that fit. Assert `few_cluster_plugin` below a floor-equal entry.

### m5 (minor). Section 6 misdescribes some status readers

- `sensitivity/marginal.py:556` *refuses* the marginal bound for `few_cluster_estimand_plugin`; it
  does not "treat it as labelled". A new floor therefore changes which estimates
  `marginal_bounds` answers (`assessment.py:6921`).
- The capability sweep has clustered few-cluster kinds: `floor_mixed_tmle` and `floor_mixed_ltmle`
  (`_capability_sweep_support.py:1793-1810`, `3662-3666`), read by
  `test_capability_row_sweep.py:169-176` and `test_plotting_result_matrix.py:520-524`.
- `test_cross_fitted_longitudinal_msm.py:904` asserts the MSM status at 19 clusters, which flips
  in PR 3.

Name these in 6 and extend `floor_mixed_*` with one new kind on each side of its floor.

### m6 (minor). The docs and test list is incomplete

Command C10 (`git grep` for the three names and the status in `docs/` and `tests/`) also finds:

- `docs/technical-reference/scope-and-refusals.md:152` ("lower or higher for their arm means")
- `method-evidence/few-cluster-floor-tmle.md:1563`
- `few-cluster-floor-cross-fitted-ltmle.md:399`
- `tests/canonical/few_cluster_arm_means{,_ltmle}/README.md:16` and `regenerate.py:11`
- `tests/unit/test_longitudinal_mixed_node.py:550` (a registry that names `measured_design`)
- `test_cluster_interval_floors.py:115`, `test_cluster_status.py:679-748`,
  `test_few_cluster_floor_design.py:1323-1859`, `test_few_cluster_reference.py:767`,
  `test_support_review_fixes.py:20,156`, `test_inference_status_registry.py`,
  `test_longitudinal_cluster_status.py`
- `tests/e2e/test_ltmle_multivalue.py:205`
- the replay call `estimator.py:12478`

`few_cluster_estimand_plugin` itself appears in `cv-tmle.md`, `longitudinal-tmle.md`,
`inference.md` and the roadmap, all of which the plan lists.

### m7 (minor). S-l2's second fit duplicates the first (equal merit, fewer fits)

C11 (`ref_check.py`, one cross-fitted draw, `reference="never"` against `"always"`):

```
max |dpsi| on common names 0.0
max |dse| 0.0
```

The level fits do not depend on `reference=`. The contrasts against `always` are differences of the
first fit's level curves, composed as `_estimates` composes them (`with_components`, MOVER). So
compute them from the first fit, or with one smoke check that the package's second-fit rows agree,
and halve S-l2's property work (about 280 of 560 CPU-h) with no claim lost. A contrast's status
under the new tables is then read in the fast test (M3), not the study.

### m8 (minor). The design key's censoring is underspecified

"Read from the data's censoring columns per node" does not say whether a declared column with no
events counts. Fix it to declared columns (M3), and record it in `PanelDesign`'s docstring and the
docs claim of 1.3.

### m9 (minor). The MSM timing is partly extrapolated

The in-sample MSM cost (0.0185 s per node and regimen) is scaled from the plain fit's ratio, not
measured, and `msm1.py` times only $J = 10$. Measure both families across counts in the pilot
before the brief.

### m10 (minor). The shipped entries omit two measured keys

Section 3.1 requires an entry for every measured key, including those equal to the default. 1.2
item 1 moves only 8/15/12/9 and omits in-sample and stacked `arm_mean` = 10, which part (k)
measured. Add them in PR 1.

### n1 (nit). Name the file of the `has_censoring` locator

"has_censoring, 2393" is `longitudinal/data.py:2393`.

### n2 (nit). The fold-evaluated admission also needs equal total mass

1.1's admission for fold-evaluated ATT/ATC also requires equal total mass per cluster
(`tmle.py:916-920`).

### n3 (nit). The S-l3 design does not separate `middle` from `never`

In S-l3's design $s$ (share of nodes at the top level) is 0 for both `middle` and `never`.
$s = $ mean level / $(\ell - 1)$ separates them.

### n4 (nit). The node-1 treatment probability reads an undefined $L_1$

5.2's treatment probability reads $L_k$ at node 1, where no $L_1$ exists. Say $L_1 \equiv 0$.

## Open questions

1. **S-l3's size.** Keep the full cross. Each link needs its own fit, because the targeting solves
   that link's score. Each design is its own claim. The roadmap's acceptance needs every count from
   the contrast floor. R comes from the M5 rule. I found no S-l3 design of equal merit with fewer
   cells. A top-down stopping design would give the same floors but drop the below-floor counts
   that acceptance requires. The equal-merit saving is in S-l2 (m7).
2. **Estimates outside (l)'s list.** They should join this row (M1). The fix-in-row rule and the
   rule that cost never decides both apply, and `ey_obs`, `par`, `paf`, the point rules and the
   multi-arm names need at most one new law. The plan's handling is not honest as written: an
   unlabelled interval from 10 or 20 is a supported claim, and registered evidence shows the
   default failing. At minimum, label anything left unmeasured below 40, with the reason.
3. **Status text length.** Agree. Also expose each estimate's own floor, in the summary or on the
   estimate. The static status text will no longer say which floor applied, and today only the
   bootstrap stamps it.
4. **Fold-evaluated ATT/ATC on one admitted law.** Agree. It is the only admitted design, since
   equal sizes and equal treated counts make the cluster treated share constant. Apply the M8(a)
   exemption.
5. **One floor per kind.** Agree for horizons, links and coefficients, which is conservative.
   Disagree where a kind would merge a measured estimate with unmeasured ones (B2).
6. **Transfer checks on a second law.** Agree with max(shipped, F) for the measured estimate's own
   cell. Apply the same rule to the point ATE and arm means on S-l1's new laws (B1).

## Commands

All are run from `/home/user/cleverly-tmle` with `PYTHONPATH=.` and `.venv/bin/python`, unless noted.
Scratch dir: `S=/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/x54l-review`.

- **C1:** `g1_pass_probability(c, R)` from `tests.studies.few_cluster_floor`, for c in
  (0.95 ... 0.928) and R in (3000, 4000, 6000). Selected results: 0.92 gives 0.88/0.965/0.998;
  0.915 gives 0.568/0.744/0.92; 0.905 gives 0.042/0.061/0.096; 0.914 gives 0.870 at 6,000; 0.909
  gives 0.405 at 6,000; 0.928 gives 0.998 at 3,000. `bias_pass_probability(.19)` is 0.889 at 4,000
  and 0.981 at 6,000.
- **C2:** `$S/ate_check.py 1 500 10` and `... 2 500 10`, two processes. Output as in B1.
- **C3:** `$S/ate_check2.py {1,2} 400 $S`. Output as in B1.
- **C4:** `MEAN_GROUP_ESTIMANDS` gives `['ate','ey','ey0','ey1','ey_obs','or','paf','par','rr']`.
  `TARGETS` groups: regime (`ey_regime`, `ate_regime`, `ey_learned_rule`, `ey_optimal_rule`,
  `ey_known_regime`, `ey_natural_course`, ...), ipsi, mtp (`ey_policy`, `ey_rr_tilt`, ...),
  effect_modification, msm.
- **C5:** `$S/scope_probe.py`. Output as in M1.
- **C6:** summary of `tests/canonical/few_cluster_arm_means{,_ltmle}/properties.csv`, positive
  rows, `all_draw_coverage` by family. Medians: `drtmle` 0.937, `ltmle_in_sample` 0.930,
  `tmle_fold_evaluated` 0.940, `tmle_in_sample` 0.930, `tmle_stacked` 0.934, `ltmle_cross_fitted`
  0.929. Minima: 0.915, 0.888, 0.915, 0.893, 0.801, 0.902. Control `paired_se_ratio_ci_upper`
  medians: 0.594 and 0.681.
- **C7:** `pilot-timing.csv` mean `main_seconds`: `drtmle` 0.769, `tmle_in_sample` 0.0111,
  `tmle_stacked` 0.0234, `tmle_fold_evaluated` 0.0267, `ltmle_in_sample` 0.0081,
  `ltmle_cross_fitted` 0.0465.
- **C8:** Monte Carlo over 2e6 normal draws of the declared node-1 hazard and cause share. Output as
  in M7.
- **C9:** `control_pass_probability(0.574, 0.0175*sqrt(797/6000), (1.121, 0.0472*sqrt(797/6000)), 6000)`
  gives 0.978; with the SDs not rescaled it gives 0.184.
- **C10:** `git grep -n "ARM_MEAN_INTERVAL_FLOORS\|MEASURED_LONGITUDINAL_DESIGNS\|ARM_MEAN_POINT_ESTIMANDS\|estimand_interval_floor\|measured_design\b\|measured_contrast\b" 69f2ff1e7 -- src tests docs`
  and `git grep -n few_cluster_estimand_plugin 69f2ff1e7 -- docs tests`. Files as in m6.
- **C11:** `$S/ref_check.py`. Output as in m7.

## Remediation (plan rev 2, 2026-11-30)

24 findings: 24 adopted, 0 rejected. The coordinator ruled B1 and M1 adopt and open question 1
(full S-l3 cross, with the m7 saving) before the revision.

| finding | verdict | sections changed | note |
| --- | --- | --- | --- |
| B1 | adopted | Summary, 1.4, 2 ("What the label can key on"), 5.1 (confirmation, transfer checks, pilot narrative), 5.4, 5.5, 8, 9 | Confirmation on 3,000 disjoint draws per cell with a four-part diagnosis is step 2, first; ATE and arm means of every S-l1 configuration gated on every new law; a confirmed red raises the family floor family-wide, because the tables cannot key on a law; open question 9.1 only if the row-level arm shows a readable feature |
| B2 | adopted | 1.2 items 1-3, 3.1 (`regimen_kind`, kinds), 4 tests 1 and 7 | Separate kinds `contrast_always_never`, `arm_mean_always_never` from `contrast_static`, `arm_mean_static`; `first` is the witness |
| M1 | adopted | Summary, 1.1, 1.2, 1.3, 2, 3.1, 5.1, 5.2, 7 | Measured: ey_obs, par, paf, regimes (static, known rule, known stochastic), IPSI, tilt, shift and modified policies, known-regime and natural-course values, projections, three-arm names, strata (row and cluster level), LTMLE stochastic and node policies. Labelled below 40 under a new `unmeasured_estimand_plugin`, each with its reason: learned and optimal rules and data-tuned policies (data-adaptive; the limiting-rule condition is not written for clusters, audit row 71), four or more arms, designs outside the grid, contrasts of two non-static regimens. `policy_weighted` is refused for every clustered fit (`estimator.py:556`), so it moved to the refused list |
| M2 | adopted | 1.2 item 5, 1.3, 3.1, 4 test 8, 7 | Stronger than the remediation: a derived estimate is labelled below 40, not below the default, to match M1's rule for unmeasured estimates; no exemption, because a callable cannot be matched to a reported kind |
| M3 | adopted | 4 test 7, 3.1 | Asserts no floor falls and lists the intended changes with reasons |
| M4 | adopted | 5.0 (Sizing), 3.2 (`key_pass_probability`), 4 test 13, budgets | Per-key R by family-wise pass probability 0.95, steps of 2,000, no cap; planning R 10,000 (`key_power.txt`) |
| M5 | adopted | 5.2, 5.3, budgets | Estimated-mechanism configuration on every design, gated with the known one (not only the three-level and three-node designs: the entry applies to estimated fits on every design); its cost ratio measured at 1.0 to 1.2 |
| M6 | adopted | 3.2, 4 test 11 | `PanelKnownMechanism` with the design passed explicitly; column-swap mutation |
| M7 | adopted | 5.2, 4 test 10, 2 | Hazard intercepts $b_1 = 0.2$, $b_k = -1.5$; cause share intercept 0.15; every gated point in [0.217, 0.703] (`hazard_range.txt`); lost and withheld shares piloted per design |
| M8 | adopted | 5.0, 5.1, 5.2 | Fold-evaluated family exempt from the unequal requirement; terminal rule declared |
| m1 | adopted | 5.1 | 0.40 replaced by C9's 0.978; predicted reds computed in the design test |
| m2 | adopted | 5.1, 4 test 10 | Pilot readings labelled as from the law without $aV$; re-pilot on the declared law before the declaration |
| m3 | adopted | 5.0, diag README | `probe.py` loop and `read_pilot.py` glob fixed, `probe.txt` regenerated; per-draw CSVs kept in `diag/` from the step-3 pilots (the rev 1 CSVs cannot be recovered) |
| m4 | adopted | 4 test 2 | One fit per (family, design), entries patched to c and c+1; `few_cluster_plugin` below a floor-equal entry |
| m5 | adopted | 6, 3.1 | Marginal refusal, the `floor_mixed_*` sweep kinds and their readers, the MSM test at 19 clusters |
| m6 | adopted | 7 | Every listed page, README, test and the replay call; a `git grep` gate in PR 1 |
| m7 | adopted | 5.2, 4 test 14, budget | One `reference="never"` fit per draw, contrasts against `always` composed and checked |
| m8 | adopted | 1.2 item 3, 3.1, 4 tests 3 and 7 | Censoring is the declared columns; declared for every node or none (`data.py:701-704`), so the rev 1 "some nodes" case does not exist |
| m9 | adopted | 5.3, diag `time_rev2*` | Measured: with one BLAS thread an MSM fit costs about the plain fit (0.059 against 0.077 s cross-fitted, 0.038 against 0.038 in sample), flat across 4 to 39 clusters; S-l3 is priced at the plain rates; the pilot measures both families across counts again |
| m10 | adopted | 1.2 item 1 | In-sample and stacked `arm_mean` = 10 move into the table |
| n1 | adopted | 0, 3.1 | `longitudinal/data.py:2392-2394` |
| n2 | adopted | 1.1 | Equal total mass (`tmle.py:916-920`) |
| n3 | adopted | 5.3 | $s$ = mean level / $(\ell - 1)$ |
| n4 | adopted | 5.2 | $L_1 \equiv 0$ |

Review open question 3 (expose each estimate's floor) is adopted too: 1.2 item 6, 3.1. Budgets
(declared, CPU-h): confirmation 2; S-l1 750 (return above 940); S-l2 1,360 (above 1,700); S-l3
3,860 (above 4,830).
