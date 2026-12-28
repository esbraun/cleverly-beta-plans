# X316 independent review of the G14 scope amendment

Reviewed: `rows/X316/g14-amendment.md` at plans commit `be0b44fe`, against library `42b6aabc` and
the census at plans commit `dd68127d`. The two earlier G14 reviews were opened only after the
findings were formed.

**Verdict: yes, clear the hold for the implementation of exactly this change, on two conditions.**

1. The amendment is corrected for findings 1 and 2, with the text given there, before any library code.
2. The clearance covers only the G14 rule, its tables, tests and wording. Registration, study launches,
   other adaptive work, G51 and the merge stay held. The finished change still needs its own
   independent review, as the amendment says.

The two corrections add no new scope. If either is resolved in another way than written here, the rule
has changed and this review must be repeated.

**Counts: 0 blockers, 2 majors, 4 minors.**

## Major findings

### 1. The user wording implies that some narrower widths were tested. None was.

- **Where:** `g14-amendment.md` lines 158 to 160: "The study used 31 columns and did not test every
  smaller width or both minima together."
- **Numbers:** all 6,400 visit-3 reads of arms 0 and 2 (1,600 fits, two arms, two units) have exactly
  31 columns. Widths 24 to 30 have no fit at all. Line 132 says this correctly, but users do not see it.
- **Second gap in the same text:** "They came from different fits" does not say that both minimums came
  from arm 2. Arm 0 never fell below 443 rows or 63 events (252 event units). The wording lets arm 0
  go down to 348 rows and 41 events, which the study never saw. Line 135 says this, and the user text does not.
- **Why it matters:** the approved exception reaches future fits with 24 to 31 columns, and this sentence is the only
  place where a user learns that the lower part of that range rests on an argument and not on a fit.
- **Smallest fix:** replace the two sentences with: "Every fit in the study had 31 columns at visit 3. No
  smaller width was tested, and no fit was at both limits at once. Both limits come from arm 2. Arm 0
  never had fewer than 443 plan rows or 63 events. The opposite direction is the same number with its
  sign changed, and was not studied separately."

### 2. The mate check has two readings that give one fit two labels

- **Where:** lines 34 to 36 (check both units on each terminal arm, and never let a missing mate count as a pass), line 177
  (validate both units before filtering), lines 181 to 184 (keep the past-limit reads, and recompute the answer
  in later views), and line 272 (a missing mate must be refused).
- **Input:** a real fit of the study's own law with 7,000 people, seed 5. The kept past-limit reads of
  arm 2 minus arm 0 at visit 3 are arm 2 with 1,389 rows, arm 2 with 784 event units, and arm 0 with 1,292 event
  units. Arm 0 has more than 1,550 rows, so its row read is inside the ordinary limit and is not in the stored layer.
- **Result:** the printed predicate answers all three reads, so the label is supported. An implementer who
  applies "missing mate" when a stored copy or replay is recomputed sees arm 0 without a row read and
  refuses. The fit and its replay then disagree. The error is toward experimental, never toward false support.
