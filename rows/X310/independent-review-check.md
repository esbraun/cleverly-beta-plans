# X310: check of the independent review

Ten findings of [independent-review.md](independent-review.md), checked in two parts against the code: no blocker, 2 major (5 and 6), 4 minor (2, 4, 7 and 9), 4 nits (1, 3, 8 and 10). The change opens none of the holes in findings 1 to 4; they are older.

**Before the PR:** settle 5 and 6, and fix 2, 4, 7 and 9.

# Part A: findings 1 to 4

Code: cleverly-tmle `4860e529`, the change since `b10cc1be`. "Before" is the merge base, run from an archive of its `src`.
Method: the code, and small real fits through the public calls (Python 3.13; `make_binary_outcome`, n = 600, linear and logistic learners; the law of `G44.law_d`, n = 2,000). No study and no test suite was run.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| 1 | a refit with `FitSplits` passes the refusal | confirmed as a bypass; no supported label comes of it | blocker | **nit** | in part: built and tested on purpose, not listed in section 9 |
| 2 | `retarget` reports a supported pooled estimate from two-fold nuisances | confirmed | blocker | **minor**, older defect | no; review m1 looked at retargets of a frozen refit only |
| 3 | longitudinal keys count copies and collapse mixed counts | partly confirmed: the key does, but no public call gets a label from it | blocker | **nit**, latent, older | yes: "`LTMLE` refits are not affected" (`fold-axis-review.md:91`) |
| 4 | equal `frozen_seeds` pass the duplicate-split check | confirmed | blocker | **minor**, older defect | no; the row's files say that only a hand-built `frozen_folds` reaches copies |

No blocker and no major. The change opens none of these four holes. Before it, the point fits of findings 1, 2 and 4 read `supported`, and nothing was refused (the forest case of finding 2 was not run there).

**How public the calls are.**

| name | where it is documented |
| --- | --- |
| `TMLE.refit`, `TMLE.retarget` | public methods with full docstrings. `cleverly.estimators.TMLE` is on no API page. `docs/architecture-invariants.md:813` describes `retarget` for developers |
| `refit` of the longitudinal engines | public, with a docstring. It is inherited, and the page template leaves inherited methods out |
| `frozen_folds`, `frozen_seeds` | in the docstrings; in the user guide and release notes for `StructuralNestedMean` only. `cv-tmle.md:838` describes a frozen refit |
| `FitSplits` | in `crossfit.__all__`, but not exported from `cleverly.learners` and in no page. Its docstring says that it is for a refuter's refit |

A study user (`CausalStudy ... .estimate()`) meets none of these. An engine user can.

## 1. A refit with `FitSplits` passes the refusal

**Confirmed. Nit.** `tmle.py:4165` and `longitudinal/estimator.py:11221` lift the floor on the type alone.

| call, two folds | `TMLE` | `LTMLE`, `SDR` |
| --- | --- | --- |
| `fit(n_folds=2)` | refused | not run here |
| `refit(frozen_folds=(split,))` | refused | refused |
| `refit(frozen_folds=FitSplits((split,)))` | .158896, SE .038731, **experimental**, `single_split_folds=2`, "The fit's split has 2 folds; the nearest row's study measured no fewer than 5" | runs, **experimental**, no key |
| the same before the change | `supported` on `T02.binary`, with or without `FitSplits` | runs, experimental, no key |

**Reading.** The review is right that the call returns a whole result with an interval. It leaves out that the label is experimental, and that the summary prints "Out-of-fold predictions: 2 folds". Refitting that `TMLE` result again meets the floor. The user must import an undocumented type from `cleverly.learners.crossfit` whose docstring says what it is for. That is a deliberate step, like setting `_exempt_fold_floor`.

`StructuralNestedMean` already did the same at the merge base with a private `_FitSplits`. A refuter's splits need the exemption, because slicing can empty a fold.

**Known.** The test at `test_few_folds.py:121` states the choice. Section 9 of the registration plan does not list it.

**Smallest fix.** Rename it `_FitSplits` and take it out of `__all__`, as in `structural.py`. No separate execution path is needed. The present tests cover the behaviour. Optional, and older: the summary note says "The fit asked for 5 folds and used 2, because the rarest group or the cluster count allowed no more", which is false for a frozen split.

## 2. `retarget` reports a supported estimate from two-fold nuisances

**Confirmed. Minor, older defect.** `retarget` classifies the receiving estimator (`tmle.py:9100`, `:9150`) and never reads `nuisance.folds`.

