# X54 PR D, S-a `few-cluster-floor-tmle` and S-b `few-cluster-floor-cross-fitted-ltmle`: post-run reading

Branch `claude/x54-part-d` at `d4fbd52e` (S-a run) on top of `3a64ef44` (S-b run). Read on
2026-11-19 through the study code: the committed `properties.csv` of each study,
`few_cluster_floor_tmle_properties.routes` / `reported_route`,
`few_cluster_floor_ltmle_properties.route`, and `few_cluster_floor.declared_outcome` on the
committed summaries and `property-replicates.parquet` (S-a 6,280,697 rows, S-b 1,015,995). As a
check that the committed summary is what `summarize_properties` gives, the S-a d5 estimated J10
cells were re-summarized from the committed rows: every `few_cluster_reference` verdict and
statistic matches the committed row exactly (the pooled row differs only because the subset holds
one cell).

**Result: not registered.** `tmle_stacked` takes the declared `redeclaration` route through its
d5 configuration. Under the brief and plan 5.8 (rev 3.7 row 2), registration stops here. No
declaration, floor, threshold or owner was changed, and nothing was committed in cleverly-tmle.

## Routes per family (`declared_outcome`)

| family (package) | floor-cell route | floor | outcome route | (C) jackknife | (B) adopted |
| --- | --- | --- | --- | --- | --- |
| `tmle_in_sample` | lowered | 6 | lowered | refused: clause (i) fails at known and estimated `equal10` J6 | no |
| `tmle_stacked` | lowered (floor cells alone: 7) | **10** | **redeclaration: 10 (d5)** | option (admissible from 10) | no |
| `tmle_fold_evaluated` | lowered | 8 | lowered | not compared | no |
| `drtmle_cross_fitted_known_mechanism` | lowered | 8 | lowered | not compared | no |
| `ltmle_in_sample` | lowered | 6 | lowered | option (admissible from 6) | no |
| `ltmle_cross_fitted` (S-b) | lowered | 4 | lowered | option (admissible from 10) | no |
| d5 reported (`tmle_stacked_d5_*`) | redeclaration: 10 | 10 | folds into `tmle_stacked` | | |

Part (c) decisions (`reference_decision`): the winner is (B) `wang_inflated` for
`tmle_in_sample` (calibrated counts A 4, B 9), `ltmle_in_sample` (A 9, B 17, C 17) and
`ltmle_cross_fitted` (A 10, B 16, C 12), and (A) for `tmle_stacked` (A 5, B 2, C 5). (B) does not
win every compared family, so rule 3 does not adopt it. No family has (C) as winner.

## The red that stops registration

`few_cluster_reference/tmle_stacked_d5_estimated__unequal_informative__j10__iid_t_control`: no
owner (`declared_route` gives `None`). J10 is the anchor, and d5 has no committed counterpart, so
the route is `redeclaration: 10`; `declared_outcome` sends `tmle_stacked` there with its floor at
the anchor (10).

What fails: clause 2. The paired IID/cluster ratio is 0.688 (99% upper end 0.734, so clause 1
passes), but the positive's shown-only SE-ratio upper end is 1.390 > 1.20. The positive itself
passes: `t_reference` covers 0.9563 (all-draw lower end 0.949), SE ratio 1.158 [1.062, 1.390],
mean SE 0.222 against an empirical SD of 0.191, standardized bias 0.127, no withheld or lost draw.
The wide upper end with a point near 1.16 points to a heavy upper tail of cluster SEs (a few very
large variance estimates) from the estimated five-covariate treatment GLM at 10 clusters, in the
direction of over-coverage. The `known` d5 J10 cell (SE ratio 0.936 [0.912, 0.961]) and the
two-covariate `tmle_stacked_estimated` J10 cell (0.991 [0.965, 1.018]) are not affected. This
is a hint for the diagnosis, not a diagnosis, and no reading may hold the red until the
redeclaration exists.

Pilot prediction: the d5 estimated controls at J4 to J9 were predicted red; J10 was not.

## Every red row, reading and owner

