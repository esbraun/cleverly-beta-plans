# X221 plan review, Part B, rev 1

**Verdict: amend then implement.** The rule, the inventory table and the band exemption hold. Two gaps change labels: one
keeps `supported` on an interval that no cell measured, and one keeps `experimental` on a target that a cell measured.

Read: `rows/X221/plan-b.md` at plans commit `edf5c975`; code at cleverly-tmle `bd9cb302`, with no local change in the tree.
Counts: **0 blockers, 2 majors, 6 minors, 2 nits.** Section 2 of `plan.md` was not reviewed again.

Method: a script listed every `cleverly*` primary and every positive cell of the cited studies, with its verdict and true
value. `resolved_plans` with `plan_descriptors` ran on every support case. Small fits (n up to 4,000) read labels. No test
suite ran.

## Verified claims

| claim | verdict |
| --- | --- |
| 98 undeclared regimen rows, 91 to declare, 7 `G42.*` | right |
| 40 studies | not reproduced: the 98 rows cite 43 studies, and the 91 cite 41 (nit 1) |
| section 1, every line of the table | right as targets. No line has a wrong target. Finding 1 limits the interval of two lines |
| longitudinal-sdr | right. The primaries of the policy and mtp rows are in sample. `mtp_up`, `policy_mix`, `selection_weighted` and `clusters_*` run five folds, and each scores one difference |
| longitudinal-incremental | right. `mean_x2`, `per_node` and `tilt_then_static` reach `G33.cross_fitted`. The study's own mixed fit reads `(x2, x0.5, x1.5)` and `(x2, x2, 1)`. `known_x2` is a level (true value 5.419). `contrast_x2_in_sample` and `no_positivity` are differences |
| vector-mtp | right. All four longitudinal cells score a difference from natural. The mixed primary reaches `G35.density` and the ordered one `G36.classifier` |
| mtp-pricing | right. Oracle, classifier, density, cross-fitted and revenue cells all score `ey_regimen[price_up]` (true value 0.646, 0.630 or 0.598; revenue 5.063), so they are levels. The in-sample censored primaries reach no row |
| mtp-tuning and its extensions | right. `population_*` is the population target and `fold_average_*` the fold average. `G41.ltmle_cross_fitted` has both, `_classifier` and `_repeated_classifier` population only, `_atoms`, `_fitted` and `_stopping` fold average only |
| sequential-baselines | right. `d2_*` and `g_*` primaries match the lines. The `d2c`, `d2s`, `d2w` and `gm` cells belong elsewhere |
| known-mechanism-sample-weights `lw_n4000` | right, the difference only |
| riesz-regimen `rl_n2000` | it ran A-both, the analytic representer, so it reaches `RZ04`. `RZ04`: level of 0 is Wald. `RZ05`: level of 0 is point only (`regimen_bias/D-both_s00_*`) |
| `G08.cross_fitted` | right. The policy difference rests on `crossfit_overfitting/cross_fitted_policy_ltmle`: n = 1,000, coverage 0.948, SE ratio 0.985, bias equivalent |
| replicate-weight-ltmle | right. Only `l31_linearized_brr` has a primary with levels. The four cells score the difference |
| long-horizon calibration cells | right. They fit known mechanisms, so they reach the `G46` rows of their K and arm count. This gives `sdr_categorical_k3` and `_k4` five Wald targets each, not one |
| case 7, learned categorical rows | right. The cited cells are controls (bias -0.0051 and -0.0139, not equivalent). The `learned_mechanism` cells are diagnostics, so `()` is correct |
| case 9, band sets | right. Both studies' bands hold the levels and the differences from the first plan. `coin vs coinlast` is not in them |
| section 3, `G42.*` | consistent. `plan.md` section 1 puts "working-model, blip and structural rows" out of scope |

## Findings

### 1. Major: the policy-weighted interval passes the check as a Wald interval

`with_target_check` (`longitudinal/estimator.py:5383`) sends `"wald"` for every estimate that shows an interval.
`variance="policy_weighted"` reports another variance and has its own kind, `wald_policy` (`_support.py:3829`). Its gated cells
(`POLICY_CELLS`, `_support_rows.py:3154`) scored one level and one difference per row, both of a plan that reads `mtp`.

