# X329: check of the [third independent review](independent-review-3.md)

Code: cleverly-tmle `701d4410aae0`. Scope: the caution only. Plan: rev 7.
Method: the code, all 4,000 S5 property draws of the limit study refitted at this head, and small simulations of the shares. No registered study and no full suite was run.

| # | finding | verdict | reviewer | severity here |
| --- | --- | --- | --- | --- |
| 1 | the texts give a weighted share as a share of rows | confirmed | major | **minor**, text; fix before the merge |
| 2 | the pooled report takes the caution of the fold-evaluated one | confirmed | major | **nit** |
| 3 | the evidence reader and the trigger differ at exactly 5% | confirmed for the code; no draw of the limit study is there | major | **nit** |
| 4 | subtraction can miss an exact 5% | confirmed | major | **nit**; a one-line fix |
| 5 | the tests would pass a caution printed twice | confirmed; it is printed once today | minor | **nit** |

No blocker and no major. No label, interval or published number changes. Only finding 1 needs a change before the merge. Findings 3 to 5 are cheap to take with it.

## 1. A weighted share, called a share of rows

**Confirmed. Minor, text.** `_scarce_share` weighs the rows, which is right for a value that is a weighted mean. The sentence "at most 5% of the rows" is then false on some weighted fits.

| simulated weights | warned samples whose rule gives more than 5% of the rows the other treatment | largest share of rows |
| --- | ---: | ---: |
| equal | 0 | 5.0% |
| lognormal, log-scale SD .5, n = 2,000, 10 folds | 2.7% | 5.4% |
| lognormal, SD 1, n = 300, 10 folds | 16% | 7.7% |
| the rare group sampled at three times its share | all | 13.4% |

The last line is an ordinary oversampling design. The warning is still apt there, because the treatment is rare in the population that the weights stand for. Only the word "rows" is wrong. The second text is true unless a row has weight 0.

**Fix.** "gives at most 5% of the rows, by weight, another treatment than its most common one", and the same words in `inference.md`. A test on the words is not needed. The weighted case of the share has one.

The caution on a stratum's value does not name the stratum. It is printed on that value, so I would leave it.

## 2. The pooled report

**Confirmed. Nit.** The caution is computed with the reported estimate's weights and copied to the other report. In the simulations the two shares fall on different sides of 5% in 0% to 5% of samples near the threshold, and in none with equal weights. The threshold is provisional, and both reports value the same learned rule, for which the same caution holds. The reviewer's example needs one fold with 10% of the weight and another with 90%.

**Fix.** None needed. A second computation would let two reports of one rule disagree.

## 3. The reader at exactly 5%

**Confirmed for the code. Nit.** `1 - 1900/2000` is slightly above .05 and `100/2000` is not. I refitted all 4,000 S5 draws of the limit study. None has exactly 100 rows of 2,000: the 99 warned draws have 1 to 99, and the 3,894 without a caution 101 to 945. The seven others have none and carry the note. So the limit study's part of the warned group, and the whole 5% to 10% group, stand.

I did not refit the larger study. A few of its draws may sit at exactly 100. Moving a few of 647 changes the coverage by a few tenths of a point at most.

**Fix.** Group by the library's condition codes, which the reader already stores, and correct a count if one moves.

## 4. The subtraction

**Confirmed. Nit.** With masses .95 and .05 the share is .05000000000000004 and the warning is missed. With equal weights of 1 an exact 5% always warned in my trials. With equal weights of .1, 1/3 or 1.7 it was missed at 2 to 3 of 6 sample sizes. The second example, a mass of 1e-17 beside 1, needs a weight that no design has.

**Fix.** Sum the masses other than the largest, and compare with a small tolerance (`<= ONE_SIDED_SHARE * (1 + 1e-9)`).
**Test.** 5 of 100 rows at weights 1, .1 and 1/3: warned.

## 5. The tests

**Confirmed as a gap. Nit.** The secondary reports are compared as sets. On replicates 1 and 834 I counted the codes in the main summary, the omitted-variable bounds, the robustness value, the cross-validation report and the first copy: each has the caution exactly once. `with_rule_condition` adds a text only if it is absent.

**Fix.** Count the codes instead of collecting them in a set.