S-a: 74 red rows (46 `few_cluster_reference`, 28 `few_cluster_candidate`); S-b: 0 red rows of
320. All owners are `X54-cluster-floor` except the one row above.

| family | reading | cells (fit, law, J, arm) |
| --- | --- | --- |
| tmle_in_sample | below floor (finite-sample) | estimated equal10 J4, J5; known equal10 J4, J5 (t_reference) |
| tmle_stacked | below floor (finite-sample) | estimated unequal J4; known equal10 J4 (t_reference) |
| tmle_stacked | control power | estimated equal10 J4, J5, J6; estimated unequal J4, J5, J6; known equal10 J4 (iid_t_control) |
| tmle_fold_evaluated | below floor (availability) | known J4 (t_reference) |
| tmle_fold_evaluated | below floor (finite-sample) | estimated J4, J5; known J5 (t_reference) |
| tmle_fold_evaluated | control power | estimated J4 to J7; known J4 to J7 (iid_t_control) |
| drtmle_known | below floor (finite-sample) | unequal J4 (t_reference) |
| drtmle_known | control power | equal10 J4 to J7; unequal J4, J5, J6 (iid_t_control) |
| ltmle_in_sample | below floor (finite-sample) | equal10 J4, J5; unequal J4 (t_reference) |
| d5 reported | below floor (finite-sample) | estimated unequal J4, J5, J6 (t_reference) |
| d5 reported | control power | estimated unequal J4 to J9 (iid_t_control) |
| d5 reported | **none (redeclaration)** | **estimated unequal J10 (iid_t_control)** |
| part (c) | candidate not non-inferior | `cluster_jackknife` and its (A) copy: in-sample known and estimated, equal10 J4 to J6 and unequal J4, J5 (20 rows); `wang_inflated` and its (A) copy: d5 known and estimated J4, J5 (8 rows) |

Against the pilot's predicted reds: every anchor red the pilot predicted (in-sample known J10,
fold-evaluated J10) passed in the run. In-sample known equal10 J10 covers 0.934 (committed 0.930).
The fold-evaluated J10 controls read paired ratios 0.761 (known, upper 0.768) and 0.772
(estimated, upper 0.780).

## Lost and withheld shares (positive `t_reference` cells)

| fit | lost | withheld | lost share | withheld share |
| --- | --- | --- | --- | --- |
| tmle_in_sample known / estimated | 0 / 3 | 730 / 727 | 0 / 0.002% | 0.55% / 0.55% |
| tmle_stacked known / estimated | 0 / 115 | 730 / 705 | 0 / 0.09% | 0.55% / 0.53% |
| tmle_fold_evaluated known / estimated | 0 / 63 | 566 / 562 | 0 / 0.10% | 0.86% / 0.85% |
| drtmle_known | 87 | 715 | 0.07% | 0.54% |
| ltmle_in_sample | 0 | 474 | 0 | 0.31% |
| d5 known / estimated | 0 / 1,056 | 164 / 63 | 0 / 1.6% | 0.25% / 0.10% |
| ltmle_cross_fitted (S-b) | 1 | 105 | 0.0007% | 0.07% |

S-a lost 1,324 keys, all `fitting_failure`: 1,049 singular GLM solves (`glm:_solve`), 176
separations, 57 DR-TMLE leave-two-out refusals, 30 training-support refusals, 12 Newton failures.
The d5 estimated losses are 805 at J4 (13.4%, the run's figure for the roadmap paragraph's
pilot 11.8%), 181 at J5, 53 at J6, 16 at J7, 1 at J8. S-b lost one replicate,
`ltmle_cross_fitted__unequal40__j6` r2174, `QuasiBinomialConvergenceError` in
`tests.studies.fractional_glm:fit`.

## m2 comparison (fold-evaluated J10, 400 shared draws)

Not run. Registration stopped at step 1, and the comparison was declared as the first item of a
diagnosis of a fold-evaluated red at J10 (rev 3.7, m2; re-confirmation n3). The run has no such
red: both J10 controls pass, and their paired ratios (0.761 and 0.772, upper ends 0.768 and
0.780) now sit near the committed `tmle_cv_evaluation` 0.758 rather than the pilot's 0.804.
Its cost is small (two fold-evaluated fits per draw at about 0.2 CPU-s each, 400 draws: a few
CPU-minutes), so it can run in minutes before registration if the redeclaration still wants it.

