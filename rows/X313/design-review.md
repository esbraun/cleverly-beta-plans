# Design review: `clustered-arm-reference` (X313) at dd787e08e09

**Verdict: queue after fixes.** 0 blockers, 4 should-fix, 5 nits. No law, seed, size or band needs to change. S1, S2 and S3 change the
declaration, so commit them before the run. S4 changes the brief's `ckpt.py` only.

| ruling | |
| --- | --- |
| (a) `whole` on the `site24` arm means is only reported | **approved** |
| (b) `arms` on the `site` ATT is only reported | **approved**, with the reason in the docstring corrected (S3) |
| (c) sizes 80,000 / 40,000 / 4,000 | **approved** |
| the expected red, `below` on the `site24` ATT, and its diagnosis | **approved** |

## Pass probabilities

Own calculation (`power.py`), not the pilot script: exact Clopper-Pearson cut-offs, the influence function of the log SE ratio, and
order-statistic errors of the medians. The fits are the pilot's, and all figures include the pilot's own error unless the row says otherwise.

| quantity | value |
| --- | --- |
| misses of all gates but the expected red, summed | 0.0013 (5.7e-12 when the pilot is taken as the truth) |
| controls that pass a gate they must fail, summed | 0.0011 |
| primary phase (bias, 0.90 floor), 31 estimates at 2,000 fits, summed | 1.5e-7; largest standardized bias 0.033 |
| **whole study without the expected red** | **at least 0.997** (rule: 0.90) |
| the expected red passes | 0.12 (0.004 when the pilot is taken as the truth) |
| **whole study with it** | **about 0.12**, so exit code 1 is the likely end |

The sums bound the joint probability, because the gates of one cell share fits. The primary SE sanity band (0.80 to 1.20) is far from every
pilot ratio (0.96 to 1.04). The label gate had 0 disagreements in the pilot, and the lost share is at most 0.007 against 0.015.

| cell | estimate | coverage | SE/SD | least likely gate | its pass probability | all its gates |
|---|---|---|---|---|---|---|
| site | ate | 0.9623 | 0.988 | se_ratio | > 0.9999 | > 0.9999 |
| site | att | 0.9459 | 0.976 | coverage_low | > 0.9999 | > 0.9999 |
| site | ey1 | 0.9538 | 0.980 | se_ratio | > 0.9999 | > 0.9999 |
| site | ey0 | 0.9532 | 0.981 | se_ratio | > 0.9999 | > 0.9999 |
| siteu | ate | 0.9649 | 0.975 | se_ratio | > 0.9999 | > 0.9999 |
| siteu | att | 0.9451 | 0.964 | se_ratio | > 0.9999 | > 0.9999 |
| siteu | ey1 | 0.9624 | 0.971 | se_ratio | > 0.9999 | > 0.9999 |
| siteu | ey0 | 0.9603 | 0.967 | se_ratio | > 0.9999 | > 0.9999 |
| site24 | ate | 0.9686 | 1.041 | se_ratio | 0.9988 | 0.9988 |
| site24 | att | 0.9512 | 1.028 | below | 0.1159 | 0.1158 |
| site24 | ey1 | 0.9621 | 1.022 | jump | > 0.9999 | > 0.9999 |
| site24 | ey0 | 0.9607 | 1.018 | jump | > 0.9999 | > 0.9999 |
| within14 | ate | 0.9464 | 0.984 | coverage_low | > 0.9999 | > 0.9999 |
| within14 | att | 0.9524 | 1.003 | coverage_low | > 0.9999 | > 0.9999 |
| within14 | ey1 | 0.9490 | 0.999 | coverage_low | > 0.9999 | > 0.9999 |
| within14 | ey0 | 0.9542 | 1.012 | se_ratio | > 0.9999 | > 0.9999 |
| insample14 | ate | 0.9517 | 1.005 | coverage_low | > 0.9999 | > 0.9999 |
| insample14 | att | 0.9538 | 1.008 | se_ratio | > 0.9999 | > 0.9999 |
| insample14 | ey1 | 0.9527 | 1.013 | se_ratio | > 0.9999 | > 0.9999 |
| insample14 | ey0 | 0.9485 | 1.002 | coverage_low | > 0.9999 | > 0.9999 |
| fold15 | ate | 0.9515 | 1.007 | coverage_low | > 0.9999 | > 0.9999 |
| fold15 | ey1 | 0.9477 | 1.001 | coverage_low | > 0.9999 | > 0.9999 |
| fold15 | ey0 | 0.9473 | 1.002 | coverage_low | > 0.9999 | > 0.9999 |
| thin | ate | 0.9545 | 1.022 | se_ratio | > 0.9999 | > 0.9999 |
| thin | att | 0.9508 | 1.007 | coverage_low | > 0.9999 | > 0.9999 |
| thin | ey1 | 0.9536 | 1.023 | se_ratio | > 0.9999 | > 0.9999 |
| thin | ey0 | 0.9512 | 0.994 | coverage_low | > 0.9999 | > 0.9999 |
| weights | ate | 0.9590 | 1.007 | se_ratio | > 0.9999 | > 0.9999 |
| weights | att | 0.9615 | 1.023 | se_ratio | > 0.9999 | > 0.9999 |
| weights | ey1 | 0.9557 | 1.009 | se_ratio | > 0.9999 | > 0.9999 |
| weights | ey0 | 0.9588 | 1.014 | se_ratio | > 0.9999 | > 0.9999 |

