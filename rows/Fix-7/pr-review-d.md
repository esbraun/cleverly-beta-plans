# Review of PR #900 (Fix-7 part D registration), head c4c4f8c

**Verdict: approve after M1.** There is no blocker. Every number checked agrees with the committed
artifacts. The six readings are what `se_ratio_reading` returns. The owner is gone, and the merge
is correct. The one major finding is a small test gap: the "no defect suspect" condition that
closes the owner is asserted nowhere. The rest are wording fixes on the pages and PR body
corrections.

Scope: the registration commit 643ee5f and the merge c4c4f8c. The declaration up to 8090f1b had
already been reviewed.

## What was checked

1. **Numbers.** Every SE ratio, interval, coverage, coverage lower limit and bias margin in the PR
   body and on the four pages matches `tests/canonical/<study>/performance-tests.csv`:
   - band 1.0336 (0.9760 to 1.0986), 0.953, lower limit 0.9330, margin 0.0068;
   - sampled 1.0377 (0.9846 to 1.0993), 0.959, lower limit 0.9400, margin 0.0115;
   - longitudinal 0.9969 (0.9386 to 1.0632), 0.957, lower limit 0.9377, and 0.9974 (0.9415 to 1.0603), 0.951, lower limit 0.9307;
   - point 1.0358 (0.9782 to 1.0995), 0.968, lower limit 0.9508, and 0.9886 (0.9345 to 1.0498), 0.952, lower limit 0.9318.

   The validation-grid rows also match:
   - worst standardized bias and lowest coverage: 0.0364/0.9520, 0.0158/0.9530, 0.0285/0.9510, 0.0125/0.9590;
   - the property counts recomputed from `properties.csv`: point 12 size cells 5 to 14, 15 power cells 44 to 50; band 10 and 12, 50 and 49; longitudinal 20 size cells 6 to 14, 27 power cells 48 to 50; sampled 9/15/12/3, 44 to 58, 49 or 50, 793 to 881;
   - the limitation counts (10, 9, 10, 7).

   The manifests and the PR body agree on the run details:
   - every manifest records 1,000 replicates and 0.2.9;
   - point and band record run commit 8090f1b, longitudinal 133c787 and sampled 589f2df;
   - the wall times are 34,550.6 s (9.6 h), 1,092.5, 574.4 and 3,192.1 s.

   The red-cell total goes from 281 in 47 studies (main) to 275 in 43, as the body says. The I2-F
   interval recomputes to (0.95787, 1.08172). I also confirmed that replicates 0 to 199 of each new
   `replicates.parquet` equal the 8090f1b artifacts, to at most 7e-12, so the registered draws are
   inside the 1,000.
2. **Readings.** `readings()` returns calibrated, calibrated, under-resolved, calibrated,
   under-resolved and consistent for longitudinal end_of_study and survival, point binomial and
   gaussian, band point and sampled gaussian. Each page publishes its reading in prose, with the
   interval and coverage, and the under-resolved rows appear as Limitations rows, as the plan's
   table requires.
3. **The X82 owner.** `git grep "X82-short\|short-study-sanity"` finds only the closing note on
   roadmap line 50 and the historical docstring at `test_refuter_sanity_sizing.py:7`. The
   remaining `X82 SP` and `X82 SJ` hits are roadmap item references, not the owner. No live text
   still gives 200 replications for these four sanity phases.
4. **`asymmetric_audit.CURRENT`.** The new entries follow the band precedent (Fix-3 7d) and Fix-7
   part A's `stochastic-categorical-ltmle`, both regenerated in full under the shipped intervals.
   The two screen rows read `current` with that reason. The interval-audit screen rows stay
   `neutral`, which is correct. `test_asymmetric_audit` passes (42) and `test_interval_audit`
   passes (212).
5. **The `_method` change.** It is a real fix and a stronger check. `cells.csv` now records C1 as
   `CTMLE[greedy]`, and `method_axis` returns `CTMLE[greedy]`. The old `split("[")[0]` compared
   `CTMLE` with `CTMLE[greedy]` and would fail. The new check compares the whole axis, so it also
   catches a wrong strategy, which the prefix check could not. The registry test passes (30).
6. **No `band_rerun.REGENERATED` entries.** This is correct. `band_rerun.py:806` reports any
   `REGENERATED` slug that is not in the plan, and none of the four is in
   `band-rerun-plan.json` (0 hits) or `band-rerun-decision.json`. No clause binding of the four
   uses `none`.
7. **The merge.**
   - Roadmap line 50 takes main's row, which already dropped `RM18-ordinary-weighted` and
     `F1-power-design` and added the F1 closing note. It removes `X82-short-study-sanity` and
     appends the X82 closing note in the same unticked style.
   - In the validation grid, the diff against main touches only the four refutation rows. Main's
     "exposure ranking with step-down max-T adjustment" row (line 185) is main's version.
8. **Documentation rules.** All paragraphs have at most six sentences. The prose test passes (25),
   with roadmap layout 39, sanity sizing 19 and red-cell ledger 73. `test_method_evidence`
   restricted to these studies and the grid gives 1,986 passed. The wording findings are below.

## Findings

### Major

