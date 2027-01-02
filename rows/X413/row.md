---
priority: S1.2
title: [Replace the support label by named cautions](scope.md)
status: pull request 1431 in CI; statistical
owner: local builds (build)
next: merge cleverly-tmle PR 1431 on green, after PRs 1423, 1425 and 1430, then close
---

## Log

- 2026-12-31: X413 opened.
- 2026-12-31: claimed for the plan.
- 2026-12-31: plan rev 1 written.
- 2026-12-31: first round of the independent review: 5 blockers and 18 majors, all confirmed ([check](independent-plan-review-check.md)). Rev 2: the count sees groups of mixed risk; a difference carries the marks of its means; the bias of limits no longer cancels; the split of arms over folds is checked again; the cluster floors go only after paired evidence; a study that cannot pass on an always-on mark; the field `support` stays until X414 so that no reading changes; a replay and tests that name the reason.
- 2026-12-31: second round of the review: 1 blocker, 6 majors, all confirmed (order of the rows changed a mark; a large thin group was never marked; a table outside its tolerance; evidence for another mark; higher cluster floors not cleared; a wrong clustered mark could pass; silent samples near a tied edge). The finer count is dropped. Rev 3 takes the two plain counts of the owner's rule, keeps every longitudinal cluster floor (X418) and adds nothing to `experimental`.
- 2027-01-01: [part 2](build-report-2.md) is built: readings are collected on every route, and 265 replayed cases do not change. The study of the counts is written, its design waits for review, and no registered key was drawn.
- 2027-01-01: part 2 [reviewed](build-review-2.md): 1 blocker (`TMLE` reads the calibrated chances, so the overlap count is silent on the laws it is for), 6 majors, 3 minors. The four questions are answered there. The study's design is cleared with two changes, and runs after the repair.
- 2027-01-01: left by X396 and X384, now closed: their screen has 4,000 fits at four thin laws (i = 0 to 999) whose coverage without a caution was never read, because no frozen count existed. They cover .966 to .975 over all fits. The draws are in `git show 1f657493ecfa308da78c513fe89e5940a8a5b6b6:rows/X396/evidence/screen/draws.tar.gz`, and `tests/studies/policy_difference_interval.py` in cleverly-tmle fits them again. Declared gate: coverage of the silent fits at .90 or more, on at least 200 of them. Read it once the counts are final.
- 2027-01-01: All ten findings on the second part are repaired on codex/x413-repair at d78172a3 and wait for their second reading. A replay of 265 cases found no change, and the counts cost 1.28% (limit 2%).
- 2027-01-01: [second reading](build-review-2b.md) of the repair: all ten findings are repaired and the study is cleared at d78172a3. One new minor goes into part 3: the default `AdaptiveIPTW` counts its own targeting as the bias of a limit. Of part 2's findings, 1 blocker, 6 majors and 3 minors were confirmed, and it took one repair run.
- 2027-01-01: part 3 is [built](build-report-3.md) (codex/x413-part3, 4faa773c): 830 replayed fits show no changed number. It is being joined with the repair, and its six questions are with the reviewer.
- 2027-01-01: [part 3](build-report-3.md) is built at 4faa773c, with no changed number in 830 replayed fits. Its six questions are [answered](build-answers-3.md): one line of the mapping was wrong, and no interval changes.
- 2027-01-01: `caution_counts` runs on Google since about 21:50Z. G1 and G2 take 0.229 CPU-seconds per draw, three times the plan's guess. Timed on development draws, all laws need about 6 CPU-hours, and about 10 if each ran to its cap ([cost](evidence/study-cost/cost.txt)). The limit of 15 stays, decided before any result was read.
- 2027-01-01: the exported status is settled: every shown interval exports `influence_curve`, and what the eight old names said is in the cautions. A blip projection with few rows carries no caution yet. Both go into the join ([answers 7 and 8](build-answers-3.md)).
- 2027-01-01: Part 3 is joined with the repaired parts 1 and 2 at 37bf3f39 ([report](build-report-4.md)). Three tests failed once at 67% of a run and could not be named, so the whole suite runs again on the last commit.
- 2027-01-02: The joined build is at 08388378 with the head of cleverly-tmle PR 1392 and X427 ([report](build-report-5.md)). Eight of 653 replayed contrasts differ from its base, and all eight equal X385.
- 2027-01-02: [Review of the join](build-review-3.md): the counts are right. Two faults repaired in c3d7e472: the caution on a score's slope changed with the unit of the score, and a yes/no dose curve got a false tail count. A user still reads the old label, because steps 4 and 5 are not built.
- 2027-01-02: [Result of `caution_counts`](counts-result.md): `poor_overlap` passes for one visit, several visits and clusters. The open reading of X396 and X384 passes too. A crash of panel fits that mix an odds tilt and a policy is repaired in 38d874ad.
- 2027-01-02: The switch (steps 4 and 5) is built in four parts ([a](switch-a-report.md), [b](switch-b-report.md), [c](switch-c-report.md), [d](switch-d-report.md)) and [joined](join-repair-report.md) with X385 and main.
- 2027-01-02: the switch (b37aa71d) is [reviewed](switch-review.md). All 813 compared numbers are equal. Four blockers: groups named by an inner number, four places that lose a finding, three untrue texts and one caution without ground, and far too long notes for curves.
- 2027-01-02: [Repaired](switch-repair-report.md) at 5e56e586 after the [review](switch-review.md): the cautions use the names of the user, none is lost in the four places found, and the longest block went from 142 to 23 lines. All 813 compared numbers are equal.
- 2027-01-02: from X403 (cleverly-tmle PR 1408, 23fa09e1): a fit of two or more splits shows `result.repeats[r]` as a point and a spread. Code and tests that need a split's interval, curve, variance or label read `_repeats`, and `_node_fits` for blip nodes; git shows no conflict for a missed reader. Left to this row: `tests/studies/curve_levels_replay.py:368` omits the fit scope from the label it expects, so X316's replay stops on main. No number depends on it.
- 2027-01-02: [Second reading of the switch](switch-review-2.md): all 813 numbers equal, the four blockers repaired. A † without a note and ten outdated tests are left.
- 2027-01-02: Repair at b85c8522 read and clear. The [join with main](main-join-report.md) equals main in every number over 16 fits. 25 tests outside the near ones still hold old texts.
- 2027-01-02: [Third repair and join with main](main-join-review.md) read, both clear. All 813 numbers equal main. Two notes now say what they mean: a share instead of a head count, and recorded outcomes instead of treatment.
- 2027-01-02: The join at 35cd5d74 is read and clear. The 25 old tests are [repaired](main-join-repair-report.md) at 082ae397. No finding was lost.
- 2027-01-02: Joined with cleverly-tmle PRs 1422, 1423 and 1424 (f32ca9d0). All 813 numbers equal PR 1423's head. An allowance for missing outcomes alone gives no caution, tested with a mutation. A mean that X387 restores carries `few_events`; a coefficient that X401 withholds carries none. None of the six notebooks that the joined repairs could move did.
- 2027-01-02: `caution_counts` is committed with its evidence page, and a test recomputes every gate. The [first 100 samples per law](evidence/counts/replay100.txt) on the final code: the caution fires on the same intervals in all 11,100 readings. In the law `rule` 52 samples now show an interval that was withheld. All 52 cover and carry a caution.
- 2027-01-02: [Last readings](last-join-reading.md): eleven faults in the cautions, none in a number, all repaired and read. PR 1431 is open at f861bb2e.
