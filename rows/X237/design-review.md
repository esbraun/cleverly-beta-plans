# X237 design review: `in-sample-design-width`

Reviewed at cleverly-tmle `ec370afb`, 2026-12-22, before the declaration. Nothing was edited in either repo except this file.

**Verdict: queue after fixes.** 1 blocker, 5 should-fix, 7 nits. The blocker is a one-line fix. Three fixes change the declaration
(B1, S1 if a cell is added, S3). The laws, truths, controls and verdict code are otherwise sound.

## Pass probabilities

Own code, not `repeated_sizing`. Three readings of the pilot at 20,000 replications a cell:

- *plug-in*: the true SE ratio is exactly what the pilot read;
- *own reading*: the cell's own pilot value with its own sampling error (flat prior), so nothing is borrowed from other cells;
- *shrunk*: empirical Bayes over the 21 cells (mean .9945, spread .0148, heterogeneity Q = 53.9 on 20 df).

| gated cell or group | pilot SE ratio | plug-in | own reading | shrunk |
| --- | --- | --- | --- | --- |
| calibration `products_4k` | .963 | 1.000 | **.965** | .999 |
| calibration `logistic_8k` (2,000 pilot draws) | .975 | 1.000 | **.981** (coverage half .982) | 1.000 |
| calibration `whole_40` | 1.030 | 1.000 | **.981** | 1.000 |
| calibration `narrow_logistic_1k` | 1.030 | 1.000 | **.981** | 1.000 |
| calibration `skedastic_4k` | 1.025 | 1.000 | .994 | 1.000 |
| calibration `confounded_4k` | .973 | 1.000 | .995 | 1.000 |
| calibration `logistic_1k`, `ridge_1k` | .976, .977 | 1.000 | .998 each | 1.000 |
| calibration `confounded_8k` | .996 | 1.000 | .999 | 1.000 |
| calibration, the other 12 | .983 to 1.011 | 1.000 | .9997 or more each | 1.000 |
| **all 21 calibration cells (SE-ratio clause)** | | **1.000** | **.894** | **.999** |
| bias clause, all 21 | at most .063 SD | 1.000 | 1.000 | |
| `label_supported`, `inside_limit` | | 1.000 | .998 for `products_4k` from the pilot; 1.000 from its exact share .9966 | |
| `names_width`, 7 cells | every draw | 1 unless a draw misses | | |
| primary, 3 estimands (93% coverage, bias .1 SD) | | .997 | .997 | |

| control | pilot | must be | power, plug-in | power, own reading |
| --- | --- | --- | --- | --- |
| `ols_tenth` | .901 | below .95 | .99999 | .994 |
| `logistic_tenth` | .887 | below .95 | 1.000 | .9999 |
| `ols_quarter`, `logistic_quarter` | .748, .689 | below .93 | 1.000 | 1.000 |
| `rare_products` | .827 | below .93 | 1.000 | 1.000 |
| `whole_60` | .843 | below .95 | 1.000 | 1.000 |
| `learned_rule` | bias +1.85 SD | above .25 SD | 1.000 | 1.000 |

**All gated cells together:** plug-in .997; shrunk .990; the study's own rule .909 (reproduced: misses .0883 + .0026); own reading
**.886**, below the .90 target. See S2.

## Blocker

**B1. `inside_limit` passes when the library could not read the width.** *Changes the declaration.*
`_fit_replication` sets `inside_limit = not named` (`in_sample_design_width_properties.py:203-206`), and `law.names_width`
(`_design_width_law.py:363-366`) looks only for "The outcome model fits". When the reader raises, `design_width` returns `past=True`
with `unread` set, and the reason starts "The number of columns the outcome model fits" (`_design_width.py`, `states_unread_width`).
I forced that error: `ols_1k`, `whole_40` and `mechanism_4k` all count as inside the limit. In the designs without a gated
`label_supported` cell (`ols_1k`, `ols_4k`, `ridge_1k`, `skedastic_4k`, `narrow_ols_1k`, `mechanism_4k`, `whole_40`) nothing else in the
run would show it. The design test reads one draw of each design, so the event is unlikely. It is a blocker because the gate can pass
for the wrong reason, and the row files could not show it afterwards.
*Fix:* count a draw as inside only when neither `names_width` nor `states_unread_width(reason)` holds, and add a mutation to the design test.

## Should-fix

