# X132 Part A plan review 3

**Verdict: amend then implement.**

Plan read: `rows/X132/plan.md` rev 3 at plans commit `c651fbef`. Diff read:
`git diff 8bcd6925 c651fbef -- rows/X132/plan.md`. Code read at cleverly-tmle `475340fe`. This review
is narrow. It covers 2.7 (the randomization reference, the clustered fallback), tests 22-31, P0-h,
the B cells and C5, section 3's `balance.py` and plotting rows, Q8, and the other lines the diff
touched (1.1 items 4-5, 2.11, 2.12, 5.3's CPU budget, 6, 7, the roadmap). Reviews 1 and 2's accepted
items and confirmed claims stand.

Counts: **0 blocker, 4 major, 5 minor, 0 nit.**

The scripts behind the new numbers are in `rows/X132/review3/`. Each was run with
`/home/user/cleverly-tmle/.venv/bin/python -I <script> <args>`. The planner's
`rows/X132/prototype/rand.py` was also rerun.

## Review-2 findings

| # | finding | status |
| --- | --- | --- |
| 1 | B2's reference rate is not 0.05 | resolved. The unclustered reference is now the Monte Carlo law of the SMD under redraws from the score. That law is exact on oracle and declared scores, so B2 is a code check. P0-h gates it, and B1 is computed at P0-g's ratio. The clustered fallback has no declared cell (new finding 2) |
| 2 | B2L and C3b cannot fail | resolved. Both read `W1*W2` and `W1^2` declared as functions, every cell states its `m` (4, 20), C5 adds the default library as information, and 2.12 and section 7 quote it. Rerun: `rand.py 300 2000 202 0 1 logit 2000` gives `any finding 0.0133 (se 0.0066)`, which agrees with the prototype's 0.021 |
| 3 | test 9's witness cannot be built | resolved (test 9 restated; 1.1 item 5 audit) |
| 4 | three readers, `test_w9`, `test_w13`, `interventions` | resolved (section 3 rows, section 4 slow list at `:671`, section 7 at `:884`) |
| 5 | pass probabilities and product | resolved. B2L is 0.9877, the design test recomputes every gated cell at P0's rates, and B1 is taken at P0-g's ratio. The bound convention behind the figures is unstated (new finding 9) |
| 6 | `functions=` frame | resolved (2.7, test 30) |
| 7 | clip condition stated on the sample | resolved (population statement, share printed, no threshold). The note's sentence is now wrong under the new reference (new finding 5) |
| 8 | nit, sentence order | resolved |

## New findings

### 1. major: the "exact null law" claim holds only for a fixed score. On a cross-fitted learned score the redraw is not the null law, and a learned score's own-term rows reject at 0, not 0.05

Evidence.

- The claim is made at 1.1 item 4 ("a p-value from the SMD's exact null law given the covariates"),
  at 2.7 (`:358`, "a valid p-value at every `B` (the Monte Carlo test is exact ...)"; `:378`, "exact
  for any function and any `n`"), in the roadmap's Eligibility paragraph, and in Q8.
- 2.7 states `H0` as "given the covariates and the training folds, each row's treatment is an
  independent draw from the fitted score". Under ten-fold cross-fitting, every row's treatment
  trains the scores of the other nine folds. So no single conditioning makes all `n` treatments
  independent Bernoulli draws from scores held fixed. The redraw changes every `A_j` while it keeps
  scores that were fitted on those `A_j`. The Monte Carlo p-value is valid only when the observed
  `A` is exchangeable with the draws given `s`. That holds when `s` does not depend on `A`: an oracle
  or a declared mechanism.
- Measured: `rand.py 300 2000 202 0 1 logit 2000` (an L0 out-of-fold main-terms logistic) prints
  `W1 at 0.05 0.0000`. An exact test rejects at 0.05. The logistic balances its own terms, so the
  observed SMD sits in the centre of the redraw law. For a flexible learner the error goes the
  other way: 99% of fits failed under the rev 2 interval (review 2, `b2l_fn.py`), and C5 is
  descriptive.
- The plan already handles this honestly as *evidence*: B2L and C5 measure the learned rates, and
  2.12 says the learner balances its own terms. Only the *claim* is overgeneral. Docs that copy
  2.7's wording would call the p-value on a default `TMLE` fit exact, which is unsupported.

Remediation. Restate `H0` and the exactness claim. The test is exact when the score is fixed
(declared mechanisms, and the oracle in the study). On out-of-fold learned scores it is the redraw
law conditional on the fitted scores taken as fixed. Its size there is not guaranteed and is what
B2L and C5 measure: conservative on terms the learner fits, near nominal on other functions under
a correct parametric learner, and possibly far above nominal under a flexible one. Carry the same
wording into 1.1 item 4, the roadmap Eligibility text, Q8, section 7's "the null" paragraph and the
docstring. 2.11's verdict ("conditional on the training folds") is unaffected, because it concerns
the target and not the reference.

### 2. major: the clustered normal reference ships under the balance grid row with no declared cell. Only the pilot P0-h measures it

Evidence. 5.3 registers point balance-band grid rows from B1, B2, B2L and B3. All four read
unclustered fits (S1, F1, L2). The clustered band's size is measured only in P0-h (2,000 LC draws,
`m = 2`). The pilot's own gate turns a failure into "descriptive". A pass leaves no declared
reading, yet clustered fits print a band under the same grid row. Test 24 checks the arithmetic,
not the size. A prototype of 2.7's clustered formula on LC (`lcbal.py 3000 2 1`, `σ_b = 2`, oracle
marginal score, clipped Hajek SMD):

