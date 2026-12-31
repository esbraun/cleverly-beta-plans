# X385, review of the study readers

By the independent reviewer, 2026-12-31. Read: library `7dfd8a84` against `91437cd3` (26 files under `tests/`) and the [report](../../readers-report.md). No study was run again. The replays are not read yet, so more studies can join.

**Verdict: the approach is right for the six studies. Two majors and one minor stay open, and both questions are answered.** A withheld interval stays in the count, has no limits, covers nothing and rejects nothing. It is not a failed fit.

## Findings

1. **Major. Most studies would still count a hidden interval as covered.** `reported_inference` in `tests/studies/evidence/schema.py` returns the diagnostic interval of every status "with no branch". The six studies stopped with an error because they read `.std_error` or `.ci`. A study that reads through the shared function raises nothing, and its next run would count intervals that no user sees. The repair belongs in that one place. For `constant_node_plugin` and `constant_arm_cell_plugin` the function returns the diagnostic spread and empty limits, and `reported_pvalue` returns an empty value, so the draw neither covers nor rejects. The two copies, `_learned_rule_law.interval` with `value_row` and `canonical_ltmle.regimen_interval` with its option, then go out. A study whose declared design reads one of these two statuses as a diagnostic on purpose keeps that reading through an explicit argument, and the report names it.
2. **Major. A comparison arm of `thin-node-supplement` can take the wrong spread.** For a draw with a constant level, `key_records` gives every arm the spread of the shipped rule. For an arm other than `rule` it must be the spread with that arm's added variance, as for a shown draw. Otherwise the width gate compares the rule with itself on those draws. Compute the arm's version first, then empty its limits.
3. **Minor.** The one-line docstrings that say "a withheld estimate counts as a lost fit" are changed in the thin-node study. Its pages and any declared text that still say so need the same change.

The two changed expectations are right. Draw 0 of the thin-node primary cell has a constant level and shows no interval, and draw 1 keeps the check of the shipped interval. In the OVB support test the constant level takes precedence over the message on few rows, and the test now reads the count itself.

## Question 1, a band without some of its members

This was ruled on before the replay ([rule and conditions](../build-questions/README.md)). It holds for every caller of `joint_coverage_rows`, so the change goes into that function once, without an option for one study.

- The band row is a miss when the missing members are exactly those with `constant_node_plugin`. The critical value is that of the whole family, from the retained curves. Any other difference still raises.
- **The pointwise control does not take the miss.** It keeps reading the retained plug-in intervals, because it passes when it covers too little, so a miss would help it. The plan in the report counts the miss in both rows. That part is refused.
- A band that was not built, because fewer than two members are left, is a miss under the same check.
- The band skipped over a constant arm cell keeps its present rule.
- Test all four, and test that a band with another missing member still raises.

The committed verdicts are read by the replay, with these draws as misses and left out. A gate that holds in one reading only stops there.

## Question 2, the control with the interpolating learner

It stays, and nothing replaces it. It is a check of the instrument: the gate must turn red when the spread of the curve is far too small. It reads the spread, which a withheld draw keeps, and the SE ratio (at most .3992) does not use coverage. So the 7,200 committed draws still show what they are for, and the gate needs no shown interval. It never was evidence about intervals that a user sees.

Its page must say so in one sentence: the package now shows no interval for this control in any of the fits looked at, and the control tests the gate, not the package. `report_interpolation` with its shown-only reading goes out, because it answers a question that the control does not ask.

`document.py` stays as it is. No committed file has the new counts, so a printed column would be empty everywhere. The next run of a study that has them can add it.

## Checks

The reported counts and the 16 mutations were read, not run again. They are run on the final commit, together with the full suite.

## Second part, reviewed on 2026-12-31

Library `a113c90f`, [report](../../readers-report.md#part-ii-final-reader-report-after-review). **0 blockers, 0 majors, 0 minors.** All points above are closed.

- One rule in `evidence/schema.py` serves every study. A constant level keeps its spread and has no limits and no p-value. Three studies ask for the retained diagnostic by an explicit argument, and none of them has a gate on it.
- The comparison arms of `thin-node-supplement` keep their own spread.
- A band that lacks exactly the constant-level members is a miss, and its pointwise control is unchanged. Another missing member still raises.
- The extra change to the sizing of the thin-node pilot is right. A constant level keeps its point and spread, so it must not spend the bound on failed fits.

On the merge with main (cleverly-tmle PR 1392 at `830b94d61c45`): 640 tests of the changed files and of provenance pass, the static tier passes (12,405), and Ruff is clean. The recount of the committed verdicts over all studies runs in the full CI of the pull request. The reported mutations were read and not run again.
