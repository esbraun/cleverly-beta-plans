# X54 (j), (k) implementation review, stages A and B

Diff `415fca9ba...fb1cf751a` on cleverly-tmle `claude/project-thread-9wjk78`, against plan rev 2.4
and `progress.md` stage A and B entries. Read-only review; the tree was clean after the mutation
runs (sha256 checked).

**Verdict: merge after fixes** (only minor findings, so no further review is needed once they are fixed).

Counts: blocker 0, major 0, minor 4, nit 1.

## Verified, no finding

- **Plan conformance (check 1).** Stage A and B items of plan 3.1, 3.2 and 4 are built:
  `ARM_MEAN_INTERVAL_FLOORS` (empty) and `estimand_interval_floor`, the `floor_table` arm-mean
  clause, per-name TMLE status (`tmle.py:6826-6848`), per-level LTMLE status
  (`estimator.py:4949-5044`), `unmeasured_estimand_status(floor=)`, the bootstrap
  `estimand_floors` stamp in both estimators, `estimand_floor` reading the map,
  `control_clauses` / `control_verdict`, `declared_route(redeclaration=, clause_one_laws=)`,
  `arm_mean_floor`, `SUPERSEDED_REDS` and the owner move in `red_cells.py`, the law keyword, the
  three study modules with design tests, bounds witness, known-mechanism guard and law pin.
  Nothing outside the plan changed, apart from the result-neutral S-a and pilot hooks, which
  `progress.md` records. Deferred items are the accepted ones.
- **Correctness (check 2), traced.** TMLE: `ate` takes the fit status, `ey0`/`ey1` the
  family's arm-mean floor, every other name the default, all from one `point_fit_floor_family`
  call that the bootstrap stamp repeats on the same `data`. LTMLE: arm levels read `arm_floor`
  only when `measured and not reports_curve and policy is None`. The measured contrast still
  reads `inference` for itself and its levels (`estimator.py:5080-5091`), so it never takes the
  arm-mean floor. All three `_estimates` call sites (8399, 8424, 12307) pass `family`, so the
  replay matches the fit. `arm_mean_floor` computes the smallest count that is at least the
  contrast floor and above the highest red, else 40, with no anchor cap. `control_verdict`
  gates clause 2 and the two-shown-draws condition on every law. `declared_route` with
  `clause_one_laws=None` reproduces the committed verdicts, and the test checks this against
  both committed summaries.
- **Cross-labelling.** No path labels the measured contrast with the arm-mean floor or an arm
  mean with the contrast floor. `test_every_arm_mean_floor_is_a_measured_count_of_a_measured_family`
  pins any entry at or above its contrast floor, so a lowered arm floor cannot be masked by the
  fit status.
- **Bootstrap `cluster_floor` against the estimate's status.** When the fit is at or above its
  contrast floor, a labelled arm mean stamps its own floor. When the fit is below its contrast
  floor, every estimate, arm means included, carries the fit-level `few_cluster_plugin`, and the
  stamp is the contrast floor (`interval_floor(key)`). That matches the status the estimate
  actually carries, so the stamp and the status never disagree.
- **Policy-weighted refusal.** Real. `_policy_matrix` is built only under
  `variance="policy_weighted"` (`estimator.py:8392`), and `_policy_variance_design_conflicts`
  refuses `data.cluster is not None` before any learner (`estimator.py:549, 6094-6100`). A
  clustered fit therefore never reaches `_policy_estimates`.
- **Tests (check 3).** 18 status tests and 121 design tests pass (`-n 2`). I ran two source
  mutations: `results.py` stamping `default_floor`, and `estimator.py` dropping
  `not data.reports_curve`. They fail 3 tests (both bootstrap-stamp tests and the curve case).
  Files restored, sha256 OK. The law pin has a nonzero witness: the MC truth uses
  `informative_mean` directly, so a `size_means` that ignored `latent` would fail.
- **Seeds.** The new seed pairs 20265431/2, 20265441/2 and 20265461/2 appear nowhere else under
  `tests/` or `src/`. `stream_seed` and `replicate_seed` mix the study's own entropy, so no
  stream overlaps a registered study's. The unit-only `"unit"` stream is a separate label.
- **Check 7.** `test_sweep_coverage.py` and `test_plotting_result_matrix.py`: 1205 passed. The
  diff adds no exemption or sweep change.
- **Row departures, judged on statistical merit.**
  - *LTMLE contrast floor 15 vs 6.* This follows plan 5.5. It is conservative, and a missing
    cell reads 15. No finding.
  - *Only the fixed-bounds positive is gated.* This is plan 5.1 (clause 2 does not apply). A
    fixed-bounds red at or above 10 is unowned (`None`), so it cannot pass silently. (The plan
    text conflict is in m4.)
  - *Law pin by tolerance.* It checks frame equality of the draws, plus a refit of S-a's
    committed replicate 0 at rel 1e-6. This is adequate and tolerant of library float drift.
    No finding.
  - *M5 plug-in sizing* and *S-k2 keeping S-b's laws.* Neither leaves a gate that passes for
    the wrong reason. A plug-in that is too optimistic only adds chance reds, and with
    `arm_mean_floor` never reading chance, those reds raise F_m, which is the conservative
    direction. In S-k2, clause 1 stays gated on both laws, so a passing control has shown the
    dependence. The probe's one value above 0.80 is `unequal40` J4 `always` (0.808), so the
    expected cost is a control-power red at J4, which `CONTROL_READING` labels. The plan text
    still needs to record both departures (m4).