```
sb=2.0 m=2 clustered-normal any finding 0.0487 (se 0.0039); diag only 0.0613
sb=2.0 m=4 clustered-normal any finding 0.0467 (se 0.0039); diag only 0.0530
```

So the form is likely sound, and the missing piece is evidence rather than design. The dropped
cross-term control is weak at the balance level (0.061 and 0.053). It cannot serve as a study
control, so test 24's mutation is the witness.

Remediation. Add a declared cell, B2C `balance_size_cluster`, on S3's existing fits (LC oracle, no
new fits): any finding at `m = 2` and at `m = 4` with the two functions declared, each with an upper
bound of at most 0.075 at R = 3,200. Its red reading is "the clustered band ships descriptive". Add
it to the grid-row list and the product. Extend P0-h's LC draws to `m = 4`, because the skew that
hurt the unclustered normal form appears on the function rows.

### 3. major: the per-call cost is stated at one point and grows as `n · m² · contrasts`. No memory bound or large-data behaviour is specified

Evidence. The default is `B = max(2000, 800 m)`, and each draw costs about `n · m` per contrast, so
the work grows as `n · m²` times the contrast count. A `K`-arm ATE has `K` contrasts. `m` counts
every row of the call, so categorical levels and contrasts enlarge it. 2.7 quotes only "0.3 s at
`n = 2000`, `m = 4`". `cost.py` times the draw loop alone, single-threaded, with 2.7's
batching (500 draws):

```
2000 4 3200 0.09s est; batch mem 0.01 GB per array
2000 20 16000 0.47s est; batch mem 0.01 GB per array
20000 20 16000 8.73s est; batch mem 0.08 GB per array
100000 10 8000 22.92s est; batch mem 0.40 GB per array
```

Scaling these: `n = 10^5` with 50 covariate rows gives `B = 40,000` and about 10 minutes per
contrast. One 500-draw batch holds several `500 × n` float arrays, which is about 2 GB at
`n = 10^5` and too large for memory at `n = 10^6`. `plotting.balance(result)` calls
`covariate_balance` (`plotting/_weights.py:613`), so a plot pays the cost again. A function that
returns at once today would become slow by default, with no stated bound.

Remediation. In 2.7 and section 3:

