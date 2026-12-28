# X334 plan review

Date: 2026-12-28

Reviewed: [plan.md](plan.md) rev 1 at plans commit `1025df1725fd48f59c0dad411b392bc6cad1cbeb`, against cleverly-tmle `0c2e4d0b`.

**Verdict: revise the plan before implementation starts.** There is no blocker. The fault is real, the replacement rule repairs it, and the limit of .3 is defensible. Four majors change the text, the design or the study, so rev 2 must settle them first. There are six minors.

The commands below use `P=/home/user/cleverly-tmle/.venv/bin/python`. The review's own scripts are in `/tmp/x334-review/`, which is scratch and can be deleted when rev 2 is accepted. "New rule" is the skew-widened t above r of .3.

## Majors

### 1. The plan leaves out the hardest common input: two policies that differ on few rows

**Severity:** major.

**Evidence.** Two policies that agree on most rows have a correlation near 1, and their difference reads only the rows where they disagree. The plan's grids require events in each whole arm, so they never make those rows sparse. I compared "treat all" with "treat all except in S", with S holding 5% of 1,000 rows. The number of events in S is small while each mean rests on many events.

`$P /tmp/x334-review/pkg_subset2.py` fits this through the package, 400 fits a law, with an estimated mechanism. Every fit reads `supported`, and none gives a sparse-influence warning.

| law | expected events in S, by arm | r | MOVER (today) | new rule | Wald |
| --- | --- | ---: | ---: | ---: | ---: |
| A: 30% treated, risks in S .10 and .05, .20 elsewhere | 1.5 and 1.75 | .983 | .995 | **.780** | .767 |
| D: 50% treated, risks in S .05 and .10, .20 elsewhere | 1.25 and 2.5 | .977 | .968 | .953 | .897 |

`$P /tmp/x334-review/subset.py` runs 2,127 such laws with r above .3, 20,000 draws each.

| smaller expected event count in S | laws | new rule, lowest | new rule, laws under .93 | MOVER, lowest | MOVER, laws under .93 |
| --- | ---: | ---: | ---: | ---: | ---: |
| under 3 | 381 | .816 | 24 | .798 | 44 |
| 3 to 5 | 249 | .930 | 0 | .907 | 19 |
| 5 to 8 | 276 | .937 | 0 | .922 | 8 |
| over 8 | 1,221 | .942 | 0 | .935 | 0 |

So the new rule is the better one overall, and it holds from about 3 events up. Below that, on some laws, the change takes a `supported` interval from safe to badly short. MOVER's cover there is an accident: with a risk of .4 outside S it covers .80 too. The plan's "lowest coverage" figures, and "agrees with Wald to first order whatever the ratio of sd to s", are true only for a fixed law with enough events where the two policies differ.

Taking the wider of MOVER and the new rule when the curve's df is under 30 does not repair it. It leaves 15 laws under .93 instead of 24 (`$P /tmp/x334-review/last.py`).

**Fix.** Add this input and its numbers to section 2a.3, and limit the claim in section 2 to it. State the limit in the docs in terms of events among the rows where the two policies differ. Decide in rev 2 what a fit below that count says: a warning, or a label other than `supported`. Add a study cell of this kind with about 5 events in S, where the new rule is predicted to pass.

### 2. "MOVER is right to second order" is false, and open question 1 rests on it

**Severity:** major.

**Evidence.** Section 2 says that for curves that do not overlap "MOVER is right to this order", and section 9 repeats it. The logit limits shift by `z^2 / 2` times `(1 - 2p) / m`, while the correction a studentized binomial mean needs is `(2 z^2 + 1) / 6` times the same factor. The two differ by `(z^2 - 1) / 6`, which does not vanish. `$P /tmp/x334-review/so.py` averages exact binomial misses over 60 sample sizes, at p of .1. The table gives the miss above minus the miss below, times the square root of m.

| m | Wald | logit | Cornish-Fisher shift |
| ---: | ---: | ---: | ---: |
| 400 | .446 | -.146 | .002 |
| 1,600 | .455 | -.153 | .005 |
| 6,400 | .449 | -.144 | .002 |

A second-order rule goes to 0, as the last column does. The logit rule removes about two thirds of Wald's error and overshoots. MOVER inherits this. The library's own page says so: "MOVER over-corrects: on D1 it misses 50 times below and 135 above" (`docs/technical-reference/inference.md:321`).

**Fix.** Say that with r near 0 MOVER removes most of the skewness error and overshoots slightly. Rest the choice to keep it on what was measured: its study, coverage of .947 or more at the 296 static laws, and a mean rejection chance of .515 against .498. The decision itself stands.

### 3. A stored `correlated_components` can go stale; compute it instead

**Severity:** major.

