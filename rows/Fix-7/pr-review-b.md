# Fix-7 part B, PR #890 review (registration)

Verdict: **fix first.** One major, a one-phrase edit to the hand-written grid. Everything else holds.

Counts: blockers 0, majors 1, minors 1, nits 2.

Scope: `git diff 6e83e77 bb6f18b` (registration), `git diff 65f5cf4 6e83e77` (run), and the
coordinator's follow-up commit `af57fef` (clause binding), read with `git show`. I did not edit the
branch. I ran the probes on `git archive` copies in the scratchpad.

## Verified, no finding

- **Declared readings hold** (`properties.csv` at `6e83e77`):
  - `static__untargeted`: bias -0.02368 to -0.01805 against a margin of 0.01638, so
    `bias_discriminated` is True and the cell passes.
  - `dynamic__untargeted`: 0.02485 to 0.02800 against 0.00916. Passes.
  - `static__targeted`: -0.00187 to 0.00421 inside 0.01768. Passes.
  - `dynamic__targeted`: -0.00093 to 0.00160 inside 0.00737. Passes.
  - The family displacement is 0.31157, at least 0.25. `property_passed` is True on all four cells.
  - `interval_calibration/static__correctly_specified` is still red on the same 2,400 draws: coverage
    0.9379 (0.9241 to 0.9499), SE ratio 0.9608 (0.9263 to 0.9985). It stays with
    `RM18-ordinary-weighted`.
- **Nothing else moved.**
  - `properties.csv`: only the four targeting rows moved, by more than 1e-9 relative, in
    `replicates`, `targeting_displacement` and the verdicts.
  - `equivalence.csv`, `performance-tests.csv` and `summary.csv` moved only by last digits (worst
    relative 5e-8 on a near-zero margin utilization).
  - `replicates.parquet` is within 6e-16.
  - `property-replicates.parquet`: all 42,400 earlier rows are within 4e-15. It adds 9,600 rows,
    which is 4 cells times 2,400 new replicates (1,200 to 3,599).
  - The static control's prefix bias is -0.019501, and its new draws read -0.021551.
  - The manifest changes only the subject environment and module hashes. The reference block is
    unchanged (`--skip-reference`) and `cleverly_worktree_clean` is true.
- **The owner narrowing is consistent:**
  - `red_cells.py` keeps the one calibration key.
  - `support_dispositions.py` drops the two targeted G03 rows.
  - `_support_rows.py` drops the same two G03 strings.
  - The roadmap owner row and fix 4's list both changed, and the numbers in the owner row match
    the artifact.
  - `test_red_cell_ledger`, `test_support_dispositions`, `test_support_rows`, `test_roadmap_layout`
    and `test_study_provenance` pass, along with the design and method-study tests and
    `test_band_rerun` and `test_regenerated_study_routes`: 1140 passed, 3 skipped.
- **Generated pages match their generators.** I ran `python -m tests.studies.evidence.document
  --slug weighted-ltmle` on a copy of `bb6f18b`. It updated 0 values on the study page, 0 ledger
  blocks and 0 navigation blocks.
- **docs_impact:** `--worktree --body-file <PR body>` prints PASS. The `technical-reference/index.md`
  waiver is true: the page quotes no G03 string and no owner count.
- **band_rerun:** no entry is needed. `weighted-ltmle` is not among the studies in
  `tests/canonical/band-rerun-plan.json`, so it needs no `REGENERATED` or `PLAIN_FORM` entry.
- **`run.py`:** setting `REGISTERED_FAMILY_REPLICATES = 1_200` is result-neutral, because
  `NECESSITY_REPLICATES` is still 1,200 and the 3,600 override is keyed through
  `TARGETING_REPLICATES`. No provenance-revisions row is needed, since diagnostic module hashes
  are not gated.
- **Ruff:** `ruff check` is clean on the changed Python files, and `ruff format --check` is clean
  on them and the changed pages.
- **`af57fef`** (`clause-bindings.csv`: `weighted-ltmle,targeting_necessity,bias discriminated` from
  `none` to `pair_collapse`):
  - The change is correct. `none` decided the clause only while the control was red.
  - `pair_collapse` is the binding that 45 of the 52 sibling `targeting_necessity` / `bias
    discriminated` rows use.
  - `tests/canonical/property_differential.py -k "weighted-ltmle and not crossfit"` passes: 93
    passed.
  - Mutation check: setting the binding back to `none` fails
    `test_each_binding_witness_decides_its_clause[weighted-ltmle/targeting_necessity/bias discriminated]`.
  - The one remaining `bias discriminated,none` row is `weighted-ltmle-crossfit,double_robustness`.
    That cell is red under `RM18-boundary`, and the plan declares it unchanged, so the binding is
    fine as long as it stays red. If part C ever turns it green, it needs the same change.

## Findings

### M1 (major): the grid's limitations cell still counts five red cells

- **Where:** `docs/technical-reference/method-evidence/validation-grid.md:144`, the limitations
  column of the ordinary weighted end-of-study longitudinal TMLE row.
- **What is wrong:** the hand edit changed the theory-properties count to 35/36, which is right
  (test-derived, `COUNTED`). The same row's limitations cell still reads "reporting evidence with
  five red or marginal property cells". The committed artifacts now hold one red cell. No
  generator owns this cell: only the three `COUNTED` columns and the headline are test-derived, so
  no test catches it. The PR's own Docs section claims the grid is updated.
- **Smallest fix:** change "five red or marginal property cells" to "one red property cell".

### m1 (minor): the PR body does not record the clause-binding fix or the test that caught it

- **What is wrong:** the targeted test list did not include `tests/canonical/property_differential.py`,
  which is the check CI failed on. The body also does not mention `af57fef`.
- **Smallest fix:** add `af57fef` to the PR's list of commits, with one line on why `none` stopped
  deciding the clause once the control passes. Add `tests/canonical/property_differential.py -k
  weighted-ltmle` (93 passed) to "Tests run".

### n1 (nit): `tests.prose` is unchecked in the PR body

- **What I found:** I ran `tests.prose` on the study page and on the roadmap. Its only output was
  advisory: one 33-word sentence at study page line 114. Nothing in it is gated.
- **Smallest fix:** tick the box, or split that sentence.

### n2 (nit): the PR attribution footer is not the required one

- **What is wrong:** the body ends `_Generated by [Claude Code](https://claude.ai/code)_`. The
  required footer is "🤖 Generated with [Claude Code](https://claude.com/claude-code)" followed by
  the session link.
- **Smallest fix:** replace the footer.

## Not reproduced

`tests/unit/test_method_evidence.py -k "weighted_ltmle or ... grid or red ..."` timed out at
1,500 s with `-n 2`, so I did not confirm the PR's figure of 1,848 passed. The grid-count test
logic (`COUNTED`) reads `property_cells_passed`, and the study page's measured value of 35 matches
the artifact.
