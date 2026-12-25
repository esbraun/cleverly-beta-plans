**Verdict: amend then implement.** The method, the evidence and the study stand. Three places in the new text would give wrong or undefined output as written: the frozen replay, the subset refutation, and `contrast()` at SE 0. Each has a small fix.

- Plans commit read: `84dcff654b`, plan rev 2, against rev 1 at `b6be63a1`. Code: cleverly-tmle `102bf605`.
- Counts of new findings: 0 blocker, 3 major, 4 minor, 1 nit.
- The checks below were short scripts in a scratch directory that is now deleted. Each finding says what its script computed. "Fresh draws" are runs of `evidence/shipped_pilot.py` with n = 2,000, 2 covariates, 10 folds and first seed 5,000,000.

## The 16 findings of the first review

| finding | state | note |
| --- | --- | --- |
| 1 MOVER loses the term | closed | three full variances give today's variance + C. The SE 0 case is new finding 3 |
| 2 the identity and the shipped term | closed | the derivation is checked below |
| 3 n C under C3 | closed | the claim is containment. The sentence about m_vu is new finding 7 |
| 4 frozen replay | **open** | the rule is right, but it cannot be built as written: new finding 1 |
| 5 evidence from the cheap version | closed | the method is named, and the shipped form has its own draws |
| 6 omitted-variable limits | closed | |
| 7 legs without an outcome | closed | two loose ends: new finding 6 |
| 8 L3 and E1 | closed | |
| 9 readers of the variance | **open** | the listed readers are answered. The subset refutation is missing: new finding 2 |
| 10 joint covariance | closed | the diagonal needs a rule: new finding 4 |
| 11 contrasts in the composition cells | closed | |
| 12 inner complements | closed | |
| 13 numbers without a source | closed | three numbers left: new finding 8 |
| 14 pages | closed | |
| 15 tests that cannot fail | closed | |
| 16 line numbers | closed | |

## New findings

### 1. Major. The frozen rule holds no folds, so its term is not defined, and two callers would use stale pair rules

Section 3.11 says that `FrozenLearnedRule` "stores the pair rules beside the fold rules". By default it stores neither fold rules nor folds: `freeze_learned_rule(result)` gives `fold_rules=None`, `folds=()` (`interventions/learned.py:798`, `:903-924`), and `__post_init__` refuses `folds` without `fold_rules` (`:703`). The columns of the pair rules are the source fit's folds, so without those folds they have no meaning.

A replay may also use other folds. A package fit with 600 rows and 5 folds, frozen and then replayed on its own data:

| run | estimate | SE | label | folds equal the fit's |
| --- | ---: | ---: | --- | --- |
| the fit, seed 1 | .403258 | .027867 | `supported` | |
| replay, seed 1 | .403258 | .027867 | `supported` | yes |
| replay, seed 2 | .399656 | .028199 | `supported` | no |

At seed 2 the fold means of the replay are not the errors F_v of the rules, so T on the replay's folds is wrong.

Two callers copy the frozen rule with `replace`, which keeps every field:

- `FrozenLearnedRule.rows` (`:749`) selects rows of `treat` only. A pair matrix would keep the old number of rows.
- `_in_place_replay` (`validation/refute.py:5592-5610`) unbinds a frozen rule, and then changes the treatment or the outcome. The pair rules would stay, and the refit would add a term for data that the rules never read. Section 1 says that such a refit has no term.

The reason in section 1 is also wrong for one caller. `benchmark` replays through `frozen_rules_in_place(fold_rules=True)` on the *unchanged* outcome with fewer covariates. It has no term because only its point is read.

**Fix.** Store the pair rules together with the source folds, in fields of their own. Only `freeze_learned_rule` fills them, never `frozen_rules_in_place`. `rows` and every unbinding set them to `None`. The term is computed only when the replay's folds equal the stored ones. On other folds the replay reads `no_fold_covariance`. Test: a replay with another seed, a subset, and a placebo refit of a frozen replay. Correct the reason for `benchmark`.

### 2. Major. The subset refutation would report that a correct SE is too large

Section 6 says that `refute`'s "tests on frozen rules are unchanged". The subset test refits subsets with the rules held fixed and divides the scatter by the original fit's `plugin_std_error` (`refute.py:7107`, `:7492-7560`; `_readings.py:210`). Its p-value is two-sided, and a small ratio reads "the standard error is too large". Fixed rules do not carry the covariance between folds, so the right reference is the curve's SE. With the full SE the ratio is too small by construction.

The table takes the ratio (variance + C) / variance from fresh draws and gives the chance that the p-value of 20 refits, the default, is below .05. It assumes the test is exact today.