| control | cell | estimate | coverage | SE/SD | must fail | power |
|---|---|---|---|---|---|---|
| former | site | ate | 0.9674 | 1.113 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | site | att | 0.9476 | 1.113 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | site | ey1 | 0.9563 | 1.141 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | site | ey0 | 0.9553 | 1.140 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| plain | site | ate | 0.9025 | 0.861 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| plain | site | att | 0.8757 | 0.821 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| plain | site | ey1 | 0.9052 | 0.880 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| plain | site | ey0 | 0.9070 | 0.883 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| reference | site | att | 0.9127 | 0.976 | coverage_low | > 0.9999 |
| arms | site | ate | 0.9837 | 0.988 | coverage_high | > 0.9999 |
| former | siteu | ate | 0.9789 | 1.122 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | siteu | att | 0.9637 | 1.112 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | siteu | ey1 | 0.9644 | 1.145 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | siteu | ey0 | 0.9625 | 1.141 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| plain | siteu | ate | 0.8996 | 0.835 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| plain | siteu | att | 0.8787 | 0.810 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| plain | siteu | ey1 | 0.8970 | 0.850 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| plain | siteu | ey0 | 0.8943 | 0.845 | se_ratio_low, coverage_low | > 0.9999, > 0.9999 |
| reference | siteu | att | 0.9161 | 0.964 | coverage_low | > 0.9999 |
| reference | siteu | ey1 | 0.9307 | 0.971 | coverage_low | 0.9995 |
| matched | siteu | att | 0.9307 | 0.964 | coverage_low | 0.9994 |
| arms | siteu | ate | 0.9905 | 0.975 | coverage_high | > 0.9999 |
| arms | siteu | att | 0.9851 | 0.964 | coverage_high | > 0.9999 |
| half | siteu | ate | 0.9834 | 0.975 | coverage_high | > 0.9999 |
| former | site24 | ate | 0.9826 | 1.197 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | site24 | att | 0.9811 | 1.183 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | site24 | ey1 | 0.9750 | 1.232 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| former | site24 | ey0 | 0.9736 | 1.229 | se_ratio_high, jump | > 0.9999, > 0.9999 |
| arms | site24 | ate | 0.9863 | 1.041 | coverage_high | > 0.9999 |
| arms | site24 | att | 0.9871 | 1.028 | coverage_high | > 0.9999 |
| half | site24 | ate | 0.9860 | 1.041 | coverage_high | > 0.9999 |

The `unlabelled` control differs from the shipped label in 13.8% to 35.7% of the `site` and `site24` fits, so it cannot pass.

## Rulings

