Verdict: fix.

# X54 PR B, part (i): implementation review

Branch `claude/x54-part-b` at `cd24e619` (worktree `/home/user/x54-b`), on PR A plus a main
merge. Diffs read against `80895cf8` (main) and PR A head `46af5337`. Plan rev 3.1 sections 1.2,
2.5, 3.2, 4.2, 6, 9. Accepted already and not re-raised: the hazard path uses `hazard_clever` as
an upper bound on the coefficient; `policy_weighted`, drift, collaborative, separable,
learned-rule, fold-average, isotonic and continuous fits are out of reach; `covariance()` and the
band refuse supplemented estimates; `score_check` keeps the curve scale.

Severity counts: 0 blocker, 3 major, 7 minor, 1 nit.

Tests run (targeted, at most 2 workers):
`pytest -q -n 2 tests/unit/test_boundary_node_variance.py tests/unit/test_event_free_node.py
tests/unit/test_plotting_result_matrix.py tests/unit/test_hazard_empty_cells.py`: 244 passed;
`tests/unit/test_capability_row_sweep.py tests/unit/test_sweep_coverage.py -k boundary_node`: 11
passed; `tests/unit/test_documentation_prose.py`: 25 passed. `nox -s docs` was not run. Probe
scripts: `/tmp/claude-0/x54-review-b/boot.py`, `mirror.py`, `sweep_im.py`.

## Findings

### M1 (major). The bootstrap on a supplemented fit neither carries the supplement nor refuses

Probe (`boot.py`): the unit fixture `_frame(quiet={1: (2,)})` fitted with `n_bootstrap=19,
bootstrap_interval="percentile"`.

```text
risk_regimen[treated @ t=2]: node True, inference influence_curve,
  ci (0.1388, 0.2311) = supplemented Wald; bootstrap ci (0.1502, 0.2031), bootstrap SE 0.0161
summary(): "Bootstrap sup-t 95% bands" lists risk_regimen[treated @ t=2] [0.111, 0.250] and
  ate_regimen[control vs treated @ t=2]; note [6] "The bootstrap bands cover all 12 rows"
the same summary's DataWarning: "... The simultaneous band leaves these parameters out"
```

