# X75 S2 `point-mtp-tuning`: design review 2 (repeat, narrow)

Reviewed: cleverly-tmle `5c40472` against `7cdf501`. This review covers only the fixes for
review 1's B1, S1, S2 and N1. It does not reopen any accepted design choice.

## Verdict: queue after fixes

B1, S1 and N1 hold. S2 is only partly fixed. The finite-sample-red criterion is now declared, but
the owner it names is "row X75", which is the study's own work row and not a red-cell owner id.
This is a text-only fix and moves nothing in the run.

Counts: 0 blockers, 1 should-fix, 3 nits.

## B1: the truth controls get a verdict rule. No finding.

- `COVERAGE_CONTROLS` (`tests/studies/evidence/property_verdicts.py:1202-1207`) now holds
  `pooled_tuner_truth_control` and `respondent_truth_control`. `calibration_verdicts` reads
  them as `coverage.high < 0.92`, which is the plan's reading for a truth substitution.
  `calibration_rule` builds one S2 `proportion_clause` for each control from the same dict,
  using `below_judge` at the coverage floor. The verdict and the accounting therefore cannot
  drift apart.
- Probe (`probe_rule.py`, budget 3, 126 rows in 42 cells, 10.9 s):
  - `summarize_properties` returns 42 rows.
  - All three truth-control rows have role `control`, coverage 0.0 and `passed` True.
  - Each row is read by exactly its own clause: `pooled-tuner-truth coverage below band` for
    strata 0 and 2, and `respondent-truth coverage below band` for Q3.
  - Every summary row has at least one clause applying to it.
  - `property_failures.differential` finds 0 disagreements between `PROPERTY_RULES` and the
    module's own verdicts.
- Failure accounting (`probe_account.py`). I dropped replicate 2 of the `missing` fit set and of
  the `strata` fit set and wrote matching records.
  - Each truth-control row gets three legs: the failure bound, its named coverage clause (support
    imputation `j=1 covered`, the adversarial direction for a below-band control), and the
    witness.
  - At 1 of 3 lost, the bound leg fails, as it should.
  - The strata positives and the marginal row use `FAILURE_BOUND = study.FAILURE_BOUND` and the
    shared calibration clauses, with requested replicates taken from the rows. That treatment is
    correct.
- Power at R = 4,000 is unchanged from review 1: pilot coverage is 0.000, 0.000 and 0.335, all
  far below 0.92.
- The new fast test `test_a_small_property_run_summarizes` would raise on any unregistered
  control kind, so it guards against B1 coming back.

**Can the change move another study's verdicts? No.**
- The verdict branch and the new clauses match the cell suffix exactly. A grep finds both kind
  names only in the S2 files, the shared dict and its pin.
- The new clause names are unique, and `FamilyRule.__post_init__` accepts them.
- `mtp_density_tails_properties.COVERAGE_CONTROLS` is a separate local dict.
- The binding search in `property_differential` reads only the clauses a subject uses (the
  `used` set), so `clause-bindings.csv` needs no new row for any other study.
- `property_verdicts.py` sits only in the ungated Python module hashes of other manifests, so no
  provenance row is needed.
- Runs:
  - `test_point_mtp_tuning_design`, `test_evidence_framework`, `test_projection_compositions_design`,
    `test_learned_rule_ep_declared_design` and `test_study_provenance`: 365 passed.
  - `test_method_evidence`: the every-family-resolves and declares-its-rules tests, and the
    committed-verdict reproduction for `mtp-tuning`, `mtp-boundaries`, `learned-rule-ep`,
    `learned-rule-learners` and `marginal-bound-limit-coverage`: 8 passed. The full
    reproduction over all 87 calibration-rule modules was stopped at the 10-minute limit
    and not finished. Because the new clauses apply to no other subject, it cannot move.

## S1: the CELL_N comment. No finding (one nit).

The new comment (`tests/studies/point_mtp_tuning_properties.py:106-114`) puts the n = 2,000
excess outside the tuning term and outside the stratum construction. It cites the paired probe
correctly and drops the kernel-noise claim. The CONFIGURATION entry
(`canonical_point_mtp_tuning.py:410`) gives no mechanism, so it needs no change.

## S2: the red-cell reading. Should-fix (partly fixed).

`canonical_point_mtp_tuning.py:23-31` now declares the finite-sample-red criterion: the SE-ratio
99% interval contains 1, coverage is consistent with 0.95, and the diagnosis finds no defect.
That part is right. The rest is not:

- **The owner is not an owner id.** The paragraph says "The owner is row X75". The guide's route
  (`docs/development/method-benchmarking.md:587`) and the ledger
  (`tests/studies/evidence/red_cells.py:71-78`, `docs/technical-reference/method-evidence/red-cells.md`)
  expect an id in the roadmap's "Red-cell owners" table. Examples are `X13-finite-sample` and
  `mtp-tuning-calibration`, which sibling `canonical_mtp_tuning.py:26-27` names before its run.
  X75 is the work row that this study's publication closes, so a red cell published under it
  would sit on a closed ask.
- **Two routes are run together.** The sentence "its thread diagnoses ... fixes code, never the
  band, under a fresh declaration" describes the defect route. It is attached to the owner of
  the finite-sample route.
- **The finite-sample route is weaker than the guide's.** "Stated as a limit of its support row"
  replaces "published red under `reporting` with an owner row". The policy is declared
  `reporting` one sentence later, so this is only a wording gap.

Smallest fix, text only:
- Name an owner id such as `point-mtp-tuning-calibration`.
- Say that a finite-sample red is published red under `reporting` with that owner row, declared
  before any repeat.
- Keep the diagnose-and-fix sentence for the defect route.

The id needs a row in the "Red-cell owners" table only if a cell actually reads red.

## Nits

- **N1 (from review 1): no finding.** `test_the_atom_cap_sits_far_from_the_atom_image` asserts a
  gap above 8 tuner SEs at N = 2,000, and it passes (measured 27).
- **N-a.** The CELL_N comment says the paired probe read "SE ratio 0.9995 to 0.9998". Elsewhere
  in the study, "SE ratio" means reported SE over empirical SD. Here the number is the stratum
  row's SE over the unstratified fit's SE, so say that. The comment also cites "design review
  S1", which lives outside the repository. Name the measurement instead.
- **N-b.** The summarize test runs budget 2. At that size a coverage control cannot pass: the 99%
  Clopper-Pearson upper bound for 0 of 2 is 0.929, above 0.92. So the test can check only that
  the summary does not crash, not the verdicts. Budget 3 (0.83) would let it also assert `passed`
  for the three truth controls, at about 5 s more.
- **N-c (at registration).** The differential job will need `clause-bindings.csv` rows for S2's
  clauses, including the two new coverage clauses. A `bias` or `pair_collapse` perturbation
  should bind them. This is not a queue item.

## Scratch files cited

All are under `/tmp/claude-0/-home-user/3edfca6e-3a55-538c-b164-d8ff4bc69bd8/scratchpad/s2-design-review-2/`:
- `probe_rule.py`: verdicts, clause application and the differential, on budget-3 rows;
- `probe_account.py`: failure accounting with lost replicates;
- `rows3.parquet` and `rows3.parquet.summary.csv`: the budget-3 rows and their summary.