**(a) Approved.** The pilot reads 1.069 and 1.066 for `whole`. The true value sits at the bar, so more fits do not help, and a control that passes
with probability 0.16 or 0.28 would make the study red for no reason. The declaration says that the study does not separate `whole` from the shipped
rule. No better control exists in the plan's laws. On fresh fits (`whole.py`, 40 to 120 a cell), the SE of `whole` over the shipped SE is 1.02 to
1.04 on the `site` and `siteu` arm means, where the shipped SE is 2% to 3% short, so `whole` would look better there. On the five other laws it is
0.995 to 1.003. A bar on a count bin or on the paired difference could only be chosen from the pilot, so I reject that. The exact test exists:
`test_the_plug_in_part_takes_no_factor` in `tests/unit/test_cluster_form.py`. If the shipped code were `whole` by mistake, the positive `se_ratio` gate would fail on
each `site24` arm mean with probability 0.84 and 0.72, so the study still has some sight of it.

**(b) Approved.** Coverage 0.977 is a real reading inside the bar. `arms` keeps five gated readings with power above 0.9999.

**(c) Approved.** The sum of misses is 0.0013 against 0.10. The smallest bin a gate reads is about 2,400 fits (`jump`, `site` EY0).

**Expected red: approved.** On the pilot's `site24` ATT, counts under 1.3 cover 0.909 at an SE ratio of 0.83 and a bias of 0.04 SD; counts in [1.3, 2)
cover 0.966. The ATE and arm means pass `below` with probability above 0.9999, and so does the condition on [1.3, 2). 55% of the fits below the
floor have a count under 1.3, as the text says.

## Should-fix

**S1. The overall coverage gate on the `site` ATT passes by averaging a shortfall that the pilot already shows, and the declaration does not say so.**
*Changes the declaration (text).* The gates by count stop at 3 (`BELOW`, `ABOVE` in `tests/studies/clustered_arm_reference.py`). Above that the pilot reads (`diag.py`, `seeds.py`):

| cell, ATT | count | share of fits | coverage | SE/SD |
| --- | --- | --- | --- | --- |
| `site` | under 3 (three bins) | 0.43 | 0.971 to 0.981 | 0.98 to 1.15 |
| `site` | [3, 5) | 0.25 | 0.939 | 0.91 |
| `site` | [5, 8) | 0.20 | 0.910 | 0.83 |
| `site` | 8 or more | 0.12 | 0.916 | 0.84 |
| `site` | 3 or more | 0.57 | 0.924 | 0.87 |
| `siteu` | 3 or more | 0.46 | 0.931 | 0.87 |

At the declared size, coverage over counts of 3 or more would have a lower end of 0.921 (`site`) and 0.927 (`siteu`), under 0.935. These fits carry no count-floor label. The `site` arm means
are at 0.929 and 0.934 for counts of 8 or more (43% of fits), though over all counts of 3 or more they read 0.942. The bins are in `counts.csv`, but no
gate and no sentence of the red reading mentions them. Plan review 1 saw only the 0.929 of EY0.

A likely cause, not proved: the count comes from the fitted propensity. On `site` the SD of the ATT barely moves over the bins up to 8 (0.045 to 0.050), while the
SE falls from 0.056 to 0.040. So a high count partly means a fitted slope that came out flat. The replaced rule covers 0.911 and 0.919 in the same two bins, so the
new rule does not cause it.

*Fix:* add a paragraph before the run. It gives these readings, says that the overall gate is a claim about the average over designs and not about a
given count, names the owner (F44 part d for the ATT), and says that the page and the docs will report the bins of 3 or more next to the overall
figure. Do not add a gate that is known to fail, and do not move one.