**M1. Nothing asserts that no truth row is a defect suspect, and `SUSPECTS` is never used.**
`tests/unit/test_refuter_sanity_sizing.py:74` defines
`SUSPECTS = frozenset({"anti-conservative", "disjoint", "conservative-beyond-band"})`, but no test
reads it. `test_every_truth_row_takes_one_reading` (`:193-196`) checks only the row count and that
the evidence row is present. The plan closes the owner only if no row is a suspect, and it says the
table is "applied in code, not by eye". With the code as it stands, a later regeneration that turned
the sampled row `disjoint` or a row `anti-conservative` would pass the fast suite. The pages and the
roadmap would still say "no defect suspect".

Fix: pin the published readings and assert that none is a suspect.

```python
PUBLISHED = {
    ("refuter-calibration-longitudinal", "end_of_study", "ate"): "calibrated",
    ("refuter-calibration-longitudinal", "survival", "ate"): "calibrated",
    ("refuter-calibration-point", "binomial", "ate"): "under-resolved",
    ("refuter-calibration-point", "gaussian", "ate"): "calibrated",
    ("refuter-calibration-band", "point", "ate"): "under-resolved",
    ("refuter-sampled", "gaussian", "ate"): "consistent",
}

def test_the_published_readings_hold() -> None:
    table = readings()
    assert table == PUBLISHED
    assert not set(table.values()) & SUSPECTS
```

### Minor

**m1. "Does not recur" misdescribes how the 200-draw readings relate to the 1,000.**
- `docs/technical-reference/method-evidence/refuter-calibration-longitudinal.md:133-134`: "The SE
  ratio of 0.9271 that the S1 row read at 200 replications does not recur."
- `refuter-sampled.md:245-246`: "The SE ratio of 1.197 ... does not recur."

The first 200 of the 1,000 replications are the registered draws, unchanged. Recomputed from the
new `replicates.parquet`, they still read 0.927 and 1.197, so nothing was independently repeated.
The 800 new draws dilute the reading. Per the documentation rules ("keep every statistical claim
accurate"), fix it as follows:
- Longitudinal: "Its first 200 replications, the registered draws, still read the SE ratio of
  0.9271; with the 800 new draws the row reads 0.9969."
- Sampled: the same sentence with 1.197 and 1.0377.

**m2. The two-look bound is not stated on any page.**
Plan Part D says that "the two-look bound of Part E (at most about 0.01 per row at the floor)
applies and is stated". Only the docstring of `tests/unit/test_refuter_sanity_sizing.py:39` states
it. On the pages:
- `refuter-calibration-point.md:123` and `refuter-calibration-band.md:90` say that the registered
  draws are read again, without the bound;
- the longitudinal and sampled pages say neither.

Fix: add one sentence to the truth-row paragraph of each of the four pages: "The first 200
replications are the registered draws, read again; at the coverage floor this second look raises
the row's chance of a false pass by at most about 0.01 (`tests/unit/test_refuter_sanity_sizing.py`)."
Then remove the partial versions at point:123 and band:90-91.

**m3. The PR body miscounts the longitudinal property rows that moved.**
The body says "the seven `*__negative_control_confounded` power rows moved". Diffing
`properties.csv` between 8090f1b and c4c4f8c shows 12 moved rows:
- six `*__negative_control_confounded` power rows: B1, B2, B3, I1, S1 and SN1, with bias down by up
  to 0.157;
- the six matching `*__negative_control` size rows, with mean z moved by up to 0.002.

No rejection count changed in any of them. Fix the body to say: "the six negative-control power
rows and six negative-control size rows moved (control z by up to 0.157); no rejection count
changed".

### Nit

**n1. Missing paragraph break.** `refuter-calibration-longitudinal.md:134-135`: the
`se_ratio_reading` sentence follows "recur." with no blank line. It renders as one six-sentence
paragraph, while the other three pages split it. Add a blank line before line 135.

**n2. Unrelated clauses joined.** `refuter-calibration-point.md:123`: "Neither is a defect suspect,
and the first 200 replications are the registered draws." Split the sentence, or fold the second
half into the m2 sentence.

**n3. Ambiguous "first".** `refuter-sampled.md:251`: "It reads this row against the I2-F interval
first." The "first" refers to the order of the plan's table and reads oddly here. Write instead:
"Because the row has independent evidence, it reads the row against the I2-F interval."

**n4. The commit message and the PR body disagree on the red-row count.** The 643ee5f message says
"Red rows fall from 289 to 283, in 44 studies". The body's "281 in 47 to 275 in 43" is right for
the merged head. If the branch merges with a merge commit, the stale numbers stay in history.
Either squash-merge with the body as the message or leave it, since the commit message describes
the pre-merge base.

**n5. Leftover entry for replaced rows.** `tests/studies/evidence/asymmetric_audit.py:277`:
`REPLAY_CAUSES["refuter-calibration-point"]` still diagnoses replay mismatches of the rows that
were just replaced, and `asymmetric-refit/refuter-calibration-{point,longitudinal}/` keep their
old captures. This is the same as the band precedent, which kept both, so it needs no change in
this PR. Note it for a later cleanup of `CURRENT` studies' refit records.

## Tests run (worktree, targeted, `-n 2`, one file at a time)

- `test_asymmetric_audit`: 42 passed
- `test_interval_audit`: 212 passed
- `test_red_cell_ledger`: 73 passed
- `test_refuter_sanity_sizing`: 19 passed
- `test_refuter_calibration_point_registry`: 30 passed
- `test_roadmap_layout`: 39 passed
- `test_documentation_prose`: 25 passed
- `test_method_evidence` filtered to the four studies and the grid: 1,986 passed, 228 skipped
