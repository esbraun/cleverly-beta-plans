# X54 plan review 2 (confirmation of rev 2)

**Verdict: amend then implement.** Counts: 0 blockers, 3 majors, 5 minors, 0 nits. All four
blockers and five of the six majors from review 1 are fixed correctly. The rev 2 separation rule
(m1) does not do what PR A needs. Two new majors come from the rev 2 material, in part (c) and
S-h. Each needs a plan-text change only, with no new study design.

Reviewed against cleverly-tmle `709e2207` and `rows/X54/plan.md` rev 2 (section 9). Scratch
checks: `/tmp/claude-0/x54-review/si_rev2.py` and `irls_ratio.py`.

## Review 1 findings: fix verified

| finding | rev 2 fix | verdict |
| --- | --- | --- |
| B1 S-i control | `paired_attributable`, law with a third treatment node | **fixed.** The stand-in for the rev 2 law gives plug-in coverage 0.583 on firing draws against 0.993 on non-firing draws at n = 200, so clause (ii) has power and reads the node, not the cell size (command below). `si_design(200)` reproduces node-4 share 0.794 and flag probability 0.457 |
| B2 "one" cell | dropped; 2.5(6) shows the all-ones node puts a single-cause regimen on its bound; contrast witness | **fixed.** 2.5(6) is correct |
| B3 S-h gate | variance-ratio lower end, L1 non-inferiority, stacked control, R = 4,000 | **fixed in intent**, with two new defects (N3, m2, m3). Sizing reproduces: non-inferiority 0.995 and 0.923 at 6% and 10% discordant draws; variance ratio 0.925 at k = 8 in the heavy case |
| B4 propensity | `_known` and `_estimated` arms on the same draws; a count passes when both pass; part (c) reads the worse of the two | **fixed** |
| M1 `:2881` | dropped, refusal pinned | **fixed** (3.1 text checked against `_nuisance.py:2881`, `:1128-1129`) |
| M2 package GLM | reported arm, lost share in the docs, Q15 | **fixed** (see Q15) |
| M3 unequal R | one 2,000-draw set for all candidates, calibration margin of 2 counts | **fixed** for the comparison itself; it creates N2 |
| M4 empty fold | (C) refused below J = 2V (R5), read as withheld, admissible from max(F(A), 2V) | **fixed**; m1 below on the trigger |
| M5 family-wise | expected floor, plug-in family probability ≥ 0.95, R up to 6,000 | **fixed**; reproduces 0.954 over 38 cells and 0.947 over 44 at coverage 0.925, R = 4,000. See m4 |
| M6 what a floor certifies | option (a); 2.2, 2.3 and 5.8 state "lower end 0.90, about 0.91" | **fixed** |
| m1 separation | `after ≤ 1e-8 × null deviance` | **not fixed**: N1 |
| m2-m10, n1, n2 | as section 9 | fixed. Anchors checked: `influence.py:583`, `tmle.py:6119-6150` (`_estimates_for`, within-fold renormalisation), `inference.md:443-445` |

## Findings

### N1 (major). The rev 2 separation rule still raises on most separated draws

Separated deviance at the iteration cap divided by the null deviance, for the first 12 separation
failures on `equal40` at J = 4 (the plan's `irls.py` with the ratio printed; columns: rows,
events, null deviance, last deviance, ratio):

```console
$ PYTHONPATH=. python /tmp/claude-0/x54-review/irls_ratio.py
(29, 27.0, 14.56, 9.16e-08, 6.3e-09)    (34, 29.0, 28.39, 2.42e-07, 8.5e-09)
(42, 41.0, 9.45, 3.53e-07, 3.7e-08)     (26, 3.0, 18.60, 1.00e-07, 5.4e-09)
(36, 31.0, 29.01, 8.76e-08, 3.0e-09)    (55, 54.0, 10.00, 2.02e-07, 2.0e-08)
(32, 27.0, 27.74, 4.08e-06, 1.5e-07)    (32, 31.0, 8.90, 1.94e-07, 2.2e-08)
(41, 38.0, 21.46, 6.39e-07, 3.0e-08)    (22, 8.0, 28.84, 7.83e-08, 2.7e-09)
(40, 39.0, 9.35, 2.17e-07, 2.3e-08)     (19, 7.0, 25.01, 1.68e-06, 6.7e-08)
```