| law | target | median ratio (1 expected) | chance of p < .05 |
| --- | --- | ---: | ---: |
| no effect, 3,553 draws | value | .85 | .22 |
| no effect | contrast with all | .84 | .28 |
| the study's law, 2,841 draws | value, contrast with all | .99 | .05 |

**Fix.** Extend section 3.9: a test that compares a scatter under *fixed* rules with a standard error reads the curve's SE. That covers the subset reading and its ladder. The placebo test uses the SE only for a numerical floor, so it should also read the curve's SE. Correct the `refute` row of section 6. Test that the subset record of a fit is the same with and without the term, with "read the full SE" as the mutation.

### 3. Major. `contrast()` does not give [0, 0] where the rule copies the comparator

Sections 1, 2 and 4 promise the interval [0, 0] and no term at SE 0. For `ate_learned_rule` that holds. `result.contrast()` on a binary outcome reads MOVER, which does not check the SE of the difference (`influence.py`, `_mover_arms`). There the value has variance s^2 + C, the comparator s^2, and the difference 0. The implied correlation is (2 s^2 + C) / (2 s sqrt(s^2 + C)), which is above 1, is clipped to 1, and leaves two arms of unequal length. With the package's `mover_ci` and `implied_correlation`, both means .6 and s = .0157:

| C / s^2 | interval of a contrast that is exactly 0 |
| ---: | --- |
| .1 | -.0023 to .0007 |
| .5 | -.0079 to .0059 |
| 1.5 | -.0192 to .0164 |

It happens in 22% of fresh draws at constant .2 against all (3,441 draws), and C is above 0 in 57% of those. With no effect it is .7% of draws, and C is above 0 in 92% of those. The pilot hides it: `shipped_pilot.py` sets `add` to 0 in the *means* too when the contrast's variance is 0, which section 3.6 does not say.

**Fix.** Say in 3.6 that a difference whose own curve variance is 0 is [psi, psi] in `_mover_interval` and `_grid_limits`, or that both means then drop C, as the pilot does. Add `contrast()` to the SE 0 test.

### 4. Minor. The joint covariance: the bound holds, but its diagonal is not the reported variance

The claims of 2a.2, checked by algebra and on 4,000 random sets of three T matrices with 10 folds:

- **Never below `contrast()`: true.** Let S be the C matrix and S+ its positive part. S+ and S+ - S have no negative eigenvalue, so c'S+c is at least max(0, c'Sc). The smallest gap found was 0 to rounding.
- **One estimate gives max(0, C): true.** Also true for the value beside known regimes and their contrasts, because they all have one T up to sign.
- S is symmetric already, since swapping u and v swaps the two factors. "Made symmetric" does nothing.
- **For two strata or two levels the diagonal is above the reported variance.** That was so in 95% of the random sets, by 2.6% of the mean term. It also depends on which estimates are selected.

`docs/technical-reference/inference.md:1016-1024`, the docstring of `estimate_covariance` (`results.py:735`: "an estimate's diagonal entry does not depend on which other estimates are selected") and that of `leverage_scaled` ("its diagonal is each stored variance") say the opposite. Readers of the diagonal are few. `exposure_ranking.py:1182` divides by it to get a correlation, which stays valid. `median_covariance` is not reached, because a learned rule with repeats takes the mean over splits. Bands read curves. The one-name test in `test_learned_rule_split_mean.py` still holds against `variance`, but its comparison with the curve's second moment must change.

**Fix.** Add to section 7 that these sentences change: the diagonal is at least the reported variance, it can depend on the selection, and `std_error` is the number to report. Test the diagonal for two strata. For repeats, average the splits' matrices before the positive part. Refuse estimates whose terms come from different folds; `shared_partition` does that only for partitions with clusters.

### 5. Minor. MOVER with two learned values: "always contains today's" is not exact

With one learned value the added terms cancel, the implied correlation stays inside [-1, 1], and no interval was shorter than today's in 60,000 random inputs. With two learned values, such as two strata or two levels, each variance is clipped on its own, so the terms do not cancel. 30,000 random inputs with means of .3 to .7 and 1,000 rows, term sizes and spreads as in the pilots:

| case | implied correlation outside [-1, 1] | shorter than today's on a side | 99% of shortfalls below | largest |
| --- | ---: | ---: | ---: | ---: |
| two strata, curves uncorrelated | .5% | 21% | .9% of the length | 2.6% |
| two levels, curves correlated 0 to .9 | .2% | 21% | 1.9% | 12% |

The clip keeps the limits finite and sensible. The shortfall comes from the uneven logit limits, not from the variance, which never falls. But section 2 says that the interval "always contains today's", and the planned test "contains today's: contrasts, each scale" would fail on such an input. The comment in `implied_correlation` ("binds at most at round-off", "come from one covariance matrix") would be false.