I retargeted the cached nuisances with a pooled `TMLE(n_folds=5)`:

| nuisances from | ate | SE | label now | label before |
| --- | ---: | ---: | --- | --- |
| a two-fold fit with fold targeting and fold evaluation | .159666 | .038269 | **supported, `T02.binary`** | same |
| the same, `ey1`, `ey0` and `rr` | | | supported, `T02.binary` | same |
| one draw of a two-fold fit with three repeats | .173753 | .038193 | **supported, `T02.binary`** | same |
| an in-sample fit with random forests | .226367 | .021506 | **supported, `T02.binary`** | not run |

- T02's label does come back, also through the estimator of a stored five-fold result. No refusal fires.
- The first estimate is, to every digit printed, what `TMLE(n_folds=2)` gave before the change. That fit is now refused.
- The last row is the worst one, and the review does not name it. The in-sample fit itself reads experimental, because forests are outside the Donsker classes. The retarget removes that warning.
- Controls: the fold-targeted fit's own estimator gives `T04`, which measured two folds. A pooled `n_folds=2` estimator gives experimental.
- One draw of a five-fold, three-repeat fit, retargeted by its own estimator, reads `T05.binary`, which measured the median of three. This part of the finding is right too. The library's own sweeps do this on every draw and then combine them, so the label belongs to their combined answer.

**Reading.** The number is right for the nuisances given, and the label is wrong. The user must pass the nuisances of one fit to the estimator of another. Every caller in the library passes a fit's own. So a normal user does not reach it. I still would fix it now: the change makes the label carry the measured count, and this is a public call where it does not.

**Smallest fix.** In the public `retarget`, before the classification, compare `nuisance.folds.n_folds` with `self._realized_splits(data)[0]`, a count or a tuple of counts. Raise a `DataError` when it is not among them. The targeting scheme needs no check, since the nuisances do not depend on it.

I tried this check by patching the method. It stops the first and the last row of the table. `truncation_curve()`, `evalue()` and `omitted_confounding()` still ran on fits of these kinds: in sample, five folds, five folds with three repeats, fold-targeted at two folds, an exempt frozen refit, frozen splits of 5 and 10 folds, and a replicate design capped at two folds. On a two-phase fit the first two ran, and the third is refused there by a rule of its own.

A check on the count does not catch five-fold nuisances from another split or another learner. The docstring should say that the nuisances must come from this estimator's own fit.

**Test.** Fold-targeted two-fold nuisances, one two-fold draw, and in-sample nuisances under a pooled five-fold estimator each raise. The three sweeps still run on a fold-targeted and on a mixed frozen fit.

## 3. Longitudinal keys count copies and collapse mixed counts

**Partly confirmed. Nit.** The key is built as the review says (`longitudinal/estimator.py:8414`). The harm it claims does not happen.

`LTMLE` on G44's law, five folds, three repeats. `SDR` gives the same labels.

| call | labels |
| --- | --- |
| `fit(repeats=3)` | supported, `G44.law_d.tmle`, `outer_folds=5, repeats=3` |
| `refit(frozen_folds=(A, A, B))` | **experimental, no key**: "This estimate was built outside a classified fit." |
| `refit(frozen_folds=(A, A, A))` | experimental, no key |
| `refit` with 5, 10 and 10 folds | experimental, no key |
| `refit` on three distinct splits, or a plain `refit` | experimental, no key |
| `refit(frozen_seeds=(17, 17, 23))` | experimental, no key |

The labels are the same before the change. `_refit_template` sets `_record_support = False` (`:11090`), so no longitudinal refit is classified, and only a refit takes frozen splits. `IPSI` has the same base class; I did not fit it.

To see the review's key I set `_record_support = True` by hand on the refit's copy. Then (A, A, B), (A, A, A) and (5, 10, 10) all read `G44.law_d.tmle` with `outer_folds=5, repeats=3`. So the review read the key right and missed the switch that keeps it from use.

**The statistics are as the review says.** The contrast of (A, A, B) is that of (A, A, A), -.051635, with the same SE, .026881. The refit does report this interval, labelled experimental.

**The point engine** does record a refit's label, so it needs the check, and has it: (A, A, B) reads experimental with `copied_splits`, and (A, A, A) reads the row of one split.

**An ordinary fit can also hold copies**, when few clusters admit few partitions: five clusters admit one five-fold split. The one clustered G44 row, `G44.law_c`, covers from its measured 800 clusters up, so by the code it cannot match. The point engine makes the same count: `TMLE(n_folds=5, repeats=3)` on five clusters holds one partition three times and keys `repeats=3`. It reads experimental on the dependence axis.