- state the cost formula;
- batch by a memory budget, not a fixed 500;
- decide, on the merits, what happens on a large call (a stated default cap on `B · n · m` with a
  coarser `draws`, the Monte Carlo resolution printed, or `draws=0` for SMDs only);
- add a unit test that a large synthetic call stays within the memory budget;
- let `plotting.balance` reuse a passed `CovariateBalance` (it already accepts one) and say so in
  the docs.

### 4. major: "seeded from the fit's `random_state`" breaks the library's seed rule on unseeded fits, so "one call on one fit always prints the same band" is false there

Evidence. 2.7 (`:363`) and section 3's `balance.py` row seed the draws "from the fit's
`random_state` and the call's rows". The library's rule for a post-fit Monte Carlo assessment is
`resolve_assessment_seed` (`utils/random.py:71-83`). An explicit seed wins, then the fit's seed. An
unseeded fit draws fresh entropy, calls `note_fresh_entropy()`, and the assessment records the seed
it used (`simulated_confounding.py:291`, `omitted_variable.py:4520`). `random_state=None` on an
estimator is "the caller asking for no seed" (`docs/architecture-invariants.md:115`). The plan
gives `covariate_balance` no `random_state=`, records no seed, and does not say what an unseeded
fit does. "The call's rows" is not defined either (a hash of the row indices?). At `B = 800 m` a p
near the threshold flips between draws, so a table and the plot of the same unseeded fit can
disagree on a finding. Test 31(c) checks only repetition on one fit.

Remediation. Add `random_state: int | None = None` to `covariate_balance`. Resolve it with
`resolve_assessment_seed`, record it on `CovariateBalance` (and in the summary's reference line),
and spawn the draw stream from a `SeedSequence` with a fixed tag, not from "the call's rows". Test
three cases: an explicit seed, the fit's seed, and an unseeded fit, which records a seed that
replays the same band.

### 5. minor: the clip note now says the opposite of what the reference does

Evidence. The draws come from the unclipped score and the weights from the clipped one (2.7;
test 31(d)). So the Monte Carlo law already contains the clip's shift of the clipped SMD, and on
unclustered fits a finding cannot come from the bound under `H0`. 2.7's paragraph (`:333-345`), the
note's sentence (`:342`, "a finding here can come from the bound"), 2.12's last item and test 26
still carry rev 2's reasoning, which belongs to a reference centred on 0. The sentence remains true
only for the clustered normal reference, which is centred on 0.

Remediation. Split the note by reference. Under the randomization reference, print the clipped
share and say that the band is for the clipped SMD and already accounts for the clip. Under the
clustered reference, keep the current sentence. Update test 26 to cover both.

### 6. minor: the band and the p-value are not defined to agree, and three edge cases are open

Evidence. A finding is `p < 0.05/m`, with `p` built from `(1 + k)/(B + 1)`. The band is the
empirical `0.05/(2m)` quantiles of the `B` draws. At `B = 800 m` the finding rule is `k ≤ 19`,
while the quantile sits between the 20th and 21st extreme draw, depending on interpolation. So an
SMD can lie just outside the band with no finding. That contradicts section 3's plotting row ("a
marker outside its band is a finding"). The band is also not centred on 0 (the clip and the Hajek
bias shift it), but the plotting row, 6 and test 27 draw "whiskers centred on 0" and read the
centres. The plan does not say:

- how a draw that empties an arm (its SMD is NaN) enters the quantiles;
- what happens when the observed SMD is not finite. A NaN satisfies neither comparison, so
  `k_hi = k_lo = 0`, `p = 2/(B + 1)`, and a spurious finding results;
- whether rows with a zero score for the realised arm are refused or reported.

Remediation.

- Define the band as order statistics that match the p rule, for example the `k*`-th smallest and
  largest draws with `k* = floor((B + 1) · 0.05/(2m))`, and test that a finding occurs exactly when
  the SMD lies outside the band.
- Draw the whisker from `smd_null_low` to `smd_null_high`, not centred on 0.
- Count empty-arm draws as extreme in the band, as the p rule does.
- Exclude a row whose observed SMD is not finite from the family, with a note.

