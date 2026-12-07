# Review of plan-fable.md (X151-F1, proposal F3)

2026-12-07. Opus review of `plan-fable.md` before it becomes plan rev 5. I read the proposal,
D1's declaration and result, and `screen/rank5.py` and `cand5.py` myself. Evidence produced for
this review (scratch only; nothing committed, no repo file changed except this one):

- **rank5 spot-check.** `rank5.py` re-run on the planner's `cand5.py` pilot pickles (session
  scratchpad `p5/`, cells `re_lnorm1_J30` and `iid_giant0.1`). It reproduces the plan's tables C
  and D exactly. The rank5 check cannot run on D1's unit files (`x151-d1-all/.../d1/results/`),
  because they store no per-cluster sums. That is a known D1 gap, which the plan closes for D2.
- **Oracle simulation of `Tw`** (`scratchpad/tw/tw.py`). The curve has independent rows, either
  normal or skewed, on D1-like mass layouts: equal 10x10, equal 100x2, giant 0.3, and lnorm1 with
  J = 30. Null runs used 20,000 replicates each. Alternative runs used a random-effects curve at
  J = 30 (lnorm1), 40,000 replicates each, and computed `Tw`, `Krho_ik`, `K0`, F3's label, and
  coverage given the label.

**Verdict: adopt with fixes.** Rev 5 should keep these parts of the frame:

- V3 as the only variance;
- the single `K - 2` reference convention;
- `Tw` in place of the ANOVA F test;
- the arm count as the Welch bound;
- the NaN fix and the ATT label reading;
- D2's fresh seeds and added cells.

Rev 5 should not adopt F3's central label rule as the leading candidate. F3 lowers `supported` on
a pretest that reads the same quadratic form as V3. That creates post-selection undercoverage by
construction (finding 1). The pilot already shows it: supported SE ratio 0.79 and 0.87. D2 as
written would most likely spend 14 core-hours confirming it. Findings 1 and 2 must be fixed
before D2. The rest are wording, declarations, or decisions to route.

## Findings

### 1. Pretest-gated label lowering selects short intervals. This is structural, not noise. (blocking)

Under F3, the draws at `re_lnorm1_J30` that stay `supported` are the draws where `Tw` does *not*
reject. `T = sum_g S_hat_g^2` and V3 = `(J-1)/J sum_g S_hat_g^2 / ...` are nearly the same
quadratic form in the cluster totals. Not rejecting therefore selects replicates whose V3 is
small, and their intervals are short. The undercoverage is a property of the rule. More
replicates will not remove it.

- **Library pilot** (rank5 on `cand5` output, R = 800). Under F3, the supported share is 2.5%
  (EY1) and 2.9% (EY0). Coverage of the supported draws is 0.900 and 0.870. Their SE ratio over
  the supported replicates is **0.790** and **0.873**. Every interval covers 0.974 and 0.967.
  Today's control covers 0.924 and 0.926. The rev 4 leader `@rT` takes Krho into the df only, so
  its label does not depend on the pretest. It covers 0.956 and 0.953 on 48% supported.
- **Oracle** (normal curve, lnorm1, J = 30, 40,000 replicates). Columns:
  - **reject** is the share of replicates where `Tw` rejects;
  - **cov sup / not rej** is coverage among replicates that are supported and not rejected, with
    their count;
  - **V3 ratio** is mean V3 among non-rejected replicates over mean V3 among all replicates.

  | ICC | floor | `Tw` level | reject | supported | cov. supported | cov. sup. / not rej. (n) | V3 ratio |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | 0.04 | 15 | 0.001 | 0.923 | 0.035 | 0.861 | 0.830 (1,013) | 0.29 |
  | 0.04 | 15 | 0.01 | 0.967 | 0.019 | 0.878 | 0.810 (358) | 0.24 |
  | 0.02 | 9 | 0.001 | 0.664 | 0.535 | 0.932 | 0.897 (12,194) | 0.47 |
  | 0.02 | 9 | 0.01 | 0.803 | 0.464 | 0.934 | 0.869 (7,018) | 0.39 |

  Raising the level to 0.01 makes the remaining misses *more* extreme. This is the opposite of
  the plan's "candidate 2 at about 0.7".

This is the difference from rev 4's `@rT`. That rule only widened the interval, through the df,
on a label taken from design counts. Its supported set is not chosen by the test, so its coverage
cannot fall below the mode-free candidate's. F3 moves the label instead. The same mechanism is
behind the plan's own note at `re+_giant0.3`: "selected by the test (SE ratio 0.90 on 129 pilot
replicates)".