## Registration changes

None. The shipped `CLUSTER_INTERVAL_FLOORS`, registry entries, red-cell ledger, support rows,
evidence pages and docs are untouched. Had `tmle_stacked` not been redeclared, the outcome would
ship floors 6 / 8 / 8 / 6 / 4 for in-sample TMLE, fold-evaluated, DR-TMLE known, in-sample LTMLE
and cross-fitted LTMLE, with `tmle_stacked` at 10 under the d5 route either way, the jackknife as
an option for stacked TMLE, in-sample LTMLE and cross-fitted LTMLE, and refused for in-sample TMLE.

## Next

1. A redeclaration for `tmle_stacked` (plan 5.8, rev 3.7 row 2) that owns the d5 J10 red. It
   should look first at the SE tail of the estimated d5 fit at 10 clusters (largest SEs, trimmed
   or median SE ratio, the treatment GLM's near-separation), as S-e's reported-limit row does.
   Decide whether the other five families may register now with `tmle_stacked` held at 10, or
   whether both studies register together after the redeclaration. Rule 3 reads all
   compared families jointly, but (B) already loses `tmle_stacked`, so the redeclaration cannot
   adopt (B).
2. Then registration as the brief lists (registry, ledger, floors, status text, support rows,
   evidence pages, plan section 6 docs, prose procedure), with the m2 run first if wanted.

## Registration under the post-run ruling: stopped at an unowned primary red (2026-11-19)

Registration under P1 to P4 (`design-review-d.md`, `11f569dd`) was started on
`claude/x54-part-d` and stopped when the red-cell ledger, run over the registered S-a, returned
one red that no declaration owns. The step-1 reading above read only `properties.csv` and missed
it, because it sits in S-a's primary truth table (`performance-tests.csv`), not in a property
family.

| row | measured | gate |
| --- | --- | --- |
| `truth` `cleverly/floor_unequal_informative_j10/ey_regimen[never]` | coverage 0.914 [0.889, 0.935], SE ratio 0.887 [0.834, 0.947], bias -0.0055 [-0.0140, 0.0030] | coverage floor: 99% lower end 0.889 < 0.90 |
| same primary, `ey_regimen[always]` | coverage 0.931 [0.908, 0.950], SE ratio 0.921 | passes |
| same primary, `ate_regimen[always vs never]` | coverage 0.931 [0.908, 0.950], SE ratio 0.908 | passes |

The primary is the in-sample LTMLE at 10 clusters on `unequal_informative`, 1,000 replications
(plan 5.8 "Primary: none new", declared only because the schema needs one), with no reading or
owner declared for a primary red. J10 is above the `ltmle_in_sample` floor of 6, so under the
declared route this is a red at or above the floor with no owner: a defect suspect for
`ltmle_in_sample`, which by the brief stops registration. No owner, reading, gate or floor was
changed.

What the evidence says, as a hint and not a diagnosis:

- The property cells of `ltmle_in_sample` measure the ATE only. At J10 `unequal_informative`
  the ATE `t_reference` passes at R = 4,000: coverage 0.9305 [0.9195], SE ratio 0.917
  [0.889, 0.947]; J9 covers 0.9325. No property cell reads an arm mean, so the arm-mean
  `ey_regimen[never]` at J10 is measured only by this primary.
- The primary's coverage gate needs the 99% lower end at 0.90, so at R = 1,000 it needs about
  0.922 observed. With a true coverage near the expected floor coverage 0.925, the chance of
  failing it on one estimand is roughly one in three (normal approximation), so a sizing reading
  is plausible. Its SE ratio 0.887 is in line with the ATE cells' 0.91 to 0.92 understatement at
  J9 and J10, and the shown interval stays inside the calibration band only through $t_{J-2}$.
- The reviewer needs to rule on the reading and owner (for example a declared primary-power
  reading under `X54-cluster-floor`, or arm-mean cells for `ltmle_in_sample`), or on whether the
  in-sample LTMLE floor of 6 stands for arm means.

State of the branch: the registration work so far (registry entries, `CLUSTER_INTERVAL_FLOORS`
6 / 10 / 8 / 8 / 6 / 4, status text pointing to F28, the in-sample TMLE jackknife refusal and the
stacked deferral in `cluster_jackknife.JACKKNIFE_FAMILY_REFUSALS`, `SHIPPED_JACKKNIFE` and
`JACKKNIFE_DEPARTURES` (P2), `REDECLARED_REDS` with owner `X54-stacked-d5-redeclaration` (P1),
the ledger claims, the sweep and plot-matrix kinds, the floor-dependent unit tests, the property
modules' `CellLaw`, the measured-text branches) is committed as WIP commit `98d27fa5` (pushed; the thread
report has it). The narrow checks there: 457 passed, 4 failed (the two differential-subset tests, pending the clause-binding search; the inference.md status-table F28 link; the owner test, pending the roadmap row). Not yet done: the evidence pages, the roadmap owner row and X54/F28 text, the other
docs, the support exemption, clause bindings (search running), the prose procedure and the docs
build. The ledger and the owner tests fail on the branch until the primary red has an owner and
the roadmap row exists.

## Registration under post-run ruling 2 (2026-11-19)

Registered on `claude/x54-part-d` under R1 to R4 (`design-review-d.md`, `fc5c84cc`), as three
commits on top of the WIP `98d27fa5` (no force push):

| commit | what |
| --- | --- |
| `51e715cd` | per-estimand floors: each `CLUSTER_INTERVAL_FLOORS` entry holds for its measured contrast; the new parameter status `few_cluster_estimand_plugin` |
| `4cca33da` | registration: primary owner by estimand floor, evidence pages, grid rows, clause bindings, `EXEMPT_STUDIES`, method-evidence gates, provenance declarations |
| `2a56e4cc` | docs: inference.md, longitudinal-tmle.md, cv-tmle.md, roadmap (X54 narrowed to (h), (j), (k); owner rows; F28), roadmap-delivered.md, reader pages |

Shipped floors, each for the measured contrast (ATE for point fits,
`ate_regimen[always vs never]` in either order for LTMLE): in-sample TMLE 6, stacked 10
(redeclaration, part (j)), fold-evaluated 8, cross-fitted DR-TMLE with a declared mechanism 8,
in-sample LTMLE 6, cross-fitted LTMLE 4. Every other estimate keeps 10 (point) or 20
(longitudinal).

**Deviation from R1's wording.** R1 named `few_cluster_plugin` for the unmeasured estimates. A fit
carries one fit status (`reported_status` refuses a mix), so those estimates take a new parameter
status, `few_cluster_estimand_plugin`: the same shown interval on t(J - 2), experimental label,
reopened by X54. When the fit already has another labelled or withheld status, that status stands
and the parameter status is not added. The cluster bootstrap of such an estimate reads the default
floor, so below it the bootstrap prints as a diagnostic range.

**Owners.** `X54-cluster-floor`: 73 property cells of S-a and S-a's primary
`ey_regimen[never]` at J10 (below the arm-mean floor of 20; `primary_owners`).
`X54-stacked-d5-redeclaration`: the d5 J10 IID control. S-b: no red row.

**Support rows.** Both studies are in `EXEMPT_STUDIES`: they set the floors the t-tier rows read,
and no support row was declared before the run.

**For the implementation review.** Plan 5.7 rule 4 said an admissible LTMLE (C) would be
"supported from F_f(C) to 39". It ships as an experimental option with no support row, a
conservative departure.

Other changes made during registration: `declared_outcome` moved from
`tests/studies/few_cluster_floor.py` into the design test, so neither study's runner imports the
other study; nine modules the runners reach only through imports are declared result-neutral in
`tests/canonical/provenance-revisions.md`. `test_method_evidence` classifies the part (c)
candidate families row by row and lists them in `SAME_DRAW_FAMILIES`; both evidence pages quote
every declared margin.
