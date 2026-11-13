# PR 2 diagnosis: `learned-rule-arms` `conservative_coverage/missing_quadratic__declared`

**Verdict: (a) chance.** The flip is Monte Carlo noise in a cell that passed with zero slack. It is
not a real asymmetry (b) and not an audit bug (c). The identity reading, 1,128 of 1,200, was
exactly the smallest count that passes the floor. Eleven fits are discordant between the two
intervals, 4 gained and 7 lost by the logit interval, and the model predicts about 4.9 and 4.7.
At the cell's bias and SE the logit interval is expected to cover 0.0002 *more* than the identity
interval, not less. An interval built from the true SD (`oracle_se`) also reads red on these same
1,200 draws (0.9367, lower bound 0.9163). On 4,000 fresh paired fits, the logit interval covers 0.9478 and the identity interval 0.9475 (14 fits gained, 13 lost).

**Recommendation.** Do not fix PR 2, and do not exclude the cell. The cell meets the guide's
finite-sample condition (SE-ratio 99% interval 0.946 to 1.051, coverage interval 0.917 to 0.954
contains 0.95, no defect found). Publish it red under `reporting` with a new finite-sample owner
whose closure is a re-declared coverage cell sized before its run. A regeneration is cheap
(about 10 minutes) and reproduces the same numbers, so it adds nothing to the verdict. **Eric
decides one thing:** whether the T45 support row (three-arm fold-evaluated learned rule, P11) is
withdrawn, as the study's declared support condition reads, or kept with a limit line, as
registered rows with later owned reds have been (`composite-high-arm`, F4).

Inputs: branch `fix3-pr2` at `cf77e51` (audit commit `2ef02b4`), read in a detached worktree. The
committed `properties.csv` is unchanged from `7048261` (md5 `3451a5bd…`), so it is the
identity-interval record. Scripts and outputs are in `rows/Fix-3/exploratory/pr2/`. Commands run
from a `fix3-pr2` worktree with `PYTHONPATH=<wt>/src:<wt>` and the cleverly-tmle venv.

## Probes

### 1. The audit join and the recomputation (rules out (c))

`learned_rule_flip.py`, section 1 (output `learned_rule_flip.out`):

```
python rows/Fix-3/exploratory/pr2/learned_rule_flip.py
alpha 0.05 floor (0.92, 0.98)
rows 1200 replicates unique 1200 range 0 1199 role ['positive']
audit rows 1200 scale ['range_logit'] trigger ['']
estimate range 0.6725 0.7746   truth range 0.7143 0.7319
committed covered == identity-normal by hand: True
audit covered_shipped == logit by hand: True
identity: covered 1128/1200 = 0.9400  99% CP (0.92011, 0.95630)
logit:    covered 1125/1200 = 0.9375  99% CP (0.91728, 0.95415)
```

- The join is on `(property, cell, replicate)`, 1:1. All 1,200 rows are the positive role, and
  none is the ×0.60 control, the margin diagnostic, or a derived control.
- The committed `covered` equals the identity normal interval `estimate ± 1.96 SE` on every row,
  so the committed interval was identity normal, not a t.
- `covered_shipped` equals the hand logit interval `expit(logit p ± 1.96 SE / (p(1-p)))` on every
  row.
- The cell is a bounded mean. `ey_learned_rule[learned rule]` is the fold-averaged value
  `Psi_{d_v}(P0)` of a binary outcome, so it is a mean in (0, 1), not a contrast. Every estimate
  and truth lies in [0.67, 0.78]. No row is withheld.
- The package itself ships this interval for this fit. On 4,000 fresh fits (probe 5) every
  `ey_learned_rule` estimate reports `interval_scale == "range_logit"`, `bounds == (0.0, 1.0)` and
  status `influence_curve`. The package's `ci` equals the hand logit formula to 2.2e-16 on all 4,000.

### 2. The fits that flip (rules out (b) as the cause)

