# X80 implementation review 3 (narrow): registration and docs, commit 194d13235

Verdict: needs another review (narrow: re-run the two failing fast-suite tests after the fixes; the
docs findings can be checked in the same pass).

Counts: blocker 2, major 0, minor 3, nit 2.

## Verified, no finding

- **Registration.** `OPTION_RATIO_TRIM_HAZARD` joins `registered()` (registry.py). The `G65` rows
  (`_x80_trim_hazard_rows`) are the 2 x 2 grid {iterative, one_step} x {in_sample, cross_fitted}.
  Each has kinds `{"point"}`, cells `hazard_trim_point/<t>_<fold>_{always,policy}`, the 8 gated
  point cells exactly, regimens static and stochastic, held, three nodes, a hazard survival
  model and `ratio_trim=True`. The four support cases (`_x80_trim_hazard_cases`, the law's
  `fit` at `_option_trim_hazard_law.py:474`, confirmed) classify into their rows:
  `test_support_rows.py` passes in full (673 with red-cell ledger and docs map) and `-k G65`
  passes 4 of 4.
- **Limit numbers** against the artifacts: 3.1 SD (controls -3.089 to -3.098, each with its
  limit equivalent), SE ratio 0.38 to 0.43 (primary 0.377, point cells 0.386 to 0.431),
  coverage 0.53 to 0.59 (0.527 to 0.587, primary 0.545), n = 2,000, and policy 0.7.