**Smallest fix.** None is needed before the merge. If wanted, move the count of `TMLE._realized_splits` to a function in `learners/crossfit.py` over the realized splits and use it in both engines. The more useful test pins what protects users: a longitudinal refit on (A, A, B) and on mixed counts reads experimental with no key.

## 4. Equal `frozen_seeds` pass the duplicate-split check

**Confirmed. Minor, older defect.** `_realized_splits` (`tmle.py:8008`) returns the declared `repeats` when no folds are frozen.

`TMLE(n_folds=5, repeats=3).refit(data, frozen_seeds=...)`:

| seeds | distinct splits | ate | SE | label now | same splits as `frozen_folds` |
| --- | ---: | ---: | ---: | --- | --- |
| 17, 18, 23 | 3 | .154268 | .038417 | supported, `T05.binary` | supported, `T05.binary` (the shipped test) |
| 17, 17, 23 | 2 | .153269 | .038404 | **supported, `T05.binary`** | experimental, `copied_splits` |
| 17, 17, 17 | 1 | .153269 | .038373 | **supported, `T05.binary`** | supported, `T02.binary` |

- Before the change all three seed fits, and both fits on copied folds, read `T05.binary`. The change closed the folds route and left the seeds route.
- With two folds the refusal is right: 17, 17, 17 is refused, because it reads the drawn splits. 17, 17, 23 runs and reads experimental.
- With all seeds equal the wrong row is named, but the fit is a five-fold single split that `T02.binary` covers. Only partial copies get a label that nothing supports.

**Reading.** The user must type the same seed twice in a list meant to hold one seed per repeat. Nobody gains by it, and the interval is that of a sound split. It is minor and not a nit because `cv-tmle.md:838-840` says that a frozen refit counts distinct partitions "among its frozen folds" and that copies beside other splits match no row. A reader will take that to hold for seeds too.

**Known.** No. `fold-axis-report.md` and `fold-axis-review.md` (R1) both say that only a hand-built `frozen_folds` reaches copies. That is wrong.

**Smallest fix.** Refuse a repeated seed without `frozen_folds` in `TMLE._refit_estimator`, as `StructuralNestedMean` does already (`structural.py:2738-2747`), with the same message. It is simpler than drawing the splits again for the key, since a two-phase fit draws its splits by another rule. The longitudinal engines can share it for consistency, though no label depends on it there.

I tried this by patching: 17, 17, 23 and 17, 17, 17 are refused, 17, 18, 23 is unchanged, three distinct frozen splits under one learner seed still run, and `refute()` on a five-fold fit with three repeats still runs.

**Test.** Those four calls.

## Not checked

`IPSI` fits, a saved and loaded result, and the shipped tests under the tried fixes. The environment has no dataframe library, so I used pandas, polars and pyarrow from a scratch folder.

# Part B: findings 5 to 10

Code: cleverly-tmle `4860e529`, the change since `b10cc1be`. Row files: `rows/X310`.
Method: derivations, the stored readings, and small probes through the shipped functions. No study and no full suite was run.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| 5 | support at larger fold counts lacks its justification | partly confirmed: the written reason is too strong; the blip reversal does not contradict the rows | blocker | **major**: text, and one open decision for `G66` | the reason, yes (accepted in plan review 2); the `G66` decision, yes, open |
| 6 | the shipped `TMLE` interval fails the plan's agreement check | confirmed | major | **major**: run it, or record a decision and limit the text | the numbers, yes; no recorded decision to depart from the rule |
| 7 | the published results cannot be reproduced from the repo | confirmed as a state; mostly planned and gated | major | **minor** now; the listed parts must land before the PR | yes, except the three gaps below |
| 8 | the blow-up test's maximum is a grid search | confirmed; no effect | major | **nit** | no |
| 9 | the reader accepts extra draws and a wrong repeat count | confirmed; the driver cannot produce either | major | **minor**, fix before packaging | no |
| 10 | 0.945 assumes a centered normal error | confirmed | minor | **nit**, text | yes: the plan says "about" and that not all intervals are Wald |

No blocker. Findings 5 and 6 should close before the PR. Finding 5 can close with text and a written decision. Finding 6 closes best with the declared run.

## 5. Support at larger fold counts

**Partly confirmed. Major.** `cv-tmle.md:801-808`, `_support.py` (comment on `SINGLE_SPLIT_FOLDS`).