**Fix (required before D2).** Make the label independent of the pretest's outcome:

- the label reads design-only counts: `K = min(K0, K_arm where the arm gate fires)`, with L2's
  dominance condition `I <= 1.07` as before;
- `Krho_ik`, gated by `Tw`, enters the reference df only (`t(min(K, Krho_ik) - 2)`, the uniform
  convention).

This is candidate 5 with the corrected convention. The plan's candidate 5 keeps rev 4's df
(`df_IK`) and is expected to fail at `ltmle_re+_ltmle5`. Declare it as the leader, or at least
as a candidate ahead of F3 in the tie order.

The cost is decision 5: `re+_fewlarge` stays `supported`, at 0.961 coverage in D1. The label
there is then a statement about the design count, not the correlation-adjusted count. If Eric
wants correlation-driven labels anyway, F3 can stay as a candidate. In that case D2 must read
coverage and the SE ratio among supported, non-rejected draws as a declared, gating quantity at
every cell where `Tw` rejects in more than half of replicates. The plan must also say the
expected outcome there is failure.

### 2. The probability judgements are not credible. D2 at `re_lnorm1_J30` lacks power for the question it is there to answer. (blocking for the D2 declaration)

The judgements were these:

- F3 passes D1's cells with probability about 0.85;
- F3 passes overall at about even odds at the 0.001 level;
- candidate 2 (the 0.01 level) passes at about 0.7;
- one of the two passes with probability about 0.75.

The data behind them are 43 and 25 pretest misses, and the plan's own SE-ratio column was not
used.

- **The plan's 2(b) arithmetic is wrong.** D1's rule 2(b) fails when the *99%* exact upper end
  of coverage is below 0.935. With 200 supported replicates at a true coverage of 0.88, the rule
  passes in about 47% of runs. It does not fail outright. (The probability is about 0.80 at 0.90,
  0.18 at 0.86, and 0.02 at 0.83; binomial calculation.) The coverage clause therefore has low
  power against exactly the undercoverage in finding 1.
- **The SE-ratio clause is the likelier failure, and the plan does not mention it.** It fails
  when the 99% bootstrap upper end is below 0.93. The pilot's supported SE ratio is 0.79 at EY1,
  so that clause probably binds there.
- **At the 0.01 level, D2 may lose the reading entirely.** At 0.01 the supported share is 1.4% to
  1.8%, so R = 8,000 gives about 110 to 145 supported replicates. That is close to 2(b)'s
  100-replicate threshold. Below the threshold the cell is not read at all. A higher level then
  makes the reading weaker, not stronger. This is a "pass by not being measured" route the
  declaration must close. Fix: R at this cell targets at least 400 supported replicates for every
  candidate's label, or the cell is read with a declared minimum sample. A cell or estimand pair
  below that minimum reads as a failure for a candidate that rests `supported` on a pretest.
- **A coarse posterior gives no support for the plan's odds.** Under a Jeffreys prior, 38/43
  gives a posterior probability of about 0.09 that the misses' coverage is at least 0.935, and
  about 0.50 that one estimand passes 2(b)'s coverage clause at n = 200. Both estimands and the
  SE clause must pass, so the overall probability is lower. Finding 1's oracle points lower still.

Rev 5 should drop the numeric judgements, or replace them with this calculation and its
assumptions. The "about 0.85 on D1's cells" figure should stay a judgement. It rests on D1
margins, which is fine, but it is not a probability.

Optional, cheap, and recommended before the full D2: run `cand5.py` on `re_lnorm1_J30` alone at
R = 4,000 to 8,000. That is about 40 core-minutes at D1's roughly 0.3 s per fit. Its seeds must
be neither `d1:` nor `d2:`. Read the selected coverage and SE ratio under F3 and under the
finding 1 fix. This decides the leader before 14 core-hours are spent.

### 3. `Tw`'s null distribution: approximately right, conservative for small clusters, slightly liberal for one giant. 0.001 is a defensible convention.

The derivation runs as follows.

1. Under independent rows, write `S_hat_g = sum_{i in g} phi_i - s_g sum phi`.
2. With `Q_g` the *observed* sum of squares, the diagonal terms of `T` cancel against
   `sum_g e_g` up to the centring terms. So `T - sum e_g` is about
   `2 sum_g sum_{i<j in g} phi_i phi_j`.
3. That sum has mean 0. Its variance is about `2 sum_g (Q_g^2 - R4_g)`, where `R4_g` is the sum
   of the fourth powers of a cluster's curve values.
4. The reference `c chi2_nu` has variance `2 sum_g e_g^2`, which is at least that.
5. The cross-product sum is also more symmetric than `c chi2_nu`, which is right-skewed.