Seven of the 12 exceed 1e-8, so they keep raising. Most of S-b's 8-9% study-learner loss at 4
clusters would stay. G1 counts it as misses, which charges the shipped estimator for an artifact
of the study learner. The planned tests at 40 and 320 rows would not show this.

**Remedy.** Detect complete separation directly. For example: the target is binary on the fitted
rows and every positive-weight fitted value lies within 1e-6 of its target. That covers all 12
cases above, and a fractional target can never meet it. Alternatively, use a ratio threshold of
1e-5, which covers the largest observed ratio of 1.5e-7 with margin. Add these 12 designs (or the
probe seeds that produce them) as test fixtures that must not raise.

### N2 (major). On the 2,000-draw set, the absolute admissibility rule is a chance event for (A) itself

Rule 1 requires validity (G1 at R = 2,000) at every count at or above F_f(A). F_f(A) itself was
set on 4,000 draws. At R = 2,000, G1 passes an all-draw coverage of 0.93 with probability 0.986
(reproduced). A point family with a floor of 6 has 9 counts × 2 laws × 2 configurations, so (A)
stays admissible with probability about 0.986³⁶ ≈ 0.60. (C) faces the same odds, so whether the
default variance changes (rule 4) rests largely on which candidates survive by chance.

**Remedy.** Define admissibility for (B) and (C) as paired non-inferiority to (A) on the same
2,000 draws: the 99% lower end of the all-draw coverage difference above −0.02 at every count at
or above max(F_f(A), 2V). Pairing makes this far better powered than an absolute floor. Treat (A)
as admissible from F_f(A) by construction. Compute the family-wise admissibility probability in
the design test.

### N3 (major). S-h's variance-ratio gate reads the mean of se², which outlier SEs inflate

The source's machine-learning failure at small m is "several outlier point estimates and variance
estimates" (`sources.md` §4). A few very large SEs raise mean(se²)/var(ψ̂) while most draws carry
SEs that are too small. The one-sided lower-end clause then passes exactly in the failure it is
meant to catch. Non-inferiority guards only L1. On L2 and L3, only G1 (about 0.91 coverage) is
left.

**Remedy.** Add a tail-robust clause to the caveat rule on every positive cell: the shown-only
coverage 99% lower end of at least 0.92 (the calibration band's lower leg, which reads coverage
directly), or a variance ratio computed from a trimmed or median-based se². Size it in the design
test; at R = 4,000 a true coverage of 0.95 passes with probability about 1. Keep the median SE
over SD as a reported column.

### m1 (minor). The R5 trigger should read the split, not J < 2V

With `stratify_folds` set, the grouped split comes from `StratifiedGroupKFold`
(`learners/crossfit.py:1257-1261`), which does not balance cluster counts. A fold can then hold
one cluster at J ≥ 2V. The default (`"none"`, `tmle.py:1300`) uses `random_partition`, which
does balance them. **Remedy.** Refuse when any fold of the drawn split holds fewer than 2
positive-mass clusters, and print J and V in the message as planned.

### m2 (minor). S-h's stacked control variant (1) cannot run

