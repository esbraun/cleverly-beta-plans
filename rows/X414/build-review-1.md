# X414: review of build steps 1 and 2
**Step 2 is cleared. Step 1 (the evidence pages) needs one repair, because it copies sentences that are no longer true.** 2027-01-02. Read `2c1ede96` and `e98d92e1` of cleverly-tmle codex/x414 ([report](build-report.md)). The repair can go in with step 3, after X413 merges. Nothing waits for it.

## Step 2, historical floors: cleared

- The two new maps were compared here with the package tables they replace: 121 point entries and 628 panel entries, all equal ([floors.py](evidence/build-review-1/floors.py)). The assignment of a failure to its owner reads nothing else from the package, so the 1,073 records follow.
- 45 tests of the two committed records pass with their study files on disk.
- The eight panel entries below 40 that are written by hand are checked against the printed tables of both pages, so they are still tested after the package table goes.
- The note in `recorded-before.md` names what moved and why the old verdicts stand. Right.

## Step 1, evidence pages

Good: every restriction has a home, and the corrections of the plan are in. 62 of the 64 numbers that I looked up from the plan's replacement sentences stand in the committed tables. The other two (0.0618 and 0.0725) belong to a paired table that I did not open.

**Major 1. Sentences that the same page contradicts.** The registry's texts were older than the pages, and they were copied as they stood.
- `survival-node-bounds.md`, twice: "The study's survtmle comparator runs are pending, so the evidence is Python property evidence only." The page says above that the comparison ran and all 12 paired cells are equivalent.
- `eliminated-competing-events.md`: "No ... comparator (R lmtp ... is the matching implementation, and its runs are pending)." The page says that lmtp refitted all 2,800 samples and agrees to 1e-8.
These were found with the word "pending". Read each of the 419 paragraphs against its own page, and against `equivalence.csv` where it speaks of a comparator. A sentence about what was not studied is the likeliest to be stale.

**Major 2. Sentences that lost their subject.** They made sense beside their row.
- `long-horizon-categorical-longitudinal-tmle.md`: "The cell is the control of a necessity family" names no cell.
- `mtp-boundaries.md`: the same contrast, `ate_regimen[p5 vs natural]`, has two paragraphs with different numbers. Only the calibration cell hints that the second is SDR. Name the estimator in both.
- `cross-fitted-end-of-study-longitudinal-tmle.md`: "an SE ratio of 1.17 to 1.33 here". Say where. The same range stands on the long-horizon page.

**Minor 1. Broken by the automatic rewrite, 17 places** ([list](evidence/build-review-1/pages.txt), at its end). A semicolon became a full stop inside brackets, or a code name got a capital: "(outcome_by_arm=True. The pooled outcome regression has ...)", "Ate_regimen[p5 vs natural]", "Variance='policy_weighted'", "on i.i.d. Unweighted data", "-0.93. Stratified-drtmle-foldwise)". Code goes in backticks.

**Minor 2. Names that go with the registry.** `T49.drtmle` (`projection-methods.md`) is a row that step 7 deletes. "The label does not cover an adaptive learner" (`few-cluster-cross-fitted-longitudinal-tmle.md`) speaks of the label. "X11 (j2)", "X63", "X28", "F18" and "F30" say nothing to a reader of these pages. Give the reason.

**Your question on length: keep the content, cut the repetition.** 14,800 words on 119 pages are justified, because this is the only home of these limits after step 7. But 37 paragraphs nearly repeat another on the same page. Four on `projection-evidence.md` differ in one cell name, and four on `option-stopping-point.md` in one number. Merge those into one sentence or a small table, and drop what the page already says above under "What was tested" or "Limits". Where a page has a section "Limits", put the sentences there and not in a second section of the same kind.

**Your question on the sixth import:** the plan's count was taken on an older tree. Five found and named is enough. The census runs again before step 7, and the import test decides there.

## Next

Steps 3 to 7 after X413 merges. Step 8 needs no more waiting for X418: [the line is 20](../X418/result.md). The evidence page must say that coverage in the panels did not fall under 20 clusters, and that the line is a safeguard.