Two consequences follow:

- **Small clusters: conservative.** For pairs, `Q^2 - R4` is about half of `Q^2`, so the
  reference variance is about twice the true variance, and the upper tail is thinner than the
  reference.
- **One giant cluster: approximately exact.** There `R4/Q^2` is about `1/m`, `T` is about
  `S_g^2`, and `T/e` is about chi-square with 1 df if the cluster total is normal. The plan's
  "exact" should read "approximately exact": `Q` is estimated, and the centring enters.

The oracle levels at a nominal 0.001 agree:

| design | P(reject), normal curve | P(reject), skewed curve |
| --- | --- | --- |
| equal 10x10 | 0.0003 | 0.0000 |
| equal 100x2 | 0.0000 | 0.0000 |
| giant 0.3 | 0.0015 | 0.0018 |
| lnorm1, J = 30 | 0.0027 | 0.0009 |

The pilot's 0 to 0.1% withheld at `iid_giant0.1` matches the giant case. The ANOVA F test
withheld 1.7% to 4.9% there. Replacing it is a real improvement and should stay.

Plan section 2 (F4) says the small-cluster level "rests on the pilot, not on a theorem". Rev 5
can state the conservative bound above instead. Two other items should be recorded as
conventions:

- the slight excess at one giant cluster, which goes up to about 2x nominal in the oracle;
- the low power with pairs.

The power loss is harmless where masses are equal, because there `Krho_ik = J` for any rho. With
unequal pairs it costs power.

Choosing 0.001 is a choice of false-alarm rate. It is not a coverage guarantee, and no level
fixes finding 1. I would keep 0.001 under the finding 1 fix, because there a rejection only
widens the df, and drop candidate 2.

### 4. Rule 1 holds.

At equal masses, `K0 = J` and `Krho_ik = J` whatever rho is. A rejection by `Tw` therefore leaves
`K` unchanged, and V3 equals today's variance to 1e-15. Ktest's label noise is the only residual
source of difference, about 0.1%, unchanged from D1. Adding `re+_equal100` to test this under a
rejecting `Tw` is right. `min()` of counts introduces no failure of rule 1. Rule 1's
variance-identity check for V3 only (change 4) is a consequence of withdrawing V3a, V3t and V3h.
It needs no decision.

### 5. The ATT reading is principled, provided D2's smoke run asserts the library's label.

Reading the lower of the candidate's label and the library grid's label scores the label users
actually receive. Clustered ATT is `experimental` in the grid today, and that status was not
granted after D1. Earlier rounds checked that the ATE is identical with and without ATT in the
request. The smoke check on 50 replicates per cell is the right guard.

Two conditions:

- The smoke run must also assert that `experimental` is the label the library emits for the
  clustered ATT. The plan's probe reports this, but it should be pinned in code.
- The ATT coverage figures must be printed and filed as their own finding: 0.77 to 0.79 at
  `mix6` today, 0.84 under F3, and 0.93 to 0.94 at `ct_equal40`. Finding 2 of the plan already
  proposes this.

On those conditions the reading takes no evidence away from D1's rules. It stops scoring a label
nobody receives.

### 6. The conservative-side clause is defensible on its logic. It was written after D1, so it needs Eric's decision and a filed owner row before D2.

The clause's logic holds. Where a candidate's variance equals today's to 1e-12 in every
replicate, a conservative SE ratio says nothing about the candidate. The clause never waives
coverage or the anti-conservative side, which is an improvement on R4-1. It also treats every
candidate alike, because all of them carry V3, so it does not favour F3.

Still, it was drafted after seeing which cells went red, and it waives a gate on a conservatism
nobody has diagnosed:

- `ct_equal40`, `ctk20_equal40` and `ct_equal100` (1.04 to 1.13);
- its stated mechanism is an influence curve that ignores the variance removed by the fitted
  propensity. That is plausible, but no one has measured it.

Rev 5 should do three things:

- **(a)** File the new finding with its D1 numbers *before* D2 starts, as the declaration's owner
  row.
- **(b)** State that the clause applies on the conservative side only, and that the cell's D2
  reading prints "today's reading, owned by X", not "pass".
- **(c)** State whether the clause carries into the registered release study of plan.md section 8.
  If it does, the release ships `supported` intervals at those cells with a documented
  conservatism of up to about 13%, and the docs must say so.

This is decision 7 and stays with Eric. The plan says the clause was written after D1; that is
the right disclosure.

### 7. L3 and `iid_mix30` choose which failures gate after seeing them. They are Eric's decisions, and the asymmetry should be stated.