- **Smallest fix:** add to step 1: "Do the mate check once, when the reads are built and before filtering. A mate
  inside the ordinary limit counts as present and passing. Store the outcome of the check on the estimate
  scope. Later steps read that outcome and never infer a missing mate from the past-limit list." Add this
  7,000-person shape (one arm's rows inside, its events past) as a test on the fit, a stored copy and a replay.

## Minor findings

### 3. One acceptance count is wrong

- **Where:** line 249, "All 27,200 earlier checks stay identical."
- **Numbers:** each phase has 43,200 checks: 1,600 for the target, 12,800 for its visit-3 neighbours, and 14,400 at
  each of visits 1 and 2. The earlier checks are therefore **28,800**. All 28,800 are identical between base and
  head, so the claim holds with the right number. The same error is in the earlier width review.
- **Smallest fix:** write 28,800.

### 4. "1,592 of 1,600 fits qualified" reads as evidence, but the minimums were built to give it

- **Where:** lines 113 and 160.
- **Numbers:** the rule sets eight fits aside, which is the most that a 99.5% share allows, and takes the
  minimums of the rest. Any fit that is not set aside then qualifies, so the count can never be below 1,592.
- **Smallest fix:** in the user text write "The limits were set so that all but eight of the 1,600 fits
  qualify", and say the same once in the evidence section.

### 5. The user text leaves out the limits of the earlier visits and the meaning of the arm numbers

- **Where:** lines 153 to 160.
- **Numbers:** a visit-2 regression past the ordinary limit still needs at most 15 columns, 448 rows and 432.61 event
  units (108.2 events), and visit 1 has no exception. A fit with 24 baseline columns needs 1,200 rows per arm at
  visits 1 and 2. "Up to 31 columns" alone suggests more than the rule gives. Arms 2 and 0 are also positions in the
  sorted treatment levels: a fit with arms named "two" and "zero" matches.
- **Smallest fix:** add "The regressions at visits 1 and 2 keep their tighter limits" and "arms 2 and 0 are the
  third and the first treatment level in the data's order".

### 6. Withdrawal is defined up to adoption, not after it

- **Where:** lines 285 to 291, and the offline fixture at line 208.
- **What would be seen:** a changed pair, table or membership fails the planned tests, and the measured-target
  inventory ties the target to its study cell. The declared study widths are pinned by
  `tests/unit/test_curve_levels_columns.py`.
- **What would not:** the fixture stores the reads. A later change in how the library counts columns or units on a
  live fit would leave the fixture green. The old count of 23 went wrong in that way.
- **Smallest fix:** add one live refit of two recorded IDs, with no new draws: ID 0 must read 31 columns and be
  supported, and ID 124 must be experimental with 156 event units. One such fit takes about a second. Add the sentence:
  "After release, a failure of this test or of the study's positive cell removes the two scoped pairs in the
  same change."

## The recount

Computed from the 1,600 raw head captures, without the recorded report:

| Rule | Supported | Not supported |
| --- | ---: | --- |
| Frozen limits (23 columns at visit 3) | 0 | all 1,600 |
| Proposed limits (31 columns at visit 3) | 1,592 | 84, 97, 124, 305, 986, 1364, 1417, 1585 |

The open reads of the eight match the amendment's table exactly. Four fail at visit 3 (124, 305, 986 and
1364) and five at visit 2 (84, 97, 986, 1417 and 1585).

**The minimums.** They are observed values chosen by a trimming rule fixed before the census, not a boundary
tuned to the result. My own version of the rule sets aside the same eight fits and gives 432.61, 164, 448 and 348.
Below them, the study did run 341 and 344 rows and 156 event units (twice). Setting aside seven or nine fits
leaves the two visit-3 minimums unchanged. The rows are the counted followers. The event units are four times the smaller
of events and non-events. Both agree with the separately stored node records.

## Checked and found sound

- **Inside the decision.** The rule covers arm 2 against arm 0 in both directions, visit 3, Wald, at most 31 columns.
  No finding.
- **Reverse direction.** On a real refit with arm 2 as the reference, the estimate is the exact negative, the standard
  error and p-value are equal, the influence curve sums to zero in every row, and the interval is mirrored.
- **Leaks.** No fit outside the measured kind came out supported before the width step, so the exception cannot reach it.
  Tried on real fits: arm 1 against either arm, visits 1 and 2, a four-visit panel, weights, clusters, a changed probability
  bound and a simultaneous band. A two-fold fit belongs to another support row. Renamed arms, and a fixed rule that sends
  everyone to arm 2, do match, correctly.
- **Neighbours.** From base to head, 12,800 neighbour reasons and 12,798 open lists change per phase, and no label does.
  The two exceptions are on ID 1112, as stated.
- **Stated text differences.** Base-to-amended reasons differ only on 124, 305, 986 and 1364. The tied fits are 389 and 713.
- **Tests and mutations.** I transcribed the rule and removed each of its 28 checks in turn. The listed witnesses catch 27.
  The one survivor is the floor of one event per column, which the amendment already calls redundant below 164 units and
  tests separately.
- **Old answers.** At 23 columns or fewer the old visit-3 pairs give the same answer, so only widths 24 to 31 change.
- **Adverse record.** The frozen result of zero, the failed census, both older commits and the eight fits are all kept, and the
  baseline step may not overwrite them. No finding.
- **Archived study numbers.** Coverage .9475 with interval .9314 to .9608, rejection .675 and SE ratio .9936 match the study's table.
  The current covered count of 1,517 matches the captures.

## Could not be checked

- No code for the change exists, so the stored scope, replay, combination and saved copies were judged as a plan only.
- Coverage at widths 24 to 30, at both minimums together, or for arm 0 near its minimums. No fit exists, and the owner's
  decision accepts this.
- The label at another confidence level. A fit at the 99% level passes the checks before width today, while the study scored
  only 95% intervals. This is how every row of the library works, and the amendment does not change it.
- Whether the two paired library versions ran on the stated commits. This rests on the recorded hashes.

## Scripts

`recount.py` (the recount and minimums), `views.py` (the check counts), `tail_and_text.py` (the trimming rule and text
differences), `fits.py` (the real fits) and `mutants.py` (the removed checks).
