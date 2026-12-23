Verdict: merge after fixes

Diff reviewed: `4940e26b...2d731b44`, Part A of plan rev 4.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 5 |
| nit | 1 |

The labels the code gives are right on every fit I ran. The major finding is about the gate that is meant to keep them right, and about the claim the docs and the PR body make for that gate.

## Verified, no finding

- **Row check (10).** I fitted the study fit of every declaring row on the branch and on an export of `4940e26b/src`, with bands on. On the 69 of 76 rows compared, each estimate, standard error, interval, p-value, status, sum of squared influence curve, and band is equal, and so is every incidence total. No label moved from experimental to supported, and no band label moved.
- **Not compared.** `G50.*` and `G65.*.in_sample` have no standard error, so my dump stopped on them; their labels were read on the branch only (2 of 3 and 2 of 15 supported, as declared). `G65.*.cross_fitted` raises "the logistic fit did not converge" on the small case sample on both sides, and `G68` needs PyTorch, which is absent. For those three rows the evidence is the inventory test alone.
- **Derived paths.** On every row that fitted, a ratio of the first and the last reported level, a `contrast()`, an `incidence_total()` and an `rmst()` of the last regimen read experimental. `incidence_total` combines checked labels as the plan says, and no competing-risk row licenses `derived`, so no total can read supported. The measured ratios, restricted means and percentile levels of `G11.nodes4` and `G12.nodes4` keep their support (tests).
- **Order of the checks.** The target check runs after the replicate, jackknife and sparse-history steps and before the bands. A replay past the bound and a sparse note also change `row_record`, so a derived estimate does not regain support.
- **Pattern search.** I searched the package for callers of `combine_support`, `smooth_contrast`, `linear_functional`, `ratio_contrast`, `replay_support` and `with_sparse_note`. I found no path that leaves an unmeasured curve estimate supported on a declaring row. Known policies only: an estimated density or rule is refused at declaration.
- **Mutations.** Reading every row in place of the rows at risk fails 13 tests. Removing both ways to recognize the natural course fails 4. The module's own mutation class passes.
- **Tests run.** Measured targets, inventory, sweep coverage, summary contract, g-formula rule and score label: 4,083 passed. Support rows and the runtime checks of the survival, plots and three edited tutorials: 734 passed. Provenance, dispositions, tiers, docs map and impact, plot matrix, restricted means and the held time-varying study: 2,254 passed, 1 skipped. Ruff passes; mypy passes on the two support modules.
- **Exemptions (7).** The diff adds none to the sweep or plot matrix. The pinned `UNDECLARED` list in the inventory test is the Part B list the plan asks for.
- **Docs impact (8).** PASS. Each waiver's reason is true.
- **Nuisance standard (9).** No descriptor, target or reason reads a learner.
- **Not run.** The slow notebook refit cells, `nox -s docs`, and Python 3.11 and 3.12. I saw no construct that needs 3.13.

## Findings

### 1. Major: the inventory test does not read every scored cell, so its red-check gate has a hole

`tests/unit/test_measured_target_inventory.py:114` (`CELLS`), `:272` (`RED`), and `test_a_red_check_supports_a_target_only_where_the_row_states_its_shortfall`. The claim is at `docs/technical-reference/longitudinal-tmle.md`, section "Which estimates a support row covers", last paragraph, and in the PR body under Evidence.

The docs say the test "reads every scored cell of each study's committed artifacts and requires that the two agree in both directions". It reads the primaries of the mapped scenarios and a hand-written list of property cells "that carry a declaration no primary scored". The other calibration cells of the same rows are never read. Four of the unread ones are red and score declared targets:

| row | unread red cell |
| --- | --- |
| `G17.three_arm` | `interval_calibration/three_arm_t3__correctly_specified` (2 vs 0 at visit 3, the one cell the row cites) |
| `G68` | `interval_calibration/risk_always_t3__stacked_initial` |
| `G68` | `interval_calibration/risk_always_t5__stacked_initial` |
| `G68` | `standardized_bias/ate_t5__stacked_initial` |

Input that fails: I replaced `G17.three_arm` with a copy whose `limits` are empty, and the red-check test still passed. So a red cell can support a target whose row states no shortfall. Today both rows do state it, so no label is wrong. A property cell that scores an undeclared target is missed in the same way.

Smallest fix: map every positive calibration and bias cell of the declaring rows in `CELLS`, add the four to `RED`, and fail on a positive calibration cell of a listed study that is neither mapped nor named as belonging to another row. If the cells are not mapped, the docs and the PR body must say what the test reads, and the red check still needs the four cells.