**The stated step is not valid as written.** "More folds train on more units, so the second-order remainder does not grow" needs two assumptions that the page does not state:

- Each learner's error does not rise with the training size. This can fail for a learner that changes its selection. The reviewer's example is right.
- The fold fits depend little on any one row. This matters when the fold count grows with n, because the training sets then nearly coincide.

**Sources.**

| source | what it supports |
| --- | --- |
| Chernozhukov et al. (2018), Remark 3.1, which the row cites | K has no first-order effect under conditions with K fixed. Four or five folds did better than two in their examples. It gives no result for K near n |
| Velez, "Debiased Machine Learning with Many Cross-Fitting Folds" (arXiv 2411.01864), which the row does not cite | Theorem 3: first-order validity for any K from 2 to n, leave-one-out included, under the rate condition and algorithmic stability (Assumption 3). Theorem 5: second-order bias, and under a further condition the mean squared error, fall as K grows, for a scalar estimand and first steps with a linear expansion |

I read the second source through a page-reading tool, not line by line. Read it first-hand before the page cites it.
It covers an estimator that solves the pooled moment equation, not a TMLE, so the page must say that pooled targeting is taken to behave the same way.
Its footnote 2 says that the ordering can fail in small samples. It also says that stability is not known for deep networks.

So "at least the measured count" is defensible as an asymptotic statement for stable learners. It is not a finite-sample guarantee.

**What is licensed.** `MEASURED_FOLDS` has no value above 10, so every label above ten folds rests on the argument alone. A plain ATE fit with n = 120 and logistic learners reads `supported` from `T02.binary` at 5, 10, 40 and 120 folds. Leave-one-out is therefore licensed, for any learner. The label already says that the rate condition is the analyst's to check. It does not name stability.

**Main was broader.** Before the change no single-split key held a fold count. A fit at any count from 2 to n read its row's label. The change removes labels and adds none above the measured counts. That is why this is not a blocker.

**The blip reversal.** `blip:cs`, A1 intercept, 48,000 draws:

| folds | SE ratio | coverage | variance of z against ten folds |
| ---: | ---: | ---: | ---: |
| 2 | 1.012 | 0.9246 | -0.027 |
| 5 | 0.998 | 0.9197 | -0.0004 |
| 10 | 1.002 | 0.9187 | |

- **The direction matters.** An interval that gets wider or more conservative with more folds cannot make an upward label unsafe. This one goes the other way: more folds cover 0.006 less. So the reversal is on the side that counts.
- **The size is small.** It is 2.7%, inside the study's own 4% margin. `ordering_reversed` allows no margin between five and two folds, and 4% between ten and five.
- **It is not about any `G66` row.** Those rows were measured at 10 folds, and one at 5. None is licensed from two folds. Between five and ten folds, `blip:cs` passes the excess gate on every coefficient, and A1 differs by 0.0004.
- **It does not show a growing remainder.** The two-fold error variance is 1.14 to 1.28 times the ten-fold one on every coefficient. The estimate improves with more folds. The reversal is in the studentized error.
- The A1 shortfall at n = 500 is present at every fold count. The row diagnosed it as fading with n.

The eight settled cells agree with the transfer from five to ten folds: the five-fold excess is 0 to 0.03. Nothing tests it above ten.

**Known before.** Plan review 2 (M7) chose the training-size argument as the licence and noted that the readings say "nothing above K = 10". Plan section 5.2 says that a rejection "makes that estimator's axis exact-match". Plan section 1 limits only an *extension*, and the code does that. Registration plan section 0 records the conflict and says that it is settled "before the PR". It is still open. The page does not mention the reversal.

**Options.**

| option | effect |
| --- | --- |
| A. Keep "at least" for all rows. State the assumptions, and that nothing above ten folds was measured. Record why `G66` stays | no label moves |
| B. A, with `G66` exact | follows plan section 5.2 to the letter. A 12-fold blip fit loses its label for a reversal seen only between two and five folds |
| C. "At least", with an upper limit, such as 10 or 20 | removes leave-one-out labels. The limit itself has no evidence behind it |
| D. Exact everywhere | a six-fold fit between two passing counts reads `experimental` |

**Recommendation: A.** The `G66` part departs from the text of plan section 5.2, so it needs a written decision by the owner. If the owner wants that text kept, B is the fallback.

**Smallest fix.** Replace the sentence at 801-803, and its copy in `_support.py`, with: more folds train on more units; under the rate condition, and for learners that are stable to a change of one row, the remainder is then no larger to second order; this is asymptotic; no support row was measured above ten folds; a count near n rests on stability alone. Report the blip reversal on the page. Amend plan section 5.2.