### 7. minor: `K`-arm draws assume rows on the simplex, which the record does not guarantee

Evidence. 2.7 draws "categorical over the arms' simplex". `Propensity.__post_init__` checks row
sums only at two arms (`estimators/_nuisance.py:213-226`). Above two arms, rows are "deliberately
allowed off the simplex". Mechanisms carry `simplex=False` at `targeting.py:2874` (armwise tilted
state), `ctmle.py:3801` and `composite.py:278`. The latter two are excluded elsewhere, but the
plan does not say what a `K`-arm row that does not sum to one does in the draw.

Remediation. Check the row sums (or the flag) on the score that is drawn from. Off the simplex,
leave the band columns empty with a stated reason rather than renormalizing, because renormalizing
tests a different score. Add the case to test 26.

### 8. minor: B1 gates a scale the unclustered band no longer uses, yet a red B1 withdraws the bands

Evidence. B1 reads the null-form `se` on S1 (unclustered). That `se` is now only a printed column
there (`smd_weighted_se`) and the diagonal of the clustered reference. The red-cell reading (5.3)
says "B1 or B2L red: the balance bands ship descriptive". So a mis-scaled printed column would
withdraw randomization bands that do not depend on it, while B1 gives no evidence about the
clustered reference it does feed.

Remediation. Restate B1's role as the printed scale and the clustered diagonal. Make B1 red
withdraw the `se` column and the clustered band (together with B2C, finding 2), not the
randomization bands.

### 9. minor: the pass probabilities assume one-sided 99% bounds, which the plan does not state; B3's power comes from a normal approximation the plan itself rejected at that tail

Evidence. `pp.py` computes the gates with two-sided 99% Clopper-Pearson bounds:

```
B2 R=3200 ceil .075 at 0.05 0.9994          (plan: 0.9998)
B2L R=2000 ceil .075 at 0.05 0.9749         (plan: 0.9877)
B2L R=2000 ceil .075 at 0.055 0.8248
B3 R=1000 floor .80 at 0.85 0.9378          (one-sided: 0.964)
B3 R=1000 floor .80 at 0.88 1.0
```

The plan's figures match one-sided 99% bounds (`rows/X132/review1/pp.py`). The plan's "99% exact
intervals" does not say which, and existing studies use two-sided intervals
(`tests/studies/_learner_assessment_rules.py:172-175`). Either way the gates are reachable: B2L is
1.000 at the measured logistic rate (about 0.02), and B2 is 0.9994 or more at 0.05. Separately,
P0-f sets L2's `c` from the null-form normal power, which "the randomization reference matches to
first order". 2.7 itself measured skewness +0.60 to +0.72 on the `W1*W2` rows, which moves the
Bonferroni tail, so B3's recomputed probability rests on an approximate power.

Remediation. State "one-sided 99% Clopper-Pearson bound" in 5.3 and in the design test. In P0-f,
confirm the chosen `c` by measuring the randomization power on about 300 L2 logistic fits, and give
the design test that measured power for B3.

## Checks with no finding

- **The redraw null on fixed scores** is right. Draws come from the unclipped score and the clipped,
  tilted (ATT/ATC) weights and the spread are recomputed per draw. Base weights are fixed under
  `H0`, so weighted fits need no correction. Rows with an unrecorded treatment are excluded, as the
  table does (`balance.py:643-646`), and missing-treatment fits are in sample, so no bands appear on
  them.
- **The Monte Carlo p-value**: `(1 + k)/(B + 1)` is valid one-sided at every `B` under
  exchangeability. Doubling the smaller tail is valid by the union bound. Counting ties and
  empty-arm draws in both tails is conservative. The minimum `B`: a finding needs
  `2/(B + 1) < 0.05/m`, so `B ≥ 40 m`, and 2.7's `ValueError` threshold is right. The default
  `800 m` leaves about 20 draws in each tail at the threshold, so the loss of power to Monte Carlo
  noise is small.
