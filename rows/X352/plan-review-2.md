# X352 plan review, rev 3

**Verdict: amend then implement.**

Read: plan rev 3 at plans commit `52ab9fbd`, code at cleverly-tmle `581e1a3a`, X334 plan rev 7 at the same commit. X334 is at rev 8 since; finding 9.
Counts: 0 blockers, 4 majors, 5 minors, 0 nits.

All ten findings of the [first review](plan-review.md) are answered in the text, and the new theory is right. The majors are a definition that no longer agrees with X334, a missing answer for bands now that `par` and `paf` are in scope, a supported fault that is left out for a reason that does not hold, and a new part of the rule that no cell exercises. My scripts are in `/tmp/x352-review`.

## The fixes

| first finding | verdict |
| --- | --- |
| 1 `paf`, `par` | fixed for the interval and the test. The band is open: finding 2 |
| 2 sign of the statistic | fixed: item 4 names `_inverted_test` and `_policy_grid`, and T7 checks the sign |
| 3 transforms | fixed. The private field on a plain two-mean contrast lets `transform_estimate` rebuild the rule on one split and on three, and T8 tests both |
| 4 several nodes | the definition is right and early slopes have a control. The shared group has none: finding 4 |
| 5, 7, 8, 9 | fixed |
| 6 length | fixed, with a remark: finding 5 |
| 10 regimens | the text is as asked, but X334's rev 7 now defines the opposite: finding 1 |

## Verified claims

| claim | verdict |
| --- | --- |
| The log-scale sum over several nodes, with one shared group over the whole follow-up | right, also for an event before the last node. A row that has its event at node j has the weight of the early gap groups up to j plus `(l1 - l0) s_(j+1)`, which is the mass that the plan gives it |
| `nodes.py` computes that rule | yes: early groups at slopes `l0` for level 1 and `l1` for level 0, both sets of cuts and the last prediction, shared rows read once by full weight, V with the later residuals |
| The shared group works over two nodes | yes, on laws of my own (`shared.py`, 2,000 fits each, shared rows with 1.3 and 2.0 expected events, means over 8 times apart). One outcome at the end: today .789, without the group .892, chosen .977. Events at two times: .867, .909, .985 |
| `paf`: the curve is `-r` times the log ratio's, the part is `r^2` times | right, and `paf.py` computes it. Level 1 has the weight `1/psi_obs`, and level 0 `abs(l0/g0 - 1/psi_obs)` |
| `par`: slopes 1 and 1, mass g at both levels | right |
| The natural course gives level a with chance `g_a` | right: its weight on every row is then 1, as in its curve |
| Numbers of sections 1, 2, 2a and 5 | match `search_read.txt`, `pilot.txt`, `nodes.txt`, `paf.txt`, `mediation.txt`, `mediation_incremental.txt`, `static_arms.txt` and `size.txt`, apart from finding 6 |
| Gate and control probabilities | the rates in `size.py` are those of the pilots. The lowest single one is .9955, and the sum of the misses leaves .994 |
| Readers and copies in item 4 | the lines are right. A fold-evaluated `paf` gets the flag back at `tmle.py:12268` |

## Findings

### 1. Major: "share a row" now means two different things

Section 1 says that two static regimens that differ at some node never share a row, so they keep today's interval. "Assumed of X334", item 4, and section 3, item 2, take the decision from X334's function. X334's rev 7 defines sharing as a positive weight in both means **at any node**, and its T3 states that the regimens (1, 1) and (1, 0) share rows at node 1. So the function would give the ratio of those two the new rule, against sections 1 and 2a.2. T2 pins only `always` against `never`, which part at node 1, and would not notice.

Fix: choose one. Either this row tests the weight to the end of follow-up, with its own small function on the same records, or it follows X334 and sections 1, 2 and 2a.2 drop the exemption for regimens that part later. Correct item 4 of the assumptions, and pin (1, 1) against (1, 0) in T2 or T3.

### 2. Major: `par` and `paf` are members of the default band, and the plan has no answer for it

Section 6 says "unchanged: a derived ratio joins no band". That was enough for `ratio()`. `par` and `paf` are fitted targets: an in-sample `TMLE` with `estimands=("ey0", "ey_obs", "paf", "par")` reports a band over `ey0`, `ey_obs`, `par` and `paf` (`band.py`). Once they carry an added part, their standard error grows. X334 settled the same question for a difference: the half-width reads the sum, the critical value standardizes each curve by its own SE, and the part goes on the diagonal of `covariance()`. This plan does not say that the `"fraction"` scale and a `par` without components follow, and no test covers it. If the critical value read the sum, one wide `paf` would lower it for `ey0` and `ey_obs`.

The table has a second leftover. It says that tilt bounds exist for static arms only and do not change, but section 2a.2 lists `par` and `paf` in `_tilt_targeting.py:867` as covered.

Fix: give `par` and `paf` X334's rules for the band and for `covariance()` in section 6, add a test like X334's T12 with both in it, and correct the tilt row. The registered band cells of the studies listed in section 5 belong in the check of registered studies.

### 3. Major: the incremental mediation effects are left out for a reason that does not hold

Section 1 reports honestly that the direct effect covers .904 and .924 and reads `supported`. It leaves the fault because "the added variance for these effects needs its own derivation". The record of section 3, item 5, applies as it stands. The incremental blocks have an outcome weight on every row (the weight of the `b[k]` tilt), and a group is a sign of the difference of the two weights. I applied exactly that rule, with cuts by weight and by prediction, to the plan's own seeds (`inc.py`, 500 fits a law, all three effects):