**S1. The `T12` pair (3 columns, 40 clusters) has no cell that ran on `T12`.** *Changes the declaration if a cell is added.*
`_support_rows.py:9335` gives `T12` the pair, and the comment above it says that a gated cell "ran for a row". Every `whole_40` draw I
read matches `T11.in_sample`. With 3 columns treated whole, 40 and 60 clusters read `T11.in_sample`, and 80 to 160 read `T12`. With site
shares from .1 to .9, 50 clusters already read `T12`. So `T12` uses the pair at about 50 to 149 clusters (above 149, 3 columns are
inside .02), with a normal reference where the cell had a t reference. The nearest reading is pilot 4's `clarm-J100-p1`, 2 columns on
100 clusters: SE/SD 1.048. `test_the_studied_pair_is_the_40_cluster_cell` (test file `:225-230`) checks that the pair is listed, not that
the cell's fits match the rows it licenses.
*Fix:* add one gated cell, 80 clusters treated whole with 3 columns, and assert the matched row of both cells. Pilot it first: at a true
ratio of 1.048 it would pass with probability about .95, not .99. Or remove the pair from `T12`, which moves labels. Decide before the
run, because a cell added later needs a second run.

**S2. The .90 target rests on treating the 21 cells as exchangeable.** *Does not change the declaration unless the result moves a size.*
The spread is real and has known causes. `skedastic_4k`, `whole_200`, `whole_40` and `narrow_logistic_1k` lie 2.6 to 3.9 standard errors
above `1 - d/m`, and `products_4k` lies 1.8 below it. The pooled rule draws each cell's truth afresh from one normal law, so it gives
`products_4k` the same chance as `ols_1k` and never reads that cell's .963. Its .918 is not a floor either: each cell on its own reading
gives .894. At 24,000 replications that becomes .920.
*Fix:* extend the pilot of `products_4k`, `whole_40`, `narrow_logistic_1k`, `logistic_8k`, `skedastic_4k` and `confounded_4k` to 12,000
draws, about half an hour on 4 cores at my timings. If their ratios hold, the own-reading joint for calibration is .988. Add that
product to the design test beside the pooled rule. This is cheaper than raising the replications and catches a real shortfall before a
6-hour run.

**S3. The red-cell reading is incomplete.** *Changes the declaration.* `tests/canonical/in_sample_design_width/regenerate.py:12-27`
says nothing about:
- a red **primary** row (coverage floor, bias, SE sanity for `ate`, `ey1`, `ey0`), though those are gated and other studies declare one;
- a red `by_row_100` or `site_100`: is the .20 cap withdrawn, as the pair is for `whole_40`? Only "does not move to pass a cell" is said;
- a red `mechanism_4k`: the rule that mechanisms are not counted loses its only cell;
- a lost replicate, or a cell above its failure bound.

*Fix:* one line for each.

**S4. The docs section claims more than this study measures.** *Does not change the declaration.* `inference.md`, "Width of an in-sample
outcome model", has no evidence here for:
- **estimands other than the ATE.** The condition reads every point estimand. The study calibrates the ATE only; `ey1` and `ey0` get a
  .90 coverage floor on one law, and ATT, ATC and ratios get nothing;
- **the smallest group's clusters**, replicate-weight units, and a continuous dose with clusters;
- **unequal or weighted clusters.** Every clustered cell has equal clusters of 20 rows;
- **the cap away from 100 clusters**, or with a prior mechanism. The page calls it "a measured size" and does not name the size;
- **"A fitted treatment mechanism hides part of the loss."** `whole_60` has no fitted twin; the figure (.95 against .82) is a planning
  pilot's. All four clustered cells at the limit use the fitted mechanism, the forgiving one, while `T12` also supports a prior one. On
  250 paired draws of `whole_40`, the prior mechanism lowered SE/SD by 3% (99% interval 1% to 5%). That is small at .02;
- **"Each pair is a gated cell of a registered study"**, which is false for `T12` (S1);
- the largest size measured, 8,000 rows, which plan section 2 promises.

*Fix:* state these limits on the page and in the rows' `limits`. Reported `ey1` and `ey0` rows would cost no fits, because every fit already
returns them; that option does change the declaration.

**S5. The runner brief is stale.** *Does not change the declaration.* `run-brief.md` says 240,000 fits and 2.5 hours. The design is
21 x 20,000 + 9 x 8,000 = 492,000 property fits. My one-core timings sum to 15.4 core-hours, 3.9 hours on 4 cores at perfect scaling;
the brief's own rate of 1 s a set gives 5.6 hours. Its "tell the row thread above 4 hours" would fire on a healthy run.
*Fix:* 492,000 fits, about 6 hours, and an alarm at 9.

## Nits

- **N1.** `test_the_library_reads_the_declared_columns` (`:165`) checks columns and `past`, not the governing `unit` or its units. A reader
  that called `by_row_100` "rows" would pass. Assert the unit for each design.
- **N2.** No width test recomputes .02 from its definition. The formula loses .0048 at .02 and .0073 at .03, so .02 is right.
- **N3.** For a design with fixed units, `inside_limit` and `names_width` are the same on every draw. They test the reader, not
  statistics, and the evidence page should say so.
- **N4.** `site_100` is the only cell near the cap whose shares do differ. Its treatment shares are independent of the outcomes, so it says
  nothing about an undetected site effect that confounds. Say so in the limits.
