Amend then implement. Wave A nuisance addendum only, no study launch approval.

Plans b0170f47c228, plan revision 2, library fe4325f3f1d including X237.
One blocker, one major, no minors or nits. Static review only. No Python, tests, fits or studies.
C denotes src/cleverly and S denotes tests/studies.

| Claim | Verdict |
| --- | --- |
| Roster and roles | S/curve_levels.py:85–171,194–250 and C/_support_rows.py:6109–6116,6134–6142,6165–6174,6245–6279 agree. Per arm the smaller rung gives 3×10 + 9 + 3 + 9 = 51 and the larger 9 + 3 = 12. Doubling gives 126 positives across 16 streams. G17 must retain the unscored plans. |
| Nuisance standard | CellProbabilities, CellMeans and AdditiveLogistic reproduce the owner roles. The projected ridge, convex selector and G17 tree serve only the study. The finite domain justifies the in-sample Donsker marker under C/_support.py:1823–1918. The unmarked tree uses the outer split. No reduced conditioning on estimated indices, learner certification, new estimator, plot or support key. Width needs finding 1. |
| Rate argument | Sound conditionally. With probability tending to one every fixed inner validation cell has mass bounded below. In the aggregate validation norm, excess loss relative to the saturated candidate gives D² ≤ O_p(1/n) + D O_p(1/√n) for distance D to truth, including finite downstream pseudo-response perturbations. Each split therefore has the same order of error. Averaging the fold trees with common coefficients and replacing the other predictions by stable full refits preserves that order. Shared pseudo-responses do not require independent tuning losses. Actual numerical transfer needs finding 2. |
| Risk recovery | C/datasets/survival_point.py:55–119,159–170,465–480,569–598 and C/longitudinal/sequential.py:520–540,2469–2509,2986–3019,4150–4165,5076–5092,6179–6207,6275–6305 agree with one assignment, retention before event, prior survival and carried risk. Removing current retention from the retention risk measure is correct. C/learners/kept.py:1–14,30–120 supports fold-specific reconstruction. Initial-risk products remain diagnostics. |
| Sparsity and uncertainty | tests/unit/test_curve_levels_support.py:16–40,170–306 gives evolving-history minima 4.724571 and 0.480695 per 2,000. Multiplying by 0.8² gives approximately 3.024 and 0.308 for inner training. Exact conditional split counts remain required. Preserve disjoint roots, fit-level dependence, all failures and existing red readings. Exact population integration removes evaluation sampling noise only. Summarize uncertainty across independent draws after aggregating folds, never treating folds as independent replicates. |

## Findings

1. **Blocker. The in-sample evidence can pass with understated dimension.** Addendum lines 89–100,129–143,189–214 specify a family marker and key parity. C/_design_width.py:404–412,605–624 uses only input width as a lower bound without a declaration. C/longitudinal/_node_widths.py:202–273,422–463 also checks effective rows, treatment products and four times the minority event units, including fractional outcomes. S/curve_levels.py:253–263 can still see the same row and inference route. On G14 visit three, W1,W2,L2,L3 give 2×4×2×2−1 = 31 saturated columns excluding the intercept. The owner's S/point_survival_common.py:583–597 instead gives 8×(4−1)−1 = 23. C/_studied_widths.py:188–198 carries 23 forward. A stack with only a family marker would report four input columns. This also affects the existing owner evidence.

   Declare role- and law-aware widths for the widest in-sample candidate, including within-arm calls. Pin G14 Q widths 7,15,31, G15 Q width 7, and binary and three-arm saturated hazard widths 15 and 23 with within-arm width 7. Fix or coordinate the existing owner count and audit affected historical designs and labels before relying on them. Preserve predictions and old adverse evidence. Capture each target's actual contributing ratios, lower-bound and unread flags, units, limits and status separately from the support key. The final overlay can leave a wide fit experimental on the same row. G14.three_arm has four existing entries. G15 and these G31 arms have none. In particular, replacing the additive hazard with a stack containing a saturated hazard increases its width even when the saturation coefficient happens to vanish. Mutate undercount, wrong horizon and missed events. Require paired active and inactive threshold fixtures with unchanged gates, checking the actual decision and ratio per estimate. Integrate the new records with S/longitudinal_width_counts.py:103–150,469–514 and tests/unit/test_design_width_studies.py:1–9, including the G15 uncounted reason if superseded. Require the existing 99.5% evidence check and its event rule through the reviewed width workflow. Hold unsupported claims and retain all draws. No automatic extension of a historical allowance, threshold change or learner exemption.

2. **Major. Specify how the numerical fits meet the conditional proof.** Addendum lines 64–82,102–125 postpone accuracy checks. S/point_survival_hazard_properties.py:121–152 sets a fixed iteration cap and leaves solver tolerance at its default. A warning-free refit alone gives no shrinking score bound. Nor does a fixed absolute tolerance on mean validation loss imply the bound in the table. Before coding, specify a scale-aware optimality certificate for the convex solution against the saturated comparator (mean excess optimization error at most order 1/n), deterministic handling of singular ties and a check of the deployed candidate transfer. For example, use a study-only accurate logistic solve with a normalized score tolerance shrinking faster than 1/√n under local nonsingularity, or retain and average the inner logistic fits as for the trees so the adaptive bound requires no logistic refit stability. Preserve the original owner call and qualify its numerical assumptions separately. Pin inaccurate but finite, separated and tied fixtures and the failure disposition. These check implementation integrity, never learner risk.

## Later review

Before declaration, budget width evidence, compressed or replayable fold assignments and diagnostic joins alongside the expanded workload. Freeze the nonzero targeting witness, actual split law, support counts, pilot uncertainty, controls and the program-wide probability calculation under plan §§4–5 and guide/studies.md. No empirical feasibility, power or pass probability is established here.

## First-pass remediation for repeat review

Design response to 500577d6ff9f, library fe4325f3f1d. The original findings
above remain the review record. This response grants no approval.

1. [Width eligibility](wave-a-nuisances.md#width-eligibility-at-fe4325f3f1d)
   fixes the width tables and within-arm calls, exact target joins, threshold
   fixtures, 99.5% and event decisions for 114 in-sample targets per phase.
   Twelve split targets per phase have no in-sample overlay. The historical
   correction, recount, isolation of legacy labels and independent review
   remain **blocking dependencies**. No historical record changed here.
2. [Numerical contract](wave-a-nuisances.md#numerical-contract-at-fe4325f3f1d)
   replaces adaptive full refits with retained fold averages, specifies
   mean-loss and gradient-gap certificates at 1e−6/n, deterministic singular
   ties, deployment replay and failure treatment. Owner numerical assumptions
   remain conditional. Report uncertainty across independent draws.

Static source and design checks only. No fits, scripts, tests or library edits.
Repeat review before implementation and separate design review before a run.