- **Project rules (check 5).** No compatibility code. Numpydoc forms are correct. No recorded
  hash was rewritten. Nothing depends on the Python version.

## Findings

### m1 (minor): stale owner in a support-row reason

`src/cleverly/_support_rows.py:7222`. The `few-cluster-floor-tmle` `EXEMPT_STUDIES` reason still
says its reds are "held by X54-cluster-floor and X54-stacked-d5-redeclaration ... under
redeclaration". Stage A removed that owner (`red_cells.py`) and moved the cell to
`X54-cluster-floor` as `superseded (study defect)`, so the published reason now names an owner
that does not exist. No test ties these reasons to `owner_ids()`, which is why the fast tier
passes.

Fix: reword it to "held by X54-cluster-floor; the five-covariate stacked control at 10 is
superseded (study defect) by few-cluster-floor-stacked", as plan 3.1 already lists.

Pattern: `tests/canonical/few_cluster_floor_tmle/README.md:25` has the same stale text. It is a
plan 7 docs item; fix it in the same edit if that is cheap.

### m2 (minor): status text says "fewer than the default floor", which the tested raised-floor path contradicts

- `src/cleverly/_inference_status.py:1319-1322` (the `FEW_CLUSTER_ESTIMAND_STATUS` comment) and
  `STATUS_RECORDS["few_cluster_estimand_plugin"].reason` (around line 945: "reads at least its
  family's interval floor ... but fewer than the default floor of its kind").
- `src/cleverly/sensitivity/marginal.py:544` ("shows it below the default cluster floor").
- `src/cleverly/assessment.py:6870` (plan 3.1 says it follows).

Failing input: `test_a_raised_floor_labels_the_arm_means_at_the_default` ships
`{"tmle_in_sample": 12}` and fits at J = 10. The code then gives `ey1` this status at the
default floor, which the text says cannot happen. The text is true today only because the map is
empty. The code path is built and tested, and plan 3.1 lists these docstrings as part of this
change.

Fix: say "fewer than the estimate's own floor: the default of its kind, or its family's
arm-mean floor (`ARM_MEAN_INTERVAL_FLOORS`)". Add one assertion that the reason text holds under
a patched map, or record in the plan that this text lands with the first entry.

### m3 (minor): `arm_mean_floor`'s incomplete-grid guard misses a wholly absent arm

`tests/studies/few_cluster_floor.py:1994` builds `arms = {key[:3] for key in cells}` from the
cells it was given. If every count of one `(configuration, law, estimand)` is missing, that arm
never enters `expected`, and the check passes. The callers drop absent rows silently:

- `few_cluster_arm_means_properties._pairs`
- `few_cluster_arm_means_ltmle_properties.floor_cells` (line 171)
- `few_cluster_floor_stacked_properties.floor_cells` (line 423) and `fixed_bounds_cells`
  (line 438)

The progress note's "a missing cell must not read as a pass" holds only within an arm that is
present. A declared run publishes every cell, so this matters only for a truncated or renamed
summary, which is why it is minor.

Fix: pass the declared arms in (an `arms=` argument built from `study.grid()` /
`arms_of(fit)`) and compare against them. Alternatively, have each `floor_cells` raise on a
declared pair missing from the summary. Add one test that drops a whole arm.

### m4 (minor): plan text does not record three implementation departures

Plan rev 2.4 still states rules the code does not follow, so a later reader, or the design
review, checks against the wrong rule:

- Section 5, common: "R per family by the arm-pooled predictive rule". The code uses M5
  plug-in, with the predictive figure reported.
- Section 5.3's variant-law rule. The code keeps S-b's laws, and the F1 probe exceeded 0.70.
- Section 5.1 "Floor" says F is taken "over every gated configuration ... (fixed-bounds arm by
  G1 and G2)". The code, following 5.4 row 2, excludes the fixed-bounds arm from F and uses its
  reds at or above F only to narrow the bounds scope.

All three are statistically defensible (see "verified" above). They are not yet a reviewed plan
change.

Fix: a plan rev 2.5 entry that states each departure and its reason, before the design review:

- 5 common: M5 plug-in.
- 5.3: S-k2 clause 1 is gated on both laws, J4 `unequal40` is expected to be a control-power
  red, and the pilot reads clause 1 power per cell.
- 5.1: reword the floor sentence to match 5.4 row 2.

### n1 (nit): the S-k2 docstring understates the probe

`tests/studies/few_cluster_arm_means_ltmle.py:15-18`. The docstring says the regimen means read
"0.64 to 0.81, close to the contrast's 0.66 to 0.77". At `unequal40` J4, `always` reads 0.808,
which is above clause 1's 0.80 ceiling, so that control cannot pass there at its probed ratio.

Fix: name that cell and its expected control-power red.