`G10.continuous` and `G24.mtp.in_sample` also declare the level of (natural, mtp) and its difference from natural, from
default-variance primaries. With the option on, those two targets match and stay `supported`, and no gated cell of these rows
measured them. Seen on the study's fit of `G10.continuous` with the option: `ey_regimen[scale at 2]` reports
`variance_source="policy_weighted"` and reads `supported`. The cells that scored this tuple with the option
(`atom_*_tail_policy`) fitted a dose with atoms, which is another row.

Remediation: add an interval kind `policy`. Declare it for `mtp` and `mtp` against `natural` on the six rows of `POLICY_CELLS`.
Send it when the fit's `variance` is `policy_weighted`. The natural level keeps `wald`, because the option leaves its variance
at the influence curve's (`_policy_estimates` docstring, `estimator.py:6081`). Add a mutation that sends `wald` again. It must
move `ey_regimen[scale at 2]`.

### 2. Major: a passing population regression cell reads experimental, and the planned limit would contradict the label

`population_quantile_regression_tau2` (coverage 0.950, SE ratio 0.996) is a cited cell of `G41.ltmle`, and
`population_regression_atoms` (0.951, 0.987) of `G41.ltmle_atoms`. The study's own fit of the second, at n = 2,000, reads
`experimental` with "uses a declared map, which no cell of them fitted". A fit of the first configuration on `G41.ltmle` reads the
same. The resolved regression cap is a `ModifiedPolicy`, so `policy_map_kind` (`_support.py:4726`) returns `modified`, and
`STUDIED_POLICY_MAPS` lists only `shift` for these rows. The fold-average regression on `G41.ltmle_cross_fitted` is not affected.

The fault is older than this plan. But case 2 adds a limit that says the regression was studied beside a reason that says no
cell fitted it, and the inventory test cannot see it, because it reads artifacts and not labels.

Remediation: read the declared policy (`NodeTuning.policy`, a `Shift`) for a tuned node instead of the resolved map, and allow the
regression only on the rows with a regression cell: population on `G41.ltmle` and `G41.ltmle_atoms`, fold average on
`G41.ltmle_cross_fitted`. The two tuners have different influence functions (`interventions/tuning.py:35-48`), so `tuned` must
not carry the regression to `G41.sdr`, `_cross_fitted` (population), `_classifier` or `_repeated_classifier`. Today the wrong map
kind blocks that by accident. If the fix goes to its own row, file it, and let each `G41` limit name only the tuners its own cells fitted.

### 3. Minor: case 8 leaves out most red cells

The inventory test compares the red checks with a pinned list. Besides `G10.categorical`, `G02` and `G05.in_sample`, these are red:
`G03` and `G04` `static` (SE ratio 0.961 and 0.979), `G24.mtp.in_sample` `p4_sdr`, `G29.g1` `treat_all`, `G40.tau2` and
`G40.tau3`, and the `price_down` difference of `G39.ltmle.tau5` and `G39.sdr.tau5`. Each row states its reading, so each target
stays. On `G40.tau2` and `G40.tau3` the red cell is the only evidence for the declared level.

Remediation: list them in case 8, with that remark for `G40`.

### 4. Minor: two planned mutations are blind on the obvious rows

- "A simulated rule read as its code": `G29.g1` declares the levels of both `1` and `rule`, so the level of an always-1 rule is
  supported either way. Only its difference moves. The probe fit gives `ey[r1]` and `ate[r1 vs none]` the code `1` today.
- "Fold average read as `tuned`": `G41.ltmle_cross_fitted` declares both, so nothing moves there.

Remediation: probe the rule against `0` as a difference, and the fold average on `G41.ltmle_cross_fitted_classifier`. Add mutations
for the parts with none: the tilt number of `rr0.25`, a BCa target read as Wald, and `learned` returned to `unrecognized`.

### 5. Minor: the band list should name `G33.cross_fitted`

The other licensed bands are safe: `G01`, `G05.cross_fitted`, `G08.*`, `G10.continuous`, `G44.law_d.*`, `G44.law_c` and `G44.law_i`
scored only targets that their primaries scored. `G33.cross_fitted` rests on `nine_tilts`, seven of whose nine factors have no
cell alone. That band is experimental already through `tilt_ratio` 2 (`_support_rows.py:6141`), and that condition also sits in the
record from before the target check, so an exemption would change nothing.