**Evidence.** `_mover_arms` promises that "a copy whose components no longer match it keeps the identity interval". Every reader checks this live. A stored flag breaks the promise in three ways.

- `replace(estimate, components=None)` leaves the flag `True`. Item 3 lets `_takes_skew` accept the flag alone, so the copy would read `skew_t` where it reads `identity` today. This pattern is in the library at `longitudinal/estimator.py:15274` and `_support.py:4370`. Neither reads the interval, so neither is wrong now, but both are one edit away.
- `with_components` is described as setting the flag when r exceeds the limit. Unless it also writes `False`, a second call on new curves keeps an old `True`. It also has a path that returns its input unchanged.
- `_restamped_variances` (influence.py:1229) replaces the variance and the components without `with_components`, so r changes and the flag does not. It serves clustered fits, which do not reach MOVER today.

The paths that rebuild through `make_estimate` and then `with_components` are safe either way: two-phase `_mapped`, the stratum embedding, tilt targeting and `_difference_of_means`. A shared leverage multiplier leaves r unchanged. No test in section 4 covers a stale flag.

**Fix.** Drop the field. Add a private method that takes the arms from `_mover_arms`'s existing checks, computes r from `_default_variance` and `_arm_variance`, and compares it with the constant. `interval_scale`, `_takes_skew` and `_unclustered_df` read it. It depends on no level or null, so an interval and its test still cannot disagree, and nothing is serialized. In `interval_reference`, when the estimate reads this rule, build the end point with `components=None` and `skew_interval=True`. `_limits.py` then needs no change. Add a test that `components=None` restores the identity interval, and one that replaced components are read again.

### 4. No study cell can see whether the skew widening works

**Severity:** major.

**Evidence.** The rule has two parts: leave MOVER, and widen for skewness. The controls test only the first. I reran [size.py](evidence/size.py): the plain Wald interval passes both rare-outcome cells and the small-tilt cell with a computed chance of 1.0000 (coverage .948, .948 and .950, largest one-sided miss .033). An interval with the wrong skew sign still contains Wald, so it would pass as well. `policy_pair` and `static_pair` have no control, and MOVER's own pilot misses there (.035 above at `policy_pair`) would pass the tail gate, which allows .04825. A green study would therefore support "not MOVER" but not the skew-widened t over Wald, which is what the plan ships.

**Fix.** Add a cell where Wald must fail. One is in the plan's own grid: 300 rows, 10% treated by a known chance, risks .2667 and .0267, odds x1.05. Over 200,000 draws (`last.py`) the new rule covers .961 and passes, while Wald covers .916 and fails its coverage gate with chance .9998 and a tail gate with chance .9997. Keep Wald and the sign-flipped rule as declared controls there, and compute the chance that the flipped rule fails before the declaration.

## Minors

### 5. An SE of 0 is not untouched

Section 2a.2 says "there is no acceleration, so the identity interval stays". Today such a difference reads MOVER, because `_mover_arms` checks the variances of the arms and not of the difference. `$P /tmp/x334-review/zero.py` gives MOVER limits of (-.00195, .00195) and a p-value of 1 for two equal means, and identity limits of (0, 0) with a p-value of `nan`. With r of 1 the new rule moves the estimate from the first to the second. Two known policies that coincide on the sample reach this. **Fix:** choose the behaviour, correct the row and add a test.

### 6. The list of committed gates to recheck leaves out power

Section 5 names coverage ceilings, length gates and studies recorded with MOVER limits. A wider interval also lowers rejection. The committed list holds 22 power, null or rejection groups with r above .3, in six studies: `deterministic-regimes`, `hazard-mtp`, `incremental-interventions`, `longitudinal-mtp`, `policy-point-mtp` and `stochastic-regimes`. The risk looks small: of the three whose committed power rates I read, two are 1.0 and `policy-point-mtp` is .963. **Fix:** add power gates to the list.

### 7. The recomputation should name the audit code that exists

`tests/studies/evidence/asymmetric_audit.py` recomputes every paired difference "exactly" under MOVER, and `asymmetric_refit.py` stores the scale, df, acceleration and arms of refitted fits. Both describe the shipped rule, and both become wrong above r of .3. `tests/unit/_inference_status_support.py:267` also rebuilds the expected interval by scale. The plan names none of them. **Fix:** extend the audit to the new rule and use it for step 3 of the work order.

### 8. The page list is incomplete

These pages also describe the changed interval:

- `method-evidence/asymmetric-wald-intervals.md`, limits table: "MOVER's scope", and "MOVER near a correlation of 1", which says r is usually near 0;
- `docs/technical-reference/longitudinal-tmle.md:2523`, on which contrasts read MOVER through `components`;
- the study pages that say a policy or regimen contrast takes correlated MOVER: `stochastic-categorical-longitudinal-tmle.md:37`, `cross-fitted-weighted-end-of-study-longitudinal-tmle.md:34` and `mtp-density-tails.md:73`;
- the shared **Recorded before** text, "a MOVER contrast interval is built from those level intervals", on the pages of the 30 studies;
- `inference.md:172`, "the arms of a TMLE difference are nearly uncorrelated on the registered laws", which the plan's own 326 groups contradict.

