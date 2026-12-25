_Independent review, third pass (the caution only), 2026-12-24. Row X329, cleverly-tmle commits `d73cb5bb...701d4410`. The text below is unedited._

**Verdict — Revise the caution before shipping.**  
**0 blockers · 4 major · 1 minor**

### Major — The warning describes an unweighted percentage

`src/cleverly/_support.py:448–457`, `docs/technical-reference/inference.md:661–667`

Suppose the rule assigns 50 rows to each treatment, with respective observation weights 20 and 1. The minority weighted share is 4.76%. The warning says at most 5% of **rows** receive another treatment, although 50% do. Zero-weight rows can similarly make the statement that every row receives the same treatment false. A stratum-specific warning also needs to identify its scope.

**Confidence high.** Say “at most 5% of the weight of the rows used for this value” and qualify the note similarly. Explain fold and stratum weighting in the reference. Add a weighted fit whose raw and weighted shares disagree.

### Major — The pooled report can inherit the wrong caution

`src/cleverly/estimators/tmle.py:1530–1531,5545–5546`

With `cv_evaluation=True`, consider two folds with minority assignment shares 0% and 8%, carrying respectively 10% and 90% of observation weight. The fold-evaluated share is 4%, while the pooled share is 7.2%. Both reports inherit the warning. Reversing the discrepancy can leave the pooled report without a warranted warning.

`estimators/base.py:402–418` explicitly distinguishes these estimators. The propagation test checks a summary on ordinary S5 fits, where the distinction disappears.

**Confidence high.** Compute each report’s condition using its own weights, retaining the existing label propagation. Test unequal fold masses in both directions.

### Major — The evidence reader and trigger disagree at exactly 5%

`evidence/coverage_by_share.py:15,23`, `evidence/marked_draws.py:36`, `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:400–405`

For 100 minority assignments among 2,000 equally weighted rows, the library computes `100 / 2000 == 0.05`. The evidence readers compute `1 - 1900 / 2000 == 0.050000000000000044`. The former warns, while the latter expression places the draw above the cutoff when compared directly with `.05`.

Consequently the stated 647 and 171 groups are not demonstrably the groups that receive and escape the warning. I could not determine how many actual draws move.

**Confidence high** in the discrepancy. Use the library’s condition codes to partition the evidence, reconcile the totals, and add a boundary regression test.

### Major — Subtraction can suppress the warning or turn it into a note

`src/cleverly/estimators/tmle.py:699–702,5561–5562`

With treatment masses `[0.95, 0.05]`, subtracting the maximum from the total gives `0.050000000000000044`, suppressing the inclusive warning. With masses `[1, 1e-17]`, subtraction gives zero despite two positive treatment masses, producing the one-treatment note.

The threshold test monkeypatches `_scarce_share`, so it bypasses both failures.

**Confidence high.** Sum the nonmodal masses directly and use a rounding-tolerant inclusive threshold. Test both numerical examples and a three-treatment case with two positive minority masses.

### Minor — The tests do not establish that the caution appears exactly once on secondary reports

`tests/unit/test_learned_rule_ovb_limits_design.py:266–277`

The omitted-variable and copy assertions convert note codes to sets. A summary printing the same warning twice passes unchanged. The main-summary assertion already checks multiplicity.

**Confidence high.** Assert the exact count of each caution code on each secondary summary.

### Checked and found sound

- **No finding** on the mathematical treatment of multiple minority arms, the separation of assignment scope from intermediate-level follower scope, or the aggregate repeat decision.
- **No finding** on `carry_support` changing labels through condition insertion, or on ordinary omitted-variable bounds and robustness-value propagation.
- **No finding** on the published interval arithmetic. The 99% Clopper–Pearson intervals for 561/647, 33/47, 420/476 and 69/80 round to the displayed endpoints. The corrected historical coverage figures agree with the permitted second check.

### Could not check

I did not rerun fits, tests or studies. The permitted evidence did not establish the number of exact-boundary draws, the resulting corrected coverage totals, or independently verify the direction of all 86 misses.