```
flips: logit gains 4 logit loses 7
 replicate  estimate   truth  std_error   err/se  id  logit   lg_lo   lg_hi
       253   0.69603 0.72570    0.01553 -1.90976   1      0 0.66476 0.72559
       286   0.69621 0.72664    0.01556 -1.95542   1      0 0.66487 0.72582
       325   0.75364 0.72444    0.01468  1.98931   0      1 0.72376 0.78127
       334   0.75206 0.72204    0.01510  1.98822   0      1 0.72130 0.78046
       564   0.69792 0.72862    0.01595 -1.92420   1      0 0.66576 0.72824
       726   0.69488 0.72499    0.01566 -1.92281   1      0 0.66336 0.72468
       755   0.75659 0.72703    0.01492  1.98141   0      1 0.72618 0.78463
       786   0.69532 0.72608    0.01578 -1.95030   1      0 0.66355 0.72533
       878   0.69468 0.72501    0.01559 -1.94575   1      0 0.66330 0.72435
      1052   0.69692 0.72785    0.01586 -1.95021   1      0 0.66497 0.72707
      1095   0.75893 0.72851    0.01497  2.03185   0      1 0.72839 0.78704
identity misses: truth below interval 36 above 36
logit misses:    truth below interval 32 above 43
error/SE: mean -0.0361 sd 1.0083   skew 0.042 (se ~0.071)
bias -0.000747 = -0.048 error SDs; SE ratio 0.9960
logit midpoint shift -0.067 SE; lower half-width x1.034, upper x0.965
```

All 11 discordant fits sit at the coverage boundary, with |error/SE| between 1.91 and 2.03. At
p ≈ 0.72 the logit interval moves toward 0.5: its upper half is 3.5% shorter and its lower half
3.4% longer. It therefore loses a fit whose estimate falls about 1.9 SE *below* the truth and
gains one about 2.0 SE *above*. That is the direction a negative bias would be penalised. But the
cell's bias is −0.048 error SDs, and its 99% interval (−0.0019 to 0.0004) contains 0. The two
4,000-draw design pilots read −0.0062 and +0.0066 SDs (pooled +0.0002,
`tests/unit/test_learned_rule_arms_design.py:PILOT`, `REVIEW_PROBE`). The errors are not skewed
either (0.042 ± 0.071). The identity misses split 36 and 36. What tips the count is 7 rows against
4 inside two windows about 0.07 SE wide.

### 3. Expected coverage difference, analytically

The estimate is modelled as N(truth + b, sd(err)²) with the SE at its observed value. The logit
coverage is integrated exactly over the estimate (section 3 of the script):

```
inputs: truth 0.7267 bias -0.000747 sd(err) 0.015435 mean SE 0.015373
bias=observed  identity 0.94879 logit 0.94896 diff +0.00016
bias=0         identity 0.94907 logit 0.94999 diff +0.00092
bias=-2*obs    identity 0.94798 logit 0.94739 diff -0.00059
per-row SE/truth: identity 0.94854 logit 0.94871 diff +0.00016
P(logit only) 0.00406 -> 4.87 fits;  P(identity only) 0.00389 -> 4.67 fits
P(net loss >= 3) under the model: 0.188
```

At the observed bias the logit interval is expected to cover 0.0002 more, which is 0.2 fits.
Doubling the bias still moves it by only −0.0006, or 0.7 fits. A net loss of 3 or more fits has
probability 0.19 from discordance alone. So (b) can account for under one fit of the three, and
only with a bias that the data do not establish.

### 4. What the cell claims and whether its floor belongs to the identity interval

- The claim is one-sided (`coverage_verdicts` in `tests/studies/learned_rule_arms_properties.py`).
  The positive passes when its bias is equivalent and the lower end of its exact 99% coverage
  interval is at or above `margins.calibration_coverage[0]` = 0.92. No verdict reads the SE ratio.
  The study README says the cell measures "coverage under an outcome model misspecified in one
  arm's regression ..., not conservativeness". The predicted SE ratio of the omitted projection
  term is 1.0004, so nothing in it relies on extra width that the logit map would remove.