| law, effect | today | skew-widened t | with the plan's record | length over today |
| --- | ---: | ---: | ---: | ---: |
| risk .01, direct | .904 | .918 | 1.000 | 2.40 |
| risk .01, indirect | .952 | .974 | .994 | 1.48 |
| risk .01, total | .950 | .966 | .980 | 1.14 |
| risk .02, direct | .924 | .940 | .996 | 1.58 |
| risk .02, indirect | .942 | .954 | .980 | 1.21 |
| risk .02, total | .944 | .964 | .964 | 1.09 |

The other terms of these curves (treatment, mediator and confounder residuals) hold no outcome that a constant group could hide, as in the static fit. The interval is wide at the first law, as at the other sparse cells. `guide/science.md` asks that a defect be fixed in the row that finds it, and this one is a wrong interval under `supported`.

Fix: take the three incremental effects into item 5, with a T3 route, a T12 formula and a cell at the first law. If they stay out, replace the reason, and open the S1 row now: the log names it as a finding, and I found no row for it.

### 4. Major: no cell exercises the shared group over several nodes

The group over the whole follow-up is this row's own construction. X334 has none. The role of `early_event` is "a survival outcome with shared early events", but at both new cells the rule without the shared group gives the same coverage to four decimals (.9652 and .9768, `nodes.txt`). So the study passes with the group missing or wrong. The plan does not say so. Only T9 tests it.

Fix: add a cell where it decides, with the rule without the group as a control on the floor. My law `shared_event` serves: 4,000 rows, S 10.6%, A1 .1, A2 .5; event risks at times 1 and 2 of .0036 and .0036 outside S, .0267 and .0267 untreated in S, .60 and .68 treated in S. It covers .985, and .909 without the group. At 4,000 fits a rate of .909 passes the floor with negligible chance. `shared_end` (risks .0072 outside, .0527 and .8737 in S) separates more widely, .977 against .892. State in the plan that `part_first` and `early_event` test the early groups only.

### 5. Minor: the length gate is less sharp than stated

"A reach that is a fifth too large or too small fails" is not in the evidence. With the reach times .8, 1 and 1.2 the mean ratio is 1.313, 1.415 and 1.519 over 1,000 fits (`length.py`). The gate's limits are 1.34 and 1.51, so a fifth lands just past them, within about one standard error of a 4,000-fit mean. Say "a quarter to a third", or gate the paired ratio against the pilot's rule on the same draws.

### 6. Minor: the account of the 12 laws left

"The policies differ on 1% to 5% of the rows" is not true of the `natural` law, where they differ by chance on every row. "Deciding rows of two kinds, one of them with hardly a row" does not describe the four `one` laws, which have one deciding stratum, nor the `natural` one. At the `one` law with 3,000 rows no side is ever constant. Describe the seven `two` laws so, and the other five by their few rows. X334's rev 8 now names that limit for a difference: fewer than about 25 deciding rows.

### 7. Minor: T3 asks for one scale name

T3 expects `log_skew_t` on every covered route. `par`, `paf` and the indirect difference read `skew_t`, and a transform reads its own name with `_skew_t`. List the name per route. `_takes_skew` accepts `"fraction"` already, because it excludes only `"ratio"`.

### 8. Minor: a ratio of two means of different times

`ratio()` accepts one regimen's risks at two times. X334's rev 7 adds nothing when two records differ in outcome or population. The plan claims every ratio of `ratio_contrast` and does not mention this. Say that such a ratio takes the skew-widened t with nothing added, and that it reads `experimental` with X334's reason.

### 9. Minor: X334 moved again

Its rev 8 lets each record hold its own predictions, and `group` in the reference script reads the last node's prediction for the cuts over followers. `reach`, the only function that `nodes.py` and `mediation.py` call, is unchanged, and at one node `group` gives the same result. So no number here needs a rerun. Cite rev 8, and take its record as the assumption of section 1.

## Open questions

1. **Ship before X334?** No, as before.
2. **Static arms?** Not in this row. The answer for static regimens that part later depends on finding 1.
3. **`supported` for a ratio of two policies?** Not in this row. The exceptions that the plan names are right.

## Remediation (plan rev 4)

| finding | answer | section | reason |
| --- | --- | --- | --- |
| 1 "share a row" | adopted | 1, 2a.2, T3 | X334's meaning. The regimens (1, 1) and (1, 0) take the rule |
| 2 bands | adopted | 6, T13 | X334's rules for the half-width, the critical value and the diagonal |
| 3 incremental effects | adopted | 1, 2a.1, 3 item 5, T12, 5 | In this row with the same record. 1,000 fits a law reproduce the finding: the direct effect goes from .903 to 1.000 |
| 4 shared group | adopted | 2a.1, 2a.3, 5 | New cell `shared_event`: .982, and .895 without the group. The role of `early_event` is corrected |
| 5 length gate | adopted | 5 | Now claims a third, not a fifth |
| 6 the 12 laws | adopted | 2a.1, 2a.3 | Described in two parts, with X334's limit of about 25 rows |
| 7 scale names | adopted | T3 | One name per route |
| 8 two times | adopted | 1, T3 | Skew-widened t, nothing added, `experimental` |
| 9 X334 rev 8 | adopted | 0, 1 | Cited |