**S2. A lost attempt counts as a miss in the upper coverage gate, where it helps the gate pass.** *Changes the declaration (one gate's denominator).*
`gate_table` reads `coverage_high` over the attempts. That is conservative for `coverage_low` and the opposite here: at the allowed loss of 1.5% it hides about 1.5 points of
over-coverage. This is part of the accepted denominator rule; I raise it because the direction is wrong for this one gate. The `site24` ATE reads 0.9686 over the attempts and 0.9752 over the
kept fits. *Fix:* read `coverage_high` over the kept fits, for the positives and the controls. The misses then rise by 0.0024 (`site24` ATE), and every `coverage_high` control keeps or gains
power. If you keep the accepted rule, publish the kept-fit coverage beside it. The figure can also be recomputed after the run, so this does not void it.

**S3. The reason given for the three reported readings is wrong for two of them.** *Changes the declaration (text).* The docstring says that the pilot "puts them within its error of
their bar". That holds for `whole`. `arms` on the `site` ATT is 2.7 standard errors inside the bar: that rejected rule would pass the gate (probability 0.91), so the study does not
separate it from the shipped rule on that estimate. `plain` on `site24` is outside the bar and would fail as a control should (pass probabilities at most 0.0017 on the SE ratio and
0.0014 on coverage). It is only reported because plan 5.1 declares it on `site` and `siteu`. *Fix:* say that for each.

**S4. A checkpoint pack taken after the fits end can break the checkpoint branch.** *No declaration change (`rows/X313/study/ckpt.py`).* After the fits, the driver writes the rows as
`.rows-*.csv` in the run scratch (`_spool_directory` in `tests/canonical/regenerate.py`) and later `.columns-*/` beside it. `pack` takes every file that is not a lock, `.tmp` or
`.started`. On a mock scratch it packed both. At 4,772,000 rows of about 179 bytes the file is about 855 MB. I expect its archive to exceed GitHub's 100 MB limit (not measured), and once
that commit exists every later push of the branch fails. I estimate that the file exists for about 7 minutes. Packs run every 20, so the chance is about a third. The run itself is
not harmed. *Fix:* skip any path with a part that starts with `.rows-` or `.columns-`.

## Nits

1. The docstring gives an SE of "about 0.86 of the SD" for counts under 1.3 on the `site24` ATT. The sizing pilot reads 0.83. (Declaration text.)
2. A control must also have its interval clear 1 (SE ratio) or 0.95 (coverage) on the failing side (`gate_table`). The docstring does not say so. (Declaration text.)
3. The docstring does not say that the study is `gated`, so that the likely outcome is a published record with exit code 1, nor what a verdict red only on `below` means for shipping.
   The record and the brief handle the first part. (Declaration text.)
4. The brief should say that about 10 to 15 minutes of tables follow the last fit with no change in the checkpoint count, so the runner does not take it for a hang. (No declaration change.)
5. `CONFIGURATION` omits the count bins and the label floors, so the manifest does not hold them. (Declaration metadata.)

## Checked and right

- **Truths.** All 9 cells recomputed with adaptive one-dimensional quadrature after conditioning the normal laws (`truth.py`): largest difference 2e-16. Cluster
  sizes and weights are drawn apart from everything else, so row and cluster targets agree.
- **Law.** `draw` matches the table. The logistic propensity holds the law in every cell. The smallest treatment probability is 0.03 in `thin`. Elsewhere it is a logit in
  normal covariates, so it has no fixed lower bound, but the slopes are mild (at most 1.4).
- **Controls.** Each `Terms` reading changes only what it names. `former` is tested against a separate formula.
- **Label gate.** `expected_label` types its own floors and recomputes both counts from the fitted propensity and the rows. It shares only the choice of propensity with the shipped code
  (`_stored_variance` and the bounds). The design test has mutations for a moved floor and a dropped note. `thin` holds almost no labels (at most 0.04%), so the gate there only catches false labels.
- **Selection.** The count reads treatment, covariates and weights, never the outcome. The pilot lost 129 fits on `weights` (all withheld), 138 on `site24` (137 separation) and 1 on `siteu`. No loss in a gated cell is unclassified.
- **Seeds.** The pilot, smoke, property and primary roots gave distinct streams in a sample of 17,000 keys, and none of the 16,000 primary seeds repeats.
- **Mechanics.** I ran the driver's own `_property_artifacts` on the pilot's 1,383,000 rows (`post.py`): every table was written, only the expected red failed, 174 s, 1.7 GB peak, 47 MB
  of Parquet. Scaled to 4,772,000 rows that is about 10 to 15 minutes, about 6 GB, and about 165 MB in parts under 90 MB. One bootstrap at 80,000 fits takes 5 s. I read the resume path but did not run it.
- **Brief.** 444,000 property fits, 16,000 primary fits, 66 tests, the thread variables and the exit-code text agree with the driver.

Probe scripts and outputs are in `/tmp/x313-review`.
