# X391 independent plan review check

**Proceed with rev 2.** Checked against cleverly-tmle 0f6148eb. All six recommendations stand with the numerical corrections below. No production change.

| Finding | Check |
|---|---|
| 1 · Major, mass range | Confirmed. At V=10 ratios 100 and 1,000 required 2,972 and 30,063 per fold. A single .001 among 1,000 otherwise unit weights now passes 4,000/4,000 with .958 fold coverage. |
| 2 · Major, minimum | Confirmed. Of 20,000 random splits at n=1,000, 10% treated, V=10, 1,981 → 15,088 shown. Recovered normal intervals covered .9224. The two-unit floor applies even when the average passes. |
| 3 · Minor, study screen | Confirmed for learned-rule-strata. Rev 1 loses S0 and the marginal in 1,177 bounded and 1,203 binary draws per 2,000. Rev 2 loses zero. The fold-targeted minimum is 209 (review reported 32). |
| 4 · Minor, separate update | Confirmed. At 200 rows, ten folds and fair assignment, 961 → 4,486 of 20,000 shown with .93290 normal coverage. Keep an independent failure kind for X406. |
| 5 · Minor, unseen mass | Confirmed. With p=.02 and weight 20, 805/4,000 samples of 80 had no heavy row, close to .98^80=.19865. All 805 passed and neither report covered once. |
| 6 · Minor, complexity | Confirmed. At scales 1e−200, 1 and 1e200, 7 failed and 8 passed, and 36 failed while 37 passed at half weight 4, V=10. Raw 20/20 leave-one-out raised ValueError at variance construction. |

## Derivation

Let T be the weighted mean of independent common-mean innovations X in a fold, h the normalized masses and S the sum of squared shares. Innovation i contributes h_i² Var(X_i) to Var(T). In the expected sum of squared h_j(X_j−T) it contributes that same amount times
`(1−h_i)² + Σ_{j≠i} h_j² = 1−2h_i+S`.
Thus the worst coefficient loss is 2 max h−S. With m equal shares and common variance σ², true variance is σ²/m, lost variance σ²/m². Summing both with factor 1/V² gives loss B/A exactly, A=Σ1/m_v and B=Σ1/m_v².

For randomly assigned folds use one reference distribution of positive unit masses. Divide by their pooled mean to get q, write H=max q and c=mean(q²)−1. Substituting common first and second moments gives reference maximum share H/m_v, S=(1+c)/m_v and reference variance proportional to (1+c)/m_v. Averaging the coefficient losses in proportion to those variances gives (2H−1−c)B/A. This combines a worst coefficient with common reference variance weights. It is a design approximation, not a bound for arbitrary realized folds. A fold can have a smaller mean mass or a different distribution of shocks. With supplied labels use the minimum size in all V slots to avoid borrowing strength across deliberately different groups.

For iid positive pairs (w,X), E[mean(w) T]=E[wX], so bias relative to E[wX]/E[w] equals −Cov(mean(w),T)/E[w]. Cauchy–Schwarz bounds its magnitude by sqrt(C Var(T)/m) for population squared coefficient of variation C. Squaring the summed bounds and using Cauchy again gives C A Σ Var(T_v). Independent fold variances add, so after dividing both by V² the relative squared bias budget is C A. Plug in c and require `1−(2H−1−c)B/A ≥ .8649(1+cA)`. The fixed-design projection and random-ratio stresses have different assumptions. Neither justifies conditional coverage, particularly with common training data.

For a separate linear arm intercept solve, k_v independent errors lose one residual degree of freedom. At constant g=mean(k_v/n_v), raw variance in units of σ²/V² is Σ(k_v−1)/(g n_v)² against true Σ1/k_v. Use the additional allocation comparison in the plan. At 8/72 then 72/8 it keeps only .351 of variance. Pooled targeting has no such solve in validation.

## Paired attacks

Run `probes/rev2.py`, `witnesses.py`, `recount.py` and `other_designs.py` from cleverly-tmle with src and repository root on the import path, one numerical thread. No registered study is run. For observed means the first sample in every cell checks both points, curves and 95% limits against actual fits. Subsequent samples use noise.py's skew-t arithmetic. Each entry below is count with today's fold / stacked coverage for that subset. A dash means no such draws. Rev 2 publishes no fold interval in the withheld subset.

| Law | V | rows per fold | Withheld | Shown |
|---|---:|---:|---|---|
| Equal | 10 | 1 positive, 1 zero | 4000 .000/.951 | — |
| Equal | 10 | 2 | 4000 .814/.954 | — |
| Equal | 10 | 3 | 4000 .893/.955 | — |
| Equal | 10 | 7 | 4000 .934/.956 | — |
| Equal | 10 | 8 | — | 4000 .936/.950 |
| Fair X | 5 | 26 | 1324 .932/.959 | 2676 .966/.951 |
| Fair X | 10 | 15 | 4000 .950/.954 | — |
| Fair X | 10 | 35 | 3172 .959/.982 | 828 .908/.844 |
| Fair X | 10 | 37 | 1703 .921/.964 | 2297 .974/.946 |
| Fair X | 10 | 48 | — | 4000 .946/.947 |
| Fair X | 50 | 48 | 4000 .913/.944 | — |
| Fair X | 50 | 124 | 3982 .941/.953 | 18 .111/.000 |
| Fair X | 50 | 128 | 2719 .921/.965 | 1281 .966/.920 |
| Rare X | 10 | 8 | 3195 .234/.969 | 805 .000/.000 |
| Three heavy | 10 | 100 | 4000 .949/.951 | — |
| Three heavy | 10 | 140 | — | 4000 .956/.956 |
| One thin | 5 | 3 then 100 | 4000 .829/.958 | — |
| One thin | 10 | 3 then 100 | 4000 .857/.952 | — |
| One thin | 50 | 3 then 100 | 4000 .928/.951 | — |
| One thin | 50 | 4 then 100 | — | 4000 .938/.952 |
| Lognormal | 5 | 40 | 17838 .967/.980 | 2162 .673/.731 |