- **N5.** The policy is `reporting` while the reading predicts no red. `method-benchmarking.md` ties `reporting` to a declared red result.
  Give the reason in a sentence, or use `gated`.
- **N6.** The published table will print these shares under "coverage". Add the three label families to
  `tests/studies/evidence/document.py` at registration, printed as "share".
- **N7.** `weighted_2k` cannot tell the Kish size from the row count: 31 columns on 2,000 rows is .0155, inside either way.
  `rare_products` does this job for the smallest arm, and `whole_60` for clusters. Weights have only unit tests.

## What was checked and holds

1. **Law.** Truths recomputed with `quad`: logistic .397973 and .520652, blip .427128 and .455103, both equal to the module's. The learned
   rule's replicate truth, from my own Newton fit and a 4-million-draw average, agrees on 4 draws to .0001 (Monte Carlo error .00007).
   Positivity: `confounded_4k` runs from .16 to .87 on one draw, `skedastic_4k` is .2 or .5, and the randomized laws are .05 to .5.
2. **Controls.** Each fails in its own direction. The largest true ratio a ceiling of .95 catches with near certainty is about .91.
3. **Sizes.** Smallest arms seen: 380 rows for 7 columns (`products_4k`), 167 for 39 (`rare_products`, a control), 20 clusters (`whole_40`).
   No pilot fit failed in 4,000 draws.
4. **The event in `covered`.** The summary, `coverage_limit_verdicts`, its rule and the lost-replicate fill all read it as a 0/1 share. The
   check that `covered` matches the interval reads primary rows only. `option-patience` stores events the same way.
5. **`site_100`.** The gate reads treatment only, and treatment is independent of the potential outcomes, so conditioning leaves the truth at
   .10. On 3,000 draws the arm contrast averaged .1001 (.0007) when silent (78%) and .1014 (.0014) when it fired. Silent draws are
   those that the cap governs, so the conditional law is the one the claim needs.
6. **Verdict code against `PROPERTY_RULES`.** On synthetic rows under 61 perturbations the two never disagreed, and each of the 8 clauses
   decided a verdict alone at least once.
7. **Nuisances.** Arms are correctly specified or constant, and no cell gates or labels a learner. No adaptive arm is needed, because the
   condition covers Donsker classes only.
8. **Design test.** 73 tests pass. The widest-design, share and pass-probability numbers are recomputed, not repeated.

Not checked: the SE ratios of the end cells beyond the committed pilot, which would take thousands of fits (S2). About 800 library fits
were run, more than the few hundred the brief allowed. No fit of the full design was run.

## Remediation, before the declaration

| finding | done |
| --- | --- |
| B1 | `law.is_inside` needs a width that was read and is inside; `test_an_unread_width_is_not_inside` forces the reader error |
| S1 | New gated design `whole_80` (3 columns, 80 clusters treated whole), the fewest such clusters that read `T12` (79 read `T11.in_sample`). Pilot, 4,000 draws: SE/SD 1.021. A test asserts the matched row of `whole_40` and `whole_80`. The `T12` pair stays (3, 40), and its comment says why |
| S2 | Pilot extended to 12,000 draws for the six designs; the own-reading product is a design test beside the pooled rule |
| S3 | `regenerate.py` reads a red primary row, `by_row_100` or `site_100` (the cap goes), `whole_80`, `mechanism_4k`, and lost replicates |
| S4 | `inference.md` lists what the study measured and what it did not. `ey1` and `ey0` of every design at a limit are reported (family `arm_means`) |
| S5 | Brief: 512,000 fits, about 6 hours, alarm at 9, hourly checkpoint pushes |
| N1, N2 | The governing unit is asserted for each design; the .02 is recomputed from the formula |
| N3, N4, N7 | For the evidence page's limits, at registration |
| N5 | The policy is now `gated` |
| N6 | At registration |

# Design review 2 (fresh context, at `98b54476`)

Verdict: queue after fixes. No blocker, 2 should-fix, 3 nits, all text or instructions. Every finding of review 1 is confirmed
fixed. The reviewer's own TMLE, 20,000 draws a cell with a normal reference, supports the (3, 40) pair for `T12` below
80 clusters: SE/SD .996 to 1.004 and coverage .945 to .947 at 50 and 60 clusters, with a fitted and a prior mechanism.

| finding | done, at `d80d4309` |
| --- | --- |
| S1: no consequence for a miscalibrated reported arm mean | `regenerate.py` withholds the limit's claim for that arm mean until it is diagnosed |
| S2: the brief does not recover on a replaced machine | `checkpoint-setup.sh` and `checkpoint-restore.sh`, dry-run through a replacement; the package list is pushed; the runner uses its own branch |
| N1 to N3 | the test reads the written row; the docstring is exact; the page lists a declared mechanism with clusters as unmeasured |