`mix6` ATE and `mix30` fail for the same stated mechanism, row-sparse arm mass (plan finding 9).
The proposal handles them differently:

- `mix6` stays gating, and L3 is introduced, which the plan says is right "for the wrong
  reason";
- `iid_mix30` is declared non-gating.

Each choice can be defended alone. L3 labels less, which is the safe direction. `mix30` fails
under every candidate, so gating on it makes "none passes" certain. Together they look like
fitting the rule set to D1's failures.

The consistent options are these:

- **(i)** Both cells report under the sparse-arm finding, and neither gates. L3 is dropped (the
  plan's option 2(b) plus decision 3).
- **(ii)** L3 is adopted as an interim rule, labelled as fitted to `mix6`, with `cvp` 12x15's loss
  of `supported` (0.99 to 0.45) stated in the docs, and with `iid_mix30` reported.

Either way Eric decides, and rev 5 should present the pair as one decision, not two. I lean to
(i). L3 costs real `supported` coverage on cluster-randomised designs whose intervals the probes
measure as conservative, 0.97 to 0.99, and it does not reach the mechanism.

### 8. The NaN fix is a bug fix. It needs no decision.

D1's rule 2(b) NaN reading (D1 result, finding 1) changes no threshold. Rev 5 should record the
corrected code next to the declaration's commit.

### 9. Unread sources: disclosed correctly, but one sentence over-reaches.

The plan says plainly that MacKinnon–Webb (2017, 2018) and Conley–Taber's full text were not
read, and it attributes the claims to MNW 2023's account. That is fine. However, section 2 (F3)
concludes "there is no interval with a theorem behind it here".

Conley and Taber do give a confidence interval with an asymptotic justification under fixed
treated groups. It rests on exchangeability of the treated and control errors, which this
setting does not meet. The plan's own next clause says the setting meets "none of these
conditions". Reword (F3) to "no interval whose conditions this setting meets (by MNW 2023's
account of MacKinnon–Webb and Conley–Taber, not read first-hand)". Do not cite either source for
any numeric claim. The conclusion that only the label is honest is unaffected, because it only
withholds.

Section 2 (F2.2)'s Welch bound is correct as stated. From `a^2 + b^2 <= (a+b)^2`,
`df >= min(J_1, J_0) - 1`, with near-equality when the smaller arm carries the variance.

### 10. Decisions for Eric: which truly need him

| # | needs Eric? | why |
| --- | --- | --- |
| 1 ATT stays `experimental` | confirm only | It is the status quo grid label. Filing the ATT finding is routine. |
| 2 L3 | **yes** | It is a post-D1 label rule with user-visible loss of `supported`. Present it jointly with 3 (finding 7). |
| 3 `mix30` non-gating, sparse-arm finding | **yes** | It removes a cell from gating after seeing it fail. |
| 4 dominant cluster with correlated curve withheld | short confirm | It follows rev 4.1's decision 1 under the uniform convention, but it is user-visible, at 73% to 81% of fits. |
| 5 `re+_fewlarge` loses `supported` | **yes, reframed** | Under the finding 1 fix it stays `supported`, at 0.961 coverage in D1. Eric chooses between design-count labels with correlation-aware df and correlation-count labels with a selected supported set. |
| 6 may `supported` rest on a pretest | **yes** | This is the substantive question behind finding 1. My recommendation is no, for the label; yes, for the df. |
| 7 conservative-side clause | **yes** | It is post-D1 and waives a gate (finding 6). |
| 8 rev 4.1's decisions | no | Unchanged. |

So decisions 2, 3, 5, 6 and 7 need him, with 2 and 3 as one item and 5 and 6 as one. Decisions 1
and 4 need only a confirmation line. Decision 8 is nothing.

### 11. Smaller items

- **Section 4 table and section 7 "expected outcome".** Add the supported SE-ratio column from
  rank5: 0.79 and 0.87 at `re_lnorm1_J30`. It is the clearest evidence for finding 1, and the plan
  printed coverage without it.
- **`ctk12_equal40` with R = 4,000 "what L3 costs".** Keep it if L3 stays. Under option (i) of
  finding 7 it becomes a plain coverage reading.
- **Candidate list.** If the finding 1 fix leads, the controls stay (6, 7, 8). Candidate 2 (`Tw`
  at 0.01) should be dropped or kept as a declared control, since a higher level cannot fix
  selection. Candidate 4 (`K0` in IK form) is fine.
- **Rule 4 tie order.** Rev 5 must restate it for the new candidate set, so that the order is
  fixed before the first replicate.