**Test.** A test that no measured count exceeds the largest count the page names. If B is chosen, a `G66` fit at 11 folds must read `experimental`. No unit test can check the asymptotic argument.

## 6. The current standard error of `TMLE`

**Confirmed. Major.** `cv-tmle.md:1121-1135`; registration plan, section 5.

**The rule.** "If the gates of `tmle:cs` and the direction of `tmle:ad` agree, the study stands ... If they do not, `TMLE`'s outcome does not describe the shipped interval. A new declared run of `TMLE` alone is then needed before a refusal can rest on it."

**The condition is met.** With the present standard error, the two-fold excess in `tmle:cs` goes from 0.03 (pass) to 0.07 (defect). The gates disagree, so the plan asks for the run.

**Did the row decide otherwise?** Not in writing. `progress.md` says "The reading of `TMLE` stands, and the results page says so". The plan's section 9 lists its departures and does not list this one. `row.md` records the decision to refuse and does not mention the probe.

**What the probe does and does not settle.**

- *Two folds.* It strengthens the refusal. A new defect in `tmle:cs` and a larger excess in `tmle:ad` both point the same way. No user gets an unsafe result.
- *Five folds, `tmle:cs`.* All 12,000 draws were refitted. The excess is 0.01 and coverage 0.955. This is solid.
- *Five folds, `tmle:ad`.* The page says "five folds pass". The stored excess is 0.011 with a standard error of 0.004, so its upper bound is about 0.02. The probe adds 0.01 on 240 draws, and the page itself calls that too few to read a gate. The sum is probably inside 0.04, but it is not a reading of the shipped interval. The refusal's message rests on this claim when it sends users to five folds.
- *Other support.* `five-fold-cvtmle` ran after the merge that brought in the new standard error, and all its gates pass. It covers GLM learners and one tree learner, not the Super Learner of `tmle:ad`.

**Smallest fix.** One of:

1. The declared `TMLE` run. The plan prices the first look of `tmle:ad` at 43 CPU-hours and both looks at 172. `tmle:cs` is cheap.
2. A dated decision in registration plan section 5 that the refusal rests on the direction, with the page changed to match. The page then says that the declared verdicts of `TMLE` describe the earlier standard error, that the two-fold refusal is the cautious side, and that five folds in `tmle:ad` were not read with the present one.

Prefer 1. The PR waits for briefs 6 and 7 anyway, so the run costs no calendar time, and it keeps the condition that the plan set. Option 2 drops that condition, so it needs an owner's written decision. In either case commit the probe's numbers (`tmle-current-se.json`, which plan section 2 lists).

**Test.** The page's current-standard-error numbers equal that file.

## 7. Evidence that is not in the repo

**Confirmed as a state. Minor now.** `tests/canonical/two_fold/` holds only `pilot/` and `sizing.json`.

**Planned and gated.** The PR is not open. `progress.md` says that it waits for briefs 6 and 7, and registration plan section 8, step 6, puts the final reading, the package and the blip part before it. The page says that the blip reading and two repeated readings are unfinished.

**The two page tables are right today.** I rendered them from `readings/stage-2.json` with the shipped `render`. No line differs from the page.

**Real gaps, which waiting does not close:**

- **No test reads the committed package or the real page.** Every test in `test_two_fold_package.py` uses made-up rows and a temporary page. After the real package lands, a changed number on the page, or a missing package, would fail nothing. Plan section 3 lists these tests ("the page's tables ... equal `reading.json`", "every point value recomputes from the rows"). They are not written.
- **Some page numbers have no artifact, planned or stored.** The present-standard-error numbers are in prose only. The plan names a file for them, and neither repo holds it. The packaging command does not write it.
- **The roadmap item for X310 is missing.** Plan section 1 asks for one that lists the red readings, because the red-cell ledger does not cover a decision study.

**Smallest fix.** Write the tests now against the real paths, so that they fail until the package lands. Do not let them skip when the files are missing. Three are enough: `fill` on the real page finds no stale table; `contradictions` of the committed reading is empty; a cheap subset of point values recomputes from the rows. Add the roadmap item and the probe file. The estimator gaps need only the limits that the page already has.

## 8. The grid in the blow-up test

**Confirmed as mathematics. Nit.** `two_fold.py:430-465`. The largest of 41 values is a lower bound on the maximum inside the set.