- The floor is the framework default `Margins()`, and it names no interval. The sizing read
  identity-interval pilots (coverage 0.9515 and 0.9535, pooled 0.9525 over 8,000). At those
  readings the logit interval differs by under 0.001 (probe 3), so the sizing holds under
  either interval.
- The design accepted a red chance of about 5%. The family passes with 0.953 at 1,200
  (`test_the_coverage_count_is_the_predictive_rule`), and the design test calls the count "thin"
  (0.907 at one adverse pilot SE). The single-cell pass probability is:

```
pass prob at true coverage 0.9515: 0.9695 | 0.95: 0.9479 | 0.945: 0.7965 | 0.94: 0.5313
smallest passing count 1128 0.94
```

  The committed run's 1,128 was the minimum pass. It sat 1.8 binomial SEs below the pilot
  reading, so any net loss of one fit would have turned the cell red.

### 5. Fresh paired draws (exploratory, throwaway seeds)

`learned_rule_fresh.py`: 4,000 fits of the `missing_quadratic` learner at n = 2,000, with sample
seed `3,100,000,000 + 2r` and fold seed `+1`. The draws are checked disjoint from
`declared_sample_seeds()` (474,252 seeds). The script reads the package's own `ci` beside the
identity interval.

```
python rows/Fix-3/exploratory/pr2/learned_rule_fresh.py 4000 4 rows/Fix-3/exploratory/pr2/learned_rule_fresh.csv
python rows/Fix-3/exploratory/pr2/learned_rule_fresh_read.py rows/Fix-3/exploratory/pr2/learned_rule_fresh.csv
scales {'range_logit': 4000} bounds ['(0.0, 1.0)'] inference ['influence_curve']
draws 4000 identity 0.9475 shipped 0.9477
shipped-only 14 identity-only 13
bias/sd -0.0066 se ratio 0.9969 skew(err/se) 0.0147
max |pkg ci - hand logit| 2.2e-16
identity 3790/4000 0.94750, 99% CP (0.9377, 0.9562)
shipped  3791/4000 0.94775, 99% CP (0.9380, 0.9564)
paired diff (shipped - identity) +0.00025, SE 0.0013
1,200-draw blocks (identity / shipped): 0.9483/0.9483, 0.9450/0.9475, 0.9550/0.9542
```

On fresh draws the paired difference is +0.00025 (SE 0.0013). The analytic prediction
was +0.0002 at the committed bias and +0.0009 at zero bias, so the two agree. The bias is
−0.007 error SDs and the skew is 0.015, so neither the bias nor the skew that (b) needs shows up.
Each of the three disjoint 1,200-draw blocks would pass under the logit interval (lowest 0.9475).
Coverage on this cell is about 0.948, and the committed 1,200 draws read low under either
interval.

### 6. Sibling cells of the same audit

```
truth rows (primary)          identity 0.9467 logit 0.9475 gains 6  losses 5
three_arms__declared (3,200)  identity 0.9425 logit 0.9419 gains 14 losses 16
drop_w1__targeted             identity 0.9317 logit 0.9342 gains 3  losses 0
missing_quadratic__declared   identity 0.9400 logit 0.9375 gains 4  losses 7
```

Across the study the logit interval gains 27 fits and loses 28. The swaps are balanced, as the
analytic difference predicts.

### 7. Did the declared reading or the plan anticipate this?

- Plan rev 6, 5.6 ("Neutral or moved") covers the case in general. A study whose recomputed row
  flips a committed verdict is "moved" and "its Python phases are regenerated under the shipped
  default". The plan does not anticipate a *green* cell turning red, and it names no route for
  one. Its declared red-cell reading (5.4) is written for study 1's cells.