**Fix.** Claim containment for symmetric scales and for one learned value beside a known one. For two learned values under MOVER say that the variance is never below today's, and test that. Update the comment. If exact containment is wanted, take the union with today's MOVER interval.

### 6. Minor. The red-cell table has two loose ends

- **`contrast()` in B4.** B4 "reads the same" as B1, which includes `contrast()`. The table names `contrast()` in B1 to B3 only, and its first row then stops the whole repair for a red `contrast()` in B4. Name B4 in the second row, or drop `contrast()` from B4, as 2a.2 does.
- **Coverage that straddles.** The gate reads the *lower end* of the 99% interval. The table says "coverage below the floor", and section 2a.4 "covers below its floor". A cell at .925 with a lower end of .919 is red by the first and not by the second. State that a leg is red when its interval does not meet the gate. Section 5's pass chances assume that.

Otherwise each gated leg has one outcome.

### 7. Minor. The condition for m_vu leaves out the learner's rate

Section 2 says that m_vu is o(n^-1/2) "when the limiting rule is optimal and few units have an effect near 0". That is not enough. When the limit is optimal, m_vu is the difference between the regrets of d_uv and d_v. If the chance of an effect below t is of order t^a, that regret is at most of order e^(1 + a), with e the largest error of the estimated effect. So e must be o(n^(-1 / (2 (1 + a)))), for example faster than n^-1/4 at a = 1. A slower learner keeps n C above 0 at an optimal limit too.

**Fix.** Say "when the regret of the fold rules falls faster than n^-1/2". The claim of containment does not need it.

### 8. Nit. Three numbers

- Section 2b: "fits inside U <= .35 cover .857 with no effect". `optimal_value.csv` now gives .8464 (`s_B1`, 40,560 draws). The old file had .8569 (`k1`). The screen also asks that the allowance be at most .8 SE, so "U <= .35" alone does not name it.
- Finding 7: "The added term is right on average or too large". For BIC against all it is too small: .41 needed and .25 added at 10 folds (`e3`), .23 and .11 at 5 (`e8`). The `linear` rows are near 0 everywhere.
- Without a committed row: the median of .0001 in finding 7, the .0001 in finding 8, and .46, .43, .28, .20 and .38 in section 2. The scripts print them. Fresh draws at constant .2 give at most .00004 for finding 8.

## The other checks

**Keeping Q_v, derived.** Let R_vu = (P_v - P)[D(Q_v, d_uv) - D(Q_uv, d_uv)]. The curve's difference is (1 - 1{A = d_uv}/g)(Q_v - Q_uv), which has mean 0 given the rows outside v when g is known. So R_vu has a second moment of at most a constant times E(Q_v - Q_uv)^2 / n, which is o(1/n) when the two models share a limit in mean square. The centred parts of T, and F_u, have second moments O(1/n). The exact centred term is T + R, so by Cauchy-Schwarz the two products differ by o(1/n). The rule need not settle, and the limit need not be right. The argument is correct for the centred form. For the shipped, uncentred form the cross term is |m_vu| times o(n^-1/2). It is o(1/n) when m_vu is O(n^-1/2), and otherwise small beside m_vu^2, which the term holds anyway. The table agrees: the two forms are within .001 in C and in coverage on every `s_` row.

**E[m_vu m_uv].** Correct. Given the rows outside u and v, the two are independent with one law at equal fold sizes.

**The pilot script.** `shipped_pilot.py` computes what the plan says: rules refitted without two folds, Q_v kept, no centring, V^-2, the clip, and MOVER with either correlation. The exception at SE 0 is in finding 3. Fresh draws agree with the table:

| law | draws | C < 0 | needed, added (value) | today: value / none / all | after |
| --- | ---: | ---: | --- | --- | --- |
| no effect | 3,553 | .117 | .51, .50 | .888 / .832 / .841 | .937 / .921 / .934 |
| the study's law | 2,841 | .402 | .03, .02 | .945 / .946 / .948 | .951 / .949 / .953 |

The .921 has a simulation error of .0045, so it is 2.7 errors below the table's .933. It is one of six readings here, and the 40,560 draws carry the weight. The design test reads this cell again.

**Numbers.** All other numbers of sections 0, 2a, 3.6 and 5 match the two csv files. The pass chances match exact sums: .9322 with 20,000 draws .9998 (error averaged in), .9319 with 20,000 .986, .935 with 8,000 .995, and .939 above .999. The cost of the clip is .8% in length at the study's law.

**Section 2b.** The facts are right, with the .857 of finding 8. The choice was not judged.

## Not checked

The EP rule with the term, an estimated mechanism, and package fits with the term, for which no code exists.