A row resample cannot put an event at a node where the sample has none, so every resample keeps
the node constant and the bootstrap distribution leaves out exactly the term the supplement
bounds. The percentile interval of the flagged estimate is the same as its unflagged horizon-1
neighbour's. Two outputs then disagree. The bootstrap sup-t band covers the supplemented
estimates, while the warning, `longitudinal-tmle.md` ("the simultaneous band | the other parameters
only") and the multiplier band (`BOUNDARY_NODE_BAND_REFUSAL`) leave them out. The bootstrap
interval is shown as "experimental" for a generic reason (no study, G14), not for this structural
one. That falls short of Eric's requirement that each operation either supports a supplemented fit
or refuses with a stated reason. The existing `constant_node_plugin.bootstrap_note` ("a resample
can hold an event at the node that the sample lacks", `_inference_status.py`) is false for row
resampling, and the PR rewrote that record without correcting it.

Remediation: for an estimate with `node`, withhold the bootstrap interval and leave it out of the
bootstrap band, with a reason naming the node ("every resample keeps the node's one value, so the
bootstrap cannot see the variance the supplement bounds"). Or keep both as diagnostics with that
reason, and make the band rule and the docs say the same thing. Correct `bootstrap_note`. Add a
test with a deliberate mutation, and add a bootstrap-fitted supplemented family to the plot
matrix, whose `bootstrap` column now reads "this fit holds no bootstrap".

### M2 (major). The all-ones (B2) witness tests a node record on an estimate that shows no interval

Plan 4.2 requires the mirror contrast to be "inside its bounds" with a nonzero node term, and a
mutation that flags only all-zero nodes must fail it. The test
`test_the_all_ones_mirror_carries_its_term_through_a_contrast`
(`tests/unit/test_boundary_node_variance.py:254-285`) asserts `-1 < psi < 1` and `node is not
None`, but the contrast takes `out_of_range_plugin` by precedence from its level. Probe
`mirror.py`:

```text
risk_regimen[treated @ t=2]             1.0      out_of_range_plugin  supplies_inference False
ate_regimen[control vs treated @ t=2]  -0.7179   out_of_range_plugin  supplies_inference False  node True
```

So no shown interval anywhere in the suite reads a cell with `value == 1`, or the `full` count in
`BoundaryCell.terms` (`hazard.py:686-695`). The mutation the test runs changes a record that is
never displayed. The case that is reachable and shown is a competing-risks hazard fit where every
follower at risk at a node has some event (the all-cause hazard is held at 1) and the causes split.
Its cause-specific incidence is interior, and its loading uses `terms = empty + full`. Plan 2.5(6)
names that route. The other route it names, a contrast against a level on its bound, does not exist
in code, because the contrast inherits `out_of_range_plugin`.

Remediation: add that competing-risks witness. Assert that the shown cause-specific incidence's
`node_variance` equals the independently built loading with `terms` counted, and add two
mutations: one that drops `full` cells and one that sets `terms = 1`. Correct plan 2.5(6) and the
4.2 wording to the precedence rule.

### M3 (major). The hazard-path coefficient witness cannot see a wrong clever-weight scale

`_hazard_witness` (`test_boundary_node_variance.py:603-660`) takes the "exact" coefficient as
`|w * hazard_clever[:, 1] * d risk / d h_2|`, with `risk(h2) = 1 - (1 - h2)(1 - h3)` written in
the test, and compares it with `|w * hazard_clever[:, 1]|`. Both sides read `hazard_clever`, so the
inequality reduces to `|1 - h_3| <= 1`. If `hazard_clever` left out a factor the influence curve
carries, such as the censoring inverse or a slot ratio, the witness and its half-weight mutation
would both still pass. Every other hazard witness also rebuilds the loading from `hazard_clever`
(`_loading`, `:113-140`; the continuous-dose test, `:353-395`). Plan 4.2 asked for the coefficient
"by central finite differences of the risk in that residual", that is, of the shipped curve. The
hazard path has no attributable study cell (rev 3.1), so its correctness rests on this witness.

Remediation: at an unflagged node of the same fixture, rebuild the node term of the shipped
`influence_curve_scaled` from `obs_weights * hazard_clever[:, t-1] * (survival factor) *
(dN - h)` and the other terms, to `rel=1e-10`. That pins `hazard_clever` as the coefficient of the
curve. Repeat it on a competing-risks fixture, where the factor is signed, and on a weighted
(MTP) fixture, where `q_observed` is one and the ratio sits in `inverse`. Keep the existing bound
test.

### m1 (minor). The iterated-mean supplemented fit is not a sweep kind or a plot-matrix family

`KINDS["ltmle_boundary_node"]` (`tests/unit/_capability_sweep_support.py:847-868`) and the plot
family `time_to_event_boundary_node` (`test_plotting_result_matrix.py:178-188`) are hazard-path
fits only. Law A's path, the iterated mean (with clusters and cross-fitting), has neither. Probe
`sweep_im.py`:

```text
iterated            problems []  ran [nuisance_models, refute, score_equations, simulated_confounding, support, truncation_curve]
iterated_clustered  problems []  ran [nuisance_models, refute, score_equations, support, truncation_curve]
```

So it passes today, but no test pins it. Eric's rule asks for each new interval to join KINDS and
the plot matrix. Remediation: add `ltmle_boundary_node_iterated` (clustered) with those rows as
`must_run`, and a matching plot family.

### m2 (minor). No witness uses non-unit weights

Each fixture has `data.weights == 1`, so a loading that used `w**2` or omitted `w` would pass every
witness. The code is right: the curve is `weights * (... + clever * residual)`
(`sequential.py:4148-4156`) and `boundary_coefficient` multiplies by `obs_weights`
(`:4010-4022`). Under CLAUDE.md's nonzero-witness rule, add one weighted fixture to the
unclustered and clustered witnesses.

### m3 (minor). `refute` reads the supplemented SE, against rev 3.1's reasoning for `score_check`

`test_refute_scales_its_shift_by_the_supplemented_standard_error` pins the refutation statistic
to `shift / plugin_std_error` with the supplement included. A refit with an added covariate keeps
the flagged node constant, so the node term cannot contribute to the shift. Rev 3.1 rejected the
same loosening for `score_check` on that ground: the supplement is a bound on a term the
operation cannot reach. Remediation: decide in the plan which SE the refutation reads, and state
the reason in the refute row's text and in the docs. The curve SE is the consistent choice.

### m4 (minor). The off-event identity compares against a monkeypatched build, not the pre-PR commit

`test_a_fit_without_a_flagged_node_is_unchanged` (`:468-479`) compares a fit with one where
`boundary_loadings` returns `None`. Both run the new code, so a change elsewhere in `_estimates` or
`make_estimate` would pass. Plan 4.2 asked for bit-identity with a fit at `709e2207` on two
fixtures. Remediation: pin `psi`, `std_error` and `ci` of two fixtures to values recorded from the
pre-PR commit.

### m5 (minor). Two out-of-reach reasons rest on "no study measures", which also holds for kinds in reach

`BOUNDARY_NODE_OUT_OF_REACH["collaborative"]` and `["learned_rule"]`
(`_inference_status.py:833-846`) give "no study measures the supplement" as the reason. Dynamic,
known stochastic and MTP regimens, including the hazard MTP slot path, are in reach and are also
unmeasured: S-i runs static regimens only. Remediation: state the structural reason, a coefficient
chosen along the fit, so the rule reads the same across kinds. Or move the measured/unmeasured
distinction into the support label.

### m6 (minor). The study module imports the harness's private `_Recorded`

`tests/studies/boundary_node_ltmle.py:64,256-264` raises `_Recorded` with placeholder
`replicate=-1, seed=-1`. The harness reads only the call, the type and the message
(`replication.py:330-340`), so the result is right. It couples the study to a private name, and no
other study does that. Remediation: give the harness a public hook, or have the study GLM raise a
type that `recordable` lists. If the design review's B1 fix makes the IRLS step converge, the
branch disappears.

### m7 (minor). The hazard-path docs sentence is vacuous

`longitudinal-tmle.md` ("its cells can show that the bounded coefficient does not lose coverage
but not that the supplement is needed") and `regenerate.py:39-40` read as evidence for the bound.
The supplement only widens, so it cannot lose coverage. Remediation: "law B measures the coverage
of the hazard-path interval on draws with a flagged node; the coefficient bound rests on its unit
witness" (design review m2).

### n1 (nit). A doc comment now sits on the wrong constant

`_inference_status.py:175-183`: `BOUNDARY_NODE_BAND_NOTE` was inserted between
`NO_CONSTANT_ARM_BANDS`'s `#:` comment and its assignment. Sphinx now attaches both comments to
`BOUNDARY_NODE_BAND_NOTE`, and `NO_CONSTANT_ARM_BANDS` has none. Move the new block above the old
comment.

## Checks with no finding

- Supplement formula: `NodeLoadings.bound` (`node_variance.py:153-180`) is plan 2.5's per-unit
  sum: inside the square across nodes when clustered, per node on rows, `|lambda|` over levels,
  over `n**2`. That matches `influence_variance`'s clustered `n**-2 sum_u (sum_i IC_i)**2`, and
  `m_t` counts the units with a positive-weight fitted row (`sequential.py:4088-4096`). The
  unclustered, clustered, contrast, ratio (finite-difference gradient to 1e-7), cross-node and
  static-disjoint witnesses, and mutations (1) to (3), pass and are independent of the loadings
  code (`test_boundary_node_variance.py:169-351`).
- Valid at fixed interior laws, conservative at a true 0, and acting only on the flagged event:
  `node` is set only when `boundary_loadings` finds a flagged cell, and the centre is unchanged.
  `test_the_supplemented_interval_contains_the_plugin_interval` holds on every pilot row, and
  `bounded_status` still applies after `_parameter_status` (`estimator.py:4425-4431`; the policy-weighted builder at `:4562` keeps the status, as R2 requires).
- `hazard_bound` and its test against `(1 - h)**m = alpha/2` at m in {1, 5, 200}; it refuses
  m = 0.
- Refusal texts: `NODE_COVARIANCE_REFUSAL`, `BOUNDARY_NODE_BAND_REFUSAL`, `shared_node` for
  loadings of different fits, the `make_estimate` argument errors, and the R2 warning
  ("This fit is {what}: {why}.") with the reach table. Each states what is missing and an
  alternative. The five out-of-reach kinds are tested (`:437-449`).
- `score_check`: the audit table is unchanged under a 100-fold node term (`:587-601`).
- The main merge in `longitudinal/hazard.py`: main added slot states (`HazardInputs.cells`), and
  `boundary_cells` was extended after the merge (b0c52188) to key cells as `constant_nodes` and
  `_held_cells` do (`hazard.py:653-696`, `:1602-1640`). `_cell_fits` keeps main's
  `cumulative_numerator` and `node_ratio`. A weighted (MTP) walk's `q_observed` is one with the
  ratio in `inverse`, so `hazard_clever` equals the loss weight there. The continuous-dose witness
  covers the slot path (`:353-395`).
- Plots: `curve()` draws the supplemented limits and names the band gap. `influence()` says that
  the curve is not the reported variance (`test_plotting_result_matrix.py:656-701`). The sweep
  kind's rows run with no `DECLINED` item.
- Docs and the prose ledger: `tests/unit/test_documentation_prose.py` passes, and
  `python -m tests.prose` runs clean against the ledger. The status table, scope-and-refusals row,
  architecture invariant, hard-stop F31 rows and roadmap X54 (i) row match the code: risk zero
  takes `out_of_range_plugin`, the reach list, the band rule, and "declared, has not run".

## Confirmation (re-declaration at `ef75e87b`)

Verdict: merge after study.

Severity counts: 0 blocker, 0 major, 1 minor open (m4), 1 minor new. Targeted tests pass:
the boundary-node, design, fractional-GLM, red-cell, provenance and prose files (395 passed), and
the plot matrix, event-free node and sweep files filtered to boundary, node, matrix or coverage
(258 passed).

- **M1 fixed.** Re-run of `boot.py`: the bootstrap of a supplemented estimate is
  `diagnostic=True, boundary_node=True` and is starred in `summary()` with the note "every
  resample of rows keeps the flagged node's one value". The flagged rows are gone from the
  bootstrap sup-t band (t = 2 rows absent), which now agrees with the multiplier band and
  `BOUNDARY_NODE_BAND_NOTE`. `bootstrap_note` is corrected. A mutation test and a
  `time_to_event_boundary_node_bootstrap` plot family were added.
- **M2 fixed.** `_competing_full` holds the all-cause hazard at 1 at node 2. The shown, interior
  `cif_regimen[treated, c1 @ t=2]` carries a node term with `terms` counted from the panel (1 when
  the causes split, 2 when cause 1 is also empty). Mutations "full dropped" and "one term" fail
  (`test_boundary_node_variance.py:329-410`).
- **M3 fixed.** `_clever_witness` reads the coefficient from the estimator itself: n times the
  central difference of psi in a unit's weight, with cell-mean learners, differenced between an
  event unit and a survivor of one cell. It checks that against `obs_weights * hazard_clever` (to
  1e-6) and the curve (to 1e-10). The censoring inverse makes the coefficient exceed 1, and the
  mutations "half" and "no censoring inverse" fail (`:819-925`). The witness covers the last node
  of a horizon (survival factor 1). Intermediate nodes still rest on the bound argument plus the
  existing bound test, which is acceptable.
- **m1 fixed.** `ltmle_boundary_node_iterated` (clustered, iterated mean) is in KINDS, and the
  iterated and bootstrap families are in the plot matrix. **m2 fixed:** weighted witnesses, with
  a wrong-weight mutation. **m3 closed:** refute keeps the reported SE, and the reason is now in
  the docs. **m5 fixed:** structural reasons for collaborative and learned-rule. **m6 fixed:**
  `_Recorded` is gone. **m7 fixed:** the wording. **n1 fixed:** the comment order in
  `_inference_status.py`.
- **m4 open (minor).** The off-event identity still compares against a monkeypatched build.
  Pin two fixtures to values from the pre-PR commit before merge.
- **New minor.** `QuasiBinomialGLM.numerical_separation` is reviewed in design confirmation B1:
  it changes behaviour only where the learner raised. The design review's PR A observation
  (long-horizon bootstrap rows) also applies here.

## Registration review

Reviewed `claude/x54-part-b` at c2a6eeee (rerun start 6c94eeab, artifacts 8169c609,
registration f314903e and c2a6eeee) against the Confirmation and Redeclaration reviews.

**Verdict: open the PR.** 0 blocker, 0 major, 2 minor, 2 nit.

### Checks with no finding

- **Registry.** `BOUNDARY_NODE_LTMLE` is in `registered()`. The new design tests pin the
  manifest seed to `SEED` and the run commit away from the first declaration
  (`test_registered_from_the_rerun_of_this_declaration`). No finding.
- **Rerun numbers.** `properties.csv` at 8169c609: all 25 gated rows pass. Control firing
  2,039; McNemar gained 347, lost 0, exact 99% lower end 0.165; clause (ii') oracle_node gained
  346, lost 0, lower end 0.149 (margin 0.05). In `performance-tests.csv`, `always` (SE ratio
  1.261, coverage 0.927) and the contrast (1.171) are red on the SE-ratio leg only, and `never`
  passes (coverage 0.941). Matches the pilot predictions in the Confirmation. No finding.
- **red_cells ledger and owner legs.** `X54-supplement-width` claims exactly the two
  `interior_n200` truth rows. `unowned_primary_failures` checks each red leg against the
  declared reading, so a bias or coverage failure on those rows is still a defect suspect.
  The roadmap owner row carries the registered numbers and states the SE-leg-only scope.
  Removing `X54-rare-event-coverage` from the roadmap is right: the leg it covered passed.
  No finding.
- **Clause bindings.** `node variance matters` is bound to `shift/3` (a one-sided paired gain
  on firing draws), which is the declared form of clause (ii'). The S7 to S2 relabel follows,
  because it is now a paired-difference reading, not a coverage level. The comment says why.
  Bias, `se_low`, `positive_diffuse` and the zero-cell `coverage/0.925` are unchanged.
  `property_differential.py` reads the study by slug and no longer as a synthetic module.
  No finding.
- **Seed-uniqueness test.** Skipping `record.slug != study.STUDY.slug` is a correct fix, not a
  gamed test. After registration the study's own record is in the registry, so its seed would
  otherwise collide with itself. The test still requires the seed to differ from every other
  registered study and from the first-run and pilot seeds, which is the property the test
  exists for. No finding.
- **Roadmap and delivery.** X54 (i) is gone from the open table. The X54 section says "(d), (f),
  (g) and (i) are delivered". `roadmap-delivered.md` links 8169c609. F31 is narrowed to the
  rare-event local regime and fits outside the supplement's reach. No finding here (see finding 2).
- **Evidence page and grid row.** The evidence page reports the gates, the firing coverage
  against nominal (plug-in 0.830, upper end 0.851) and the width cost. The validation-grid row
  and the `TestPublishedVerdicts` row-by-row check recompute the committed verdicts. No finding.
- **m4 (pre-PR pins).** Closed by 03e75140: the off-event identity test pins psi, SE and CI of
  two fixtures to values recorded at 709e2207.
- **Targeted tests.** `test_boundary_node_study_design`, `test_red_cell_ledger`,
  `test_study_provenance`, `test_documentation_prose`, `test_evidence_framework` (390
  passed); `test_method_evidence -k "boundary or Published or property or grid or claims or
  ledger"`: 104 passed, 29 skipped (each skip is a cell kind the study does not declare). The wider `-k` selection hit a 590 s timeout on the shared machine and was not rerun.

### Findings

1. **Minor: the `width_ratio_to_oracle` fix is not tracked.** The code still takes a plain
   `np.median` (`tests/studies/boundary_node_properties.py:494`), so the n = 100 `always` and
   contrast readings are NaN. Publishing the committed column with a note is correct: the
   column is ungated and hashed, and editing the code now would change a result without a run.
   But the fix "lands with the next rerun" only in the canonical README and the evidence page,
   with no roadmap item or code comment, so nothing ensures it lands. The evidence page's "The
   fixed formula is ..." also reads as if the code already had it.
   *Remediation:* add a one-line comment at line 494 naming the NaN-aware formula to adopt at
   the next declared run, or a roadmap line under X54. Reword the page to "the corrected
   formula, which the next declared run will use, is ...".
2. **Minor: stale priority line in the roadmap.** `docs/roadmap.md:72` still lists "X54 parts
   (a) to (c), (e), (h) and (i)" among the open gaps.
   *Remediation:* drop "(i)".
3. **Nit: misplaced comment in `red_cells.py` CLAIMS.** The `X54-supplement-width` entry was
   inserted between the `X41-negative-control` comment and its entry, so that comment now sits
   above the wrong key. *Remediation:* move the X54 entry above the X41 comment.
4. **Nit: declared but unused owner.** `PRIMARY_RED_READINGS["risk[never]"]` still names
   `X54-rare-event-coverage`, and the owner assertion is relaxed to the width owner. This is
   deliberate and documented (the test docstring, the canonical README, `regenerate.py`), and a
   future red would fail the ledger's owner check, so it is safe. *Remediation (optional):*
   none needed. If kept, the docstring already states why.
