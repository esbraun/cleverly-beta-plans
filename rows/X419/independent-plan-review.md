# X419: independent review of plan rev 1

**Amend, then implement** · 0 blockers, 1 major, 4 minors. Plan read at plans `329b16f8`, code at cleverly-tmle `ab7b9df6` (still main).

Warning instead of withholding is right. The check is at the wrong place and covers a third of the failure it describes. One plainer form, finding 1, settles findings 1 to 3.

## Verified

| claim | verdict |
| --- | --- |
| Withhold nothing | Right. The estimate averages over the people observed in the group, so the group is not empty, and no variance term is missing. Section 1 of [cautions.md](../../guide/cautions.md) then asks for an interval |
| The identity in section 2 | Right. I derived it first. With a zero fit the odds are one constant set by the limit, and arm means already solve the targeting equation, so the result is the crude difference |
| The two paired fits, the three masks, the three limits | Rerun, same numbers |
| Zero in an average of models | Exact zero survives a super learner of two majority learners in both directions ([sl.py](evidence-review/sl.py)). No tolerance needed |
| No study to rerun | Right. In my five paired fits every estimate and limit was identical with and without the check. I did not repeat the scan of the 253 registrations |
| Exclusions (collaborative, doubly robust, Riesz) | Right at the lines cited |

## Findings

**1. Major. The rule misses the same failure in the other direction and in the ATE.** The plan warns only when the group's own chance is 0. By the plan's own identity, a comparison arm at 0 gives the same constant odds and the same crude difference. Majority-class learner, outcome model wrong, 300 data sets of 500 rows ([mirror.py](evidence-review/mirror.py), [output](evidence-review/mirror.txt)):

| treated share | estimate | bias | coverage | plan's warning |
| --- | --- | ---: | ---: | --- |
| 0.2 | ATT | +0.078 | 0.68 | always |
| 0.2 | ATC | +0.085 | 0.65 | never |
| 0.2 | ATE | +0.083 | 0.65 | never |
| 0.8 | ATT | +0.067 | 0.72 | never |
| 0.8 | ATC | +0.075 | 0.66 | always |
| 0.8 | ATE | +0.068 | 0.76 | never |

With a logistic treatment model, coverage is 0.97 to 0.98 in all six. Main gives the general warning in all six bad cases. So a user who asks for all three in one fit would read that one of them is unsafe, and take the others as safe. The reason in section 1 for leaving out the ATE, that it has no conditioning group, no longer holds once the warning is about a failed treatment model and not about an empty group.

*Smallest fix, tried* ([fix.py](evidence-review/fix.py), [output](evidence-review/fix.txt)). Make the warning about the **arm**:

- For each arm of `nuisance.propensity`, warn when its raw fitted chance is 0 on every used row of a cell. Keep the plan's cells: pooled rows, or one fold where folds are updated or evaluated alone, each split by stratum, with positive weight and in phase two.
- Run it once per fit, beside the call of `_warn_on_positivity` at `estimators/tmle.py:5471`, over every repeat. Skip known and unfitted mechanisms and the incremental axis, as that method does. No map from estimand to group is needed.
- Suggested text: "The fitted probability of arm {label} is zero on all {n} positive-weight rows{place}. The weights for that arm then come from the truncation bound alone and do not adjust for confounding, so an estimate that reads this arm rests on its outcome model. It can be biased and its interval can miss. Check the treatment model and refit."

It warns for ATT, ATC and ATE alike and stays silent for the logistic model. It also names a stratum of 20 in 600 rows, where main says nothing because 3.3% is under its 5% line. Make that stratum a test: it is the clearest gain over main. Replace the test that a mean or ATE gets no new record by tests of all three targets in both directions.

**2. Minor. The place in section 2 repeats the warning in sweeps.** `_retarget_detailed` also runs for each limit and repeat of a sweep. With the check there, `truncation_curve()` on a fit of three repeats raises 21 more warnings, none with its repeat number, because that route passes no `repeat` ([sweep.py](evidence-review/sweep.py), [output](evidence-review/sweep.txt)). Raw chances do not depend on the limits, so the fit's record already says it. Finding 1's place cures this. Then drop the requirement that a retarget warns again, and test that a sweep adds none.

**3. Minor. `self._updates_by_fold()` fails.** It is a property (`estimators/tmle.py:9035`), so the call raises `TypeError`. Drop the brackets.

**4. Minor. The warning does not find a useless treatment model.** A learner that gives everyone the observed share of 0.2 produces the same bias and coverage as in the table, to three digits, with no warning on main or in the plan. The user owns that check ([cautions.md](../../guide/cautions.md), section 3). Say so in one sentence in section 1 and on the docs page, so that silence is not read as approval.

**5. Minor. Title and older tests.** The row's title and scope still say "withhold"; change the title with the amendment. Many tests read `PositivityWarning`. Run those whose fixtures have an arm at 0 on a whole cell, and change a count only where the new warning is the cause.

## The plan's questions

- Withhold: no, agreed.
- Near zero: no, agreed. Graded overlap belongs to X413, whose [mapping](../X413/mapping.md) keeps warnings as they are. This warning adds no caution.

## Early challenge

Section 2a answers its four questions. The route it leaves out is the sweep (finding 2), and the input that breaks the rule is the other arm at 0 (finding 1). The fix changes the rule, so I read the amendment once before the build.

# Second reading: rev 2

**Clear. Build it.** · 0 blockers, 0 majors, 1 minor. Rev 2 read at plans `aa0172da`, code at cleverly-tmle `f53face3`. `estimators/tmle.py` is unchanged since rev 2's base; `estimators/iptw.py` moved, so its line anchors have shifted.

All five findings are settled. I reran [rev2.py](probes/rev2.py): it warns in all six cases, stays silent for the logistic model, gives one warning for three repeats and none in the sweep, and every number is identical.

I tried the rule where that script does not ([axes.py](evidence-review/axes.py), [output](evidence-review/axes.txt)). Three arms: it names both empty ones. Missing outcomes, `AdaptiveIPTW` and updates in each fold: it warns. Natural course: silent, as nothing was fitted. `CTMLE`: silent, rightly, because its selected model gives up to 0.225. Estimates and intervals are the same with and without the check in each. Read in the code only, not run: a missing treatment, DR-TMLE, a continuous treatment (no arm columns, so nothing to scan), direct Riesz and the two-phase first pass. Its flag is needed, because the filter there hides the message but not the stored record.

6. **Minor, for the build.** With updates in each fold, an arm at 0 everywhere gives one sentence per fold and repeat: five in my run, 50 with ten folds and five repeats. When an arm is hit in every scanned cell of every repeat, write one sentence with no place, and count the used rows of the whole sample. Otherwise list the cells as planned. Test both. This changes only the text, so it needs no further reading of the plan.

The finished change still gets its independent review.
