# X326 Part A: check of the independent review

Each finding of [independent-review.md](independent-review.md), checked on 2026-12-24 against cleverly-tmle `e9bc7c70` by two sessions that did
not write the change. One major (finding 1), six minor.

## Check of findings 1, 3 and 5

Code read and run at `e9bc7c70`. "Shipped" is `moved_mean_half_width` (`src/cleverly/sensitivity/_limits.py:67-150`) or the package limit that calls it. Probes ran on 4 cores with scikit-learn 1.9.1. No study or test suite was run, and nothing was edited.

| finding | verdict | severity (reviewer) | known before |
| --- | --- | --- | --- |
| 1 | confirmed; the cause is wider than stated, and the proposed fix does not repair it | **major** (blocker) | in part |
| 3 | confirmed as arithmetic; not reached by any real fit tried | **minor** (major) | no |
| 5 | confirmed; 11 of 3,680 draws, no printed number changes | **minor** (major) | no |

### Finding 1. Increasing confidence can narrow the interval

**Verdict: confirmed. Major.** It is easy to reach when one arm has about 10 outcomes and the other has almost none. The same cancellation also costs coverage, which matters more than the lost nesting.

#### The reviewer's numbers

The shipped function returns the table: -.005419, -.005195, -.004801, -.004176 at .90, .95, .975, .99 (the reviewer's first entry is -.005420). At that input the reversal is still there at r = .99 (from .95 up) and is gone at r = .98.

The strength example also reproduces: the lower limit rises from .000385 at b = 0 to .000522 at b = .0005.

#### Can a real fit have such a correlation?

Yes. For a rare outcome and a constant treatment chance g, both curves are driven by the outcomes. The curve of `ey1` counts those of the treated arm. The curve of the bias term counts those of both arms, through the pooled residual variance. So, to leading order,

    r = sqrt(p1 / (p1 + p0)),   p1 = P(Y = 1, A = 1),   p0 = P(Y = 1, A = 0).

r tends to 1 when the other arm has few outcomes, as with a harm that only the treatment causes. With equal risks and g = .5 it is .71, and 40 fits gave a median of .70 and a highest value of .83. The committed diagnostic has comparable arms only (an odds ratio of e^.8), so it never enters this region.

In-sample logistic fits, P(A = 1) = .5, `ey1` near .02, no covariate effect unless stated:

| n | outcomes in arm 1, arm 0 | r, median (5% to 95%) | draws whose .99 limit is narrower than one at .90 to .975, worst strength |
| ---: | --- | --- | ---: |
| 1,000 | 9.8, 0 | .996 (.986 to .999) | 62% |
| 1,000 | 10.1, 1.0 | .946 (.852 to .998) | 22% |
| 2,000 (with covariate effects) | 21, 2.1 | .936 (.877 to .988) | 2% |
| 5,000 | 50, 0 | .999 (.997 to 1.000) | 71% |
| 5,000 (`ey1` = .04) | 100, 5 | .970 (.947 to .988) | 0% |

(1,500, 1,000, 1,000, 800 and 800 draws.)

One fit through `omitted_variable_bounds`, 6 and 0 outcomes, `ey1` = .0119, cf_y = cf_d = .1: `ci_lower` is -.001115, -.000993, -.000719, -.000263 at levels .90, .95, .975, .99. `robustness_value_ci` rises with the level from .95 on: .0869, .0866, .0889, .0957. It should fall.

**Size.** In the first row's law, the .99 limit lies inside the widest limit at a lower level by at most .43 standard errors of the end, and by a median of 0 to .03.

**When the level order breaks.** On a grid of the formula (two curves driven by N outcomes, levels .80 to .995), the smallest r with a reversal is .95 at N = 5, .97 at 10, .98 at 20 and .999 at 50.

**When the strength order breaks.** Both q and b are linear in the strength, and |r| <= 1, so the half-width falls no faster than q rises. A reversal therefore needs q > b, that is z se(b)/b > ln 2. If the outcomes alone drive se(b), that is fewer than about 1.4 outcomes in total at .95 and 2.8 at .99. Poor overlap can also cause it. In practice it is a curiosity. On one split the distance is convex in the strength and the start is below the null, so the robustness value still has one root.

#### Coverage

One-sided coverage of the lower limit of `ey1`. "Old" is the logit scale at the end, "normal" is quantile times se(end), and "nested" is the reviewer's fix in level (the widest half-width over levels .50 up to the stated one).

| law (outcomes) | strength | true end | stated | shipped | old | normal | nested |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9.8, 0 | .105 | .005 | .95 | .925 | .924 | .983 | .925 |
| | .143 | 0 | .95 | .900 | .537 | .986 | .900 |
| | .214 | -.010 | .95 | **.725** | .991 | .991 | .768 |
| | .214 | -.010 | .99 | **.789** | .999 | .999 | .791 |
| 10.1, 1.0 | .204 | -.010 | .95 | **.755** | .985 | .985 | .755 |
| 21, 2.1 | .206 | -.010 | .95 | .852 | .969 | .969 | .852 |
| 50, 0 (n = 5,000) | .214 | -.010 | .99 | .894 | .998 | .998 | .896 |
| 100, 5 (n = 5,000) | .299 | -.020 | .95 | .920 | .965 | .965 | .920 |
| the same, `supported` fits only | .299 | -.020 | .95 | .929 | .969 | .969 | not read |

(Monte Carlo error about .01.)

So the repair covers less than the rule it replaced in part of this region, by up to .27. The old rule fails elsewhere: .47 to .66 where the true end is near 0.

**Why.** With one source of variation, the end is psi - k sqrt(psi) for some k. Its first derivative vanishes when b = 2 psi, so se(end) falls to near 0 there. The joined rule becomes |d - q|, which passes through 0 near that point. The rule matches z se(end) only to first order, and there the first-order term is itself near 0. The asymptotic argument still holds at a fixed law with se(end) > 0.

#### Why major and not blocker

- The large losses sit where the true end is below 0. A lower limit for a risk then says "down to 0" either way. For an end above 0 the shipped rule covers .92 or more at .95.
- Every fit in the first three rows read `experimental` (one of 1,000 excepted). Among `supported` fits of the last law no level reversal occurred, and the lowest coverage was .91 at .95 (strength .398, where the old rule covers .915 and nesting does not help either).
- Part A licenses nothing new, and the committed studies' laws are not of this kind.

It is not less than major, because the documentation is wrong for these fits. `docs/technical-reference/inference.md` says that with about 6 outcomes in an arm "a 95% limit can therefore cover near 90%", and `docs/user-guide/sensitivity.md` says a limit held "in as few as 90% of samples". Here it is 73% with 10 outcomes in the arm itself. If Part B licensed a row that admits such a fit, this would be a blocker. Its floor on the smallest arm event count would keep them out.

#### Is outward nesting a sound fix?

It is valid but not sufficient. It only moves limits outward, so it cannot lower coverage, and at a fixed law with b > 0 it is inactive in the limit, so Theorem 4 still applies. But it repairs only the order of the levels. Coverage goes from .725 to .768 in the worst cell and from .755 to .755 in the next, because the limit is too narrow at every level at once.

**Smallest sound fix.** Where r > 0, floor the half-width at the estimate's own multiple carried to the end:

    half-width = max(sqrt(d^2 + q^2 - 2 r d q), d se(end) / se(psi))

- The floor has the same first-order term, z se(end), so the asymptotic claim is unchanged.
- At zero strength it equals d, so the agreement with `ci` holds.
- It is convex in the strength, so the robustness value keeps one root.
- It removed every level reversal on the formula grid (N = 3 to 100, r = .5 to .999).

| law | strength | stated | shipped | with the floor |
| --- | ---: | ---: | ---: | ---: |
| 9.8, 0 | .143 | .95 | .900 | .966 |
| | .214 | .95 | .725 | .978 |
| | .214 | .99 | .789 | .997 |
| 10.1, 1.0 | .204 | .95 | .755 | .949 |
| | .272 | .95 | .887 | .891 |
| 100, 5 | .299 | .95 | .920 | .949 |
| | .398 | .95 | .885 | .896 |

It does not repair the .272 and .398 cells, where the normal limit fails as well (.682 and .889). Limit the floor to r > 0: with r <= 0 nothing cancels, and it would only widen the other end on rare outcomes. I tested the floor on lower ends only, and on these laws only. It would need the paired check of the registered studies again. No proof of strict level order was attempted; the grid is the evidence.

If the rule is kept instead, the least acceptable change is to state the .73 case and its condition on both pages, and to add this law to the diagnostic. Add the reviewer's two inputs as tests in either case. The strength one should assert the condition q <= b, not strict order.

#### Known before?

In part. `impl-review-b.md` recorded as "not a finding" that a limit need not be monotone in the strength, with the right cause (r near 1 and se(b) above b), and it saw only widening with the level. `plan-review.md` finding 1 saw the rare-outcome loss at r of about .68, with a lowest coverage of .899. Its monotonicity check used means from .05 to .95. Nobody had the level reversal, the case of one arm with almost no outcomes, or coverage near .73. Plan section 4 still lists "monotone" as a property; the test that carries it (`tests/unit/test_moved_mean_limits.py`, `test_the_limits_widen_with_the_level_and_move_out_with_the_strength`) uses fits that cannot break it.

### Finding 3. Cancellation with repeated splits

**Verdict: confirmed as arithmetic. Minor.** The input cannot arise from ordinary repeated fits.

The shipped function on the reviewer's combined errors (psi = .5, b = .1, d = .025678):

| se(b) | r | shipped | direct sum |
| --- | ---: | ---: | ---: |
| 2^-16 | -4.1e3 | .0770691 | .0770691 |
| 2^-24 | -1.0e6 | .0770642 | .0770648 |
| 2^-28 | -1.7e7 | .0767456 | .0770648 |
| 2^-30 | -6.7e7 | .0796722 | .0770648 |
| 2^-34 | -1.1e9 | 0 | .0770648 |
| 2^-40 | -6.9e10 | 0 | .0770648 |

The reviewer's r of about -2^36 is right. The loss needs |r| above about 1e7. The relative error of the square is about 1e-16 r^2.

**Can real splits come near it?** I found no way. The median is 1-Lipschitz, so |r| is bounded by the largest per-split product of the two errors (displacement included) over the product of their medians. That ratio does not grow as the strength goes to 0. For |r| = 1e7, the majority of splits of one data set must have a bias error 1e7 times smaller than another split's.

240 repeated cross-fits (60 each of four designs: 5 or 7 splits, n = 300 to 1,000, logistic and tree outcome models, common and rare outcomes), both arm means, both ends, strengths 1e-18 to .7:

- For strengths of 1e-14 and up, r lay in [-.983, .981]. At 1e-16, rounding alone gave values from -3.1 to 2.9, which is harmless because q is then about 1e-17.
- No half-width was 0. The largest relative gap from the direct sum at strengths of 1e-8 and up was 3e-16.

**Is the direct sum the right fix?** Yes. For r < 0 all three terms are nonnegative, so nothing cancels. On 100,000 random inputs with r from -1e-3 to -1e9, its largest relative error against 80-digit arithmetic was 2.2e-16. The shipped form was wrong by a factor of up to 16. The two forms agree at r = 0, so the switch makes no jump.

**Smallest fix.** At `_limits.py:149`: use `d^2 + q^2 - 2 r d q` when `correlation < 0`, and the present form otherwise. Add the five-split input as a test. It is a two-line change that cannot move an ordinary limit, so it is worth making with the fix of finding 1.

**Known before?** No. `impl-review-a.md` checked tiny strengths on one split and found no cancellation there, which is right.

### Finding 5. Withheld draws in the diagnostic

**Verdict: confirmed. Minor.**

The path is as described. `half_widths` (`tests/diagnostics/x326_moved_mean_limits/run.py:111-144`) never reads `estimate.inference`, and `one` counts every draw. The package takes the identity path for such an estimate (`omitted_variable.py:3987-3990`). On seed 713 of the rarest law, `ey0` has no outcome and `SensitivityBounds.ci_lower` raises `CapabilityError`.

**Count.** `reading.csv` holds only the mean event count, so I redrew the data from the diagnostic's own seeds. The mean counts equal the committed ones for all four laws.

| law (n, draws) | mean outcomes, rarer arm | draws with a constant arm |
| --- | ---: | ---: |
| 2,000, 3,160 | 374.6 | 0 |
| 2,000, 2,800 | 36.5 | 0 |
| 1,000, 3,840 | 38.1 | 0 |
| 1,000, 3,680 | 5.7 | 11 (.30%), all in arm 0 |

The reviewer's estimate was about 9. Only `ey0` in the last law is affected; `ey1` never has an empty arm.

**Effect.** I refitted all 3,680 draws of that law. The replay matches every committed coverage to the four digits stored. Without the 11 draws:

- the largest change of any coverage, over all rules, ends, strengths and both levels, is .0030, and .0029 for the shipped rule at .95;
- the affected lower limits all cover, and the upper ones mostly miss, so lower cells fall by up to .0002 and upper cells rise by up to .003;
- the lowest .95 coverages go from .9005, .8777, .8549, .8957, .9052 to .9005, .8803, .8545, .8957, .9052 (old, normal, transport, symmetric, shipped).

The published row "1,000 | 6 | .905 | .901" does not change, because both minima are cells of `ey1`. The ranking of the rules does not change. "Material relative to some of the reported differences between rules" is true of single cells (.003), but not of any statement that rests on them. The 109 fits marked `sparse_arm_plugin` keep a reported interval, so they belong in the denominator.

**Smallest fix.** In `one`, skip an estimate whose status is in `UNREPORTED_INTERVAL_STATUSES`, store the count used for each row, and say in the module docstring that 11 draws of `ey0` are withheld. `_lowest` in `tests/unit/test_x326_moved_mean_limits_reading.py` multiplies by `draws`, so it must read the new count, and `LOWEST` changes for the normal rule (.880) and possibly the transport rule. The inference page needs no new number. The package-equality test the reviewer asks for exists on two draws (`test_the_joined_rule_is_the_packages_limit`).

**Known before?** No note or review of this row mentions it.

### Limits of this check

- The coverage probes use in-sample logistic fits, two covariates and `ey1` lower ends. By symmetry the upper end is the affected one when the outcome is near 1; I did not run that.
- I did not look for the case in stratum, regime or learned-rule values, which share the code.
- The bound on |r| in finding 3 is a short argument plus 240 fits, not a full proof for every variance rule.

## Check of findings 2, 4, 6 and 7

Checked at cleverly-tmle `e9bc7c70` (change `2239d922...e9bc7c70`). Nothing was edited in any repo. No study or suite was run.

| finding | verdict | reviewer | this check | known before |
| --- | --- | --- | --- | --- |
| 2. the audit marks two studies current | partly confirmed | blocker | **minor** | no |
| 4. the probe's decision cannot be checked | partly confirmed | major | **minor** | the evidence was known and stored; the gap was not named |
| 6. zero-strength equality without its level | confirmed | minor | **minor** | half: a review named it on another page |
| 7. same-cell regression not disclosed | confirmed | minor | **minor** | the plan knew it and says the docs state it; they do not |

No finding shows a wrong result or a verdict that should change.

### Finding 2. Partly confirmed, minor

**True**

- `ovb-limit-default-level` and `learned-rule-ovb-limits` stay in `CURRENT` (`tests/studies/evidence/asymmetric_audit.py:229-231`), reason "run under the shipped intervals". The comment at `:164-165` defines `CURRENT` as rows that "already hold the shipped interval". After this change that is false for their binary-mean ends.
- `screen_row` returns before it loads anything (`:1121`). Probe: with both studies' row files absent it still returned `current` and 0.0.
- `asymmetric-audit-screen.csv:128,180` therefore says `current`, 0.0. The paired probe measured changes up to .0075 (two-sided, gated cells) and .0104 (one-sided).
- `docs/technical-reference/method-evidence/ovb-limit-coverage.md:20-21` says the interval audits "judge the committed rows under the shipped rule". This change made that false for the binary means (`O1_ey1`, `O3_coin`, `O5_plus1`). `interval_audit.py:844-856` reads them on the logit scale at the end, the replaced rule. Lines 17-19 of the page, edited here, state the new rule just before.

**Not true, or without effect**

- This is not a gate passing for the wrong reason. The screen covers MOVER differences and the skew-widened t only (module docstring). It never judged a logit-scale mean.
  - Probe: with both studies taken out of `CURRENT` and their rows present, it asks for refits of 13 and 12 groups. One is a binary-mean end (`S7_optimal_upper_upper_scale`, a necessity cell); the rest are contrasts, continuous means and other ends. Both studies then read `refits`, for lack of refit records and not because of this change.
- The gate for this change is `tests/canonical/recorded-before.md` with `tests/unit/test_recorded_before.py`. Both studies have a row and a page note there, and both say that the run used the old rule.
- `CURRENT` together with a ledger row is the normal state: 22 of the 71 `CURRENT` studies have one, 20 of them from earlier changes.
- The recorder version (`asymmetric_refit.py:118`) changes no verdict. Records of these ends carry scale `range_logit`, which is not in `NEW_SCALES`, before and after the change. Their stored limits in `asymmetric-refit/ovb-limit-coverage/` are the old rule's, and version 2 does not say so.
- `ovb-limit-coverage` gates the end plus or minus 1.96 SE, which did not move.

**Who is misled.** Someone who reads the screen or `CURRENT` alone would think that the two runs measured today's limits, with zero change. A reader of the `ovb-limit-coverage` page would think that its binary-mean rows were re-judged under the new rule.

**Known before.** No. The first implementation review noted that `range_logit` is outside `NEW_SCALES` (its F5) and had an earlier sentence of the same page corrected (its F7). Neither review named `CURRENT` or lines 20-21.

**Smallest fix**

1. Page, lines 20-21: say that the audits read a binary mean on the logit scale at the end, the rule before #1310, and that the paired probe of `ovb-limit-default-level` covers the new rule on the same laws.
2. Two reason strings: "run under the intervals shipped at 3c19a0c6; the limits of a binary mean changed in #1310, see recorded-before.md" (and `80da1a41`). Refresh the two rows of the csv.
3. One sentence at `:164`: `CURRENT` speaks of MOVER, the logit interval and the skew-widened t; the ledger dates later changes.

A new disposition and new refit records are not needed.

### Finding 4. Partly confirmed, minor

**Where the evidence is**

- cleverly-tmle holds the conclusion only: `recorded-before.md:58,142` and the two page notes. They link no evidence.
- The plans repo holds per-cell results in `rows/X326/evidence/paired-{d,lr}-{primary,prop}.csv`, with the probe and reader scripts. Columns: committed coverage, N, probe draws D, change, sum, 99% interval. The reviewer saw the diff only.
- Not stored: gain and loss counts, a gate column, study D's paired level gain, and the per-draw probe rows. The reader opens `/tmp/probe/*.parquet`, which no longer exists.

**The decision recomputes, and it holds**

I recovered the discordant draws from each interval's width and read each gate from the study code.

| gate | cells | intervals outside | tightest cell | margin |
| --- | ---: | ---: | --- | ---: |
| study D, .95 limit, [.92, .98] | 40 | 0 | `S7_optimal_upper__default` .9316 to .9419 | .0116 |
| study D, .975 limit, floor .955 | 40 | 0 | `S7_optimal_upper__measured` .9607 to .9706 | .0057 |
| study D, .85 limit, below .92 | 20 | 0 | `S1_value_lower__measured`, upper .8644 | .0556 |
| study D, .995 limit, above .98 | 20 | 0 | `S7_optimal_upper__measured`, lower .9894 | .0094 |
| study D primary, two-sided, read against [.92, .98] | 16 | 0 | `S3_value_lower` .9303 to .9502 | .0103 |
| learned-rule primary, two-sided, the same | 10 | 0 | `S6_value_upper` .9457 to .9678 | .0122 |
| learned-rule calibration, [.92, .98] | 14 | 0 | `S5_z0_upper__declared` .9306 to .9570 | .0106 |

- **Study D's primary phase was read.** The reviewer asks for its own check; `paired-d-primary.csv` is that check.
- **Paired counts.** The interval uses the variance of the paired differences, so it does tell 4 against 0 from 24 against 20 (`paired_read.py`). In study D's property cells there are at most 10 discordant draws in 1,000, nearly all gains. The reviewer's 44-draw case does not occur in any gated cell.
- **Shared draws.** The interval ignores the overlap with the committed run. That is conservative: the covariance of old coverage and change is -(losses x (1 - c) + gains x c)/N, never positive. On the S7 cells including it narrows each side by at most .0002.
- **Independent replay.** I refitted 1,000 committed draws of the S7 cell, the tightest one. Estimates and standard errors equal the committed rows exactly. All 8 readings (four ends, .95 and .975) match the csv to four digits, with 0 to 6 gains and 0 losses.
- **Stress test.** I added separate exact 99% bounds for committed coverage, gains and losses, far stricter than any project rule. Two of 160 gated readings then graze an edge: `S7_optimal_upper__measured` at .975 (.9549 against .955) and `S5_z0_upper__declared` (.9192 against .92). The decision rests on the plan's interval, which is already stricter than the project's rule.
- The level gain is not in the csv. The second implementation review reports a least mean gain of .015. I did not recompute it.

**Do the rules require more?** No. `method-benchmarking.md`, "When a study reruns", asks for a few hundred paired draws and the shift added to the committed statistic. A rerun follows only if the projected value fails. The ledger asks for "a paired probe and its reading". Neither asks for committed counts or a test. No escalation was due, since no interval crossed an edge.

**Known before.** The second implementation review reran the reader, got the csv files back exactly, and had the .85 and .995 levels added. It did not name the missing counts or the missing link.

**Smallest fix.** Add gain, loss and gate columns to the four csv files, and the level gain for study D. Copying them beside the diagnostic in cleverly-tmle and naming the path in the two ledger rows would let a reader of that repo check the claim. A test is optional.

### Finding 6. Confirmed, minor

- `docs/technical-reference/inference.md:174-175`: "At no confounding the omitted-variable limits are the estimate's `ci`." No level is given. The default is `level=0.95`, one-sided (`src/cleverly/sensitivity/omitted_variable.py:3643`), and `ci` is two-sided 95%.
- Probe, one in-sample fit, `ey1`, both strengths 0:

| reading | lower | upper |
| --- | ---: | ---: |
| `ci` | .54400 | .60586 |
| limits, default level .95 | .54906 | .60097 |
| limits, level .975 | .54400 | .60586 |

- The display at `:186-201` also omits the stopping margin, which the code adds outside the root, and the median rule over repeated splits. With repeats and a stopping rule the limits can be wider than `ci` at zero strength.
- Mitigation: the display itself is right for one split without a margin, since `d` is defined by the one-sided limit. The level is stated correctly in `validation-methods.md` (1369-1371 and the passage near 2205), in the user guide (`sensitivity.md:176-181`) and in the `_limit` docstring.

**Known before.** The sentence predates this change, which reworded it. The first implementation review found the same gap on `validation-methods.md` (its F8), and only that page was fixed.

**Smallest fix.** "At no confounding, on one split, the limits at `level` $1 - \alpha/2$ are the estimate's `ci`." After the display add: "This is the limit on one split without a stopping rule. A stopping margin is added outside the root, and repeated splits combine each part by the median rule." Link the repeated-split section.

### Finding 7. Confirmed, minor

Both pairs are in `tests/diagnostics/x326_moved_mean_limits/reading.csv` (lines 64 and 76), n = 1,000, about 6 events, 3,680 draws, lower limits at .95:

| end | multiplier | old rule | new rule | change |
| --- | ---: | ---: | ---: | ---: |
| `ey0` | .1054 | .9647 | .9250 | -.040 |
| `ey1` | .2739 | .9378 | .9052 | -.033 |

- `inference.md:203-217` compares the lowest coverage of each rule (.905 against .901) and does not say that the minima fall in different cells. They do: .9052 is `ey1` at .2739, .9005 is `ey1` at .1054. A reader would conclude that the new rule is at least as good everywhere.
- The loss is not confined to the rarest law. With 37 to 38 events the largest same-cell losses are .018 and .020, and 7 of 40 cells lose more than .005. There the new rule still covers at least .939. With 375 events the largest loss is .002.
- The choice of rule stands: the old rule's worst cell is .848 and the new rule's is .905.

**Known before.** Yes. `plan.md:136-137` gives these numbers and says "The docs say so". No doc page does, and no implementation review caught it.

**Smallest fix.** One sentence after the table: "Each column is the lowest over 20 limits, and the two lowest are not the same limit. In one limit the new rule can cover less: with about 6 outcomes, .905 against .938 and .925 against .965."

### Order of work

All four are text or csv changes. No rerun, no code change in `src` and no new probe is needed for them.