- **Learner deviation: acceptable.** `Logistic` is a test-only class, and `matches` compares by
  `is`. A row that pinned it would match no user fit, so it would have no effect. `G63`
  takes the same approach and states the learner scope in its limit text, and `G65` does the
  same ("Measured only with node-wise logistic hazard regressions ... holds only as far as that
  learner is consistent"). The study claims consistency under correct hazards only, so a
  learner pin would add nothing that the limit text does not already say. There is no better
  option short of rerunning the study with an sklearn learner, which this result does not need.
- **Shared-test edits.** document.py: the `share_` prefix is needed, and no other study has a
  `share_` cell (checked over every properties.csv). Moving the families to `_BIAS_GATED` and
  `_X76_REPORTED` is correct. registry.py, support_cases.py and test_support_rows.py (`G65`
  option) are correct. test_method_evidence.py: the `SAME_DRAW_FAMILIES` entry is correct
  (every fit reads one draw). clause-bindings.csv: I re-ran
  `property_differential --bindings DIR --subjects option-ratio-trim-hazard` and it bound 4 of 4
  clauses with the same four witnesses. test_option_ratio_trim_hazard_design.py: the seed test
  excludes its own record, and the registered-after-run test checks for the artifacts. 115
  passed.
- **Evidence page.** The remainder display matches longitudinal-tmle.md and the witness test.
  It is presented as the package's own step. Thresholds 2.126 and 1.488 and the later-node
  factor at most 1.0821 are pinned in test_option_ratio_trim_hazard_design.py:443-483. Truths
  0.1521, 0.1357 and 0.0974 match. The never-treat reading (0.0063, 0.70 SD, below
  `CONTROL_FLOOR_SD` = 1.5) and the 0.99 reading (-0.78 SD, limit -0.0148) match the
  artifacts. Sizing (planning 0.05 SD, ceiling 0.12 SD, R 1,200, cap 4,600) matches
  regenerate.py and the design test. The measured-values table resolves
  (`TestTheQuotedMeasurements` passes). The limitations hold.
- **The other docs.** inference.md, scope-and-refusals.md, evidence.md and
  architecture-invariants.md are accurate:
  - The `SEPARABLE_RATIO_TRIM_REFUSAL` row in scope-and-refusals.md is `INVALID_DECLARATION`,
    which matches `separable.py:159`.
  - Every mutation that the evidence.md row names exists in the two test files.
  - The H17 bytes in longitudinal-tmle.md match `PATH_TRIM_BYTES` and
    `PATH_TRIM_STATE_BYTES`.

  The user guide, the roadmap and roadmap-delivered.md are also accurate. No stale X80 or R-d1
  reference remains outside test_hazard_refusals.py, whose docstring records the closure.
  Gruber et al. (2022) in both pages says what sources.md records. The quantile rule is
  attributed to `lmtp`.
- **Docs impact** passes. Each waiver is true: the waived pages have no ratio-trim rule, and the
  linked heading `weight-trimming-shorter-histories-and-node-bounds` still exists. The PR body's
  numbers are true: point standardized bias 0.08 to 0.10, controls -3.09 to -3.10.
- **`nox -s docs`** succeeded (no other docs run was active). `python -m tests.prose` exits 0.

## Findings

### B1 (blocker): the fast suite has no per-row rule for the three new families
tests/unit/test_method_evidence.py:2130 (`BIAS_GATED_PROPERTIES`) and :2570
(`DIAGNOSTIC_PROPERTIES`).
Failing input:
`pytest tests/unit/test_method_evidence.py -k option-ratio-trim-hazard` fails
`TestPublishedVerdicts::test_no_property_row_publishes_another_row_s_verdict[option-ratio-trim-hazard]`
with "['hazard_trim_necessity', 'hazard_trim_point', 'hazard_trim_reported'] declare cells but no
per-row rule". The commit added these families to `document.py`'s `_BIAS_GATED` and
`_X76_REPORTED`, but not to the test's own sets.
Fix: add `"hazard_trim_point"` and `"hazard_trim_necessity"` beside `"trim_point"` and
`"trim_necessity"` in `BIAS_GATED_PROPERTIES`. Add `"hazard_trim_reported"` beside
`"trim_reported"` in `DIAGNOSTIC_PROPERTIES`.

### B2 (blocker): the declared truth of the 0.95 trimmed-share cells is the 0.99 share
tests/studies/option_ratio_trim_hazard_properties.py:206-236 (`share_name`,
`DeclaredLaw.truth`) and :264.
Failing input: the same run fails
`TestPropertyTruthsAreTheDeclaredLawsOwn::test_each_committed_truth_is_the_declared_laws_integral[option-ratio-trim-hazard]`
on the 6 `share_*_trim95_*_node1` cells. For example, the always-treat cell publishes 0.50217
while the declared law gives 0.10043.
- `share_name(regimen, node)` carries no quantile, so `truth()` writes the 0.95 share and then
  overwrites it with the 0.99 share under the same key.
- The committed rows are right: `_fit_replication` uses `law.trimmed_share(regimen, quantile,
  node)` with the setting's own quantile, and the page reads 0.5022.
- Only the declared-cell binding is wrong, so this is a defect in the truth gate, not in the
  result.

Fix: put the quantile in the estimand name, for example
`f"trimmed_share[{regimen}, node {node}, q={quantile:g}]"`, in `truth()` and `declared_cells()`.
The estimand name appears in no artifact: properties.csv and property-replicates.parquet have no
estimand column. So the edit is result-neutral. Declare it in
`tests/canonical/provenance-revisions.md` rather than rewriting the manifest hash. Pattern check:
`option-ratio-trim` has one share cell, so it has no collision.

### m1 (minor): the plug-in SE-ratio range disagrees with the primary row and with the `G65` limit
docs/technical-reference/method-evidence/option-ratio-trim-hazard.md:147 and :194.
- Line 147 says the trimmed fits' plug-in SE is "0.39 to 0.43" of the spread. The primary row on
  the same page is a trimmed fit and reads 0.3768, and the `G65` limit says "0.38 to 0.43".
- Line 194 labels 0.3856 "lowest plug-in SE ratio of a trimmed fit", which the primary row
  contradicts.

Fix: write "0.38 to 0.43" at :147, and relabel :194 "lowest plug-in SE ratio of a point cell".
Alternatively, add the summary `se_ratio` row as the lowest value.

### m2 (minor): "-3.10 SD" for all four controls
docs/technical-reference/longitudinal-tmle.md:2342 and option-ratio-trim-hazard.md:139. The two
stacked controls read -3.089 and -3.089, which print as -3.09. Fix: write "-3.09 to -3.10 SD", as
the PR body does, or "3.1 SD", as the `G65` limit does.

### m3 (minor): Petersen et al. (2012) Section 3.3 is cited slightly beyond what sources.md records
docs/technical-reference/longitudinal-tmle.md:2317 and docs/references.md:1873.
- Both pages say Section 3.3 states that a DR estimator with a bounded, inconsistent mechanism
  stays consistent when the outcome regression is.
- sources.md records that Section 3.3 gives the general condition: Q_n is consistent and g_n
  converges to some g* that satisfies positivity. It marks "a trimmed or bounded g_n is such a
  case" as **[derivation]**, and on bounding says only that it "can improve finite sample
  performance".

Fix: "Section 3.3 states that a doubly robust estimator stays consistent when the outcome
regression is and the mechanism converges to any g* that satisfies positivity, which a bounded
mechanism does".

### n1 (nit): comment overruns the line limit
tests/studies/evidence/descriptions.py, the `_TRIM_HAZARD_SLUG` comment: one line is 143
characters. E501 is ignored under tests/, so nothing flags it. Fix: rewrap.

### n2 (nit): unwrapped Markdown line
docs/technical-reference/longitudinal-tmle.md:2317 is about 115 characters, longer than the
page's wrap width. Fix: rewrap.

## Test runs (scratch logs, deleted)
- test_option_ratio_trim_hazard_design.py: 115 passed.
- test_support_rows.py -k G65: 4 passed. Full test_support_rows.py, test_red_cell_ledger.py and
  test_docs_map.py: 673 passed.
- test_study_provenance.py -k trim: 2 passed.
- test_method_evidence.py -k option-ratio-trim-hazard: **2 failed** (B1, B2), 56 passed, 13
  skipped.
- property_differential binding search: 4 of 4 clauses bound, the same witnesses as the CSV.
- `nox -s docs`: build succeeded. `tests.docs_impact`: PASS.
