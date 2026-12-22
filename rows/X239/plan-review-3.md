Verdict: **amend then implement**

# X239 plan review 3

Plan rev 3, plans commit `305f63e6`. Changes read: `6521e670..305f63e6 -- rows/X239/`. Code read at main `4940e26b`
and in the merged tree of `x221ref` and `origin/audit/x217`.

Counts: blocker 0, major 0, minor 3, nit 1.

Both major findings of review 2 are resolved. The new findings are text fixes. They change no design, seed, size or
threshold, so they need no further plan review.

## Previous findings

| finding | resolved? | note |
| --- | --- | --- |
| 1 major, rules of the `untargeted` controls | yes | Both rules work with the registry's functions (output A). New finding 1 covers the contradictory pass wording, and new finding 3 how the targeted SD reaches the verdict |
| 2 major, the check on longitudinal rows | yes | All five `D10` rows and all four `T53` rows have `key.kind == "point"`. The test and the mutation are listed |
| 3 minor, guarded pair on correct nuisances only | yes | The rule matches the parent's: `Margins` defaults are a coverage floor of 0.90 and an SE band of (0.80, 1.20) |
| 4 minor, red reading against test 5 | yes | Section 4 test 5 and section 5 now agree |
| 5 minor, `test_derived_intervals[binary_stacked]` | partly | The adopted fix is right, but the combined record does not hold what it needs (new finding 2) |
| 6 nit, the callback files | yes | |

## New findings

### 1. Minor: section 5 uses "a control passes" in two opposite senses

The registry marks a control `passed=True` when it detects the fault. The design test uses that sense: "A constant plug-in
with a bias of 0.1 targeted SD does not pass as a control". The red-cell reading uses the opposite one: "A control that
passes means the instrument failed, and nothing is declared until that is diagnosed". Read with the registry's column,
that rule blocks every declaration after a good run, and lets one through when the controls miss the fault.

The `untargeted` bullet has a related error: "These are the cells that fail if targeting is removed". The controls hold
the plug-in already, so removing the fluctuation does not change their verdict. The *positive* cells on `tables` and
`drift` are the ones that then fail.

**Fix.** Red-cell reading: "A control row with `passed=False` means that the instrument missed a known fault. Nothing is
declared until that is diagnosed." Control bullet: "They show what the positive cells would read if targeting were
removed."

### 2. Minor: a derived record that is already experimental names no row, so the target reason cannot be found from it

Section 3.4 adds the target reason to an experimental derived record. `combine_support` returns that record with
`row=None`, both when the row licenses no `derived` and when sparse inputs have different reasons (output B). So
`_row_of(record)` is `None`, and the shared matching finds no targets. The reason is silently left out. The label stays
experimental, so no over-claim follows.

A second effect is on `contrast()`. Its inputs' reasons already hold the target sentence, so adding it again gives two
copies. `test_derived_intervals[binary_stacked]` requires exactly one, and review 2's remediation table says that the
assertion holds as it stands.

**Fix.** In section 3.4, say that the point path reads the declaring row from the input records, before they are
combined, and adds the sentence only when the combined reason does not hold it already.

### 3. Minor: the plan does not say how the targeted SD reaches `bias_role_verdicts`

`bias_role_verdicts` takes no scale. It reads the `bias_equivalent` and `bias_discriminated` columns that
`summarize_cells` wrote from each cell's own SD. The accounting's `bias_role_rule` reads `bias_margin`. Calling
`standardized_bias_verdict(scale=...)` alone changes none of them, and the control then passes at any bias (output A,
row 2). The planned design-test case catches this only if it runs through the study's own `summarize_properties`.

**Fix.** Say that `summarize_properties` overwrites `bias_margin`, `standardized_bias`, `bias_equivalent` and
`bias_discriminated` of each `drift` control row from `standardized_bias_verdict(scale=<SD of its targeted cell>)`, before
it calls `bias_role_verdicts`. `option_patience_properties.paired_verdicts` is the precedent for `bias_margin`. Run the
0.1 SD design-test case through `summarize_properties`.

### 4. Nit: the guarded wrong-nuisance cells state no n, and the pass probability does not name them

The pilot and the budget use n = 3,000, but the parent's family runs at n = 2,000, and the text says "as the parent study
has". The design test's joint probability covers "the primaries and controls" only.

**Fix.** Write "n = 3,000, R = 1,600 per configuration", and include these nine cells in the joint pass probability.

## Checks with no finding

- **`untargeted_control`.** With side `above`, an SE-ratio interval of [5.0, 5.3] passes and [1.00, 1.05] does not. The
  accounting rule gains the matching clause by itself. `calibration_verdicts` accepts both positive suffixes.
- **`target_bias` positives.** They read `bias_equivalent` at 0.25 of their own SD, as the plan says. The largest pilot bias
  is 0.077 SD (`or[mid vs high]` on `drift`), and the half-width at R = 6,000 is 0.033 SD.
- **`ey[mid]` control.** 0.25 x 0.0256 = 0.0064, against a bias of 0.040.
- **Guarded pair.** `robustness_verdicts` accepts `corrected_mar_inference`, and its band is (0.1, 10). The both-wrong bias is
  2.27 to 2.59 SD, so the control needs no floor of its own. The one-wrong bias is at most 0.026 SD and the SE ratio 1.048 to
  1.106, as quoted. `corrected_mar_rules` accepts `both_wrong_floor=None`, so the accounting rule exists.
- **Budget.** 2.34 hours from review 2, plus 3 x 1,600 x 1.55 s = 2.07 hours, is 4.4. The plan says about 4.5 in both places.
- **Whole-plan read.** The cell counts (17 x 3 + 3 = 54), arms, targets and order of work agree. Apart from findings 1 and
  2, the edits left no contradiction.

## Commands and outputs

Library `.venv/bin/python`, `OMP_NUM_THREADS=1`. Scripts were in scratch, now deleted. No pilot was rerun.

**A.** `bias_role_verdicts` and `calibration_verdicts` on hand-built rows, R = 6,000, targeted SD 0.0256.
```
cell                     role      passed  margin
targeted estimate        positive  True    0.0064
plug-in 0.1 SD, own SD   control   True    0.0000   <- passes at any bias
plug-in -0.04, targeted  control   True    0.0064
plug-in 0.1 SD, targeted control   False   0.0064
untargeted_control [5.0, 5.3]  True     untargeted_control [1.00, 1.05]  False
```

**B.** Merged tree, `combine_support(..., kind="derived")` on hand-built records.
```
T53.stacked.binary, two experimental   experimental | row None | SENT. Row ... licenses no derived estimate ...
T53.stacked.binary, two supported      experimental | row None | qualify_target returns it unchanged
D10.tmle_three_arm, two sparse levels  experimental | row None | Sparse arm low. Sparse arm mid.
D10.tmle_three_arm, one sparse level   experimental | row None | Sparse.
```

## Remediation (plan rev 4)

All four findings are adopted, in sections 3.4 (finding 2) and 5 (findings 1, 3 and 4). They change text only, so the
review loop ends here.