- **Bonferroni with Monte Carlo p-values** is valid, because each p is marginally super-uniform.
- **Clustered formula**: it is 2.3's structure applied to `IF_SMD`, and its size on LC is near 0.05
  (finding 2's numbers).
- **Q8 (null band and p-value against the scope's "intervals")** is honest. 1.1 item 4, section 3's
  `_balance.py` row ("never an interval for the SMD"), the roadmap and Q8 all name it a null band,
  and Q8 refers the reading of "an interval" to Eric before implementation. The decision belongs to
  the scope owner. With finding 1 fixed, the docs need no other change.
- **Study CPU budget**: about 0.3 s per call at `m = 4` is consistent with `cost.py` (0.09 s for the
  draw loop alone), and LH's `m = 20` calls are about 0.5 s. The 0.7 CPU-hour line holds.
- **Gates reachable**: B2 is 0.9994 or more at 0.05, B2L is 1.000 at the measured learned rate, and
  B3 is 1.000 at 0.88 (finding 9 states the bound convention).

## Remediation (rev 4)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| 1 | adopted. `H0` and the exactness claim are restated: exact for a fixed (declared or oracle) score; on out-of-fold learned scores it is the redraw law with the scores taken as fixed, and its size is measured. On the merits question, I compared the redraw and null-form normal references on the same learned fits (`prototype/learned_ref.py`). On the L0 logistic at `m = 4`, the redraw family rate was 0.0175 against 0.040 for the normal. On L2 detection of `W1*W2` (`m = 3`), the rates were 0.953 against 0.960 at `c = 0.2`, and 1.000 for both at `c = 0.3`. So detection is equal within noise, and the normal reference over-rejects on fixed scores. The redraw reference stays. The docs say it is conservative on learned scores and quote B2L | 1.1 item 4, 2.7, 2.12, 7 (validation-methods, docstring), roadmap Eligibility, 9 (Q8) | - |
| 2 | adopted: cell B2C on S3's fits, `m = 2` and `m = 4`, each gated; P0-h's LC draws extended to `m = 4`; grid-row list and red cells updated | 2.7 (Clusters), 5.2 (P0-h), 5.3 | - |
| 3 | adopted: the cost formula `6 · B · n · m · c`; batches sized by a 256 MB budget; a `6 · 10^10` work cap that reduces `B` to no less than `200 m`, with the resolution printed, and below that empty bands with a cost note; `draws=0` for SMDs only; `plotting.balance` reuses a passed table; tests 27 and 31(h, i) | 2.7, 3, 4, 6, 7 | - |
| 4 | adopted: `random_state=` resolved by `resolve_assessment_seed`, the stream spawned from `SeedSequence([seed, BALANCE_TAG])`, the seed recorded on `CovariateBalance.seed` and in the summary; test 31(c) covers three cases | 2.7, 3, 4, 6 | - |
| 5 | adopted: the note is split by reference | 2.7, 2.12, 3, 4 (test 26), 6 | - |
| 6 | adopted: the band is defined as order statistics (`k_max = ceil((B + 1) · 0.05/(2m)) − 2`), and a finding occurs exactly when the SMD lies outside the band; whiskers run from low to high; empty-arm draws are extreme in both tails; rows with a non-finite SMD are left out of the family; tests 27 and 31(f, g) | 2.7, 3, 4, 6 | - |
| 7 | adopted: a simplex check on the drawn score (the flag, or a row sum off 1 by more than `1e-8`) gives empty bands with a reason, and the score is not renormalized; test 26 | 2.7, 4 | - |
| 8 | adopted: B1 is restated as the printed scale and the clustered diagonal; B1 red withdraws only those | 5.3 | - |
| 9 | adopted: one-sided 99% Clopper-Pearson bounds are stated in 5.3 and in the design test; P0-f confirms `c` with the measured redraw power on 300 L2 fits, which the design test uses for B3 | 5.2, 5.3 | - |

New prototype script: `rows/X132/prototype/learned_ref.py`.
