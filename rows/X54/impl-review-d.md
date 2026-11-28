# X54 PR D: implementation review

Branch `claude/x54-part-d` at `2a56e4cc` against `origin/main`. Read with plan rev 3.8,
`design-review-d.md` (post-run rulings 1 and 2) and `postrun-d.md`. I read the `src/` diff in
full, the registration helpers in `tests/studies/few_cluster_floor.py`, the floor and status tests,
the provenance declarations and the reader and reference docs the diff touches. I also ran probes
in the scratchpad (in-sample TMLE at 7 clusters, LTMLE at 6 clusters, the jackknife refusals, the
cluster bootstrap, the marginal and omitted-variable bounds, serialization, plots).

Narrow checks: `test_cluster_interval_floors.py`, `test_cluster_status.py`,
`test_few_cluster_floor_design.py`, `test_inference_status_registry.py`,
`test_bootstrap_floor_note.py`: 252 passed, with `-n 2`. The LTMLE status, jackknife and
method-evidence subset result is under "Checks run" below.

## Verdict: fix then merge

The floors, the per-estimand split, the LTMLE contrast match, the jackknife refusals and deferral,
and the registration all match the rulings. The problems are narrow. `few_cluster_estimand_plugin`
is the first shown parameter status. One consumer that gates on the fit-level status
(`marginal_sensitivity_bounds`) does not see it (B1). One new guard has no witness (B2). Neither
fix moves a study row or a verdict, and neither needs a rerun.

## What checks out

- **The floor applies to the measured contrast only.** Point TMLE: `tmle.py` builds
  `statuses = {name: status if name == MEASURED_POINT_ESTIMAND else general}` over the headline,
  pooled and fold-evaluated reports. `general` comes from `unmeasured_estimand_status`, which
  re-reads the default floor only when the fit status is `influence_curve`. A probe at 7 clusters
  (in-sample TMLE, estimands `ate, att, ey1, ey0`) gives `ate` the status `influence_curve` and the
  other three `few_cluster_estimand_plugin`, all on t(5). Multi-arm `ate[b vs a]` and stratum
  aliases `ate[S=...]` are not named `ate`, so they keep the default floor, which is conservative.
  `DRTMLE` takes its family only when the fit is stacked, foldwise and guarded with a declared
  mechanism (`point_floor_family`, `_foldwise`). The support key reads the same family
  (`floor_family`), so the status and the dependence tier agree.
- **LTMLE.** The contrast's own status reads `inference`, and both levels are re-read at the
  family floor. Every level, every other contrast, every curve (`reports_curve`: survival and
  repeated outcomes, which covers competing risks), every policy-weighted estimate and every MSM
  coefficient takes `general`. The probe at 6 clusters gives the two means
  `few_cluster_estimand_plugin` and `ate_regimen[always vs never]` the status `influence_curve`.