**How much it misses.** I compared the grid with 1,201 points at the tables on both sides of each verdict boundary. These were 2,394 tables, at ten draw counts from 4,000 to 48,000, up to 14 values of c at each, and levels 0.002, 0.008 and 0.01.

| quantity | value |
| --- | ---: |
| largest miss | 2.1e-5 |
| the test's allowance | 4.0e-5 |
| tables with a miss above the allowance | 0 |
| tables whose verdict changes | 0 |
| tables whose maximum is inside the set, not at an end | 529 |

**Published verdicts.** The stored readings hold 29 different count triples. The largest miss is below 1e-15, and no verdict changes at any level. Their p-values are far from the levels: the pass p-values are below 1e-7.

**The level holds.** I summed the exact chance of each verdict at the margin over 4,000 nuisance values up to 0.002:

| draws | level | pass side | defect side |
| ---: | ---: | ---: | ---: |
| 4,000 | 0.002 | 0.00130 | 0.00154 |
| 4,000 | 0.008 | 0.00674 | 0.00794 |
| 12,000 | 0.002 | 0.00175 | 0.00192 |
| 12,000 | 0.008 | 0.00735 | 0.00768 |
| 48,000 | 0.002 | 0.00193 | 0.00188 |
| 48,000 | 0.008 | 0.00789 | 0.00780 |

The allowance is owed to the values outside the set, so it does not formally cover the miss. The level could exceed its nominal value by about 2e-5 at most on the tables tried. This is numerical evidence and not a certified bound.

**Smallest fix.** One sentence in the docstring: the maximum is taken on 41 points, and a finer grid moved it by at most 2.1e-5 at the declared sizes. Do not change the declared function after the run.

**Test.** One table with an interior maximum (b = 130, c = 5, 20,000 draws, defect side: 0.011198 on the grid, 0.011214 on the fine one), asserting that the miss stays below the allowance.

## 9. What the reader accepts

**Confirmed. Minor.** `two_fold_run.py:344-364, 388-400, 528-538`. Both inputs were built and read.

| input | result |
| --- | --- |
| both looks complete (6,000 draws), plus one full draw numbered 6,000 | accepted; read on 6,001 draws; the two-fold excess moves from 0.0401 to 0.0395 |
| the same with 3,000 extra draws | accepted; read on 9,000 |
| one extra draw and one missing inside the look | refused |
| a cell settled at its first look, plus one draw | refused |
| a conditional stream with `repeats=1` | accepted; reads `clean: True`, as with `repeats=11` |
| the package test's own fixture | writes `repeats=1` for every stream, and is packed |

**Why minor.** The driver cannot write either input. `plan` stops at the declared draw, and `_fits` gives the conditional stream (2, 11, 11) and nothing else. All inputs must share one commit, and a fit held twice is refused. The published readings are not affected: every cell's draw count in `stage-2.json` is exactly a declared look. The two repeated readings on the page behave as eleven splits do, with an excess of -0.08 to -0.24 and SE ratios up to 1.24. I did not open their rows.

It still matters, because the packaging command reads the last rows with this code, and `clean` decides whether repeats may be recommended.

**Smallest fix.** In `read_cell`, use the frame that `_complete` returns, or refuse any draw at or above `last`. In `_complete`, compare `(folds, split, repeats)` with the declared set from `_fits`. Apply `repeats=1` to the gated, control and reported streams, and 11 to the conditional one. Correct the fixture. The run commit's `read` stays as it is, and the packaging command then checks every row again.

**Test.** One extra draw past the second look, and one conditional stream with `repeats=1`. Each must be refused.

## 10. The coverage reading of the margin

**Confirmed. Nit.** `cv-tmle.md:1050-1052`; the docstring of `two_fold.py` has "about".

The number is right for a centered normal error: 0.9454. Other shapes move it little:

| ten-fold error | coverage change at a variance ratio of 1.04 |
| --- | ---: |
| normal, centered | -0.0046 |
| normal, shifted by 0.5 SE | -0.0050 |
| t with 3, 5 or 8 df, calibrated at ten folds, same shape | -0.0025 to -0.0036 |

Variance added only in rare large errors lowers coverage less. The study has a separate blow-up gate for that, and it reads coverage directly beside a defect.

**Known before.** Plan section 2 says "about", and that the shipped intervals are not all Wald, "so the formula guides the margin and shipped coverage is read directly as well". The page dropped the "about" and the Wald condition. It does keep the coverage clause.

**Smallest fix.** "At 0.04, a Wald interval calibrated at ten folds covers about 0.945 if its error is centered and normal." No test is needed.
