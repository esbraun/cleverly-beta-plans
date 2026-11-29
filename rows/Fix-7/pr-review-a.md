# Fix-7 part A, PR #895 review (registration)

Verdict: **merge.** There are no blockers and no majors. The two minors are a one-line page edit
and a correction to the PR body. They are cheap, so fix them before merging, but they do not need
another review.

Counts: blockers 0, majors 0, minors 2, nits 2.

Scope: I read the registration as `git diff 218292b origin/claude/fix7-a` (commits `3cbde6c` and
`c9912d3`) and the run as `git diff d54dd2e 218292b`. I also read the PR body with the REST API. I
did not edit the branch. I ran the probes and the generators on a `git archive` copy of
`origin/claude/fix7-a` in the scratchpad.

## Verified, no finding

### The four departures from the brief

All four are correct.

- **`REGENERATED` names `d54dd2e`.** `band_rerun.regenerated_findings`
  (`tests/studies/evidence/band_rerun.py:1347`) compares the entry with the manifest's
  `generated_with.subject.cleverly_commit`. That field is
  `d54dd2e193d4fcffede2be326b8ef5b64fc3fb07`, with `cleverly_worktree_clean: true`, and the
  manifest has no composite and no `generation_mode`. Naming the results commit `218292b` would
  fail. The three earlier entries also name their run commit. The reason string names `218292b`.
- **The `support_dispositions` row is removed.** `_TABLE` holds "one line per positive red row"
  (`support_dispositions.py:197`). The power cell is no longer red, so its `G08.in_sample` /
  `experimental` line had to go. `_support_rows.py` has no wald note for `G08` that depends on it.
  `test_support_dispositions` and `test_support_rows` pass.
- **The study joins `asymmetric_audit.CURRENT`.** The new `replicates.parquet` shows asymmetric
  intervals on every `cleverly` row: the largest asymmetry is 3.7e-4 to 5.8e-3 for each estimand,
  where the old rows were symmetric to 6e-17. The `lmtp` rows are still symmetric. The reason
  follows the Fix-9 precedent, and the screen row becomes `current`. `test_asymmetric_audit`
  passes.
- **Failure-bound rows on the page, and "small-sample scale" in the grid.**
  - The manifest's `configuration` holds `failure_bound` = 0.01 for both implementations and
    `property_failure_bound` = 0.01. The old composite manifest did not carry them in this form.
  - The document generator reports 0 values to update, so the four rows are what the generator
    writes.
  - The page's intervals row and the grid's interval cell match what the artifacts show: logit
    intervals for the three means and MOVER for the two contrasts. The link
    `../inference.md#small-sample-scale` resolves.

### The power cell

- At n = 10,000, R = 800 and 0 failures, the cell rejects at 0.91125, which is 729 of 800.
- I recomputed the Clopper-Pearson 99% interval as 0.88221 to 0.93526. It clears
  `MINIMUM_POWER` = 0.80 (`property_verdicts.py:448`).
- I recomputed the exact power with `design_power(-0.048828125, EFFICIENCY_SD["mix"], 10_000)`:
  it is 0.90039, and the interval contains it. The pass probability at R = 800 is 1 - 1.3e-8.
- The mutation at `NULL_N` = 4,000 gives a power of 0.5365 and a pass probability of 1.9e-72.
- The other measures on the cell:
  - bias -0.000241, with a 99% interval of -0.00158 to 0.00110, inside the margin of 0.00368;
  - coverage 0.955;
  - SE ratio 1.0229.
- This is the reading the plan's section 5 declared, so the owner closes as routed.

### The interval change moved no verdict but the power cell's

- **`properties.csv`.** I compared every boolean column (`passed`, `property_passed`,
  `bias_equivalent` and `bias_discriminated`). Only `power/mix__alternative` changes, from False
  to True. The properties total goes from 29/30 to 30/30.
- **The other tables.** `performance-tests.csv`, `summary.csv` and `equivalence.csv` change only
  in their coverage columns, and every `passed` and conclusion is unchanged.
- **`replicates.parquet`.**
  - Estimates and SEs are within 7.8e-16.
  - 12 of the 10,000 `cleverly` covered indicators flip, and every flip is upward.
  - The lowest primary coverage goes from 0.9355 to 0.9375.
  - The `lmtp` rows are unchanged.
- **`property-replicates.parquet`.**
  - The coverage and rejection flips fall in fit sets whose estimates are bit-identical.
  - The cross-fitted tree coverage goes from 0.94035 to 0.948275 through 317 upward flips, none
    downward.
  - The type-I rejection rate goes from 0.0425 to 0.04125.
  - `root_n_and_efficiency/mix__n_500` reads 0.9525. It matches `mix__n_2000` by coincidence:
    both are 762 of 800.
  - Two fit sets did not replay exactly. See minor 1.

### The other checks

- **`F1-power-design` is gone from every live table:**
  - `red_cells.CLAIMS`;
  - `LIMIT_OWNERS`;
  - the `_TABLE` row;
  - the roadmap's owner prose and owner table row;
  - the generated `red-cells.md`, which reads 288 red rows in 47 studies and lists the study
    under "reporting without red" with 45 verdicts and 0 red;
  - the page's limits table.

  The name still appears only as history:
  - the fix 4 line of the roadmap, without backticks;
  - the study and properties docstrings;
  - the docstring of the design test.

  `test_red_cell_ledger` and `test_roadmap_layout` pass.