Remediation: say so in case 9, and declare no set for it. State that a set holds levels and differences, compared after equal
descriptors collapse (`always` and `always_rule` are both `1`). `band_support` receives labels only, so both call sites
(`estimator.py:10464` and `:11372`) must pass the members' targets.

### 6. Minor: the inventory helper reads only the first support case of a row

`_plans` takes the first `CASES` entry with the row's id. The plans of these targets are not in it: `per_node` and
`tilt_then_static` (`G33.cross_fitted`), `mix` and `taper` (`G08.*`), `policy_b` and x2 together (`G29.g2_g5`), `p1` to `p4` (`G10.continuous`),
`high`, `switch` and `taper` (`G46.*`), and `coinlast` and the `sdr_categorical_k3` policies, which no support case resolves.

Remediation: resolve plans per study cell, and fail on a label that two cases read differently. Do not type a descriptor by hand.

### 7. Minor: the paired differences of `G46` need a stated route

`coin vs coinlast`, `mix vs mixlast` and `taper vs mix` are gated, but the study computed them with `result.contrast`
(`long_horizon_primary.py:240`). That call reads `experimental` before and after this change, because the rows do not license
`derived`. The target is reachable only with `reference="coinlast"`. The page says that `contrast` is never supported "since no cell
measured a user's function" (`longitudinal-tmle.md:2305`), which is not the reason here.

Remediation: declare the differences, say in the limit that they need that reference, and correct the sentence.

### 8. Minor: new words have no reason text, and one dose class is too wide

- `_regimen_text` (`_support.py:5184`) looks up `_NODE_NAMES[regimen]`, so `learned`, `tuned`, `tuned_fold_average`,
  `fitted_fold_average`, `dose`, `dose_rule` and `rr0.25` raise `KeyError` when a reason names them. Add the names and one test
  per word.
- `dose` for one number per node makes (0.5, 3.0) equal to the studied (0.5, 0.5, 0.5), while (1, 0) never equals a constant plan.
  Not matching the number is defensible, because the estimator treats doses alike and a unit change moves it. A sequence that
  changes was not studied. Read it as a tuple, or say in the limit that the studied dose was 0.5 at every node.

### 9. Nits

1. The study counts are 43 and 41, not 40. Print the count from the registry.
2. Case 5 says that it covers `G29.g3`. That row's key holds `static` and no `rule`, so a plan with a rule never reaches it and
   nothing changes there.

## Checks with no finding

- **Class judgements.** `tuned` and `dose_rule` are as defensible as `mtp`, given finding 2. A tilt factor and `rr0.25` must match
  as numbers, since each is the parameter itself.
- **Case 1.** The value of the fit's own learned rules is what `G47` and `G47.three_node` scored.
- **Case 6.** The gated table matches the artifacts. The one red Wald row (`sdr_categorical_k5_switch`, level of `switch`, coverage
  0.913) reports, so that level is BCa only.
- **Case 9.** The exemption is sound. The band's own cell measured joint coverage of that set, the members' other conditions
  still apply, and no member's label reads it.
- **Derived results.** `ratio()` on `G02`, `G55.*.end_of_study`, `RZ04` and `RZ05` becomes experimental, as on `G12` in Part A. Only
  `G01` and `G44.law_d.*` have a ratio cell. The docs should name this change.

## Remediation (plan-b.md rev 2)

| finding | fix |
| --- | --- |
| 1 | case 10: interval kind `policy`, with its mutation |
| 2 | case 2: the declared policy is read for a tuned node, and the regression is allowed on three rows only |
| 3 | case 8 lists the other red targets |
| 4 | section 4: probes moved, four mutations added |
| 5 | case 9 states the set, its comparison and `G33.cross_fitted` |
| 6 | section 4: plans per study cell |
| 7 | case 11 and section 5 |
| 8 | section 4 names one test per word; case 4 covers unequal doses |
| 9 | counts corrected; the `G29.g3` sentence removed |

The implementation review checks these fixes against the code.