### 2. Minor: the visit-1 rule sentence names a wrong row and omits others

`docs/technical-reference/longitudinal-tmle.md:2317`. "On `G11`, `G12`, `G13`, `G24`, `G27`, `G37` and `G38` a rule that reads the data at visit 1 is experimental at that visit."

- `G37` declares odds tilts only (`_support_rows.py`, `tilts`), so a rule is experimental there at every visit.
- On `G24.survival.cross_fitted` and `G24.competing` a rule is also experimental at every visit, and on `G38.continuous` at visits 1 and 2.
- `G48.in_sample` and `G48.cross_fitted` declare the same targets as `G11` and are missing.

Fix: list `G11`, `G12`, `G13`, `G24.survival.in_sample`, `G27`, `G38.in_sample`, `G38.cross_fitted`, `G48.in_sample` and `G48.cross_fitted`.

### 3. Minor: the table overstates `G49` and understates `G11.nodes4`

Same section, second table.

- `G49` sits under "each difference from the reference, at every visit of the study". The difference of `separable(1,0)` from arm 0 for death at visit 1 is not declared and reads experimental on the study's own fit.
- `G11.nodes4` lists percentile intervals for always 1 at visits 2 to 4 and leaves out the percentile restricted mean of always 1, which the row also calibrates.

`test_the_reference_table_places_every_declaring_row_once` checks that each row appears once, not that it sits in the right group. Fix: state both exceptions in the text. The other rows match the declarations.

### 4. Minor: the map from scenario to row is not recomputed

`tests/unit/test_measured_target_inventory.py:45` (`PRIMARIES`). Plan section 5, test 1, says a cheap subset of the map is recomputed in CI. The support-case tests check the row of one case per row, and I checked that the study slugs agree with the map, but nothing ties a scenario such as `known_16k` or `or10_qcorrect_crossfit` to its row. A scenario listed under a sibling row (in sample against cross-fitted) would let the wrong evidence pass where both score the same names. Fix: for the cases whose `cell` is a primary scenario, assert that it is in `PRIMARIES[case.row]`.

### 5. Minor: the `unrecognized` descriptor has no witness

`src/cleverly/longitudinal/_target_descriptors.py`, `_node_descriptor` and `_reads_a_risk_ratio_tilt`. With the fitted, tuned and continuous-node branches removed, or with `_reads_a_risk_ratio_tilt` always false, all 72 tests outside the mutation class pass. No wrong label follows today: a risk-ratio tilt adds `rr_delta` to the key and matches no row, and a tuned cap on the hazard path is refused. The branches are a second barrier that nothing checks. Fix: one direct `plan_descriptors` test with a `RiskRatioTilt` plan (on `G18.policy` data) and one with a tuned cap.

### 6. Minor: a docstring names the wrong test

`src/cleverly/_support_rows.py`, `_measured_targets`. It says `tests/unit/test_measured_targets.py` reads the committed artifacts. `tests/unit/test_measured_target_inventory.py` does.

### 7. Nit: over-long source lines

Several edited paragraphs were not rewrapped, for example `docs/user-guide/reading-output.md` (first paragraph of the new section), `docs/technical-reference/collaborative-tmle.md:715` and `docs/technical-reference/longitudinal-tmle.md:1822`, `:1890` and `:1924`.

## Remediation

Fixed at `1518e8386679f4a17ca076104a67b7c840895400`.

| finding | change |
| --- | --- |
| 1 major | `test_measured_target_inventory.py` reads every positive calibration, bias and clustered-inference cell of the declaring rows' studies. Each cell is placed on one target, on a target another cell already declares, or named as evidence for another row; an unplaced cell fails. The four red cells joined `RED`. With the limits of `G17.three_arm` emptied, the red check now fails. The docs and the PR body say what the test reads. |
| 2 minor | the visit-1 sentence lists the nine rows the review named |
| 3 minor | the text states the `G49` and `G11.nodes4` exceptions |
| 4 minor | `test_a_study_fit_reaches_the_row_its_primary_is_mapped_to` |
| 5 minor | `test_a_tuned_or_risk_ratio_tilted_node_matches_no_declaration` |
| 6 minor | the docstring names the inventory test |
| 7 nit | the edited paragraphs are rewrapped, except two inside lists |

Also split one paragraph of seven sentences in `longitudinal-tmle.md`.

Checks: measured targets, inventory, prose and links 7,999 passed; Sphinx `-W`, Ruff, mypy and docs impact pass.