- **The reverse order (author's issue 4)** is sound. The interval of `never vs always` is the exact
  negation of the measured one on the identity scale, so its coverage is the same.
- **Parameter status rather than fit status (author's issue 1)** is the right shape:
  `reported_status` refuses a mix, and `PRECEDENCE`, `SHOWN` and `PARAMETER_STATUSES` include the
  new status. The summary note, the support label (`experimental`, evidence `X54`), `to_frame`,
  `dumps`/`loads` and the forest and influence plots all carry it (probe). B1 is where it does not
  reach.
- **Jackknife refusals.** `TMLE(cross_fit=False, cluster_variance="jackknife")` raises at
  construction with the measured reason. Its numbers match `properties.csv`:
  `tmle_in_sample_{known,estimated}__equal10__j6`, `failed_refit_share` 0.09, gain lower end
  -0.0705. Stacked raises the deferral with roadmap X54. Fold-evaluated, DR-TMLE, repeats and a
  bad value refuse with their own reasons, and `SDR` rejects the keyword. Bands, the truncation
  curve, marginal bounds and the omitted-variable limits refuse a jackknife fit. The LTMLE
  jackknife kinds are in `KINDS` and in the plot matrix.
- **Registration (P1 to P4, R1 to R4).** `REDECLARED_REDS` names exactly the d5 J10 control.
  `red_owners` raises on any other unowned red, and on a named red that a route holds
  (`test_any_other_unowned_red_fails_the_owner_map`). `NO_DEFECT_DIAGNOSES` is empty and
  asserted so. `SHIPPED_JACKKNIFE` matches `declared_outcome` except for the one
  `JACKKNIFE_DEPARTURES` entry (stacked: option to deferred). `primary_owners` reads
  `estimand_floor`. The R3 tests cover the committed `ey_regimen[never]` row, the contrast-floor
  mutation that leaves it unowned, and arm-mean reds at 20 and 30 that stay unowned. P3 option (a)
  is in plan rev 3.8. The roadmap owner rows, F28, the 13.4% figure and part (k) exist.
- **Provenance.** The committed `property-replicates.parquet` hashes to `01c78004…71b49ed0`,
  which is what `manifest.json` records. `run.log` keeps the run's `317f4d4a…7e5a1`. I decoded the
  committed file with `read_rows` and hashed `csv_text`: the result is `cedd3489…01800560`, the
  digest the declaration states. The nine result-neutral rows are accurate as far as I traced
  them: `fitted_rows` takes the study's own sampler and row builder, and
  `clustered_crossfit_ltmle` takes only `IFE_*` constants from `canonical_clustered_tmle`.
  `tests/conftest.py` has no import-time side effect that a fit could read.

## Blocking

**B1. `marginal_sensitivity_bounds` serves a bound for a `few_cluster_estimand_plugin` estimate,
where it refuses the same situation under `few_cluster_plugin`.**
`src/cleverly/sensitivity/marginal.py:471-483` (`marginal_bound_refusal`) refuses whenever the
*fit* status is not `influence_curve`. `_withheld_status` (`:538`) refuses only withheld
statuses. The new status is a shown parameter status beside an `influence_curve` fit status, so it
passes both gates.

- Failure scenario: in-sample TMLE with GLM learners on 7 clusters, `estimands=("ate", "ey1",
  "att")`. `marginal_sensitivity_bounds(r, estimand="ey1")` returns rows at Gamma 1, 1.5 and 2 with
  a t(5) "95% interval for the range". The only caveat is the generic "No validation study
  licenses the interval for the range for this kind of fit" (probe). On `main`, or on this branch
  with stacked TMLE at 7 clusters, the same request raises `CapabilityError` with the
  few-cluster reason.
- Consequence: an estimate that ruling 2 says has no few-cluster evidence gets a sensitivity
  interval. The fit-level status that says the same thing refuses one.
- Fix: in `_withheld_status`, or in a sibling check after `_resolve_target`, refuse when
  `estimate.inference == FEW_CLUSTER_ESTIMAND_STATUS`, with its `status_record` reason and
  `reopened_by="X54"`, as `marginal_bound_refusal` does for `few_cluster_plugin`. The ATE of the
  same fit stays allowed.
- Add a capability-sweep kind and a plot-matrix family for a fit at a family floor with mixed
  statuses (in-sample TMLE at 6 clusters, and `LTMLE` at 6 clusters). Neither `KINDS`
  (`tests/unit/_capability_sweep_support.py:2171`) nor `FAMILIES`
  (`tests/unit/test_plotting_result_matrix.py:360`) has one today. That gap is why no sweep row
  caught B1. Pin the marginal row's refusal for `ey1` and its success for `ate`.

**B2. The new bootstrap guard has no witness.** `src/cleverly/inference/results.py:1550-1566`
(`attach_bootstrap`, the `unmeasured` branch) puts the cluster bootstrap of a
`few_cluster_estimand_plugin` estimate below the default floor, as a diagnostic range. It is a
guard that disappears if the branch is deleted or its condition flips. No test names
`few_cluster_estimand_plugin` together with a bootstrap: the only files that mention the status
are `test_cluster_status.py`, `test_longitudinal_cluster_status.py` and
`test_inference_status_registry.py`, and none of them fits with `n_bootstrap`.

- Failure scenario: a refactor drops `or unmeasured`. In-sample TMLE at 7 clusters with
  `n_bootstrap=60` then prints `ey1`'s percentile interval as an experimental CI rather than "a
  diagnostic, not a confidence interval, because the fit reads fewer than 10 clusters". The probe
  shows the correct output today (`below_floor=True`, `cluster_floor=10` for `ey1`;
  `below_floor=False` for `ate`). No test fails if it changes.
- Fix: add the witness, with `ey1` diagnostic and `ate` not, plus the mutation
  (monkeypatch `FEW_CLUSTER_ESTIMAND_STATUS` in `inference.results` to a dummy) that must fail it.
  Add one LTMLE case with `n_bootstrap`, so that the longitudinal `kind != "point"` default (20)
  is also exercised.

## Minor

**m1. `measured_contrast` is broader than the measured design (author's issue 3).**
`src/cleverly/longitudinal/estimator.py:4585-4618` accepts any two `Regimen`s that assign the
label 1 and 0 at every node. It does not check the node count, the node levels or censoring.

- The in-sample LTMLE floor of 6 rests on one binary node with no censoring:
  `clustered_few_cluster_tmle.fit_cleverly` uses `treatment=["A"]`, and the evidence page says
  "on one node". The cross-fitted floor of 4 rests on two binary nodes with censoring.
- The unit test's own witness, `fit_end_of_study`, uses `multivalue_panel`, where `A1` has levels
  {0, 1, 2}. My probe there gives `ate_regimen[always vs never]` the status `influence_curve` at 6
  clusters, a design no cell measured.
- Families are extended across designs elsewhere too, and the shipped floor of 20 also rested on
  one node, so this is not blocking.
- Fix: either restrict `_static_arm` to fits whose decision nodes are binary, or state the
  measured designs (in sample: one binary node, no censoring; cross-fitted: two binary nodes,
  censored) beside the table at `docs/technical-reference/inference.md:526`. Plan rev 3.8 should
  record that the in-sample LTMLE floor is extended from a one-node design.

**m2. The measured contrast's cluster bootstrap is no longer a diagnostic below the default
floor.** `attach_bootstrap` reads `below_floor` from the key's dependence, which now uses the
family floor. So the ATE of in-sample TMLE at 6 to 9 clusters, and the LTMLE contrast at 6 (or 4)
to 19, print a percentile CI under `experimental`. Before, they printed "a diagnostic … fewer than
10 clusters" (probe at 7 clusters: `ate` `below_floor=False`).

- No X54 cell measured a bootstrap. Plan line 1823 asked for this text change, so it is declared.
  But `docs/user-guide/longitudinal.md` ("The floor is 20 … An LTMLE fit's always-treat versus
  never-treat contrast has a floor of 6, or 4") reads as if the bootstrap had a measured floor.
- Fix: either keep the bootstrap diagnostic below the default floor for every estimate (one
  line: use `cluster_interval_floor(None, ...)` for the bootstrap), or say on the reader page
  that the floor was measured for the t interval and the bootstrap only follows it.

**m3. The new evidence page describes the one-node plans as two-time plans.**
`docs/technical-reference/method-evidence/few-cluster-floor-tmle.md:50-52` reads "treat at both
times" and "treat at neither time" for an in-sample LTMLE "on one node". The text comes from
`tests/studies/evidence/descriptions.py:2456,2474`, inherited from `clustered-few-cluster-tmle`,
which has the same defect. Fix: give the one-node LTMLE studies their own plan wording ("treat",
"do not treat"), as `POINT_REGIMENS` does for point studies, and regenerate both pages.

**m4. "main effect" on reader pages.** `docs/user-guide/results-assessment.md:205`,
`docs/workflow.md:182` and `docs/examples/cross-fitting.ipynb:734` say a few fits have a lower
floor "for their main effect". A regression-literate reader takes "main effect" to mean a
non-interaction term, and for `LTMLE` the floor holds for one specific contrast. Fix: "for the
average treatment effect (for `LTMLE`, the always-treat versus never-treat difference) only".

**m5. A post-hoc contrast disagrees with the fit's own contrast.** On the LTMLE fit at 6
clusters, `result.contrast(fn, ["ey_regimen[always]", "ey_regimen[never]"])` takes the precedent
of its inputs, `few_cluster_estimand_plugin`. The fit's own `ate_regimen[always vs never]`, which
is the same number with the same interval, is ordinary. The same holds for a point-fit
`contrast` over `ey1` and `ey0`. This errs on the conservative side, so it is not blocking.
Document it in inference.md "Few clusters", or leave it.

**m6. The LTMLE jackknife departure (author's issue 2) is acceptable.** No support row is a
conservative departure from rule 4: it withholds a label and widens no claim, and plan rev 3.8
(line 2087) records it. Two gaps remain:

- The option is offered at every count, although (C) was admissible for cross-fitted LTMLE only
  from 10 clusters. That is harmless while every jackknife interval is experimental, but the
  evidence page should say so.
- `few-cluster-floor-cross-fitted-ltmle.md:412` and the LTMLE row of `few-cluster-floor-tmle.md`
  should call the missing support row a declared departure, as the stacked row does.

**m7. Part (k) covers the arm means only.** ATT, ATC, `rr`/`or`, the second LTMLE contrast (`rule
vs never`), curves and MSM coefficients also stay at the default floor under the new status, and
no roadmap row names cells for them. R4 asked only for arm means, so either add a sentence to (k)
or leave it.

**m8. Shown parameter statuses no longer warn in LTMLE.** `_warn_parameter_statuses`
(`estimator.py`, the new `interval == "shown"` skip) has no test. Today the only shown parameter
status is the new one. Add a one-line assertion that an LTMLE fit at 6 clusters emits no
parameter-status warning, and that `constant_node_plugin` still does.

## Checks run

- Narrow pytest, `-n 2`: the five files above, 252 passed.
- LTMLE status, jackknife and method-evidence subset (`test_longitudinal_cluster_status.py`,
  `test_cluster_jackknife.py`, `test_method_evidence.py -k` few-cluster, floor, jackknife and
  cluster): not run to completion (killed at the background time limit; the fixes rerun it).
- Probes, in the scratchpad: statuses, summary and plots at 7 and 6 clusters; marginal (B1),
  omitted-variable and E-value; bootstrap (B2, m2); construction refusals; `csv_text` digest.

## Fixes

On `claude/x54-part-d`, on top of `2a56e4cc`.

| item | fix | commit | tests |
| --- | --- | --- | --- |
| B1 | `marginal_sensitivity_bounds` refuses an estimate under `few_cluster_estimand_plugin` with its record's reason, per estimand; the `marginal_bounds` row resolves per named estimand (`_marginal_estimand_gated`). Audit of the other consumers: E-value, omitted-variable bounds, refute, nuisance, score and plotting read the per-estimate status, which supplies the shown interval, so none changed. New sweep kinds `floor_mixed_tmle` and `floor_mixed_ltmle` (6 clusters; the LTMLE kind is in M3's `fails_on`) and plot-matrix families `point_tmle_floor_mixed` and `ltmle_floor_mixed` | `a0b8f536` | `test_cluster_status.py::TestTheMarginalBoundsReadTheEstimandStatus` (ey0 refuses, ate bounds, mutation of the status guard serves a bound); `test_capability_row_sweep.py::test_a_floor_fit_bounds_the_ate_and_refuses_an_arm_mean` |
| B2 | witness and mutation control for the bootstrap `unmeasured` branch, plus the LTMLE `n_bootstrap` split | `75d60d64` | `test_support_review_fixes.py`: `ey1` at 7 clusters reads floor 10 and a percentile range, `ate` a percentile CI; monkeypatching the guard's status fails; measured LTMLE design: means below 20, contrast at its floor |
| m1 | restricted (preferred option): `MEASURED_LONGITUDINAL_DESIGNS` and `measured_design`; the contrast reads its family floor only on one binary node without censoring (in sample) or two binary nodes with censoring (cross-fitted). Any other design keeps 20 for every estimate. `MEASURED_CONTRASTS` text, inference.md and longitudinal-tmle.md name the design; plan omission 1 row updated | `a3428140`, `cf7d9bcc` | `test_longitudinal_cluster_status.py`: three-level node and two censored nodes keep 20; a mutation reading every design as measured fails; the design table |
| m2 | wording: the lower floor was measured for the influence-curve interval, and the bootstrap of the measured contrast follows it with no cell of its own (behaviour kept) | `cf7d9bcc` | prose ledger, sphinx `-W` |
| m3 | plan names "treat" and "do not treat" in `descriptions.py`; both evidence pages regenerated | `cf7d9bcc` | `test_method_evidence.py -k` the three floor slugs: 183 passed, 30 skipped |
| m4 | "main effect" replaced by the average treatment effect (always-versus-never difference for LTMLE) on results-assessment.md, workflow.md and cross-fitting.ipynb | `cf7d9bcc` | documentation tests |
| m5 | inference.md "Few clusters" documents that a post-hoc `contrast()` over arm means takes their `few_cluster_estimand_plugin` label | `cf7d9bcc` | sphinx `-W` |
| m6 | both evidence pages call the missing LTMLE jackknife support row a declared departure and say the option is offered below its admissible count | `cf7d9bcc` | method-evidence subset |
| m7 | roadmap part (k) names ATT, ATC, `rr`/`or`, the second LTMLE contrast, curves, MSM coefficients and unmeasured designs | `cf7d9bcc` | link test |
| m8 | an LTMLE fit at the floor emits no parameter-status warning; `constant_node_plugin` still warns | `a3428140` | `test_longitudinal_cluster_status.py::test_a_shown_parameter_status_warns_nothing` |

Checks: narrow batch `-n 2` (cluster status, LTMLE status, status registry and reach, bootstrap note, jackknife, support, sweep, plot matrix, red-cell ledger, refusal codes, documentation, marginal, LTMLE bootstrap, floor design, row predicates): 7867 passed. Method-evidence for `clustered-few-cluster-tmle`, `few-cluster-floor-tmle`, `few-cluster-floor-cross-fitted-ltmle`: 183 passed, 30 skipped. Sphinx `-W`: clean. Prose: ledger unchanged, `test_documentation_prose.py` passes.

Left open: multi-arm and stratum ATE aliases keep the default floor (outside the measured contrast); the fit-level support-key dependence tier still reads the family floor on an unmeasured LTMLE design (labels only); the marginal gate has no entry in the sweep `MUTATIONS`, covered by its own pin and mutation tests.

## Confirmation (cf7d9bcc)

I read `2a56e4cc..cf7d9bcc` (21 files). I probed a copy of `cf7d9bcc` extracted to the scratchpad
with `git archive`, leaving the author's worktree untouched. I also ran the new tests with
`-n 2`: `TestTheMarginalBoundsReadTheEstimandStatus`,
`test_a_floor_fit_bounds_the_ate_and_refuses_an_arm_mean`,
`TestTheFloorHoldsForTheMeasuredContrast` and the four new `test_support_review_fixes.py` tests.
All 23 passed.

**Verdict: fix then merge.** One small item, C1 below, remains. Every original finding is fixed.

| item | confirmed |
| --- | --- |
| B1 | Fixed. `_withheld_status` returns `few_cluster_estimand_plugin`, so `marginal_sensitivity_bounds` refuses it with the record's reason ("labels its interval"). The `marginal_bounds` row resolves per named estimand (`_marginal_estimand_gated`). The new sweep kinds and plot families cover the mixed-status fit, and the mutation test fails as it should. |
| B2 | Fixed. There is now a witness for `ey1` (floor 10, percentile range) beside `ate` (CI), a mutation that blinds the guard, and the measured-design LTMLE bootstrap split. |
| m1 | Fixed, taking the stricter option. `measured_design` requires one binary node without censoring in sample, and two binary nodes with censoring when cross-fitted. Any other design reads every estimate at 20. The three-level and two-censored-node witnesses pass, and so does the mutation. |
| m2, m4 to m7 | Wording confirmed. "main effect" is gone from both reader pages. |
| m3 | Fixed. The evidence page reads "treat" and "do not treat". |
| m8 | Fixed, with a witness and the `constant_node_plugin` control. |

### Rulings on the author's open notes

**Support-key dependence tier on an unmeasured LTMLE design: no better label, so not blocking.**

- What I probed: in-sample LTMLE at 8 clusters on `multivalue_panel` (two nodes, a three-level
  node, censoring), with `n_bootstrap=20`.
- What every estimate gets, the contrast included:
  - status `few_cluster_estimand_plugin`;
  - label `experimental`;
  - t(6);
  - a cluster bootstrap that is a diagnostic below 20.
- Why the label cannot be better: `support_for` makes any shown status experimental, so the "t"
  tier the key reads cannot license a row.
- The bootstrap is right only because of the `unmeasured` branch in `attach_bootstrap`. That
  branch keys on the parameter status. So the key's tier and the status are coupled:
  - If a later change stamps `few_cluster_plugin` on these fits without also making
    `floor_family(key)` aware of the design, the key still reads "t".
  - Its bootstrap would then print as a CI.
  - Any such change must move both together.

**C1 (small, the reason for fix then merge). The status text is false on an unmeasured
design.**

- The text, for the case probed above:
  - `result.inference_status` is `few_cluster_estimand_plugin` for the whole fit.
  - The summary note reads: "This fit has enough clusters for its measured effect, but this
    estimate is not that effect" (`_inference_status.py:827`).
  - The note covers `ate_regimen[always vs never]` too.
  - The record's `reason` likewise speaks of "a measured fit family that reads at least its
    family's floor".
- Why it is false here:
  - The fit has no measured effect.
  - The contrast is that effect, on a design no cell measured.
  - The case is common: multi-node in-sample LTMLE at 6 to 19 clusters.
- Fix, either of these:
  - (a) Reword `plain_reason`, `reason`, `assessment_note` and `shown_reason` so that they also
    cover "this fit's design is not the one the floor study measured". This is the smallest
    change, and labels are unchanged.
  - (b) Read the fit's family floor only on a measured design: `_inference_status` passes
    `family=None` when `measured_design` is false, so these fits take `few_cluster_plugin`. In
    the same change, make `floor_family(key)` design-aware, for example a `measured_design`
    qualifier on the key. Then the dependence tier reads `below_floor` and the bootstrap stays
    a diagnostic.
  - (a) is enough for this PR. (b) is the cleaner end state.
  - Add a summary-text assertion to `test_an_unmeasured_design_keeps_the_default_floor`.

**Multi-arm and stratum ATE aliases keep the default floor: acceptable.** No cell measured
`ate[b vs a]` on more than two arms, or a stratum ATE. Keeping 10 is conservative, and the
family floor still counts the fewest clusters in a stratum. No change is needed.

**Marginal gate with no sweep `MUTATIONS`/`SEAMS` entry: acceptable.** The gate has its own
witness (`ey0` refuses, `ate` bounds) and a mutation that serves a bound. The new sweep kinds pin
the row's outcome on both estimands. A sweep mutation would add coverage without catching a new
failure, so I would not require one.