- **The clause bindings.** I probed `property_differential.judge("stochastic-categorical-ltmle", kind)`:
  - `none`: `('power', 'rejection floor')` is not decisive, so the old binding would now fail
    `test_each_binding_witness_decides_its_clause`;
  - `rejection/0.01`: decisive, with 0 wrong verdicts;
  - `se_high`: decisive, with 0 wrong verdicts.

  36 of the 59 power bindings use `rejection/0.01`. The 39 targeted cases for this subject pass:
  the binding witnesses, the stated reasons, and agreement under `none` and under the rejection
  perturbations.
- **The generated pages match their generators.** `python -m tests.studies.evidence.document --slug stochastic-categorical-ltmle`
  on the archive copy updated 0 values in the page, 0 blocks in `red-cells.md` and 0 navigation
  blocks, and left the tree clean. `test_method_evidence -k stochastic_categorical` gives 68
  passed and 3 skipped.
- **The hand-written text.** I searched the page, the grid, `evidence.md`, `longitudinal-tmle.md`
  and the roadmap for `29/30`, `0.9355`, `0.9404`, `0.4041`, `0.5365`, `0.5575`, `underpowered`,
  `7,460`, `eight` limits, `289` and `48 studies`. None is stale. The grid says 30/30, a lowest
  coverage of 0.9375, a power cell at n = 10,000 with exact power 0.9004, and seven declared
  limits; the page has seven limit rows. `evidence.md:524` says 30/30 and 0.9004 / 0.9113. The
  old values 0.5365 and 0.5575 appear only as history in the page's prose (minor 2).
- **docs_impact.** `python -m tests.docs_impact --base 305c37c --body-file <PR body>` gives PASS.
  The four pages it lists as worth a look need no change:
  - `index.md` and `scope-and-refusals.md` call the study "reporting" or "registered" and quote
    no count;
  - `capabilities.md` does not name it;
  - `evidence.md` is updated.
- **Provenance.** The stale module hashes of `stochastic_categorical_ltmle_properties.py` in the
  `longitudinal-sdr` and `band-t-reference` manifests are Python module hashes, which no test
  gates. `provenance-revisions.md` gates only reference sources, so the file needs no row.
- **Targeted tests run.** All pass:
  - `test_stochastic_categorical_ltmle_design`, `test_red_cell_ledger`,
    `test_support_dispositions` and `test_band_rerun`: 308 passed, 3 skipped;
  - `test_asymmetric_audit`, `test_roadmap_layout` and `test_support_rows`: 663 passed;
  - the method-evidence and property-differential selections above.

## Findings

### Minor 1: the PR body says every unchanged fit set replays, and two do not

The PR body, under "What else moved", says: "Every estimate and SE of the unchanged fit sets
replays the old rows to within 8e-16. Only the intervals moved." That holds for
`replicates.parquet`, but two property fit sets in `property-replicates.parquet` did not replay:

- **`crossfit_overfitting/in_sample_control`.** 50 of the 40,000 replicates have moved estimates,
  by up to 0.0059, and moved SEs, by up to 1.3e-4. The first is replicate 1200, then 4172, 4636
  and so on. Its coverage change from 0.4041 to 0.4047 mixes these refits with interval flips
  (40 up, 16 down).
  - The likely cause: the baseline was written at `cleverly` 0.1.2 (`cef2aa6`/`6016304`) and this
    run at 0.2.9. A fully grown in-sample tree is the fit most sensitive to drift in the code and
    the stack, so this does not look like a defect.
  - No verdict moves. It is a control, the cell passes, and coverage sits about 0.4 below
    nominal.
  - The cross-fitted tree fit set is bit-identical.
- **`simultaneous_coverage/primary__pointwise_joint_control`.** All 2,000 "estimates" move, from
  a mean of 1.305 to 1.298. This cell's estimate is computed from the pointwise intervals, with
  `std_error` fixed at 1.959964, so it moves with the interval form. No verdict moves.

The registration record should not claim an exact replay that the artifacts contradict. The
plan's section 5 treats an unexplained change as a defect suspect.

**Fix:** replace the sentence with: "Every estimate and SE of the primary rows, and of every
unchanged property fit set but one, replays the old rows to within 8e-16. The in-sample tree
control refits differently in 50 of 40,000 replicates (estimate up to 0.006), which is drift
between `cleverly` 0.1.2 and 0.2.9 in a fully grown tree, and moves no verdict. The pointwise
joint control's statistic is read from the intervals, so it moves with them."

### Minor 2: the page's history prose gives the wrong study's exact power

In `docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md:119-121`,
"...a size copied from the categorical study, where the contrast is 0.125. There the exact power
was 0.5365..." The "There" follows "the categorical study", so the sentence says the categorical
study's power was 0.5365. In fact 0.5365 is this study's power at n = 4,000.

**Fix:** change "There the exact power was 0.5365" to "At that size this study's exact power was
0.5365".

### Nit 1: the re-declaration sentence on the page is out of order

Lines 124-125 of the same page read: "re-declared at n = 10,000 on a fresh seed stream from its
exact power, before its run". The phrase "from its exact power" seems to attach to the seed
stream.

**Fix:** "re-declared before its run at n = 10,000, the size its exact power calls for, on a
fresh seed stream".

### Nit 2: the PR body's footer is not the attribution the session gives

The PR body ends with "_Generated by [Claude Code](https://claude.ai/code)_". The attribution the
session gives is "🤖 Generated with [Claude Code](https://claude.com/claude-code)" followed by the
session link.

**Fix:** replace the footer when the body is edited for minor 1.