- The study README declares the route for "a red positive cell" in advance: "The cell is
  diagnosed before a route is chosen. With no defect found, it is published red under
  `reporting` with an owner row, and the row is not added." It also makes the T45 support row
  conditional ("added if and only if") on "both `conservative_coverage` verdicts".
- `guide/studies.md`, Red cells: a finite-sample red needs an SE-ratio 99% interval containing 1,
  coverage consistent with 0.95, and no defect found:

```
SE ratio 0.99595, 99% bootstrap [0.9456, 1.0505]   (4,000 resamples, seed 7)
coverage 0.9375, 99% CP [0.9173, 0.9541]            contains 0.95
oracle-SE coverage 0.9367 (0.9163, 0.9534); empirical-SD coverage 0.9392 (0.9192, 0.9556)
```

  All three conditions hold.

## Recommendation for PR 2

1. **No PR 2 defect and no exclusion.** The audit is exact, and the package ships the logit
   interval for this estimand. No theory says the identity interval is the right interval for a
   bounded mean at 0.72, since the two agree to first order. Keeping the identity verdict for
   this one cell would relabel the cell to pass, which is gaming.
2. **Not a design fault.** The cell measures what it claims. It was sized by its declared rule,
   which accepted about 5% red, and it measures a one-sided coverage claim that the logit
   interval does not weaken.
3. **Route: a finite-sample red under `reporting` with a new owner.** One possible name is
   `learned-rule-arms-coverage-draws`, reading `finite-sample`. Its text: logit coverage 0.9375,
   lower bound 0.9173 against 0.92; identity 0.940 and 0.9201, the minimum pass; 4 gained and 7
   lost; an expected difference of +0.0002; the oracle-SE interval also red on the same draws;
   SE ratio 0.996 [0.946, 1.051]; fresh draws 0.9478 (logit) against 0.9475 (identity) on 4,000. Closure: a re-declared
   `conservative_coverage` cell under the logit interval. Its count is chosen before its run by
   the predictive rule on the pilots' readings, and its seeds are new. A larger run that happens
   to pass does not close the owner, the same closure as `X13-finite-sample`. Record the logit
   verdict from `interval-audit.parquet`. A regeneration (about 2,000 core-seconds) reproduces
   the estimates bit for bit (T17), so it is optional bookkeeping. If PR 2 regenerates to follow
   5.6 literally, the cell must move to `reporting` first, because the study is `gated`.
4. **Docs in PR 2:** `learned-rule-arms.md` (the cell's row, "coverage-floor lower endpoint", the
   coverage sentence at `:148`), the validation-grid row ("7/7 cells pass" becomes 6/7 with the
   owner), red-cells, the roadmap owner row, and the existing
   `test_the_learned_rule_conservative_cell_falls_below_its_floor`.

## For Eric

**Decision: T45.** The study README makes the P11 row conditional on both
`conservative_coverage` verdicts passing. That held at registration under the identity interval
and fails under the shipped default.

- **(A) Withdraw T45.** The three-arm fold-evaluated learned rule reads experimental until the
  owner closes. This is recommended, because it applies the condition the study declared before
  any run.
- **(B) Keep T45 with a limit line**, for example "The misspecified-arm coverage cell is red
  (`learned-rule-arms-coverage-draws`)". This follows the registered rows that later gained an
  owned red cell (`D10.three_arm`, "The high-arm truth row is red (composite-high-arm).", and
  the F4 calibration-draw limit). It is defensible if the iff is read as a gate at registration
  only.

Either way, the evidence says the method covers at about 0.95 (8,000 identity-interval pilot draws read 0.9525, and
4,000 fresh draws read 0.9478 logit and 0.9475 identity). The red is the 1,200-draw sample. Nothing else needs his input. Routing to an owner
and taking no PR 2 fix follow from the guide.