All use Y=5+X+uniform noise on [−.1,.1]. Fair X is Bernoulli(.5) with w=1+3X. Rare X is Bernoulli(.02) with w=1+19X. Lognormal uses X=w=exp(.5Z) for standard normal Z. Else X=0, with three weights of 8 together in fold one or zeros padding the thin fold. Counts here exercise the random partition branch. For 50 folds with four positive then 100 the random loss is .09108, supplied loss .25. At three it is .14090 even in the random branch. The policy suppresses some sound intervals. It can select very poor subsets, even for bounded weights. Only 18 passed in one tail. These are diagnostics of the rule's limits, never a calibration or a justification to tune the line.

### Rare arms and updates

For the normal-reference stress, sample k_v from Binomial(n/V,p), then independent uniform treatment effects on [−1,1]. Count eligibility on 20,000 designs and coverage on the first 5,000 with both arms present throughout, excluding empty-arm draws from the denominator. In the table coverage is the fold result before withholding. The stacked comparison pools the treated units. This matches the review's reference calculation apart from enforcing the two-unit floor.

| n, p, V | Occupied | Rev 1 → rev 2 shown | Withheld / shown coverage | Stacked on shown |
|---|---:|---:|---:|---:|
| 1000, .05, 5 | 19996 | 6061 → 14935 | .904 / .922 | .937 |
| 1000, .08, 10 | 19958 | 57 → 3437 | .912 / .929 | .945 |
| 1000, .10, 10 | 19993 | 1981 → 15088 | .923 / .924 | .941 |
| 5000, .10, 50 | 19978 | 0 → 15450 | .928 / .937 | .956 |

The update check uses independent normal errors, a fitted arm mean in each validation fold and a constant reference fraction estimated across folds. The 4,486 shown require both allocation comparisons and both count checks. They still leave 15,514 designs flagged. At k=1 per arm the loss is complete. X406 has a real decision to replace.

### Library witnesses

In witnesses.py the original five-fold singleton printed 3 (3,3) versus stacked 3 (1.68694,4.31306). All 54 occupied partitions among 1,000 fail. At two rows per fold the separate linear ATE update has one row per arm, with fold coverage 0/4,000 versus stacked .817. At three, alternating treated counts 1/2 give ATT 1.16069 (.94849,1.37290) on the example and coverage .595625 versus .954063 on 3,200 draws. Every design in these three examples fails. At 8/72 and 72/8 alternating, the allocation check fails despite passing mean and arm counts, with coverage .75575 versus .94125 at 8/8.

As a separate check, fit 400 samples per V at 100 rows per fold, 10% treated, uniform X on [−1,1], Y=5+X+A(1+X), exact regressions and truth 1. The table counts hits with actual library limits on occupied fits. One 50-fold sample lacked an arm. No change to these numerical limits is proposed on passing fits.

| V | Occupied | Rev 1 → rev 2 shown | Fold hits withheld | Fold hits shown | Stacked hits on shown |
|---|---:|---:|---:|---:|---:|
| 5 | 400 | 123 → 309 | 81/91 | 295/309 | 298/309 |
| 10 | 400 | 32 → 297 | 99/103 | 275/297 | 282/297 |
| 50 | 399 | 0 → 308 | 84/91 | 286/308 | 294/308 |

### Study audit

The proposed study shortcut in independent/studies_recorded.py substitutes a minimum for the average even in the pooled branch. The actual count vectors give zero losses across 17,600 weighted calibration samples in fold-evaluated-strata, including the sample with smallest margin .039793 (bounded, replicate 4024). The corresponding 29,600 in learned-rule-strata give zero losses and a smallest margin .043331 (bounded, replicate 12415). Rev 1 would have affected S0 and margins on 5,248 bounded and 5,340 binary calibration samples in the first, 8,880 and 8,790 in the second. The checks include the full marginal share block. Neither study needs a new verdict.

The fold-targeted branch of that shortcut calls canonical_cvtmle and ten folds. The actual study uses fold_targeted_cvtmle's own seeds and two equal supplied folds from zepid_partition. Regenerate assignments and arm masks only, checking against complete draws at replicates 0 and 1599. The corrected minimum is 209 across 1,600 assignments, with no flags. Its replicate file is missing. See [§5](plan.md#5-studies) for all six available studies, remaining declaration-level groups and limits. The original study-screen.md and probes CSVs remain historical rev 1 evidence.