**Fix:** add them, and run `python -m tests.docs_impact` before the PR.

### 9. The red-cell reading skips the diagnosis

Section 2a.4 goes straight from a red cell to its outcome. The studies guide asks for a diagnosis first, and for the designed chance of a red row. **Fix:** put the diagnosis first and keep the stated outcomes as what follows a confirmed shortfall.

### 10. The witness of the shared test must be rebuilt

The plan asks whether the arms of `test_a_p_value_below_alpha_always_means_outside` pass the limit. They do: r runs from .968 to .987 over its 40 fixtures (`$P /tmp/x334-review/turn.py`). The assertion `turned > 0` would then fail, because the new rule's limits always widen. **Fix:** state this in section 4 and rebuild the witness on `mover_ci`.

## Checks that pass

1. **Code claims.** The cited lines in `influence.py`, `results.py`, `_limits.py`, `refute.py` and the summary modules say what the plan says, except finding 5.
2. **Theory.** The third moment, the expansion with `rho` and `kappa`, the scale identity, the containment of Wald and the widening with the level are right. I rederived each one. Finding 2 is the exception, and finding 1 limits the first-order claim. No index or reduced regression is fitted, so the linear-remainder question does not arise.
3. **Sources.** The plan says which sources it did not read and rests no new claim on them. No finding.
4. **Scope.** The rule uses standard steps, nothing well posed is silently approximated, and no choice trades quality for study time. No finding.
5. **Tests.** T1 to T8 have witnesses that can fail. Findings 3, 5 and 10 add the missing ones.
6. **Studies.** The gate limits (.931, .97375 and .04825), the first three rows of predictions and their chances reproduce from `size.py`. The MOVER controls fail with chance 1.0000. I did not rerun the 4,000-fit pilots behind `policy_pair` and `static_pair`. Finding 4 is the gap.
7. **Plots and assessment.** Every operation has an answer. No plot reads `"mover"`: `plotting/` branches only on `"range_logit"`. No finding.
8. **Nuisances.** The plan meets the four points of the nuisance standard. No finding.
9. **Feasibility.** `grid_reachable.py`, `strat.py`, `mono.py` and `package.py` reproduce the plan's tables, including .862 against .958 on the rare law. `strat.py` runs 2,080 laws in all.
10. **The limit of .3.** I looked for a law where choosing by the sample's r hurts. Over 4,192 laws of two policies with r from below .1 to 1 (`$P /tmp/x334-review/mid.py`, 8,000 draws each, at least 4 expected events and non-events in each arm of S), the switched rule covers .934 or more, with no one-sided miss over .048. For r of .25 to .4 its lowest coverage is .939, against .922 for MOVER alone. No finding.
11. **Committed studies.** Containment of Wald keeps the coverage floors of studies recorded with Wald limits, and the plan rightly does not extend that to studies recorded with MOVER limits. Finding 6 is the gap.

## Open questions

1. **Use the skew-widened t everywhere and drop MOVER?** No, as the plan recommends, but for the measured reasons in finding 2.
2. **Withhold `supported` above r of .3 until the study passes?** No separate step is needed for the general case. The sparse case of finding 1 needs its own decision.

## Remediation, plan rev 2

| finding | answer | where in the plan |
| --- | --- | --- |
| 1 | superseded by the answer to the [second pass](plan-review-2.md), blocker 1. Rev 2 said: contrasts on the new rule read `experimental` when the df of their own curve is under 20, the smallest floor that marks all 63 failing laws of a wider search. Cells `subset_pair` and `sparse_pair` added | 1, 2, 2a.3, 3 item 6, T11, 5 |
| 2 | adopted. The claim is gone, and keeping MOVER rests on what was measured | 2, 9 |
| 3 | adopted. The choice is computed from the arms, and the stored field is dropped | 3 items 2 to 4, T10 |
| 4 | adopted, with another cell. The proposed law has 30 treated rows, so an in-sample fit carries the sparse-arm label. `thin_tilt` has 200 and stays `supported`. Wald and the reversed sign are compared with the rule on paired draws, because the tail gate alone fails the reversed sign with a chance near .26 | 5 |
| 5 | adopted. MOVER stays where the difference has no spread, with the label | 2a.2, T9 |
| 6 | adopted | 5, registered studies |
| 7 | adopted | 5, registered studies |
| 8 | adopted | 7 |
| 9 | adopted | 2a.4 |
| 10 | adopted | 4 |
