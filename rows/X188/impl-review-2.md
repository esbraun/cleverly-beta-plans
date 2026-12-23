**Verdict: merge once the known notebook runs are done. Every fix is right; no new finding.**

Counts: blocker 0, major 0, minor 0, nit 0.
Reviewed: `git diff 499d9c32...f7d86efa` in cleverly-tmle, fixes only. No repository file was edited.

## Verified

1. **M1, no finding.** `discharge-to-readmission` cell 43, "half as common among offered patients and
   doubling the risk". Direction: with no true effect, prevalences of 0.25 (offered) and 0.50 (not
   offered) and a doubled risk give an observed ratio of 0.833, below 1 like the estimate. The old
   wording gave 1.20. Size: the largest bias is 0.75 = 1/B(2, 2), at prevalences 0.5 and 1. It moves
   0.714 to 0.952, still protective, and the interval end 0.784 to 1.045, past no effect. The end is
   reached once the not-offered prevalence is at least 0.76, so "could" is the right word. The
   E-values recompute to 2.15 and 1.87.
2. **m1, n1, n2, n3, no finding.**
   - `exact-event-times` cell 25: "such a pair of links" refers to the pair and trade-off stated above
     it. The censoring condition and the descriptive-limit caveat are kept.
   - `separable-effects` cell 26: "such a pair" is clear, and the numbers and the follow-up condition
     are kept. Its reader-measure and narration tests pass.
   - `quickstart.md`: "about 3.34" is right (limit 3.3414).
   - `sensitivity.md`: "about 2.0" is right (ratio 1.998).
3. **m2, m3, no finding.** The three moved tests keep every assertion; only the quickstart pattern
   gained "about". The tests left in `test_plotting_evalue.py` changed helper names only.
   - Mutations, on copies of the pages outside the checkout or by monkeypatch: trade-off text changed
     in the library, 2 failed; one stale number in the `assessment.md` row, the `sensitivity.md` row,
     its 3.4, its 2.0, its 3.17, and the quickstart 3.34, 1 failed each. Unmutated, 5 passed.
   - Tier: the subject is documents, which `tests/tiers.py` puts in `ONCE`. The entry is in order.
     `every` collects 34 tests and `once` 5, so the library checks stay on every interpreter.
4. **`exact-event-times`, no finding.** Against `ac229ecb`, 39 cells in both. Differences: the E-value
   reading in cell 24, the markdown of cell 25, cell metadata, and the notebook's execution stamp.
   The code hash is unchanged and no printed number moved.

Tests run, 2 workers: the two E-value modules and `test_test_tiers` (42 passed); the narration,
reader-measure and related tests selected for the three edited notebooks (26 passed, 5 skipped).
Ruff check and format are clean on the changed files. Not run: `nox -s docs`, mypy, slow notebook
cells, the fast or full suite.

## Findings

None.
