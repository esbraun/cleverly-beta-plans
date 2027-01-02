# X413: review of the joined build
**The counts are right and may be built on. The row is not finished: steps 4 and 5 of the plan are not built, so a user still reads the old label.** 2027-01-02. Read `08388378` ([report](build-report-5.md)). Two faults are repaired here in `c3d7e472` (branch claude/project-thread-eyeqgy of cleverly-tmle). The builder reads that commit.

## What is open: the switch (1 blocker for the merge)

The summary of an ordinary fit at `08388378` still has the column `support`, prints `experimental`, and says "cleverly marks it experimental: no validation study supports the widened interval there". `to_frame` and `to_dict` still export `support`, `support_reason`, `support_evidence` and `support_limits` and no cautions. `OutcomeTailWarning` is still raised. Plan section 8 has five steps, and the join holds the first three, with the exported status as the only piece of the fourth. As it stands, a fit at 10 clusters exports `influence_curve` and no caution, so it must not merge in this state.

**Next build, on `c3d7e472`: steps 4 and 5 in one go.**
1. Plan 3.4 as written: the table without its last column, one line per caution with the estimates it concerns, the mark `†`, the short note on assumptions, the three texts (DR-TMLE, continuous outcome without bounds, adjusted p-values). `cautions` and `assumptions` in every export, repr, plot and assessment. `available_methods()` names a gap in theory only.
2. Plan 3.5: `support` leaves every output and docstring and keeps its readers. `OutcomeTailWarning` goes with its class, its call and its suppressions.
3. The points that [report 3](build-report-3.md) left for the switch: unavailable, added, flagged, dropped and restored cases, the chosen side report, mixed tables, and notes on their own columns. Each named call runs, and the refusal of `check_interval()` is asked before the call is suggested.
4. Texts that the join wrote with the old word: "their intervals are experimental" and "carry an experimental interval (X95)" for a dose window with few rows (`estimators/dose_response.py:2018`, `assessment.py:5419`), and "labelled `experimental`" in `docs/user-guide/`. Those are thin data, not a gap in theory.
5. The documentation of plan section 7: about 95 pages and notebooks name the label, outside release notes and evidence pages.
6. The text for `poor_overlap` waits for the counting study. Write it as planned. If a gate fails, the sentence of plan 2a, point 4 replaces it.
7. Checks: numbers stay equal in the replay, no output says "supported" or "experimental" outside the theory list of guide/cautions.md, every shown reading of the sweep appears in the summary and in the export, and the leak check of the plan.

## The five questions

**1. The slope of a score must be read on the reported scale: 1.00 and 1.08. The fault was in answer 2.** Its table said "turned back to the scale of the score", its script forgot that step, and the build followed the script. The witness is the unit of the score. Times 10, the reading was 1.71 and 1.84, and times 0.1 it was 0.02, for the same fit, so the caution came and went with the unit. The plain least-squares formula, without the library's loadings, gives 1.001 and 1.079 for every unit, and so does the repaired code ([slope.txt](evidence/build-review-3/slope.txt)). The slope now carries `limits_bind` at limits (0.3, 0.7). A test holds the reading under three units.

**2. No `heavy_tail` for a yes/no dose curve. Answer 3 holds, and answer 8 was wrong there.** Its witness came from a script that read no outcome type. The reading would be a false alarm: in 250 samples for each of 12 windows with a rare outcome (3 to 13 events), it fires on 55 to 100% of the intervals, and those cover 0.944 to 1.000 ([dose_rare.txt](evidence/build-review-3/dose_rare.txt)). `few_rows` by window stays. The sweep test now asserts that the tail count is silent there.

**3. Eight contrasts that equal X385's own merge: right.** They belong to X385's replay and release note.

**4. `poor_overlap` against the standard error before the addition for unseen outcomes: right.** The addition pays for variance that the sample hides, and the count asks about an effect in people nobody can see. Measured against the widened error the caution would go silent because another problem was found. When X426 joins, its `_pre_mar_std_error()` is the same quantity and is used. `limits_bind` keeps the error of the shown interval.

**5. The remaining checks on Google: right as listed**, but run them once, after the switch. The whole suite now would be repeated then. What is running may finish.

## Checked here

| what | result |
| --- | --- |
| the trial of 18 laws, same seeds as the [second reading](build-review-2b.md), 150 draws each | 8,100 readings: coverage and firing equal in every one ([screen.txt](evidence/build-review-3/screen.txt)) |
| exports over the 253 kinds | 699 shown intervals, all exported as `influence_curve`. Of the 189 with one of the eight inner statuses, every one carries a caution or a note that names what was not checked. The blip projections now have theirs ([carry.txt](evidence/build-review-3/carry.txt)) |
| panels with clusters, 360 fits, against `d78172a3` | 4,824 intervals equal, and the set of codes equal in every row. 45 rows gain a second `limits_bind` record |
| the five conflicts of the merge with X385 and X427 | read, no reading lost |
| tests | 123 of `test_cautions.py` and `test_level_bound.py` before the repair, 25 that touch it after, and the static tier (12,547) pass |

**Minor.** A contrast of two panel arms can carry `limits_bind` twice, once for the arms and once for "stored omission reach". The place is an inner name. In the switch, one line per code and estimate is enough, and the place must be a name the user knows.

**Not checked:** the whole suite, the assessment of every kind, the notebooks. X418's study runs on `c3d7e472`, because its panels read nothing that the switch changes.