Row-level folds with `id=` are refused by `check_integrity` (`crossfit.py:1081-1111`, "Every row
of a cluster must land in the same fold"), so the pilot will always fall to variant (2). Variant
(2) feeds a full-sample interpolating fit through the stacked targeting and variance code. That
is the no-fold-refit control review 1 proposed, and it is acceptable, but it shows overfitting
through the stacked reading, not a cross-fitting finite-sample failure. **Remedy.** Declare
variant (2) only, and say what it targets.

### m3 (minor). "On L1, where the GLM is correct" contradicts 5.1

5.1 (B4) says the main-terms outcome is misspecified on `equal10`, because the cluster latent
enters it. **Remedy.** Say that L1's GLM is the committed parametric baseline: correct propensity,
outcome misspecified only through the latent. The non-inferiority clause then reads "no worse
than the evidence the caveat rests on", which is what it measures.

### m4 (minor). Plug-in family sizing from 400-draw pilots is optimistic

A pilot coverage has an SD of about 0.011 at 400 draws. The plug-in family probability treats a
pilot reading of 0.93 as the truth, while the true value may be 0.915. The guide's predictive
rule exists for this case. **Remedy.** Integrate the pilot uncertainty (beta posterior per cell),
or state that the 0.95 is a plug-in figure and leave the 6,000 cap as is.

### m5 (minor). S-i constraint (3) holds at n = 200 only, and the supplement is about 3-4 times the plug-in SE

At n = 100, `si_design` gives flag probabilities of 0.22, 0.23 and 0.31 for nodes 1 to 3, so the
n = 100 cell mixes several flagged nodes. Stand-in for the rev 2 law (IPW product-limit, not the
LTMLE):

```console
$ for n in 100 200 400; do python /tmp/claude-0/x54-review/si_rev2.py $n 4000; done
n=100 … node-4 firing share=0.689  plug-in: firing 0.645 non-firing 0.984 | supplemented: firing 1.000  median SE ratio 3.99
n=200 … node-4 firing share=0.461  plug-in: firing 0.583 non-firing 0.993 | supplemented: firing 1.000  median SE ratio 3.62
n=400 … node-4 firing share=0.215  plug-in: firing 0.381 non-firing 0.989 | supplemented: firing 1.000  median SE ratio 2.99
```

**Remedy.** State that the firing split is by node 4, and report draws with several flagged
nodes separately. Put the measured width cost (m5 of review 1) in the docs as planned: at this law
the supplemented interval is valid but wide.

## New material with no finding

- **S-i paired clauses and third node.** Clause (ii) compares firing with non-firing draws of the
  same cell. These differ in more than the node (the follower count is random), but every
  difference stems from the firing event, which is the event the claim concerns. The 2.5 per-unit
  Minkowski bound is correct for any within-unit correlation. The unclustered cross-node terms
  vanish as martingale increments.
- **Dual exact and estimated propensity arms:** consistent across 5.1, 5.7 and 5.8. The budget
  arithmetic reproduces (jackknife 63 s per draw × 2 × 2 × 2,000 = 140 CPU-h).
- **S-e:** the deflated control is an instrument-resolution check and is acceptable as such. The
  8,000-draw ceiling and the 12 CPU-h budget are consistent.
- **Family-wise rule:** fixed before the pilot, with no post-run tuning.

## Q15

**Agree: report the package-GLM arm and do not gate it.** On draws where both learners run, the
fits coincide: the MLE is unique, and the package GLM raises only at separation. A package-GLM user
therefore loses availability, through an error, not interval validity. One condition: publish the
study learner's shown-only coverage separately on the draws where the package GLM raised and on
those where it ran. A reader can then see that the gated coverage is not carried by the separated
draws, which package-GLM users never get an interval for. With N1 fixed, that split is meaningful.

## Review 3 (confirmation of rev 3)

**Verdict: implement.** No new blockers or majors. N1, N2, N3, the five minors and the Q15
condition are fixed correctly (rev 3 section 9, "Rev 3: plan review 2"; text checked at
`plan.md:72`, `:173`, `:749-750`, `:1202`, `:1354`).

- **N1 fixtures.** All 12 seeds in `diag/separation-seeds.txt` raise at `709e2207`. On each, the
  target is binary on the positive-weight rows, and the largest |y − fitted| at the iteration cap
  is between 1.9e-8 and 7.5e-7, so the new 1e-6 rule keeps all 12
  (`PYTHONPATH=. python /tmp/claude-0/x54-review/n1_check.py`; for example
  `9204121 [(True, 7.51e-07)]`, `9204163 [(True, 2.86e-07)]`). The largest is within a factor of
  1.3 of the tolerance. A tolerance of 1e-4 would leave more room, and a fractional target still
  cannot meet it (optional, not a finding).
- **N2 sizing.** Hand check of the per-cell clause at a margin of −0.03, R = 2,000, 6% discordant
  draws, true difference 0: SE = √(0.06/2000) = 0.0055. A pass needs an observed difference above
  −0.03 + 2.576 × 0.0055 = −0.0159, which is z = −2.90, so the pass probability is 0.998. That
  matches `sizing-output-rev3.txt` (0.9981; family of 36, 0.998³⁶ = 0.935). The pooled clause
  (−0.01) passes a true difference of −0.005 with probability 1.000 and rejects a true difference
  of −0.01 with probability 0.995.
- **N3.** `shown_coverage_lower` (0.92) passes a true 0.95 with probability 1.000 and 0.94 with
  0.992 at R = 4,000. Outlier SEs cannot carry it.
- **Minors.** m1: the R5 trigger reads the drawn split. m2: only the no-fold-refit control is
  declared, with its target stated. m3: the L1 wording is fixed. m4: the predictive figures are
  reported beside the plug-in one. m5: draws with several flagged nodes are a separate group, and
  the width numbers are quoted.
